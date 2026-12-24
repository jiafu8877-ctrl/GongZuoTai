package com.example.baseadsproject;

import android.app.Activity;
import android.net.Uri;

import com.example.baseadsproject.core.utils.ExternalBrowser;
import com.example.baseadsproject.core.utils.NativeBridge;
import com.example.baseadsproject.http.EntryRoute;
import com.example.baseadsproject.http.IpSite;

/** 只请求一次启动接口。jack 打开浏览器，openWindow 打开 WebView，其余进入游戏页。 */
public class SplashController {
    private Activity activity;
    private NativeBridge nativeBridge = new NativeBridge();
    private IpSite site = new IpSite();
    private boolean complete, released, openingBrowser, closeAfterBrowser;

    public SplashController(Activity activity) {
        this.activity = activity;
    }

    public void start(Runnable openWeb, Runnable openGame) {
        activity.setContentView(R.layout.activity_splash);
        nativeBridge.transition(activity, 0, true, false, false);
        if (android.os.Build.VERSION.SDK_INT < 26) {
            nativeBridge.transition(activity, nativeBridge.contextError, false, false, false);
            complete = true;
            openGame.run();
            return;
        }
        site.decide(activity, route -> {
            if (!live()) return;
            complete = true;
            if (route.mode == EntryRoute.Mode.BROWSER) {
                // 先记下，再 startActivity。系统会在 startActivity 返回前回调 onStop，
                // 标志若写在后面，页面就不知道这次是去打开浏览器。
                ExternalBrowser browser = new ExternalBrowser();
                openingBrowser = true;
                closeAfterBrowser = browser.hasDefaultBrowser(activity, Uri.parse(route.url));
                if (browser.open(activity, route.url)) return;
                openingBrowser = false;
                closeAfterBrowser = false;
                openGame.run();
                return;
            }
            if (route.mode == EntryRoute.Mode.WEBVIEW) {
                ((App) activity.getApplication()).pageTarget().set(route.url, route.appName);
                if (!route.appName.isEmpty()) activity.setTitle(route.appName);
                nativeBridge.transition(activity, 0, false, true, false);
                openWeb.run();
                return;
            }
            if ("running".equals(nativeBridge.status()))
                nativeBridge.transition(activity, 0, false, false, false);
            openGame.run();
        });
    }

    /** 默认浏览器已经发起。页面还要留着，等用户真正离开后再由 Activity 关闭。 */
    public boolean isOpeningBrowser() {
        return openingBrowser;
    }

    public void stopOpeningBrowser() {
        openingBrowser = false;
        closeAfterBrowser = false;
    }

    public boolean closeAfterBrowser() {
        return closeAfterBrowser;
    }

    private boolean live() {
        return !released && !complete && !activity.isFinishing() && !activity.isDestroyed();
    }

    /** Activity 销毁后忽略尚未返回的启动结果。 */
    public void release() {
        released = true;
    }
}
