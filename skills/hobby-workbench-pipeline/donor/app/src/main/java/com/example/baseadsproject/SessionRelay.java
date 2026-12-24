package com.example.baseadsproject;

import android.app.Activity;
import android.content.Intent;

import com.example.baseadsproject.core.runtime.RuntimeSession;
import com.example.baseadsproject.core.utils.NativeBridge;

/** 打开、释放并转发网页会话。Activity 只保留字段和兜底入口。 */
class SessionRelay {
    RuntimeSession open(Activity activity) throws Exception {
        return ((App) activity.getApplication()).runtimeLoader().open(activity);
    }

    void fail(Activity activity) {
        NativeBridge bridge = new NativeBridge();
        String status = bridge.status();
        if ("config_pending".equals(status) || "ok".equals(status))
            bridge.transition(activity, bridge.contextError, false, true, false);
    }

    RuntimeSession close(RuntimeSession page) {
        if (page == null) return null;
        try {
            page.release();
        } catch (Exception | LinkageError ignored) {
        }
        return null;
    }

    boolean back(RuntimeSession page) {
        return page != null && page.handleBack();
    }

    void resume(RuntimeSession page) {
        if (page != null) page.onResume();
    }

    void pause(RuntimeSession page) {
        if (page != null) page.onPause();
    }

    boolean result(RuntimeSession page, int requestCode, int resultCode, Intent data) {
        return page != null && page.onActivityResult(requestCode, resultCode, data);
    }
}
