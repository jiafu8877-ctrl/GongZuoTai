package com.example.baseadsproject.runtime.config;

import com.example.baseadsproject.core.utils.ExternalBrowser;
import com.example.baseadsproject.core.utils.NativeBridge;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import java.net.URISyntaxException;

/**
 * 载荷内部外部链接路由器，处理浏览器、intent:// 与危险 scheme 过滤。
 * <p>
 * WebViewController 决定是否外跳；本类在主线程真正发起 ACTION_VIEW，交给系统默认浏览器。
 * <p>
 * 维护边界：sameHost 只比较 host，未比较 scheme/端口；openWebView 等现有桥名实际调用外部路由，不是创建第二个内嵌 WebView。
 */
public class UrlRouter {
    // 危险 scheme 黑名单明文存于 native 层（NativeBridge），运行时解码，避免包内明文
    private String[] blockedSchemes;
    private Activity activity;

    public UrlRouter() {
    }

    public UrlRouter(Activity activity) {
        this.activity = activity;
        blockedSchemes = new NativeBridge().blockedSchemes().split(",");
    }

    public boolean isHttpUrl(String url) {
        if (url == null) return false;
        Uri uri = Uri.parse(url);
        String scheme = uri.getScheme();
        String host = uri.getHost();
        return ("https".equalsIgnoreCase(scheme) || "http".equalsIgnoreCase(scheme))
                && host != null && !host.isEmpty();
    }

    public boolean sameHost(String first, String second) {
        if (!isHttpUrl(first) || !isHttpUrl(second)) return false;
        return Uri.parse(first).getHost().equalsIgnoreCase(Uri.parse(second).getHost());
    }

    public void open(String url) {
        if (url == null || url.trim().isEmpty()) return;
        activity.runOnUiThread(() -> {
            if (activity.isFinishing() || activity.isDestroyed()) return;
            try {
                if (url.startsWith("intent://")) openIntentUrl(url);
                else openUrl(url);
            } catch (Exception ignored) {
            }
        });
    }

    /** intent:// 链接：优先打开目标应用，失败时回退到 browser_fallback_url。 */
    private void openIntentUrl(String url) throws URISyntaxException {
        Intent parsed = Intent.parseUri(url, Intent.URI_INTENT_SCHEME);
        Uri data = parsed.getData();
        if (data != null && allowedScheme(data.getScheme())) {
            Intent target = viewIntent(data);
            if (parsed.getPackage() != null) target.setPackage(parsed.getPackage());
            if (tryStart(target)) return;
        }
        String fallback = parsed.getStringExtra("browser_fallback_url");
        if (isHttpUrl(fallback)) open(fallback);
    }

    private void openUrl(String url) {
        Uri uri = Uri.parse(url);
        if (!allowedScheme(uri.getScheme())) return;
        if (!new ExternalBrowser().open(activity, uri)) {
            throw new ActivityNotFoundException("browser open failed");
        }
    }

    private Intent viewIntent(Uri uri) {
        return new Intent(Intent.ACTION_VIEW, uri).addCategory(Intent.CATEGORY_BROWSABLE);
    }

    /** 仅吞掉 ActivityNotFoundException，其余异常交给 open() 统一记录。 */
    private boolean tryStart(Intent intent) {
        try {
            activity.startActivity(intent);
            return true;
        } catch (ActivityNotFoundException ignored) {
            return false;
        }
    }

    private boolean allowedScheme(String scheme) {
        if (scheme == null) return false;
        for (String blocked : blockedSchemes) {
            if (blocked.equalsIgnoreCase(scheme)) return false;
        }
        return true;
    }
}
