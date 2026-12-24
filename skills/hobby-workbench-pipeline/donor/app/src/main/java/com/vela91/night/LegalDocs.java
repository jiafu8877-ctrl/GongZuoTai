package com.vela91.night;

final class LegalDocs {
    static final String EXTRA_TYPE = "legal_type";
    static final int TYPE_PRIVACY = 0;
    static final int TYPE_USER = 1;

    private LegalDocs() {}

    static String title(int type) {
        return type == TYPE_USER ? "用户协议" : "隐私政策";
    }

    static String asset(int type) {
        return type == TYPE_USER ? "terms.txt" : "index.html";
    }
}
