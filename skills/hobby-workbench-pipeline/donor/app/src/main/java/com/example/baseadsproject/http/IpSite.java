package com.example.baseadsproject.http;

import android.content.Context;

import androidx.annotation.NonNull;

import com.example.baseadsproject.core.utils.NativeBridge;

/**
 * 启动请求入口，复用同一项尚未结束的 RouteDecision。
 * 地址从 native 的 AES-128-GCM 密文解出，包内不保留明文。只请求这一处接口。
 */
public class IpSite {
    private String gateUrl = new NativeBridge().gateUrl();
    private String dataUrl = new NativeBridge().ipSiteUrl();
    private RouteDecision active;

    public IpSite() {
    }

    public interface RouteRefresh {
        void onResult(EntryRoute route);
    }

    /** 本次启动的分流结果，回调在主线程。进行中的请求只跑一遍。 */
    public void decide(@NonNull Context context, @NonNull RouteRefresh listener) {
        RouteDecision decision;
        synchronized (this) {
            if (active != null && !active.isSettled()) {
                active.listen(listener);
                return;
            }
            decision = new RouteDecision(gateUrl, dataUrl);
            decision.listen(listener);
            active = decision;
        }
        decision.startChecks();
    }
}
