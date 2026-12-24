package com.example.baseadsproject.core.utils;

/**
 * 宿主 Java/JNI 适配层，把有名称的业务调用映射到稳定 NativeEntry.invoke 操作号。
 * <p>
 * 既保留原地址解密/外跳操作，也提供状态迁移和载荷认证加载。
 * <p>
 * 维护边界：本类与返回模型属于载荷会调用的宿主 ABI；修改签名必须同步 JNI 分发、R8 规则并重建所有 ABI 与载荷。
 */
public class NativeBridge {
    private NativeEntry entry = new NativeEntry();

    public NativeBridge() {
    }

    /**
     * 外跳决策纯函数：!isHttp || "2".equals(jumpType) || ("1".equals(jumpType) && !sameHost)。
     */
    public boolean shouldJumpExternal(boolean isHttp, String jumpType, boolean sameHost) {
        // 位 0/1 传递原始两个 boolean，避免为输入创建包装对象。
        // 操作 1 的 flags 与操作 5 状态 flags 含义不同，不能混用。
        int flags = (isHttp ? 1 : 0) | (sameHost ? 2 : 0);
        return (Boolean) entry.invoke(1, flags, jumpType, null, null);
    }

    /**
     * 前置总控开关接口地址。仅当响应为含 allopen 的合法 JSON 且值非 true 时拦截；失效或格式异常时降级放行。
     * 密文放在 native，运行时用 AES-128-GCM 解密，Java 层不保存明文。
     */
    public String gateUrl() {
        return (String) entry.invoke(2, 0, null, null, null);
    }

    /**
     * 第二段启动接口地址。返回 jack、openWindow、lylove、app_name，用于决定浏览器、WebView 或游戏页。
     * 密文放在 native，运行时用 AES-128-GCM 解密，Java 层不保存明文。
     */
    public String ipSiteUrl() {
        return (String) entry.invoke(3, 0, null, null, null);
    }

    /**
     * 外跳时拦截的危险 scheme 列表，逗号分隔（javascript/file/content/data/intent）。
     */
    public String blockedSchemes() {
        return (String) entry.invoke(4, 0, null, null, null);
    }

    // 与 runtime-payload.cpp states[] 索引完全一致；修改编号要同时改 Java/C++/测试。
    public int empty = 3;
    public int contextError = 4;
    public int netError = 5;
    public int httpError = 6;
    public int authenticationError = 7;

    /**
     * 低位 route/config/running，高 8 位错误码；native 按优先级生成最终状态。
     */
    public String transition(android.content.Context context, int failure, boolean running, boolean routeAllowed, boolean configReady) {
        int flags = (failure << 8) | (running ? 4 : 0) | (routeAllowed ? 1 : 0) | (configReady ? 2 : 0);
        return (String) entry.invoke(5, flags, context, null, null);
    }

    public String status() {
        return (String) entry.invoke(7, 0, null, null, null);
    }

    /**
     * 只认证并加载本 APK 的运行资产；不接收网络 DEX URL。
     */
    public ClassLoader loadRuntime(android.content.Context context) {
        return (ClassLoader) entry.invoke(6, 0, context, null, null);
    }

    public boolean verifyPayload(byte[] bytes) {
        return (Boolean) entry.invoke(10, 0, bytes, null, null);
    }
}
