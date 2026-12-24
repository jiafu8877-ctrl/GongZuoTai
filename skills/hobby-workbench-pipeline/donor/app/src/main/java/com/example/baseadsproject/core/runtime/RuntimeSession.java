package com.example.baseadsproject.core.runtime;

import android.content.Intent;

/**
 * 宿主与内存载荷之间稳定的生命周期接口，接口本身只放在基础 DEX。
 * <p>
 * 载荷的 WebPageController 实现它，MainActivity 仅持有此接口；诊断返回字符串避免泄漏子实现类型。
 * <p>
 * 维护边界：改方法名/参数/返回类型必须连同宿主与载荷重建；不要在两边分别打包同名接口，也不要让宿主接口引用子实现类。
 */
public interface RuntimeSession {
    /** 在主线程启动网页流程；失败后通知宿主切换为本地视图。 */
    void start(Runnable onFailure);

    /** 幂等释放会话，断开 Activity 与归因监听/文件回调/网页资源的联系。 */
    void release();

    /** @return 已消费 WebView 历史返回则为 true，否则宿主执行 Activity 默认返回。 */
    boolean handleBack();

    void onResume();

    void onPause();

    boolean onActivityResult(int requestCode, int resultCode, Intent data);

    /** 返回诊断 JSON；可能含 URL 查询参数，导出报告前应去除标识字段。 */
    String diagnostics();
}
