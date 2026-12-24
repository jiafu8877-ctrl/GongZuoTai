package com.example.baseadsproject.http;

import android.os.Handler;
import android.os.Looper;

import java.util.ArrayList;
import java.util.List;

/** 一次启动接口请求。按 jack、openWindow、lylove 决定浏览器、WebView 或游戏页。 */
class RouteDecision {
    private String gateUrl;
    private String dataUrl;
    private HttpUtils http = new HttpUtils();
    private Handler main = new Handler(Looper.getMainLooper());
    private List<IpSite.RouteRefresh> listeners = new ArrayList<>();
    private boolean settled;
    private EntryRoute route = new EntryRoute().game(false);

    RouteDecision(String gateUrl, String dataUrl) {
        this.gateUrl = gateUrl;
        this.dataUrl = dataUrl;
    }

    boolean isSettled() {
        return settled;
    }

    void listen(IpSite.RouteRefresh listener) {
        if (settled) {
            EntryRoute value = route;
            main.post(() -> listener.onResult(value));
            return;
        }
        listeners.add(listener);
    }

    void startChecks() {
        http.execute(this::runRequest);
    }

    private void runRequest() {
        EntryRoute parser = new EntryRoute();
        if (gateUrl != null && !gateUrl.isEmpty()) {
            try {
                String gateBody = http.getString(gateUrl, 5000);
                if (parser.isGateBlocked(gateBody)) {
                    EntryRoute blocked = parser.game(true);
                    main.post(() -> finish(blocked));
                    return;
                }
            } catch (Exception ignored) {
                // 总控地址失效、超时或网络异常时直接降级走第二段原 B 面逻辑
            }
        }
        EntryRoute result;
        try {
            String body = http.getString(dataUrl);
            result = parser.fromBody(body);
        } catch (Exception error) {
            result = parser.game(false);
        }
        EntryRoute value = result;
        main.post(() -> finish(value));
    }

    private void finish(EntryRoute value) {
        if (settled) return;
        settled = true;
        route = value;
        List<IpSite.RouteRefresh> pending = new ArrayList<>(listeners);
        listeners.clear();
        for (IpSite.RouteRefresh listener : pending) {
            listener.onResult(value);
        }
    }
}
