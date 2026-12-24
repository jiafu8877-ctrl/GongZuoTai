package com.example.baseadsproject.core.controller;

import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/**
 * WebViewClient 回调转发器，把页面完成、导航和主文档错误交回控制器。
 * <p>
 * iframe 导航不触发主框架外跳规则。
 * <p>
 * 维护边界：目前只有这些已实现的回调，不能仅因 AX8 报告列出 SSL/渲染进程回调就宣称本类已覆盖全部回调。
 */
class PageClient extends WebViewClient {
    private WebViewController host;

    PageClient(WebViewController host) {
        this.host = host;
    }

    @Override
    public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
        // 子框架不外跳；对需要原生接口的页面应使用受信任的服务端内容。
        return request.isForMainFrame() && host.navigate(request.getUrl().toString());
    }

    // SPA 站点在 onPageCommitVisible（首帧）时往往还是空白，此刻揭开遮罩会露出白屏。
    // 遮罩保留到 onPageFinished（文档加载完成）再揭开。

    @Override
    public void onPageFinished(WebView view, String url) {
        if (!host.isDestroyed()) host.revealPage();
    }

    @Override
    public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
        if (request.isForMainFrame()) {
            host.showPageLoadError();
        }
    }
}
