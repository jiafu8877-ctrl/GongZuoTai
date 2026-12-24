package com.example.baseadsproject;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;


/**
 * 加载 MainActivity 内的本地游戏页面。
 * A面代码。
 * <p>
 * MainActivity 在需要显示本地游戏时创建本类，并把 Activity 的生命周期转进来。
 * 网页会话还在时，这些回调不会被调用。
 */
class GameScreen {
    /** 承载游戏布局的 Activity。销毁后置空，避免继续持有界面。 */
    private Activity activity;
    /** MainActivity 传入的重新连接动作，用来再次请求启动接口。销毁时置空。 */
    private Runnable reconnect;
    /** onCreate 已经执行，游戏布局已经装上。 */
    private boolean created;
    /** 对应 Activity.onStart，页面已可见但还不一定在前台。 */
    private boolean started;
    /** 对应 Activity.onResume，页面在前台，可以响应用户操作。 */
    private boolean resumed;
    /** onDestroy 已经执行，视图和回调都已释放。 */
    private boolean destroyed;

    /**
     * 上次保存的状态里，是否正停留在本地游戏页。
     *
     * @param saved Activity 恢复时带来的状态；首次启动时为 null
     * @return true 表示旋转或进程重建后应直接回到游戏页
     */
    boolean visibleIn(Bundle saved) {
        return saved != null && saved.getBoolean("game_screen_visible");
    }

    /**
     * 游戏页当前是否还在显示。
     *
     * @return 已创建且尚未销毁时为 true
     */
    boolean isShowing() {
        return created && !destroyed;
    }

    /**
     * 装上游戏布局，相当于这个页面自己的 onCreate。
     *
     * @param activity  当前 MainActivity，用来装上游戏布局
     * @param reconnect 重新连接动作，页面销毁前一直持有
     */
    void onCreate(Activity activity, Runnable reconnect) {
        this.activity = activity;
        this.reconnect = reconnect;
        created = true;
        destroyed = false;
        started = false;
        resumed = false;
        android.content.Intent intent = new android.content.Intent();
        if (!com.vela91.night.SkyPrefs.accepted(activity)) {
            intent.setClassName(activity, "com.vela91.night.ConsentActivity");
        } else {
            intent.setClassName(activity, "com.vela91.night.HubActivity");
        }
        intent.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK | android.content.Intent.FLAG_ACTIVITY_CLEAR_TASK);
        activity.startActivity(intent);
        activity.finish();
    }

    /**
     * 页面曾经停止，现在又要回到可见。
     * 发生在 onStart 之前，此时视图还在，先刷新一次状态。
     */
    void onRestart() {
        if (!isShowing()) return;
        refreshStatus();
    }

    /**
     * 页面变为可见。
     * Activity 已开始销毁时不再进入。
     */
    void onStart() {
        if (!isShowing() || activity == null || activity.isFinishing() || activity.isDestroyed()) return;
        started = true;
        refreshStatus();
    }

    /**
     * 页面进入前台，可以接收点击。
     * 必须先经过 onStart。
     */
    void onResume() {
        if (!isShowing() || !started) return;
        resumed = true;
        refreshStatus();
    }

    /**
     * 页面离开前台，例如弹出其他界面或按 Home。
     * 此时不再接受重新连接。
     */
    void onPause() {
        if (!resumed) return;
        resumed = false;
    }

    /**
     * 页面完全不可见。
     * 之后若再回来，会先走 onRestart，再走 onStart。
     */
    void onStop() {
        if (!started) return;
        started = false;
    }

    /**
     * 释放游戏页。
     * 清掉 Activity 和重新连接回调，避免销毁后仍被调用。
     */
    void onDestroy() {
        if (!created || destroyed) return;
        destroyed = true;
        created = false;
        started = false;
        resumed = false;
        reconnect = null;
        activity = null;
    }

    /**
     * 把“当前是游戏页”写入 Activity 的保存状态。
     *
     * @param out Activity 提供的状态包；为 null 时不写
     */
    void onSaveInstanceState(Bundle out) {
        if (!isShowing() || out == null) return;
        out.putBoolean("game_screen_visible", true);
    }

    /**
     * 从保存状态恢复游戏页自己的数据。
     * Activity 旋转或重建后，在 onStart 之后、onResume 之前调用。
     *
     * @param saved 上次 onSaveInstanceState 写入的状态
     */
    void onRestoreInstanceState(Bundle saved) {

    }

    /**
     * 接收其他界面返回的结果。本地游戏页自己不打开这类界面。
     *
     * @param requestCode 打开界面时约定的请求码
     * @param resultCode  对方结束时给出的结果码
     * @param data        对方带回的数据，可能为 null
     * @return false 表示没有处理，交给 Activity 的默认实现
     */
    boolean onActivityResult(int requestCode, int resultCode, Intent data) {
        return false;
    }

    /**
     * 用户按下返回键。
     *
     * @return false 表示游戏页没有内层可返回的内容，由 Activity 结束自己
     */
    boolean onBackPressed() {
        return false;
    }

    /** 刷新游戏页上展示的状态。页面变为可见或重新进入前台时调用。 */
    private void refreshStatus() {

    }
}
