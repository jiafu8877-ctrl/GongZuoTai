package com.example.baseadsproject.core.controller;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;

import com.example.baseadsproject.R;
import com.example.baseadsproject.core.manager.GameJsBridge;
import com.example.baseadsproject.runtime.config.AppConfig;
import com.example.baseadsproject.core.utils.NativeBridge;
import com.example.baseadsproject.runtime.config.UrlRouter;

import java.util.LinkedHashSet;

/**
 * 运行载荷中的 WebView 持有者，集中管理加载遮罩、桥注册、导航与生命周期。
 * <p>
 * 创建并配置 RuntimeWebView；处理返回历史、文件选择回调和销毁。
 * <p>
 * 维护边界：主文档 onPageFinished 才揭开遮罩。迁移此类勿在宿主重复打包，也勿把 URL 外跳当内嵌导航。
 */
public class WebViewController {
    private int fileRequestCode = 4101;
    private Activity activity;
    private AppConfig config;
    private GameJsBridge bridge;
    private UrlRouter router;
    private WebView webView;
    private ValueCallback<Uri[]> fileCallback;
    private View cover;
    private NativeBridge nativeBridge;
    private boolean destroyed;

    public WebViewController(Activity activity, AppConfig config, GameJsBridge bridge, UrlRouter router) {
        this.activity = activity;
        this.config = config;
        this.bridge = bridge;
        this.router = router;
        nativeBridge = new NativeBridge();
        webView = new RuntimeWebView(activity);
        configureSettings(webView.getSettings());
        LinkedHashSet<String> names = new LinkedHashSet<>(config.bridgeNames);
        names.add("jsBridge");
        for (String name : names) {
            webView.addJavascriptInterface(bridge, name);
        }
        android.webkit.CookieManager.getInstance().setAcceptCookie(true);
        android.webkit.CookieManager.getInstance().setAcceptThirdPartyCookies(webView, false);
        bridge.setJsSink(this::evaluateJs);
        // 首帧绘制前透明，透出窗口背景（启动图），避免 WebView 默认白底造成白屏
        webView.setBackgroundColor(Color.TRANSPARENT);
        webView.setOnLongClickListener(view -> true);
        webView.setWebViewClient(new PageClient(this));
        webView.setWebChromeClient(new FileChooserClient(this));
        webView.setDownloadListener((url, ua, disposition, mime, length) -> router.open(url));
    }

    private void configureSettings(WebSettings settings) {
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setUseWideViewPort(true);
        settings.setLoadWithOverviewMode(true);
        settings.setDefaultTextEncodingName("utf-8");
        settings.setCacheMode(WebSettings.LOAD_NO_CACHE);
        settings.setSupportZoom(false);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);
        settings.setTextZoom(100);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(true);
        settings.setSupportMultipleWindows(false);

        String userAgent = settings.getUserAgentString();
        if (userAgent != null && !userAgent.contains(";WebApp")) {
            settings.setUserAgentString(userAgent + ";WebApp");
        }
    }

    // ------------------------------------------------------------------
    // 以下方法供拆分出去的 PageClient / FileChooserClient 回调调用，
    // fileCallback、destroyed 等状态仍由本类统一管理。
    // ------------------------------------------------------------------

    boolean isDestroyed() {
        return destroyed;
    }

    /**
     * 主框架加载失败提示。
     */
    void showPageLoadError() {
        Toast.makeText(activity, R.string.page_load_failed, Toast.LENGTH_LONG).show();
    }

    /**
     * 由 FileChooserClient 转交：保存回调并拉起系统文件选择器。
     */
    boolean startFileChooser(ValueCallback<Uri[]> callback, Intent intent) {
        if (fileCallback != null) fileCallback.onReceiveValue(null);
        fileCallback = callback;
        try {
            activity.startActivityForResult(intent, fileRequestCode);
        } catch (ActivityNotFoundException error) {
            cancelFileChooser();
        }
        return true;
    }

    /**
     * 返回 true 表示交给外部打开，WebView 不再加载。
     */
    boolean navigate(String url) {
        bridge.setDownloadUrl(url);
        // 外跳判断逻辑在 native 层（NativeBridge.shouldJumpExternal）；
        // URL 是否合法、是否同域仍由 UrlRouter 用系统 Uri 解析后传入，保证规则一致。
        boolean external = nativeBridge.shouldJumpExternal(
                router.isHttpUrl(url),
                config.urlJumpType,
                router.sameHost(webView.getUrl(), url));
        if (external) router.open(url);
        return external;
    }

    /**
     * @param cover 页面首帧绘制前覆盖在 WebView 上方的加载视图，可为 null
     */
    public void load(String url, View cover) {
        FrameLayout container = new FrameLayout(activity);
        container.addView(webView, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        this.cover = cover;
        if (cover != null) {
            container.addView(cover, new FrameLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        }
        activity.setContentView(container);
        new WindowController(activity, config).applyInsets(container);
        webView.loadUrl(url);
    }

    /**
     * onPageFinished 时揭开启动图。只在当前还有遮罩时执行。
     */
    void revealPage() {
        if (cover == null) return;
        if (cover.getParent() instanceof ViewGroup) {
            ((ViewGroup) cover.getParent()).removeView(cover);
        }
        cover = null;
        webView.setBackgroundColor(Color.WHITE);
    }

    /**
     * getAdjustContext 在 JS 桥线程回调，脚本必须回到主线程执行。
     */
    private void evaluateJs(String script) {
        if (destroyed || script == null || script.isEmpty()) return;
        activity.runOnUiThread(() -> {
            if (!destroyed) webView.evaluateJavascript(script, null);
        });
    }

    public boolean goBack() {
        if (destroyed || !webView.canGoBack()) return false;
        webView.goBack();
        return true;
    }

    public void onResume() {
        if (!destroyed) webView.onResume();
    }

    public void onPause() {
        if (!destroyed) webView.onPause();
    }

    public boolean onActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode != fileRequestCode) return false;
        ValueCallback<Uri[]> callback = fileCallback;
        fileCallback = null;
        if (callback != null) {
            callback.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(resultCode, data));
        }
        return true;
    }

    private void cancelFileChooser() {
        if (fileCallback == null) return;
        fileCallback.onReceiveValue(null);
        fileCallback = null;
    }

    public String diagnostics() {
        org.json.JSONObject out = new org.json.JSONObject();
        try {
            out.put("webViewClass", webView.getClass().getName());
            out.put("webViewLoader", webView.getClass().getClassLoader().getClass().getName());
            out.put("url", webView.getUrl());
            out.put("ua", webView.getSettings().getUserAgentString());
            out.put("bridge", "jsBridge");
        } catch (Exception ignored) {
        }
        return out.toString();
    }

    public void destroy() {
        destroyed = true;
        cover = null;
        cancelFileChooser();
        webView.stopLoading();
        bridge.setJsSink(null);
        webView.removeJavascriptInterface("jsBridge");
        for (String name : config.bridgeNames) webView.removeJavascriptInterface(name);
        webView.setWebChromeClient(null);
        webView.setWebViewClient(new WebViewClient());
        if (webView.getParent() instanceof ViewGroup) {
            ((ViewGroup) webView.getParent()).removeView(webView);
        }
        webView.removeAllViews();
        webView.destroy();
    }
}
