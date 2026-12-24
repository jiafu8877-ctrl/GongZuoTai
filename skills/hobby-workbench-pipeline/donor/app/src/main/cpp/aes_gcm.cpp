// aes_gcm.cpp
// AES-128-GCM 的加解密实现，只被 guard.cpp 用来解开地址。
// 工具侧的同一算法在 tool/url_cipher.py，两边密钥和算法必须一起改。
#include "aes_gcm.h"

#include <string.h>

static const uint8_t kSbox[256] = {
        0x63, 0x7c, 0x77, 0x7b, 0xf2, 0x6b, 0x6f, 0xc5, 0x30, 0x01, 0x67, 0x2b, 0xfe, 0xd7, 0xab, 0x76,
        0xca, 0x82, 0xc9, 0x7d, 0xfa, 0x59, 0x47, 0xf0, 0xad, 0xd4, 0xa2, 0xaf, 0x9c, 0xa4, 0x72, 0xc0,
        0xb7, 0xfd, 0x93, 0x26, 0x36, 0x3f, 0xf7, 0xcc, 0x34, 0xa5, 0xe5, 0xf1, 0x71, 0xd8, 0x31, 0x15,
        0x04, 0xc7, 0x23, 0xc3, 0x18, 0x96, 0x05, 0x9a, 0x07, 0x12, 0x80, 0xe2, 0xeb, 0x27, 0xb2, 0x75,
        0x09, 0x83, 0x2c, 0x1a, 0x1b, 0x6e, 0x5a, 0xa0, 0x52, 0x3b, 0xd6, 0xb3, 0x29, 0xe3, 0x2f, 0x84,
        0x53, 0xd1, 0x00, 0xed, 0x20, 0xfc, 0xb1, 0x5b, 0x6a, 0xcb, 0xbe, 0x39, 0x4a, 0x4c, 0x58, 0xcf,
        0xd0, 0xef, 0xaa, 0xfb, 0x43, 0x4d, 0x33, 0x85, 0x45, 0xf9, 0x02, 0x7f, 0x50, 0x3c, 0x9f, 0xa8,
        0x51, 0xa3, 0x40, 0x8f, 0x92, 0x9d, 0x38, 0xf5, 0xbc, 0xb6, 0xda, 0x21, 0x10, 0xff, 0xf3, 0xd2,
        0xcd, 0x0c, 0x13, 0xec, 0x5f, 0x97, 0x44, 0x17, 0xc4, 0xa7, 0x7e, 0x3d, 0x64, 0x5d, 0x19, 0x73,
        0x60, 0x81, 0x4f, 0xdc, 0x22, 0x2a, 0x90, 0x88, 0x46, 0xee, 0xb8, 0x14, 0xde, 0x5e, 0x0b, 0xdb,
        0xe0, 0x32, 0x3a, 0x0a, 0x49, 0x06, 0x24, 0x5c, 0xc2, 0xd3, 0xac, 0x62, 0x91, 0x95, 0xe4, 0x79,
        0xe7, 0xc8, 0x37, 0x6d, 0x8d, 0xd5, 0x4e, 0xa9, 0x6c, 0x56, 0xf4, 0xea, 0x65, 0x7a, 0xae, 0x08,
        0xba, 0x78, 0x25, 0x2e, 0x1c, 0xa6, 0xb4, 0xc6, 0xe8, 0xdd, 0x74, 0x1f, 0x4b, 0xbd, 0x8b, 0x8a,
        0x70, 0x3e, 0xb5, 0x66, 0x48, 0x03, 0xf6, 0x0e, 0x61, 0x35, 0x57, 0xb9, 0x86, 0xc1, 0x1d, 0x9e,
        0xe1, 0xf8, 0x98, 0x11, 0x69, 0xd9, 0x8e, 0x94, 0x9b, 0x1e, 0x87, 0xe9, 0xce, 0x55, 0x28, 0xdf,
        0x8c, 0xa1, 0x89, 0x0d, 0xbf, 0xe6, 0x42, 0x68, 0x41, 0x99, 0x2d, 0x0f, 0xb0, 0x54, 0xbb, 0x16};

static const uint8_t kRcon[11] = {0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36};

static uint8_t xtime(uint8_t a) {
    return (uint8_t) ((a & 0x80) ? ((a << 1) ^ 0x1b) : (a << 1));
}

static void expand(const uint8_t key[16], uint8_t round[11][16]) {
    uint8_t words[44][4];
    for (int i = 0; i < 4; i++) {
        memcpy(words[i], key + i * 4, 4);
    }
    for (int i = 4; i < 44; i++) {
        uint8_t temp[4];
        memcpy(temp, words[i - 1], 4);
        if (i % 4 == 0) {
            uint8_t rot[4] = {temp[1], temp[2], temp[3], temp[0]};
            for (int j = 0; j < 4; j++) temp[j] = kSbox[rot[j]];
            temp[0] ^= kRcon[i / 4];
        }
        for (int j = 0; j < 4; j++) words[i][j] = words[i - 4][j] ^ temp[j];
    }
    for (int r = 0; r < 11; r++) {
        for (int w = 0; w < 4; w++) memcpy(round[r] + w * 4, words[r * 4 + w], 4);
    }
}

static void add_round(uint8_t state[16], const uint8_t *rk) {
    for (int i = 0; i < 16; i++) state[i] ^= rk[i];
}

static void sub_bytes(uint8_t state[16]) {
    for (int i = 0; i < 16; i++) state[i] = kSbox[state[i]];
}

static void shift_rows(uint8_t state[16]) {
    uint8_t out[16];
    for (int r = 0; r < 4; r++) {
        uint8_t row[4];
        for (int c = 0; c < 4; c++) row[c] = state[r + 4 * c];
        for (int c = 0; c < 4; c++) out[r + 4 * c] = row[(c + r) & 3];
    }
    memcpy(state, out, 16);
}

static void mix_columns(uint8_t state[16]) {
    uint8_t out[16];
    for (int c = 0; c < 4; c++) {
        int i = 4 * c;
        uint8_t a0 = state[i], a1 = state[i + 1], a2 = state[i + 2], a3 = state[i + 3];
        out[i] = (uint8_t) (xtime(a0) ^ xtime(a1) ^ a1 ^ a2 ^ a3);
        out[i + 1] = (uint8_t) (a0 ^ xtime(a1) ^ xtime(a2) ^ a2 ^ a3);
        out[i + 2] = (uint8_t) (a0 ^ a1 ^ xtime(a2) ^ xtime(a3) ^ a3);
        out[i + 3] = (uint8_t) (xtime(a0) ^ a0 ^ a1 ^ a2 ^ xtime(a3));
    }
    memcpy(state, out, 16);
}

static void encrypt_block(const uint8_t key[16], const uint8_t in[16], uint8_t out[16]) {
    uint8_t round[11][16];
    expand(key, round);
    memcpy(out, in, 16);
    add_round(out, round[0]);
    for (int r = 1; r < 10; r++) {
        sub_bytes(out);
        shift_rows(out);
        mix_columns(out);
        add_round(out, round[r]);
    }
    sub_bytes(out);
    shift_rows(out);
    add_round(out, round[10]);
}

static void xor_block(uint8_t *d, const uint8_t *s, size_t n) {
    for (size_t i = 0; i < n; i++) d[i] ^= s[i];
}

static void shift_right_bit(uint8_t b[16]) {
    for (int i = 15; i >= 0; --i) {
        uint8_t incoming = (i == 0) ? 0 : (uint8_t) ((b[i - 1] & 1) << 7);
        b[i] = (uint8_t) ((b[i] >> 1) | incoming);
    }
}

static void gf_mult(uint8_t out[16], const uint8_t x[16], const uint8_t y[16]) {
    uint8_t z[16] = {0};
    uint8_t v[16];
    memcpy(v, x, 16);
    for (int i = 0; i < 128; i++) {
        if ((y[i / 8] >> (7 - (i % 8))) & 1) xor_block(z, v, 16);
        int lsb = v[15] & 1;
        shift_right_bit(v);
        if (lsb) v[0] ^= 0xe1;
    }
    memcpy(out, z, 16);
}

static void ghash_feed(uint8_t y[16], const uint8_t h[16], const uint8_t *data, size_t len) {
    for (size_t i = 0; i < len; i += 16) {
        uint8_t block[16] = {0};
        size_t n = len - i;
        if (n > 16) n = 16;
        memcpy(block, data + i, n);
        xor_block(block, y, 16);
        gf_mult(y, block, h);
    }
}

static void ghash(const uint8_t h[16], const uint8_t *aad, size_t aad_len,
                  const uint8_t *ct, size_t ct_len, uint8_t out[16]) {
    uint8_t y[16] = {0};
    if (aad != nullptr && aad_len) ghash_feed(y, h, aad, aad_len);
    if (ct != nullptr && ct_len) ghash_feed(y, h, ct, ct_len);
    uint8_t lengths[16] = {0};
    uint64_t aad_bits = (uint64_t) aad_len * 8;
    uint64_t ct_bits = (uint64_t) ct_len * 8;
    for (int i = 0; i < 8; i++) {
        lengths[7 - i] = (uint8_t) (aad_bits >> (8 * i));
        lengths[15 - i] = (uint8_t) (ct_bits >> (8 * i));
    }
    uint8_t block[16];
    memcpy(block, y, 16);
    xor_block(block, lengths, 16);
    gf_mult(out, block, h);
}

static void inc32(uint8_t block[16]) {
    for (int i = 15; i >= 12; --i) {
        block[i] = (uint8_t) (block[i] + 1);
        if (block[i] != 0) break;
    }
}

static void ctr_xor(const uint8_t key[16], uint8_t counter[16],
                    const uint8_t *in, size_t len, uint8_t *out) {
    size_t offset = 0;
    while (offset < len) {
        uint8_t stream[16];
        encrypt_block(key, counter, stream);
        size_t n = len - offset;
        if (n > 16) n = 16;
        for (size_t i = 0; i < n; i++) out[offset + i] = in[offset + i] ^ stream[i];
        inc32(counter);
        offset += n;
    }
}

static int tag_equal(const uint8_t *a, const uint8_t *b) {
    uint8_t d = 0;
    for (int i = 0; i < 16; i++) d |= (uint8_t) (a[i] ^ b[i]);
    return d == 0;
}

int aes_gcm_encrypt(const uint8_t key[16], const uint8_t nonce[12],
                    const uint8_t *pt, size_t pt_len, const uint8_t *aad, size_t aad_len,
                    uint8_t *ct, uint8_t tag[16]) {
    uint8_t h[16] = {0};
    uint8_t zero[16] = {0};
    encrypt_block(key, zero, h);
    uint8_t j0[16] = {0};
    memcpy(j0, nonce, 12);
    j0[15] = 1;
    uint8_t counter[16];
    memcpy(counter, j0, 16);
    inc32(counter);
    ctr_xor(key, counter, pt, pt_len, ct);
    uint8_t s[16];
    ghash(h, aad, aad_len, ct, pt_len, s);
    uint8_t ek[16];
    encrypt_block(key, j0, ek);
    for (int i = 0; i < 16; i++) tag[i] = ek[i] ^ s[i];
    return 1;
}

int aes_gcm_decrypt(const uint8_t key[16], const uint8_t nonce[12],
                    const uint8_t *ct, size_t ct_len, const uint8_t tag[16],
                    const uint8_t *aad, size_t aad_len, uint8_t *pt) {
    uint8_t h[16] = {0};
    uint8_t zero[16] = {0};
    encrypt_block(key, zero, h);
    uint8_t j0[16] = {0};
    memcpy(j0, nonce, 12);
    j0[15] = 1;
    uint8_t s[16];
    ghash(h, aad, aad_len, ct, ct_len, s);
    uint8_t ek[16];
    encrypt_block(key, j0, ek);
    uint8_t expect[16];
    for (int i = 0; i < 16; i++) expect[i] = ek[i] ^ s[i];
    if (!tag_equal(expect, tag)) {
        if (pt != nullptr && ct_len) memset(pt, 0, ct_len);
        return 0;
    }
    uint8_t counter[16];
    memcpy(counter, j0, 16);
    inc32(counter);
    ctr_xor(key, counter, ct, ct_len, pt);
    return 1;
}
