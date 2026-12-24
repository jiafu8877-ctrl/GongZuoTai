/**
 * JNI 注册入口、外跳判断和地址常量。
 * FindClass 的 NativeEntry 完整路径和 invoke 描述符是包名迁移时的硬契约；仅改 Java imports 不够。
 * operation 1/3/4 处理外跳和地址；5/6/7/10 转交 runtime-payload.cpp。
 * 只导出 JNI_OnLoad 的规则来自 js.exports；更改库名须同时更新 CMake 与 Java System.loadLibrary。
 */
#include "secret.h"
#include "runtime-payload.h"

#include <jni.h>
#include <string>
#include <cstring>

// ---------------------------------------------------------------------------
// 外跳判断（纯函数，无副作用）：等价于原 Java navigate() 的布尔表达式
//   !isHttp || "2".equals(jumpType) || ("1".equals(jumpType) && !sameHost)
// isHttp / sameHost 仍由 Java 的 UrlRouter（android.net.Uri）计算后传入，
// 保证 URL 解析规则与系统一致，不在 C++ 重新解析以免产生安全差异。
// ---------------------------------------------------------------------------
static jboolean shouldJumpExternal(JNIEnv *env, jobject thiz,
                                   jboolean isHttp, jstring jumpType, jboolean sameHost) {
    if (isHttp == JNI_FALSE) return JNI_TRUE;
    const char *type = (jumpType != nullptr)
                       ? env->GetStringUTFChars(jumpType, nullptr) : nullptr;
    bool isType2 = (type != nullptr) && strcmp(type, "2") == 0;
    bool isType1 = (type != nullptr) && strcmp(type, "1") == 0;
    if (type != nullptr) env->ReleaseStringUTFChars(jumpType, type);
    if (isType2) return JNI_TRUE;
    if (isType1 && sameHost == JNI_FALSE) return JNI_TRUE;
    return JNI_FALSE;
}

// 启动接口与危险 scheme 都以 AES-128-GCM 密文放在本文件，解密在 secret.cpp。
// 更换地址时用同一密钥重新加密，格式为 12 字节 nonce || ciphertext || 16 字节 tag。
// 这里只保存唯一启动接口，返回 jack、openWindow、lylove、app_name，不再请求 config。
static const uint8_t kGateUrl[] = {
        0xe3, 0x9a, 0xe8, 0x6c, 0x63, 0x22, 0x49, 0x40,
        0xcf, 0x99, 0xe3, 0x3d, 0x52, 0x87, 0xee, 0x61,
        0x48, 0x81, 0x43, 0x54, 0xcb, 0xa4, 0xa0, 0xa2,
        0x28, 0x74, 0x6f, 0xb1, 0xc7, 0x84, 0xb7, 0x0d,
        0x46, 0x8f, 0xd9, 0x0e, 0xf0, 0x13, 0x23, 0x53,
        0xce, 0xd1, 0x0f, 0xc2, 0x07, 0x00, 0x8f, 0xf9,
        0x97, 0x98, 0xe1, 0xdb, 0x32, 0x30, 0x5a, 0x2a,
        0x8f, 0x45, 0x6f, 0xd6, 0x71, 0x1f, 0x87, 0x17,
        0xc8, 0x3c, 0xda, 0xe2, 0x23, 0xc4, 0xed, 0x7e,
        0x25, 0x16, 0x91, 0xd4, 0x77, 0x6f, 0x74, 0x19,
        0x6e, 0x23, 0x1b, 0x0a, 0x10, 0x06, 0xca, 0x5d,
        0x00, 0x55, 0x4e, 0x8c, 0x44, 0xef, 0xc4, 0x6a,
        0xa1, 0x68, 0x5d, 0x6f, 0xb6, 0x32, 0x4d, 0xc5,
        0xc1, 0x30, 0x68, 0x29, 0x03, 0xbe, 0x9f, 0x12,
        0x59, 0xd2, 0xb9, 0x09
};

static const uint8_t kEntryUrl[] = {
    0x82, 0xd2, 0xa0, 0x40, 0x11, 0x99, 0x4c, 0x26, 0x9a, 0x62, 0xd3, 0x22,
    0x35, 0xa8, 0x3a, 0x45, 0xac, 0xf1, 0x0e, 0xb8, 0xe9, 0xf5, 0x7b, 0x8a,
    0x20, 0x0f, 0xc5, 0x43, 0x01, 0xd8, 0x92, 0x2e, 0xd3, 0xd8, 0x4f, 0x7a,
    0x99, 0x9d, 0xc7, 0xca, 0x6f, 0xab, 0xc1, 0xe9, 0x66, 0xe4, 0x3f, 0x04,
    0x03, 0x81, 0x46, 0x87, 0x7f, 0x8f, 0x6f, 0x58, 0x88, 0x9b, 0xd9, 0x12,
    0x07, 0x45, 0xf3, 0x80, 0x83, 0x99, 0xf8, 0x83, 0xdb, 0x21, 0xe0, 0xcf,
    0x2e, 0xb3, 0x1b, 0x6b, 0xe3, 0x51, 0x73, 0x9c, 0xda, 0x3e, 0xa3, 0x50,
    0xf9, 0xd3, 0xd3, 0xcb, 0xf8, 0x97, 0x05, 0x73, 0x79, 0x17, 0x36, 0xd0,
    0x55, 0x05, 0xd6, 0x28, 0xa0, 0x28, 0x32, 0x3e, 0x67, 0x14, 0x63, 0xb8,
    0x87, 0xc2, 0x6e, 0xc3, 0x43, 0x09,
};

static const uint8_t kBlockedSchemes[] = {
        0x26, 0x30, 0x9c, 0xfa, 0xc8, 0xfd, 0xd5, 0xdc,
        0x0a, 0x38, 0xf2, 0x4d, 0xaa, 0x0e, 0xa6, 0xbd,
        0x1d, 0x2d, 0xd3, 0x0f, 0x6f, 0x32, 0x39, 0xf9,
        0xfb, 0x25, 0x7a, 0x92, 0x61, 0x67, 0xc9, 0xfe,
        0x60, 0x4f, 0xc8, 0x52, 0x1e, 0x89, 0x21, 0x04,
        0x5e, 0x3b, 0x4e, 0x7b, 0xaa, 0x20, 0xf6, 0xb1,
        0xf3, 0x2b, 0x94, 0xf9, 0xe7, 0x56, 0x90, 0x7b,
        0x15, 0x1d, 0x7d, 0xa4, 0xfc, 0x44, 0x66};

static jstring gateUrl(JNIEnv *env, jobject) {
    return secret_open(env, kGateUrl, sizeof(kGateUrl));
}

static jstring ipSiteUrl(JNIEnv *env, jobject) {
    return secret_open(env, kEntryUrl, sizeof(kEntryUrl));
}

static jstring blockedSchemes(JNIEnv *env, jobject) {
    return secret_open(env, kBlockedSchemes, sizeof(kBlockedSchemes));
}

/**
 * 稳定的单方法 JNI 边界。业务操作仍调用上方原实现，不改解密或外跳语义。
 * 参数只由同版本 NativeBridge 构造；外部 H5 不接触这些编号。
 * Object 返回只用于统一 ABI，Java 层立即按原返回类型转换。
 */
static jobject invoke(JNIEnv *env, jobject entry, jint operation, jint flags,
                      jobject first, jobject second, jobject third) {
    if (operation == 5 || operation == 6 || operation == 7 || operation == 10)
        return runtime_operation(env, operation, flags, first, second, third);
    switch (operation) {
        case 1: {
            jboolean result = shouldJumpExternal(env, entry,
                                                 (flags & 1) ? JNI_TRUE : JNI_FALSE,
                                                 (jstring) first,
                                                 (flags & 2) ? JNI_TRUE : JNI_FALSE);
            if (env->ExceptionCheck()) return nullptr;
            jclass booleanClass = env->FindClass("java/lang/Boolean");
            if (booleanClass == nullptr) return nullptr;
            jmethodID valueOf = env->GetStaticMethodID(booleanClass, "valueOf",
                                                       "(Z)Ljava/lang/Boolean;");
            if (valueOf == nullptr) {
                env->DeleteLocalRef(booleanClass);
                return nullptr;
            }
            jobject value = env->CallStaticObjectMethod(booleanClass, valueOf, result);
            env->DeleteLocalRef(booleanClass);
            return value;
        }
        case 2:
            return gateUrl(env, entry);
        case 3:
            return ipSiteUrl(env, entry);
        case 4:
            return blockedSchemes(env, entry);
        default: {
            jclass error = env->FindClass("java/lang/IllegalArgumentException");
            if (error != nullptr) {
                env->ThrowNew(error, "Unknown native operation");
                env->DeleteLocalRef(error);
            }
            return nullptr;
        }
    }
}

// RegisterNatives：只固定最小 NativeEntry 外壳，上层 NativeBridge 可被 R8 改名。
// 必须 C 链接，否则 C++ 名字修饰会让运行时找不到 JNI_OnLoad。
extern "C"
JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM *vm, void *reserved) {
    JNIEnv *env = nullptr;
    if (vm->GetEnv(reinterpret_cast<void **>(&env), JNI_VERSION_1_6) != JNI_OK) {
        return JNI_ERR;
    }

    // 不再通过字符串查找 NativeBridge 或其业务方法名。
    jclass bridge = env->FindClass("com/example/baseadsproject/core/utils/NativeEntry");
    if (bridge == nullptr) return JNI_ERR;
    const JNINativeMethod bridgeMethods[] = {
            {"invoke",
             "(IILjava/lang/Object;Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;",
             reinterpret_cast<void *>(invoke)},
    };
    if (env->RegisterNatives(bridge, bridgeMethods,
                             sizeof(bridgeMethods) / sizeof(bridgeMethods[0])) != JNI_OK) {
        return JNI_ERR;
    }
    env->DeleteLocalRef(bridge);

    return JNI_VERSION_1_6;
}
