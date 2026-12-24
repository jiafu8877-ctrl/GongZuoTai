// aes_gcm.h
// 自带的 AES-128-GCM。地址密文格式是 12 字节 nonce、密文、16 字节 tag。
// 不依赖系统加密库，这样密钥材料留在 libjs.so 里。实现见 aes_gcm.cpp。
#pragma once

#include <stddef.h>
#include <stdint.h>

// nonce 固定 12 字节。aad 传空表示没有附加数据。
// 成功返回 1。校验标签不一致时会清掉输出缓冲区。
int aes_gcm_decrypt(const uint8_t key[16], const uint8_t nonce[12],
                    const uint8_t *ct, size_t ct_len, const uint8_t tag[16],
                    const uint8_t *aad, size_t aad_len, uint8_t *pt);

int aes_gcm_encrypt(const uint8_t key[16], const uint8_t nonce[12],
                    const uint8_t *pt, size_t pt_len, const uint8_t *aad, size_t aad_len,
                    uint8_t *ct, uint8_t tag[16]);
