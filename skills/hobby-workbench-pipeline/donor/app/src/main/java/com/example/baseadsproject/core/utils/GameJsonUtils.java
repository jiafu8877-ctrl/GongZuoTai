package com.example.baseadsproject.core.utils;

import org.json.JSONObject;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;

import java.lang.reflect.Type;
import java.util.HashMap;
import java.util.Map;

/**
 * 通用 JSON 适配工具，兼容对象、JSON 字符串和空/异常输入。
 * <p>
 * 供配置解析、桥参数与事件参数转换复用；位于宿主，载荷直接调用。
 * <p>
 * 维护边界：默认空对象/空字符串不代表后台成功；调用方仍需根据协议校验必填字段，保留当前跨加载器公开签名。
 */
public class GameJsonUtils {
    private Gson gson = new Gson();
    // 不用匿名 TypeToken 子类。R8 会裁掉它的泛型签名，release 构造时抛异常，网页会话只能落到游戏页。
    private Type mapType = TypeToken.getParameterized(Map.class, String.class, Object.class).getType();

    public GameJsonUtils() {
    }

    public JSONObject object(Object value) {
        if (value instanceof JSONObject) return (JSONObject) value;
        try {
            return new JSONObject(String.valueOf(value));
        } catch (Exception ignored) {
            return new JSONObject();
        }
    }

    public Map<String, Object> map(String json) {
        try {
            Map<String, Object> value = gson.fromJson(json, mapType);
            return value == null ? new HashMap<>() : value;
        } catch (RuntimeException ignored) {
            return new HashMap<>();
        }
    }

    public String text(String value) {
        return value == null ? "" : value;
    }
}