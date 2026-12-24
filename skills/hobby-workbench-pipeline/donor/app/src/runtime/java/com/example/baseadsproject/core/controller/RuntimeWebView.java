package com.example.baseadsproject.core.controller;
import android.content.Context;
import android.webkit.WebView;
/**
 * 真正承载网页的系统 WebView 子类，其定义只存在于内存载荷。
 * <p>
 * 行为基于 Android System WebView；自定义类型用于清晰标识宿主/载荷加载边界。
 * <p>
 * 维护边界：继承 WebView 不等于独立浏览器内核或规避站点识别；诊断中的类加载器应为 InMemoryDexClassLoader。
 */
public class RuntimeWebView extends WebView {
    public RuntimeWebView(Context context){super(context);}
}
