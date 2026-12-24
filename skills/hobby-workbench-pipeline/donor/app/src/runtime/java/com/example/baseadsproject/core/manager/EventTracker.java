package com.example.baseadsproject.core.manager;

import android.content.Context;

import com.example.baseadsproject.runtime.config.AppConfig;

import org.json.JSONObject;

import java.util.Map;

/**
 * 事件入口保留给 H5 桥调用。Adjust 与 AppsFlyer 上报已移除，这些方法不再向外发送。
 */
public class EventTracker {
    public EventTracker(Context context, AppConfig config, AttributionManager attribution) {
    }

    public String adjustAppToken() {
        return "";
    }

    public void trackAdjustPayload(JSONObject payload) {
    }

    public void mapped(String name, JSONObject data, String amountKey) {
    }

    public synchronized void debounced(String name, Double amount) {
    }

    public boolean direct(String token, JSONObject data, String amountKey,
                          String orderId, String callbackId, JSONObject callbackParameters) {
        return false;
    }

    public void appsFlyer(String name, Map<String, Object> parameters) {
    }
}
