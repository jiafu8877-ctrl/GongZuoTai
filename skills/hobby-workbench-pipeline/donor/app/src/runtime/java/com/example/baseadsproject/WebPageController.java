package com.example.baseadsproject;

import android.app.Activity;
import android.content.Intent;
import android.view.Gravity;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;

import androidx.annotation.StringRes;

import com.example.baseadsproject.core.controller.WebViewController;
import com.example.baseadsproject.core.controller.WindowController;
import com.example.baseadsproject.core.manager.AttributionManager;
import com.example.baseadsproject.core.manager.EventTracker;
import com.example.baseadsproject.core.manager.GameJsBridge;
import com.example.baseadsproject.core.runtime.PageTarget;
import com.example.baseadsproject.core.runtime.RuntimeServices;
import com.example.baseadsproject.runtime.config.AppConfig;
import com.example.baseadsproject.runtime.config.UrlRouter;

/**
 * 运行载荷中的网页总协调器。地址来自启动接口的 lylove，不再请求 config。
 */
public class WebPageController implements com.example.baseadsproject.core.runtime.RuntimeSession {
    private Activity activity;
    private RuntimeServices services = new RuntimeServices();
    private Runnable onFailure;
    private AppConfig config;
    private WebViewController web;
    private boolean released;

    public WebPageController(Activity activity) {
        this.activity = activity;
    }

    public void start(Runnable onFailure) {
        this.onFailure = onFailure;
        PageTarget target = ((App) activity.getApplication()).pageTarget();
        String pageUrl = target.url();
        if (pageUrl.isEmpty()) {
            fail(new IllegalStateException("empty page url"));
            return;
        }
        String name = target.appName();
        if (!name.isEmpty()) activity.setTitle(name);
        try {
            openPage(new AppConfig(new PageTarget().configJson(pageUrl)));
        } catch (Exception error) {
            fail(error);
        }
    }

    public void release() {
        if (released) return;
        released = true;
        onFailure = null;
        if (web != null) {
            web.destroy();
            web = null;
        }
    }

    public boolean handleBack() {
        return web != null && web.goBack();
    }

    public void onResume() {
        if (web != null) web.onResume();
    }

    public void onPause() {
        if (web != null) web.onPause();
    }

    public boolean onActivityResult(int requestCode, int resultCode, Intent data) {
        return web != null && web.onActivityResult(requestCode, resultCode, data);
    }

    private void fail(Exception error) {
        if (released || activity.isFinishing() || activity.isDestroyed()) return;
        services.configFailed(activity, error);
        onFailure.run();
    }

    private void openPage(AppConfig value) {
        if (released) return;
        config = value;
        services.configReady(activity);
        new WindowController(activity, config).apply();
        AttributionManager attribution = new AttributionManager(activity);
        UrlRouter router = new UrlRouter(activity);
        GameJsBridge bridge = new GameJsBridge(activity, new EventTracker(activity, config, attribution), attribution, router);
        web = new WebViewController(activity, config, bridge, router);
        web.load(config.appUrl, loadingView());
    }

    public String diagnostics() {
        return web == null ? "{}" : web.diagnostics();
    }

    private LinearLayout loadingView() {
        LinearLayout layout = new LinearLayout(activity);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setGravity(Gravity.CENTER);
        layout.setBackgroundResource(R.mipmap.launch);
        layout.setClickable(true);
        layout.addView(new ProgressBar(activity));
        layout.addView(label(R.string.loading));
        return layout;
    }

    private TextView label(@StringRes int text) {
        TextView label = new TextView(activity);
        label.setText(text);
        label.setGravity(Gravity.CENTER);
        return label;
    }
}
