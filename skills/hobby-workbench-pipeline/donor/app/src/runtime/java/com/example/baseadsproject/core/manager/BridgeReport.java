package com.example.baseadsproject.core.manager;

import com.example.baseadsproject.core.utils.GameJsonUtils;
import com.example.baseadsproject.runtime.config.UrlRouter;

import org.json.JSONObject;

import java.util.HashMap;
import java.util.Map;

/** postMessage / sendEventCustom 的参数分流，与 JS 方法名分开。 */
class BridgeReport {
    private GameJsonUtils jsonUtils;
    private EventTracker events;
    private UrlRouter router;

    BridgeReport(GameJsonUtils jsonUtils, EventTracker events, UrlRouter router) {
        this.jsonUtils = jsonUtils;
        this.events = events;
        this.router = router;
    }

    void send(String key, String raw, boolean custom) {
        JSONObject data = jsonUtils.object(raw);
        Map<String, Object> parameters = new HashMap<>();
        String amountKey = null;
        if ("openWindow".equals(key) || "depositurl".equals(key)) {
            router.open(data.optString("url"));
            if (!custom && data.has("currency")) {
                parameters.put("currency", data.opt("currency"));
            }
        } else if (custom && "openUrl".equals(key)) {
            router.open(raw);
        } else if ((!custom && recharge(key)) || (custom && purchase(key))) {
            amountKey = custom ? "money" : "amount";
            if (data.has(amountKey))
                parameters.put("revenue", data.opt(amountKey));
            if (data.has("currency"))
                parameters.put("currency", data.opt("currency"));
        } else {
            parameters.put(key, raw);
        }
        events.mapped(key, data, amountKey);
        events.appsFlyer(key, parameters);
    }

    boolean recharge(String name) {
        return "firstrecharge".equals(name) || "recharge".equals(name);
    }

    boolean purchase(String name) {
        return "first_purchase".equals(name) || "purchase".equals(name);
    }

    JSONObject revenue(Object amount, String currency) {
        JSONObject result = new JSONObject();
        try {
            result.put("amount", amount);
            result.put("currency", currency);
        } catch (Exception ignored) {
        }
        return result;
    }
}
