package com.example.baseadsproject.core.manager;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.Handler;
import android.os.Looper;

import com.example.baseadsproject.core.utils.GameJsonUtils;

import org.json.JSONException;
import org.json.JSONObject;

/**
 * 进程级标识快照。Adjust 与 AppsFlyer 初始化、会话和事件上报已移除。
 */
public class AttributionManager {
    private GameJsonUtils jsonUtils = new GameJsonUtils();

    /** 读取本地设备标识，回调在主线程。 */
    public interface DeviceIdCallback {
        void onReady(String adid, String gpsAdid);
    }

    /**
     * 归因数据快照，供 JS 桥跨线程读取。
     */
    public class Snapshot extends com.example.baseadsproject.core.runtime.AttributionSnapshot {
        Snapshot(String afUid,String adid,String gpsAdid,String attribution,boolean afReady,boolean adReady) {
            super(afUid,adid,gpsAdid,attribution,afReady,adReady);
        }
    }

    private SharedPreferences preferences;
    private Handler main = new Handler(Looper.getMainLooper());
    private String afUid = "", adid, gpsAdid, attribution;
    private boolean afReady, adidReady, gpsReady;

    public AttributionManager(Context context) {
        preferences = context.getSharedPreferences("ajdata", Context.MODE_PRIVATE);
        adid = preferences.getString("adid", "");
        gpsAdid = preferences.getString("gpsadid", "");
        attribution = preferences.getString("adjust_attribution", "");
        adidReady = !adid.isEmpty();
        gpsReady = preferences.contains("gpsadid");
    }

    public Snapshot snapshot() {
        return new Snapshot(afUid, adid, gpsAdid, attribution, afReady, adidReady && gpsReady);
    }

    /** 回调在主线程，只返回本地已有标识。 */
    public void readDeviceIds(DeviceIdCallback callback) {
        main.post(() -> callback.onReady(jsonUtils.text(adid), jsonUtils.text(gpsAdid)));
    }

    /**
     * 可在 JS 桥接线程读取；SharedPreferences 负责线程安全。保持原来的字符串字段协议。
     */
    public String reportSdkData() {
        JSONObject data = new JSONObject();
        JSONObject adjust = new JSONObject();
        try {
            adjust.put("ad_adid", preferences.getString("adid", ""));
            adjust.put("ad_gps_adid", preferences.getString("gpsadid", ""));
            adjust.put("ad_install_referer", preferences.getString("adjust_attribution", ""));
            data.put("adjust", adjust);
        } catch (JSONException ignored) {
        }
        return data.toString();
    }

    public String getAfUid() {
        return "";
    }
}
