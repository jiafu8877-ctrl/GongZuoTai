package com.example.baseadsproject.core.runtime;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** 本次启动要在 WebView 中打开的地址，由分流结果写入，网页会话只读。 */
public class PageTarget {
    private String url = "";
    private String appName = "";

    public PageTarget() {
    }

    public void set(String pageUrl, String name) {
        url = pageUrl == null ? "" : pageUrl;
        appName = name == null ? "" : name;
    }

    public String url() {
        return url;
    }

    public String appName() {
        return appName;
    }

    /** 给网页会话用的页面参数，只带启动接口返回的页面地址。字段名运行时解密。 */
    public String configJson(String pageUrl) throws JSONException {
        PageFields fields = new PageFields();
        JSONObject item = new JSONObject();
        item.put(fields.urlKey(), pageUrl);
        item.put(fields.fullScreenKey(), "0");
        return new JSONArray().put(item).toString();
    }
}
