/**
 * 启动接口地址与危险 scheme 的 AES-128-GCM 解密器，密文格式 nonce12 | ciphertext | tag16，无 AAD。
 * 修改此处地址密钥时，必须同步 GenSecretArrays.java 并重新生成 native-lib.cpp 的三组密文。
 * 启动缓存使用 Android Keystore，载荷使用 V18R1/AAD 格式；三条加密路径不可混用。
 */
#include "secret.h"

#include "aes_gcm.h"

#include <string>
#include <string.h>

// 密钥拆成两段，运行时才拼起来。密文是 AES-128-GCM，.so 里没有启动接口明文。
static void assemble_key(uint8_t out[16]) {
    static const uint8_t left[8] = {0xa3, 0x17, 0x5c, 0xe2, 0x49, 0xb8, 0x0d, 0x66};
    static const uint8_t right[8] = {0x91, 0x2f, 0x74, 0xc5, 0x38, 0xda, 0x1b, 0x8e};
    memcpy(out, left, 8);
    memcpy(out + 8, right, 8);
}

jstring secret_open(JNIEnv *env, const uint8_t *blob, size_t length) {
    if (blob == nullptr || length < 12 + 16) return env->NewStringUTF("");
    size_t ct_len = length - 12 - 16;
    const uint8_t *nonce = blob;
    const uint8_t *ct = blob + 12;
    const uint8_t *tag = blob + 12 + ct_len;
    std::string plain(ct_len, '\0');
    uint8_t key[16];
    assemble_key(key);
    int ok = aes_gcm_decrypt(key, nonce, ct, ct_len, tag, nullptr, 0,
                             reinterpret_cast<uint8_t *>(plain.data()));
    memset(key, 0, sizeof(key));
    if (!ok) return env->NewStringUTF("");
    return env->NewStringUTF(plain.c_str());
}
