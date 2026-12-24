package com.example.baseadsproject.runtime.config;

import com.example.baseadsproject.core.runtime.PageFields;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Iterator;
import java.util.List;

/**
 * WebView 打开 lylove 时使用的页面参数：地址、方向、全屏和外跳方式。
 */
public class AppConfig {
    public String appUrl, screenType, fullScreen, urlJumpType, jumpWebType;
    public List<String> bridgeNames;

    public AppConfig(String raw) throws JSONException {
        JSONArray array = new JSONArray(raw);
        if (array.length() == 0) throw new JSONException("配置数组为空");
        Object first = array.get(0);
        JSONObject json = first instanceof JSONObject
                ? (JSONObject) first : new JSONObject(String.valueOf(first));
        PageFields fields = new PageFields();
        appUrl = json.optString(fields.urlKey(), "").trim();
        if (!new UrlRouter().isHttpUrl(appUrl)) {
            throw new JSONException("页面地址必须是有效的 HTTP/HTTPS URL");
        }
        screenType = json.optString("app_screenType", "1");
        fullScreen = json.optString(fields.fullScreenKey(), "0");
        urlJumpType = json.optString("app_urlJumpType", "1");
        jumpWebType = json.optString("app_jumpWebType", "1");
        bridgeNames = Collections.unmodifiableList(parseBridgeNames(json.optJSONObject("js_bridge_json")));
    }

    private List<String> parseBridgeNames(JSONObject bridges) {
        List<String> names = new ArrayList<>();
        if (bridges == null) return names;
        Iterator<String> keys = bridges.keys();
        while (keys.hasNext()) {
            String name = bridges.optString(keys.next(), "").trim();
            if (!name.isEmpty() && !names.contains(name)) names.add(name);
        }
        return names;
    }

    public boolean isFullScreen() {
        return "1".equals(fullScreen);
    }
}
