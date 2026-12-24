#pragma once

#include <jni.h>
#include <stddef.h>
#include <stdint.h>

// 解开 AES-GCM 密文（12 字节 nonce || ciphertext || 16 字节 tag），返回 UTF-8 字符串。
jstring secret_open(JNIEnv *env, const uint8_t *blob, size_t length);
