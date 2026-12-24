package com.example.baseadsproject.core.controller;

import android.net.Uri;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebView;

/**
 * WebChromeClient 文件选择适配器。
 * <p>
 * 将 onShowFileChooser 转交 WebViewController，后者保存回调并启动系统选择 Intent。
 * <p>
 * 维护边界：与 MainActivity.onActivityResult 成套使用；取消或销毁时必须以 null 完成旧回调，当前没有重写所有 JS 对话框回调。
 */
class FileChooserClient extends WebChromeClient {
    private WebViewController host;

    FileChooserClient(WebViewController host) {
        this.host = host;
    }

    @Override
    public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
        return host.startFileChooser(callback, params.createIntent());
    }
}
