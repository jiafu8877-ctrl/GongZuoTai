package com.example.baseadsproject.core.manager;

import android.content.Context;

import com.example.baseadsproject.core.utils.GameJsonUtils;
import com.example.baseadsproject.runtime.config.UrlRouter;

import org.json.JSONException;
import org.json.JSONObject;

import java.util.HashMap;
import java.util.Map;

/**
 * 桥接口的内部实现，处理 V18 新旧事件协议、外部 URL、SDK 上下文和新增读取/存储。
 * <p>
 * JS 桥线程不直接操作 UI；回调经 JsSink；getAdjustContext 异步读取设备 ID；不请求公网 IP。
 * <p>
 * 维护边界：getConfig 返回 SDK 标识对象而非后台 config 原文；getMyDeviceId 为 AF UID，getDeviceId 为应用 UUID；占位返回不得描述为真实查询结果。
 */
class GameBridgeHandler {
    private GameJsonUtils jsonUtils = new GameJsonUtils();


    private EventTracker events;
    private AttributionManager attribution;
    private UrlRouter router;
    private BridgeReport reports;
    private BridgeIdentity identity;
    private volatile String downloadUrl = "";
    private volatile GameJsBridge.JsSink jsSink;

    public GameBridgeHandler(Context context, EventTracker events, AttributionManager attribution, UrlRouter router) {
        this.events = events;
        this.attribution = attribution;
        this.router = router;
        reports = new BridgeReport(jsonUtils, events, router);
        identity = new BridgeIdentity(context, attribution, events);
    }

    public void setJsSink(GameJsBridge.JsSink sink) {
        jsSink = sink;
    }

    public void setDownloadUrl(String url) {
        downloadUrl = jsonUtils.text(url);
    }

    public void triggerFunction(String jsonString) {
        JSONObject json = jsonUtils.object(jsonString);
        String name = json.optString("event");
        if ("EXTERNAL".equals(name)) {
            router.open(json.optString("url"));
            return;
        }
        if ("openWindow".equals(name)) {
            router.open(jsonUtils.object(json.opt("data")).optString("url"));
            return;
        }
        boolean revenue = "FirstRecharge".equals(name) || "Recharge".equals(name);
        events.mapped(name, json, revenue ? "amount" : null);
    }

    public void trackEvent(String token) {
        events.direct(token, null, null, null, null, null);
    }

    public void trackRevenueEvent(String token, String currency, double amount, String orderId) {
        JSONObject revenue = reports.revenue(amount, currency);
        events.direct(token, revenue, "amount", orderId, null, null);
    }

    public void trackEventCallbackId(String token, String id) {
        events.direct(token, null, null, null, id, null);
    }

    /**
     * 本页协议：H5 调用 {@code jsBridge.getAdjustContext()}，
     * App 通过 {@code window.onAdjustContext(jsonString)} 回传上下文。
     */
    public void getAdjustContext() {
        // 启动接口不使用公网 IP；直接读取本地标识，不再等待额外网络查询。
        attribution.readDeviceIds(this::deliverAdjustContext);
    }

    /**
     * 本页协议：{@code jsBridge.trackAdjustEvent(JSON.stringify(payload))}。
     * s2s 为 0 或 1 都交由 Adjust SDK 上报。原有 postMessage / adjustEvent 不走这里。
     */
    public void trackAdjustEvent(String payload) {
        events.trackAdjustPayload(jsonUtils.object(payload));
    }

    public void adjustEvent(String name) {
        events.debounced(name, null);
    }

    public void adjustEvent(String name, double amount) {
        events.debounced(name, amount);
    }

    public void upload(String name) {
        events.mapped(name, null, null);
    }

    public void eventTracker(String name, String data) {
        if ("downloadApp".equals(name)) router.open(downloadUrl);
        events.mapped(name, null, null);
        events.appsFlyer(name, jsonUtils.map(data));
    }

    public void postMessage(String key, String data) {
        if (key == null || key.isEmpty() || data == null || data.isEmpty()) return;
        reports.send(key, data, false);
    }

    public void sendEventCustom(String key, String data) {
        if (key == null || key.isEmpty()) return;
        reports.send(key, jsonUtils.text(data), true);
    }

    public void postMessage(String jsonString) {
        JSONObject root = jsonUtils.object(jsonString);
        JSONObject params = jsonUtils.object(root.opt("params"));
        String method = root.optString("method");
        if ("trackAdjustEvent".equals(method)) {
            events.direct(params.optString("eventToken"),
                    jsonUtils.object(params.opt("revenues")), "revenue", null, null,
                    params.optJSONObject("cbParams"));
        } else if ("openUrlByBrowser".equals(method)) {
            router.open(params.optString("url"));
        }
    }

    public void bgBiEvent(String key, String raw) {
        JSONObject data = jsonUtils.object(raw);
        String amountKey = null;
        if (reports.recharge(key)) {
            if (data.has("amount") && !data.optString("currency").isEmpty()) amountKey = "amount";
            else if (data.has("af_revenue")) {
                data = reports.revenue(data.opt("af_revenue"), "INR");
                amountKey = "amount";
            }
        }
        events.mapped(key, data, amountKey);
    }

    public void onEvent(String jsonString) {
        JSONObject root = jsonUtils.object(jsonString);
        String name = root.optString("eventName");
        JSONObject value = jsonUtils.object(root.opt("eventValue"));
        Map<String, Object> parameters = new HashMap<>();
        if (value.has("value"))
            parameters.put("revenue", value.opt("value"));
        if (value.has("currency"))
            parameters.put("currency", value.opt("currency"));
        events.appsFlyer(name, parameters);
    }

    public String getMyDeviceId() {
        return attribution.getAfUid();
    }

    public String getReportSdkData() {
        return attribution.reportSdkData();
    }

    public void openWebView(String url) {
        router.open(url);
    }

    public void openAndroid(String url) {
        router.open(url);
    }

    public void openURL(String url) {
        router.open(url);
    }

    public void onEventJs(String name) {
    }

    public void onEventJsRecharge(String name) {
    }

    public void onEventJsFirstRecharge(String name) {
    }

    private void deliverAdjustContext(String adid, String gpsAdid) {
        JSONObject json = new JSONObject();
        try {
            json.put("platform", "Android");
            json.put("adjustAppToken", events.adjustAppToken());
            json.put("adid", jsonUtils.text(adid));
            json.put("gps_adid", jsonUtils.text(gpsAdid));
            json.put("idfa", "");
            json.put("idfv", "");
            // 保留 H5 字段结构以兼容现有页面；客户端不再采集公网 IP。
            json.put("ip_address", "");
        } catch (JSONException ignored) {
        }
        String body = json.toString();
        GameJsBridge.JsSink sink = jsSink;
        if (sink == null) {
            return;
        }
        sink.evaluate("if(typeof window.onAdjustContext==='function'){window.onAdjustContext("
                + JSONObject.quote(body) + ");}");
    }

    public String adid(){return attribution.snapshot().adid;}
    public String gaid(){return attribution.snapshot().gpsAdid;}
    public String attribution(){return attribution.snapshot().attribution;}
    public String getConfig(){return identity.config();}
    public String getLaunchParams(){return identity.launchParams();}
    public String getDeviceId(){return identity.deviceId();}
    public String getDeviceInfo(){return identity.deviceInfo();}
    public String getStorage(String key){return identity.read(key);}
    public void setStorage(String key,String value){identity.write(key, value);}
    public void removeStorage(String key){identity.remove(key);}
    public void callBackToJs(String value){GameJsBridge.JsSink sink=jsSink;if(sink!=null)sink.evaluate("if(typeof window.onNativeMessage==='function'){window.onNativeMessage("+JSONObject.quote(value)+");}");}

}
