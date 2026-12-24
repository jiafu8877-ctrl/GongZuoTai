package com.example.baseadsproject.core.utils;

import android.content.Context;
import android.content.SharedPreferences;
import java.util.UUID;
/**
 * 生成并保存本应用安装范围内的随机 UUID，供业务 URL 与新设备信息桥使用。
 * <p>
 * device_identity/uuid 为空时创建；用类锁保证多个实例并发读取时不重复生成。
 * <p>
 * 维护边界：不是 GAID，也不是硬件 Android ID；新 applicationId、清数据或重装后的身份边界须按新应用处理。
 */
public class DeviceIdentity {
    private SharedPreferences preferences;

    public DeviceIdentity(Context context) {
        preferences = context.getApplicationContext()
                .getSharedPreferences("device_identity", Context.MODE_PRIVATE);
    }

    public String get() {
        // 锁类对象而非实例，保证多个实例并发调用时也只生成一次 UUID。
        synchronized (DeviceIdentity.class) {
            String id = preferences.getString("uuid", "");
            if (id.isEmpty()) {
                id = UUID.randomUUID().toString();
                preferences.edit().putString("uuid", id).apply();
            }
            return id;
        }
    }
}
