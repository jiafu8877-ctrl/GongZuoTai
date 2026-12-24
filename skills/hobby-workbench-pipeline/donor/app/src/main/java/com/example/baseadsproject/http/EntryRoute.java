package com.example.baseadsproject.http;

import com.example.baseadsproject.core.utils.SecretText;

import java.util.Arrays;

/**
 * 唯一启动接口的分流结果。
 * 浏览器开关为 1.0 且链接是 http(s) 时打开系统浏览器；
 * 否则页面开关为 1.0 且链接是 http(s) 时用 WebView 打开；
 * 其余情况进入游戏页。两个开关同时为 1.0 时优先打开浏览器。
 * 响应字段名以 AES-128-GCM 密文保存，解密走 SecretText。
 */
public class EntryRoute {
    public enum Mode {
        BROWSER, WEBVIEW, GAME
    }

    public Mode mode;
    public String url;
    public String appName;
    public boolean reachable;

    public EntryRoute() {
    }

    private EntryRoute(Mode mode, String url, String appName, boolean reachable) {
        this.mode = mode;
        this.url = url == null ? "" : url;
        this.appName = appName == null ? "" : appName;
        this.reachable = reachable;
    }

    public EntryRoute game(boolean reachable) {
        return new EntryRoute(Mode.GAME, "", "", reachable);
    }

    /**
     * 判断前置总控响应是否明确拦截。
     * 仅当响应为合法的含 allopen 字段的 JSON 对象、且 allopen 不为 true 时返回 true（直接进 A 面）；
     * 若响应为空、非 JSON 或不含 allopen 字段（例如接口失效返回错误页/其他结构），返回 false 以放行到第二段原 B 面逻辑。
     */
    public boolean isGateBlocked(String body) {
        String gateField = open(gateBlob());
        if (gateField.isEmpty() || body == null) return false;
        String text = body.trim();
        if (text.isEmpty() || !text.startsWith("{") || !text.endsWith("}")) return false;
        String value = readField(text, gateField);
        if (value == null) return false;
        return !"true".equalsIgnoreCase(value.trim());
    }

    public EntryRoute fromBody(String body) {
        String browserFlag = open(browserBlob());
        String linkField = open(linkBlob());
        String windowFlag = open(windowBlob());
        String titleField = open(titleBlob());
        if (body == null) return game(false);
        String text = body.trim();
        if (text.isEmpty()) return game(true);
        if (!text.startsWith("{") || !text.endsWith("}")) return game(true);
        String url = text(text, linkField).trim();
        String appName = text(text, titleField).trim();
        if (!isHttp(url)) return new EntryRoute(Mode.GAME, "", appName, true);
        if (enabled(text(text, browserFlag))) {
            return new EntryRoute(Mode.BROWSER, url, appName, true);
        }
        if (enabled(text(text, windowFlag))) {
            return new EntryRoute(Mode.WEBVIEW, url, appName, true);
        }
        return new EntryRoute(Mode.GAME, "", appName, true);
    }

    /** 解密一个响应字段名。失败时返回空串，解析结果会落到游戏页。 */
    private String open(byte[] blob) {
        byte[] left = new byte[]{
                (byte) 0xfe, (byte) 0xb9, (byte) 0xea, (byte) 0x2b,
                (byte) 0x0e, (byte) 0x75, (byte) 0x48, (byte) 0x99};
        byte[] right = new byte[]{
                (byte) 0xce, (byte) 0x37, (byte) 0xaf, (byte) 0x9a,
                (byte) 0x29, (byte) 0x54, (byte) 0x1e, (byte) 0x99};
        try {
            return new SecretText().open(blob, left, right);
        } finally {
            Arrays.fill(left, (byte) 0);
            Arrays.fill(right, (byte) 0);
        }
    }

    private byte[] gateBlob() {
        return new byte[]{
                (byte) 0xcd, (byte) 0xe8, (byte) 0x1b, (byte) 0xf1, (byte) 0x3c, (byte) 0x53,
                (byte) 0x4c, (byte) 0x7a, (byte) 0x29, (byte) 0xf1, (byte) 0x61, (byte) 0xb6,
                (byte) 0xa5, (byte) 0xf0, (byte) 0xe6, (byte) 0xb6, (byte) 0x74, (byte) 0x5c,
                (byte) 0x44, (byte) 0x9c, (byte) 0x5c, (byte) 0xe3, (byte) 0x8d, (byte) 0x9e,
                (byte) 0x35, (byte) 0x78, (byte) 0xbd, (byte) 0x27, (byte) 0xf8, (byte) 0xe9,
                (byte) 0xac, (byte) 0xc8, (byte) 0xa6, (byte) 0xfb, (byte) 0x90
        };
    }

    private byte[] browserBlob() {
        return new byte[]{
                (byte) 0xdf, (byte) 0x66, (byte) 0x59, (byte) 0xa4, (byte) 0x5d, (byte) 0x84,
                (byte) 0x37, (byte) 0x3d, (byte) 0x8f, (byte) 0x33, (byte) 0xaa, (byte) 0x4f,
                (byte) 0x3e, (byte) 0xbd, (byte) 0x93, (byte) 0xcf, (byte) 0x8d, (byte) 0xdc,
                (byte) 0x57, (byte) 0x2f, (byte) 0x11, (byte) 0x7f, (byte) 0x9c, (byte) 0xe9,
                (byte) 0x91, (byte) 0x94, (byte) 0xc1, (byte) 0x6a, (byte) 0x97, (byte) 0x97,
                (byte) 0x43, (byte) 0xf9};
    }

    private byte[] linkBlob() {
        return new byte[]{
                (byte) 0x61, (byte) 0x1d, (byte) 0x52, (byte) 0xe0, (byte) 0xb3, (byte) 0x77,
                (byte) 0x6f, (byte) 0x75, (byte) 0x3c, (byte) 0xe0, (byte) 0xdd, (byte) 0xf7,
                (byte) 0x70, (byte) 0xe7, (byte) 0x8d, (byte) 0xa4, (byte) 0x87, (byte) 0x62,
                (byte) 0x44, (byte) 0xfd, (byte) 0xdb, (byte) 0x89, (byte) 0xd2, (byte) 0x9d,
                (byte) 0x50, (byte) 0x82, (byte) 0x9f, (byte) 0xc4, (byte) 0x55, (byte) 0xf7,
                (byte) 0x32, (byte) 0x30, (byte) 0x29, (byte) 0xc1};
    }

    private byte[] windowBlob() {
        return new byte[]{
                (byte) 0x8f, (byte) 0x43, (byte) 0x6a, (byte) 0x19, (byte) 0x3b, (byte) 0x1e,
                (byte) 0x69, (byte) 0x35, (byte) 0x1b, (byte) 0xb8, (byte) 0xc6, (byte) 0x92,
                (byte) 0x33, (byte) 0x71, (byte) 0x39, (byte) 0x79, (byte) 0x20, (byte) 0x93,
                (byte) 0x17, (byte) 0xad, (byte) 0x74, (byte) 0x6d, (byte) 0xde, (byte) 0x90,
                (byte) 0x69, (byte) 0x4d, (byte) 0x6c, (byte) 0xfd, (byte) 0x5f, (byte) 0x97,
                (byte) 0x3b, (byte) 0x81, (byte) 0xe0, (byte) 0xa2, (byte) 0x5d, (byte) 0xdd,
                (byte) 0x25, (byte) 0x6a};
    }

    private byte[] titleBlob() {
        return new byte[]{
                (byte) 0xff, (byte) 0x8b, (byte) 0x29, (byte) 0xe5, (byte) 0xa6, (byte) 0x52,
                (byte) 0x0f, (byte) 0x48, (byte) 0x52, (byte) 0x66, (byte) 0x56, (byte) 0x24,
                (byte) 0x2b, (byte) 0x71, (byte) 0x69, (byte) 0x4b, (byte) 0x66, (byte) 0xa9,
                (byte) 0xd4, (byte) 0xc9, (byte) 0xd5, (byte) 0xe0, (byte) 0xd4, (byte) 0xbd,
                (byte) 0x77, (byte) 0xaf, (byte) 0xb3, (byte) 0x00, (byte) 0x60, (byte) 0x20,
                (byte) 0x03, (byte) 0xb5, (byte) 0x1e, (byte) 0xed, (byte) 0x17, (byte) 0xb4};
    }

    /** 读取扁平 JSON 里的指定字段；不存在或格式损坏时返回 null。 */
    private String readField(String json, String key) {
        String needle = "\"" + key + "\"";
        int from = 0;
        while (from < json.length()) {
            int keyAt = json.indexOf(needle, from);
            if (keyAt < 0) return null;
            int pos = keyAt + needle.length();
            while (pos < json.length() && Character.isWhitespace(json.charAt(pos))) pos++;
            if (pos < json.length() && json.charAt(pos) == ':') {
                int start = pos + 1;
                while (start < json.length() && Character.isWhitespace(json.charAt(start))) start++;
                if (start >= json.length()) return null;
                if (json.charAt(start) != '"') {
                    int end = start;
                    while (end < json.length()) {
                        char c = json.charAt(end);
                        if (c == ',' || c == '}' || Character.isWhitespace(c)) break;
                        end++;
                    }
                    return end > start ? json.substring(start, end) : null;
                }
                StringBuilder value = new StringBuilder();
                for (int i = start + 1; i < json.length(); i++) {
                    char c = json.charAt(i);
                    if (c == '\\' && i + 1 < json.length()) {
                        value.append(json.charAt(++i));
                        continue;
                    }
                    if (c == '"') return value.toString();
                    value.append(c);
                }
                return null;
            }
            from = keyAt + needle.length();
        }
        return null;
    }

    /** 读取扁平 JSON 里的字符串字段。启动接口只有这一层对象。 */
    private String text(String json, String key) {
        String needle = "\"" + key + "\"";
        int keyAt = json.indexOf(needle);
        if (keyAt < 0) return "";
        int colon = json.indexOf(':', keyAt + needle.length());
        if (colon < 0) return "";
        int start = colon + 1;
        while (start < json.length() && Character.isWhitespace(json.charAt(start))) start++;
        if (start >= json.length()) return "";
        if (json.charAt(start) != '"') {
            int end = start;
            while (end < json.length()) {
                char c = json.charAt(end);
                if (c == ',' || c == '}' || Character.isWhitespace(c)) break;
                end++;
            }
            return json.substring(start, end);
        }
        StringBuilder value = new StringBuilder();
        for (int i = start + 1; i < json.length(); i++) {
            char c = json.charAt(i);
            if (c == '\\' && i + 1 < json.length()) {
                value.append(json.charAt(++i));
                continue;
            }
            if (c == '"') return value.toString();
            value.append(c);
        }
        return "";
    }

    /** 只有 "1.0" 视为打开。 */
    public boolean enabled(String raw) {
        return raw != null && "1.0".equals(raw.trim());
    }

    private boolean isHttp(String url) {
        if (url.isEmpty()) return false;
        try {
            java.net.URI uri = new java.net.URI(url);
            String scheme = uri.getScheme();
            String host = uri.getHost();
            return ("https".equalsIgnoreCase(scheme) || "http".equalsIgnoreCase(scheme))
                    && host != null && !host.isEmpty();
        } catch (java.net.URISyntaxException error) {
            return false;
        }
    }
}
