package com.example.baseadsproject.core.runtime;

import android.app.Activity;

import com.example.baseadsproject.core.utils.NativeBridge;

import org.json.JSONException;

import java.security.GeneralSecurityException;

/** 把网页会话的打开和失败写回 native 启动状态。 */
public class RuntimeServices {
    public void configReady(Activity activity) {
        new NativeBridge().transition(activity, 0, false, true, true);
    }

    public void configFailed(Activity activity, Exception error) {
        NativeBridge bridge = new NativeBridge();
        String message = String.valueOf(error.getMessage());
        int failure = error instanceof GeneralSecurityException || message.equals("HTTP 401")
                ? bridge.authenticationError
                : message.startsWith("HTTP ") ? bridge.httpError
                : error instanceof JSONException || message.startsWith("empty") ? bridge.empty
                : bridge.netError;
        bridge.transition(activity, failure, false, true, false);
    }
}
