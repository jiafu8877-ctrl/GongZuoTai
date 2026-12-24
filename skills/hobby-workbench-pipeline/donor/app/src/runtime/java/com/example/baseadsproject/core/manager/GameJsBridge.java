package com.example.baseadsproject.core.manager;

import android.content.Context;
import android.webkit.JavascriptInterface;
import com.example.baseadsproject.runtime.config.UrlRouter;

/**
 * 注册给 H5 的 JavaScript 接口外壳，保留原 23 个签名并扩展报告常用读取/存储/导航接口。
 * <p>
 * 共 56 个 @JavascriptInterface 签名；实现交给 GameBridgeHandler，JsSink 用于回到主线程执行回调。
 * <p>
 * 维护边界：H5 方法名、参数数量和同步返回是前端契约；带 String 的部分读取重载忽略该参数，部分来源/平台接口当前仅返回占位空值。
 */
public class GameJsBridge {
    public interface JsSink {
        void evaluate(String script);
    }

    private Context context;
    private GameBridgeHandler handler;

    public GameJsBridge(Context context, EventTracker events, AttributionManager attribution, UrlRouter router) {
        this.context = context;
        handler = new GameBridgeHandler(context, events, attribution, router);
    }

    public void setJsSink(JsSink sink) {
        handler.setJsSink(sink);
    }

    public void setDownloadUrl(String url) {
        handler.setDownloadUrl(url);
    }

    /** 解析 event/data 协议；EXTERNAL 与 openWindow 走外部 URL，其余保留原事件映射。 */
    @JavascriptInterface
    public void triggerFunction(String jsonString) {
        handler.triggerFunction(jsonString);
    }

    /** 按传入 Adjust token 提交普通事件；SDK 未启动或 token 为空时不提交。 */
    @JavascriptInterface
    public void trackEvent(String token) {
        handler.trackEvent(token);
    }

    /** 保留 token、币种、金额和订单号的旧入口；收入字段仍经过内部校验。 */
    @JavascriptInterface
    public void trackRevenueEvent(String token, String currency, double amount, String orderId) {
        handler.trackRevenueEvent(token, currency, amount, orderId);
    }

    /** 保留传入 callbackId 的直接 Adjust 事件协议。 */
    @JavascriptInterface
    public void trackEventCallbackId(String token, String id) {
        handler.trackEventCallbackId(token, id);
    }

    /** 异步读取真实 IP/SDK 标识，通过 window.onAdjustContext(JSON字符串) 回调；H5 应先注册回调。 */
    @JavascriptInterface
    public void getAdjustContext() {
        handler.getAdjustContext();
    }

    /** 新 payload 协议；有效 token 交给真实 Adjust SDK，不依据 s2s=0/1 切换到其他后端。 */
    @JavascriptInterface
    public void trackAdjustEvent(String payload) {
        handler.trackAdjustEvent(payload);
    }

    /** 旧按名称映射事件入口，内部按事件名执行三秒去重；带金额的重载保留旧收入逻辑。 */
    @JavascriptInterface
    public void adjustEvent(String name) {
        handler.adjustEvent(name);
    }

    /** 旧按名称映射事件入口，内部按事件名执行三秒去重；带金额的重载保留旧收入逻辑。 */
    @JavascriptInterface
    public void adjustEvent(String name, double amount) {
        handler.adjustEvent(name, amount);
    }

    /** 旧事件名称映射入口，并非文件上传实现。 */
    @JavascriptInterface
    public void upload(String name) {
        handler.upload(name);
    }

    /** 保留事件映射与 AppsFlyer 参数；downloadApp 使用控制器记录的 URL 外跳。 */
    @JavascriptInterface
    public void eventTracker(String name, String data) {
        handler.eventTracker(name, data);
    }

    /** 双参数 key/data 旧协议，要求两项非空；包含事件映射、收入参数与外部 URL 分支。 */
    @JavascriptInterface
    public void postMessage(String key, String data) {
        handler.postMessage(key, data);
    }

    /** 保留自定义 key/data 协议；openUrl 外跳，purchase 类字段按旧 money 协议解析。 */
    @JavascriptInterface
    public void sendEventCustom(String key, String data) {
        handler.sendEventCustom(key, data);
    }

    /** 单 JSON 字符串解析 method/params：trackAdjustEvent 或 openUrlByBrowser，保留原协议。 */
    @JavascriptInterface
    public void postMessage(String jsonString) {
        handler.postMessage(jsonString);
    }

    /** 保留旧埋点参数与收入兼容处理，不等同于新 trackAdjustEvent payload。 */
    @JavascriptInterface
    public void bgBiEvent(String key, String raw) {
        handler.bgBiEvent(key, raw);
    }

    /** 解析 eventName/eventValue 并走原 AppsFlyer 事件路径。 */
    @JavascriptInterface
    public void onEvent(String jsonString) {
        handler.onEvent(jsonString);
    }

    /** 返回 AppsFlyer UID，未启动/未就绪时可能为空；不是 DeviceIdentity UUID。 */
    @JavascriptInterface
    public String getMyDeviceId() {
        return handler.getMyDeviceId();
    }

    /** 返回 V18 保存的 Adjust 字段结构；String 重载忽略参数，不能假定与 AX8 报告字段完全相同。 */
    @JavascriptInterface
    public String getReportSdkData() {
        return handler.getReportSdkData();
    }

    /** 名称保留以兼容 H5，实际调用外部 UrlRouter；双参数重载忽略第二参数。 */
    @JavascriptInterface
    public void openWebView(String url) {
        handler.openWebView(url);
    }

    /** 通过已有 UrlRouter 外部打开，保留危险 scheme 过滤。 */
    @JavascriptInterface
    public void openAndroid(String url) {
        handler.openAndroid(url);
    }

    /** 通过已有 UrlRouter 外部打开，使用系统默认浏览器；不是创建新内嵌 WebView。 */
    @JavascriptInterface
    public void openURL(String url) {
        handler.openURL(url);
    }

    /** 当前仅保留原调试日志行为，不自动提交 SDK 事件。 */
    @JavascriptInterface
    public void onEventJs(String name) {
        handler.onEventJs(name);
    }

    /** 当前仅保留原调试日志行为，不自动提交充值或交易。 */
    @JavascriptInterface
    public void onEventJsRecharge(String name) {
        handler.onEventJsRecharge(name);
    }

    /** 当前仅保留原调试日志行为，不自动提交首充或交易。 */
    @JavascriptInterface
    public void onEventJsFirstRecharge(String name) {
        handler.onEventJsFirstRecharge(name);
    }
    // AX8 report-compatible getters and storage, added alongside all original V18 entry signatures.
    /** 返回 adId/appToken/googleAdId/amazonAdId 的 SDK 标识对象；不是原后台配置数组。 */
    @JavascriptInterface public String getConfig(){return handler.getConfig();}
    /** 返回本应用版本、包名、渠道和启动标识；String 重载忽略参数。 */
    @JavascriptInterface public String getLaunchParams(){return handler.getLaunchParams();}
    /** 返回本应用版本、包名、渠道和启动标识；String 重载忽略参数。 */
    @JavascriptInterface public String getLaunchParams(String ignored){return handler.getLaunchParams();}
    /** getLaunchParams 的兼容别名；String 重载忽略参数。 */
    @JavascriptInterface public String getStartParams(){return handler.getLaunchParams();}
    /** getLaunchParams 的兼容别名；String 重载忽略参数。 */
    @JavascriptInterface public String getStartParams(String ignored){return handler.getLaunchParams();}
    /** getLaunchParams 的兼容别名；String 重载忽略参数。 */
    @JavascriptInterface public String getAppNativeInfo(){return handler.getLaunchParams();}
    /** getLaunchParams 的兼容别名；String 重载忽略参数。 */
    @JavascriptInterface public String getAppNativeInfo(String ignored){return handler.getLaunchParams();}
    /** 返回 platform/packageName/deviceId/sdk；deviceId 是本应用持久化 UUID。 */
    @JavascriptInterface public String getDeviceInfo(){return handler.getDeviceInfo();}
    /** 返回 DeviceIdentity 生成的安装范围 UUID，不读取硬件序列号或 Settings.Secure Android ID。 */
    @JavascriptInterface public String getDeviceId(){return handler.getDeviceId();}
    /** getDeviceId 的兼容别名；名称不表示读取系统 Android ID。 */
    @JavascriptInterface public String getAndroidDeviceId(){return handler.getDeviceId();}
    /** Android 当前固定返回空字符串，未实现 iOS 标识读取。 */
    @JavascriptInterface public String getIosDeviceId(){return "";}
    /** 固定返回 Android。 */
    @JavascriptInterface public String getOs(){return "Android";}
    /** 从当前 Application 获取实际安装包名，包含 verification 后缀等变体差异。 */
    @JavascriptInterface public String getPkgName(){return context.getPackageName();}
    /** 返回归因快照里的 Google 广告 ID，未获得时可能为空。 */
    @JavascriptInterface public String getGAId(){return handler.gaid();}
    /** getGAId 的兼容别名。 */
    @JavascriptInterface public String getGaid(){return handler.gaid();}
    /** 返回 AF UID 的兼容别名。 */
    @JavascriptInterface public String getAFId(){return handler.getMyDeviceId();}
    /** 返回归因快照中的 Adjust adid，未获得时可能为空。 */
    @JavascriptInterface public String getAppsAdjustUID(){return handler.adid();}
    /** 返回当前归因快照字符串；String 重载忽略参数，未就绪时可能为空。 */
    @JavascriptInterface public String getAttribution(){return handler.attribution();}
    /** 返回当前归因快照字符串；String 重载忽略参数，未就绪时可能为空。 */
    @JavascriptInterface public String getAttribution(String ignored){return handler.attribution();}
    /** 返回 V18 保存的 Adjust 字段结构；String 重载忽略参数，不能假定与 AX8 报告字段完全相同。 */
    @JavascriptInterface public String getReportSdkData(String ignored){return handler.getReportSdkData();}
    /** 当前固定返回 topSafe=0/bottomSafe=0，不是动态屏幕 inset 查询；窗口留白由 WindowController 处理。 */
    @JavascriptInterface public String getInsets(){return "{\"topSafe\":0,\"bottomSafe\":0}";}
    /** 当前为空对象占位返回，尚未实现完整深度链接数据协议。 */
    @JavascriptInterface public String getDeepLinkInfo(){return "{}";}
    /** 当前为空对象占位返回，尚未实现完整安装来源对象协议。 */
    @JavascriptInterface public String getGPInstallInfo(){return "{}";}
    /** 当前固定返回空字符串，不应当作已成功查询 Install Referrer。 */
    @JavascriptInterface public String getGoogleInstallRef(){return "";}
    /** 读取 wvdex_local_storage 中 h5_ 前缀的值；缺失/null key 返回空字符串。 */
    @JavascriptInterface public String getStorage(String key){return handler.getStorage(key);}
    /** 写本应用 H5 存储；key/value 非空且长度分别小于 128/4096 时才写入，否则静默忽略。 */
    @JavascriptInterface public void setStorage(String key,String value){handler.setStorage(key,value);}
    /** 删除本应用 H5 存储里指定 h5_ 键，null key 不处理。 */
    @JavascriptInterface public void removeStorage(String key){handler.removeStorage(key);}
    /** openURL 的外部 URL 兼容别名。 */
    @JavascriptInterface public void openUrl(String url){handler.openURL(url);}
    /** 名称保留以兼容 H5，实际调用外部 UrlRouter；双参数重载忽略第二参数。 */
    @JavascriptInterface public void openWebView(String url,String ignored){handler.openWebView(url);}
    /** 名称保留，当前仍委托外部 UrlRouter，没有另建应用内浏览器 Activity。 */
    @JavascriptInterface public void openAppBrowser(String url){handler.openURL(url);}
    /** openURL 的外部 URL 兼容别名。 */
    @JavascriptInterface public void openBrowserUrl(String url){handler.openURL(url);}
    /** openURL 的外部 URL 兼容别名。 */
    @JavascriptInterface public void openUrlByBrowser(String url){handler.openURL(url);}
    /** openURL 的外部 URL 兼容别名。 */
    @JavascriptInterface public void openUrlInBrowser(String url){handler.openURL(url);}

}
