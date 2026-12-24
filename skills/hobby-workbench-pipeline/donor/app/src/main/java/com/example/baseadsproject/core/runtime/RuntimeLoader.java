package com.example.baseadsproject.core.runtime;

import android.app.Activity;
import android.os.Build;

import com.example.baseadsproject.core.utils.NativeBridge;

/**
 * 宿主的内存载荷入口：检查 native 状态、系统版本并调用 native 创建加载器。
 * <p>
 * 每进程缓存一个 ClassLoader；每次 open 返回新的 Activity 会话，不缓存 Activity。
 * <p>
 * 维护边界：RuntimeEntry 完整类名与 open(Activity) 是反射契约；重命名需同步字符串。API 26 以下拒绝载荷，未实现落盘兼容分支。
 */
public class RuntimeLoader {
    private ClassLoader loader;
    private int loadCount;

    public RuntimeLoader() {
    }

    /**
     * 只允许启动接口 openWindow 放行后的状态创建新会话；缓存的是代码加载器而不是 Activity/网页实例。
     * 父加载器提供 RuntimeSession/配置/SDK，子加载器提供 RuntimeEntry 与网页实现。
     *
     * @throws Exception 状态未通过、系统版本不支持、入口/ABI 不匹配或 native 加载失败
     */
    public synchronized RuntimeSession open(Activity activity) throws Exception {
        NativeBridge bridge = new NativeBridge();
        String status = bridge.status();
        if (!"config_pending".equals(status) && !"ok".equals(status))
            throw new IllegalStateException("Runtime status: " + status);
        if (Build.VERSION.SDK_INT < 26) {
            bridge.transition(activity, bridge.contextError, false, true, true);
            throw new IllegalStateException("Memory runtime requires Android 8+");
        }
        if (loader == null) {
            loader = bridge.loadRuntime(activity);
            loadCount++;
        }
        // 此完整类名是迁移包结构时必须同步修改的反射字符串；IDE 重构不一定会更新它。
        Class<?> entry = loader.loadClass("com.example.baseadsproject.runtime.RuntimeEntry");
        // 防止误把实现放回 main 后由父优先委派悄悄加载，导致“看似动态、实际来自宿主”。
        if (entry.getClassLoader() != loader)
            throw new SecurityException("Runtime resolved from unexpected loader");
        Object runtime = entry.getDeclaredConstructor().newInstance();
        return (RuntimeSession) entry.getMethod("open", Activity.class).invoke(runtime, activity);
    }

    public synchronized int loadCount() {
        return loadCount;
    }

    public synchronized String loaderName() {
        return loader == null ? "" : loader.getClass().getName();
    }
}
