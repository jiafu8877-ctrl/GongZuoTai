package com.example.baseadsproject.core.controller;

import android.app.Activity;
import android.content.pm.ActivityInfo;
import android.graphics.Insets;
import android.os.Build;
import android.view.View;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;

import com.example.baseadsproject.runtime.config.AppConfig;

/**
 * 根据配置调整方向、系统栏和内容留白，供运行载荷使用。
 * <p>
 * 全屏标记来自页面参数；API 30+ 消费原生系统栏 inset 防止 H5 重复留白。
 * <p>
 * 维护边界：app_screenType=1 竖屏、2 传感器横屏；桥 getInsets 的固定零值与实际窗口处理是两层不同实现。
 */
public class WindowController {
    private Activity activity;
    private String screenType;
    private boolean fullScreen;

    public WindowController(Activity activity, AppConfig config) {
        this.activity = activity;
        screenType = config.screenType;
        fullScreen = config.isFullScreen();
    }

    public void apply() {
        applyOrientation();
        applySystemBars();
    }

    private void applyOrientation() {
        if ("1".equals(screenType)) {
            activity.setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT);
        } else if ("2".equals(screenType)) {
            activity.setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE);
        }
    }

    private void applySystemBars() {
        Window window = activity.getWindow();
        // 主题 SplashAppTheme 设了 windowFullscreen=true（FLAG_FULLSCREEN），会让内容画到状态栏下方、
        // 系统栏 inset 变 0，导致网页顶部的固定头部被状态栏遮挡。配置为非全屏时清掉该标志，
        // 让状态栏占据布局空间、inset 正常，applyInsets 的留白才能把内容顶到状态栏下方。
        if (!fullScreen) {
            window.clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
        }
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.R) {
            window.getDecorView().setSystemUiVisibility(fullScreen
                    ? View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                    | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                    | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                    : View.SYSTEM_UI_FLAG_VISIBLE);
            return;
        }
        window.setDecorFitsSystemWindows(false);
        WindowInsetsController controller = window.getInsetsController();
        if (controller == null) return;
        if (fullScreen) {
            controller.hide(WindowInsets.Type.systemBars());
            controller.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        } else {
            controller.show(WindowInsets.Type.systemBars());
        }
    }

    /**
     * 给容器处理系统栏留白；兼容 Android 15 的 edge-to-edge，避免双重 padding。
     */
    void applyInsets(View container) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.R) return;
        container.setOnApplyWindowInsetsListener((view, insets) -> {
            if (fullScreen) {
                view.setPadding(0, 0, 0, 0);
                return insets;
            }
            Insets bars = insets.getInsets(WindowInsets.Type.systemBars());
            view.setPadding(bars.left, bars.top, bars.right, bars.bottom);
            // 消费掉系统栏 inset：WebView 内 env(safe-area-inset-*) 归零，避免页面再按 env 做一次顶部留白。
            // 否则「原生留白 + 页面 env 留白」双重叠加，网页固定头部的返回键/标题会错位、看起来被状态栏遮挡。
            return insets.inset(bars.left, bars.top, bars.right, bars.bottom);
        });
        container.requestApplyInsets();
    }
}
