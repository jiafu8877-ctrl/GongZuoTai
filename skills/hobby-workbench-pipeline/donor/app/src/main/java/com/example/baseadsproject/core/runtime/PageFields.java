package com.example.baseadsproject.core.runtime;

import com.example.baseadsproject.core.utils.SecretText;

import java.util.Arrays;

/**
 * 页面参数的字段名。密文由 SecretText 解密。
 * 这把密钥只用于页面参数字段，与启动地址、启动接口字段名的密钥都不是同一把。
 */
public class PageFields {
    public String urlKey() {
        return open(urlBlob());
    }

    public String fullScreenKey() {
        return open(fullScreenBlob());
    }

    private byte[] urlBlob() {
        return new byte[]{
                (byte) 0x8e, (byte) 0x34, (byte) 0x4a, (byte) 0xc3, (byte) 0x93, (byte) 0x28,
                (byte) 0x7b, (byte) 0x07, (byte) 0x32, (byte) 0xd1, (byte) 0xae, (byte) 0x27,
                (byte) 0x21, (byte) 0xa6, (byte) 0x55, (byte) 0x6f, (byte) 0x1b, (byte) 0xb8,
                (byte) 0xb3, (byte) 0x43, (byte) 0x67, (byte) 0xc4, (byte) 0x73, (byte) 0x9f,
                (byte) 0xed, (byte) 0x05, (byte) 0xb9, (byte) 0x39, (byte) 0x1b, (byte) 0x74,
                (byte) 0x9d, (byte) 0x92, (byte) 0xa6, (byte) 0xa2, (byte) 0xdb};
    }

    private byte[] fullScreenBlob() {
        return new byte[]{
                (byte) 0x34, (byte) 0xc5, (byte) 0xf5, (byte) 0x07, (byte) 0x57, (byte) 0xbf,
                (byte) 0x5d, (byte) 0xae, (byte) 0x92, (byte) 0x2e, (byte) 0xe4, (byte) 0x95,
                (byte) 0x6a, (byte) 0x00, (byte) 0x30, (byte) 0x35, (byte) 0x05, (byte) 0xa0,
                (byte) 0xbf, (byte) 0x65, (byte) 0xe6, (byte) 0x27, (byte) 0x60, (byte) 0x30,
                (byte) 0x20, (byte) 0x7e, (byte) 0x16, (byte) 0x37, (byte) 0x26, (byte) 0x27,
                (byte) 0x65, (byte) 0xc1, (byte) 0x4d, (byte) 0xbd, (byte) 0xe7, (byte) 0x6e,
                (byte) 0x82, (byte) 0xbd, (byte) 0x18, (byte) 0x48, (byte) 0x0b, (byte) 0x05};
    }

    private String open(byte[] blob) {
        byte[] left = new byte[]{
                (byte) 0x9d, (byte) 0xbc, (byte) 0x51, (byte) 0x47,
                (byte) 0x22, (byte) 0xd1, (byte) 0x22, (byte) 0x50};
        byte[] right = new byte[]{
                (byte) 0xd8, (byte) 0x2d, (byte) 0xfd, (byte) 0x7f,
                (byte) 0xb2, (byte) 0x76, (byte) 0x32, (byte) 0x37};
        try {
            return new SecretText().open(blob, left, right);
        } finally {
            Arrays.fill(left, (byte) 0);
            Arrays.fill(right, (byte) 0);
        }
    }
}
