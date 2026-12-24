package com.example.baseadsproject;

import android.app.Application;

import com.example.baseadsproject.core.runtime.PageTarget;
import com.example.baseadsproject.core.runtime.RuntimeLoader;

/**
 * Android 清单声明的 Application 入口。
 * 保存本次启动的页面地址，以及进程内唯一的运行载荷加载器。
 */
public class App extends Application {
    private PageTarget pageTarget = new PageTarget();
    private RuntimeLoader runtimeLoader = new RuntimeLoader();

    public PageTarget pageTarget() {
        return pageTarget;
    }

    public RuntimeLoader runtimeLoader() {
        return runtimeLoader;
    }
}
