package com.example.baseadsproject.core.utils;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.util.Arrays;

import javax.crypto.Cipher;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;

/**
 * AES-128-GCM 解密。格式为 12 字节 nonce || ciphertext || 16 字节 tag，无 AAD。
 * 调用方各自持有密钥和密文。启动地址仍由 native 解密，不走这里。
 */
public class SecretText {
    public String open(byte[] blob, byte[] left, byte[] right) {
        if (blob == null || left == null || right == null) return "";
        if (blob.length < 12 + 16 || left.length < 8 || right.length < 8) return "";
        byte[] key = new byte[16];
        System.arraycopy(left, 0, key, 0, 8);
        System.arraycopy(right, 0, key, 8, 8);
        try {
            Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
            cipher.init(Cipher.DECRYPT_MODE, new SecretKeySpec(key, "AES"),
                    new GCMParameterSpec(128, blob, 0, 12));
            byte[] plain = cipher.doFinal(blob, 12, blob.length - 12);
            return new String(plain, StandardCharsets.UTF_8);
        } catch (GeneralSecurityException error) {
            return "";
        } finally {
            Arrays.fill(key, (byte) 0);
        }
    }
}
