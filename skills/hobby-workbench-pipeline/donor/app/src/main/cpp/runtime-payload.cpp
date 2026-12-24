/**
 * v22 运行载荷 native 实现：状态由本文件的原子变量保存，只认证并加载随 APK 发布的资产。
 * 不访问网络、不下载 DEX、不将解密内容写入应用目录；ART 可能自行管理优化元数据。
 * 宿主 NativeEntry.invoke 的 5/6/7/10 号操作转交这里，编号必须和 NativeBridge 同步。
 * 迁移包名时，本文件的平台类名不变；业务 JNI 注册路径位于 native-lib.cpp。
 */
#include "runtime-payload.h"
#include "aes_gcm.h"
#include <android/asset_manager.h>
#include <android/asset_manager_jni.h>
#include <atomic>
#include <vector>
#include <cstring>

// Native-owned states: running, ok, blocked, empty, context_error, net_error, http_error, authentication_error.
// 索引即 Java 错误码。flags 的错误优先级由下面 operation==5 的表达式决定。
static std::atomic<int> state{0};
static const char* states[]={"running","ok","blocked","empty","context_error","net_error","http_error","authentication_error","config_pending"};
static void fail(JNIEnv* env,const char* message,int code){
    state.store(code);
    if(!env->ExceptionCheck()){jclass error=env->FindClass("java/lang/SecurityException");if(error){env->ThrowNew(error,message);env->DeleteLocalRef(error);}}
}
/**
 * 格式：5 字节 V18R1 | 12 字节 nonce | 密文 | 16 字节 tag（固定开销 33）。
 * V18R1 作为 AAD 参与认证；密钥/头/nonce/tag 需与 tools/runtime/PackPayload.java 完全一致。
 * 这里与 secret.cpp 的地址解密格式不同，不能直接互换两种密文。
 */
static bool decrypt(const std::vector<uint8_t>& blob,std::vector<uint8_t>& plain){
    if(blob.size()<33||memcmp(blob.data(),"V18R1",5)!=0)return false;
    const uint8_t key[16]={0xa3,0x17,0x5c,0xe2,0x49,0xb8,0x0d,0x66,0x91,0x2f,0x74,0xc5,0x38,0xda,0x1b,0x8e};
    size_t n=blob.size()-33;plain.resize(n);
    return aes_gcm_decrypt(key,blob.data()+5,blob.data()+17,n,blob.data()+17+n,blob.data(),5,plain.data())==1;
}
/** 通过明确的 Context 读取本 APK 资产；4 MiB 是加密资产总长度上限，不是 DEX 方法数上限。 */
static bool readAsset(JNIEnv* env,jobject context,std::vector<uint8_t>& bytes){
    if(context==nullptr)return false;
    jclass cls=env->GetObjectClass(context);
    jmethodID getAssets=env->GetMethodID(cls,"getAssets","()Landroid/content/res/AssetManager;");
    if(!getAssets)return false;
    jobject assets=env->CallObjectMethod(context,getAssets);
    if(env->ExceptionCheck()||!assets)return false;
    AAssetManager* manager=AAssetManager_fromJava(env,assets);
    AAsset* asset=manager?AAssetManager_open(manager,"runtime/v18-runtime.dat",AASSET_MODE_BUFFER):nullptr;
    if(!asset)return false;
    const auto length=AAsset_getLength(asset);
    if(length<33||length>4*1024*1024){AAsset_close(asset);return false;}
    bytes.resize(length);size_t offset=0;
    while(offset<bytes.size()){
        int n=AAsset_read(asset,bytes.data()+offset,bytes.size()-offset);
        if(n<=0){AAsset_close(asset);return false;}offset+=n;
    }
    AAsset_close(asset);env->DeleteLocalRef(assets);env->DeleteLocalRef(cls);return true;
}
/** 必须先通过启动接口的 openWindow 放行；认证或 DEX 头校验失败时拒绝创建类加载器。调用方已保证 API 26+。 */
static jobject load(JNIEnv* env,jobject context){
    const int current = state.load();
    if(current!=1 && current!=8){fail(env,"Runtime gate is not approved",2);return nullptr;}
    std::vector<uint8_t> encrypted,plain;
    if(!readAsset(env,context,encrypted)){fail(env,"Bundled runtime is unavailable",3);return nullptr;}
    if(!decrypt(encrypted,plain)){fail(env,"Runtime authentication failed",7);return nullptr;}
    if(plain.size()<112||memcmp(plain.data(),"dex\n",4)!=0){fail(env,"Invalid runtime DEX",7);return nullptr;}
    // 将明文复制到 Java 字节数组，用 ByteBuffer.wrap 交给 ART；没有创建 .dex/.jar 文件。
    jbyteArray array=env->NewByteArray(static_cast<jsize>(plain.size()));
    if(!array)return nullptr;
    env->SetByteArrayRegion(array,0,static_cast<jsize>(plain.size()),reinterpret_cast<const jbyte*>(plain.data()));
    memset(plain.data(),0,plain.size());
    jclass byteBuffer=env->FindClass("java/nio/ByteBuffer");
    if(!byteBuffer)return nullptr;
    jmethodID wrap=env->GetStaticMethodID(byteBuffer,"wrap","([B)Ljava/nio/ByteBuffer;");
    if(!wrap)return nullptr;
    jobject buffer=env->CallStaticObjectMethod(byteBuffer,wrap,array);
    if(env->ExceptionCheck())return nullptr;
    jclass contextClass=env->GetObjectClass(context);
    jmethodID getLoader=env->GetMethodID(contextClass,"getClassLoader","()Ljava/lang/ClassLoader;");
    if(!getLoader)return nullptr;
    // 父加载器提供宿主 RuntimeSession/AttributionSnapshot 与原 SDK 依赖。
    jobject parent=env->CallObjectMethod(context,getLoader);
    jclass loaderClass=env->FindClass("dalvik/system/InMemoryDexClassLoader");
    if(!loaderClass)return nullptr;
    jmethodID constructor=env->GetMethodID(loaderClass,"<init>","(Ljava/nio/ByteBuffer;Ljava/lang/ClassLoader;)V");
    if(!constructor)return nullptr;
    jobject loader=env->NewObject(loaderClass,constructor,buffer,parent);
    if(env->ExceptionCheck())return nullptr;
    env->DeleteLocalRef(array);env->DeleteLocalRef(buffer);env->DeleteLocalRef(byteBuffer);
    env->DeleteLocalRef(contextClass);env->DeleteLocalRef(parent);env->DeleteLocalRef(loaderClass);
    return loader;
}
jobject runtime_operation(JNIEnv* env,jint operation,jint flags,jobject first,jobject second,jobject third){
    if(operation==5){
        // flags: bit0=routeAllowed，bit1=configReady，bit2=running，高 8 位为错误码。
        // 优先级：无 Context -> 合法错误码(3..7) -> running -> blocked -> config_pending -> ok。
        int failure=(flags>>8)&255;
        int next=first==nullptr?4:failure>=3&&failure<=7?failure:(flags&4)?0:!(flags&1)?2:!(flags&2)?8:1;
        state.store(next);return env->NewStringUTF(states[next]);
    }
    if(operation==6)return load(env,first);
    if(operation==7)return env->NewStringUTF(states[state.load()]);
    // 认证测试只返回 Boolean，不加载传入字节，也不修改当前运行状态。
    if(operation==10){
        std::vector<uint8_t> bytes,plain;
        if(first!=nullptr){auto array=static_cast<jbyteArray>(first);jsize n=env->GetArrayLength(array);if(n>0&&n<=4*1024*1024){bytes.resize(n);env->GetByteArrayRegion(array,0,n,reinterpret_cast<jbyte*>(bytes.data()));}}
        bool valid=decrypt(bytes,plain);if(!plain.empty())memset(plain.data(),0,plain.size());
        jclass cls=env->FindClass("java/lang/Boolean");jmethodID method=env->GetStaticMethodID(cls,"valueOf","(Z)Ljava/lang/Boolean;");
        jobject result=env->CallStaticObjectMethod(cls,method,valid?JNI_TRUE:JNI_FALSE);env->DeleteLocalRef(cls);return result;
    }
    return nullptr;
}
