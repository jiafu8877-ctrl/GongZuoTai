package com.example.baseadsproject.core.runtime;

import org.json.JSONObject;

/**
 * 宿主定义的归因快照，解决父加载器不能反向解析子实现类型的问题。
 * <p>
 * 载荷中的 AttributionManager.Snapshot 继承它，供 JS 桥读取设备标识。
 * <p>
 * 维护边界：新增字段或改构造器是 ABI 变更，须同步宿主 keep 规则、载荷编译及真实参数回归。
 */
public class AttributionSnapshot {
    public String afUid, adid, gpsAdid, ajData, attribution;
    public boolean afReady, adReady;

    public AttributionSnapshot(String afUid, String adid, String gpsAdid, String attribution, boolean afReady, boolean adReady) {
        this.afUid = afUid;
        this.adid = adid;
        this.gpsAdid = gpsAdid;
        this.attribution = attribution;
        this.afReady = afReady;
        this.adReady = adReady;
        JSONObject data = new JSONObject();
        try {
            data.put("adid", adid);
        } catch (Exception ignored) {
        }
        ajData = data.toString();
    }
}
