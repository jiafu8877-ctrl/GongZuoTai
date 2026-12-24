package com.example.baseadsproject.core.manager;

import android.content.Context;

import com.example.baseadsproject.BuildConfig;
import com.example.baseadsproject.core.utils.DeviceIdentity;

import org.json.JSONObject;

/** 设备标识和本地存储，与事件上报分开。 */
class BridgeIdentity {
    private Context context;
    private AttributionManager attribution;
    private EventTracker events;

    BridgeIdentity(Context context, AttributionManager attribution, EventTracker events) {
        this.context = context;
        this.attribution = attribution;
        this.events = events;
    }

    String config() {
        JSONObject data = new JSONObject();
        try {
            data.put("adId", attribution.snapshot().adid);
            data.put("appToken", events.adjustAppToken());
            data.put("googleAdId", attribution.snapshot().gpsAdid);
            data.put("amazonAdId", "");
        } catch (Exception ignored) {
        }
        return data.toString();
    }

    String launchParams() {
        JSONObject data = new JSONObject();
        try {
            data.put("code", "");
            data.put("version", BuildConfig.VERSION_NAME);
            data.put("bundleId", context.getPackageName());
            data.put("appId", "1");
            data.put("isGP", "google".equals(BuildConfig.CHANNEL) ? "1" : "0");
            data.put("gray", "0");
            data.put("env", "1");
            data.put("aid", attribution.snapshot().adid);
            data.put("sid", attribution.snapshot().gpsAdid);
            data.put("deviceId", deviceId());
        } catch (Exception ignored) {
        }
        return data.toString();
    }

    String deviceId() {
        return new DeviceIdentity(context).get();
    }

    String deviceInfo() {
        JSONObject data = new JSONObject();
        try {
            data.put("platform", "Android");
            data.put("packageName", context.getPackageName());
            data.put("deviceId", deviceId());
            data.put("sdk", android.os.Build.VERSION.SDK_INT);
        } catch (Exception ignored) {
        }
        return data.toString();
    }

    String read(String key) {
        return key == null ? "" : store().getString("h5_" + key, "");
    }

    void write(String key, String value) {
        if (key != null && value != null && key.length() < 128 && value.length() < 4096) {
            store().edit().putString("h5_" + key, value).apply();
        }
    }

    void remove(String key) {
        if (key != null) store().edit().remove("h5_" + key).apply();
    }

    private android.content.SharedPreferences store() {
        return context.getSharedPreferences("wvdex_local_storage", Context.MODE_PRIVATE);
    }
}
