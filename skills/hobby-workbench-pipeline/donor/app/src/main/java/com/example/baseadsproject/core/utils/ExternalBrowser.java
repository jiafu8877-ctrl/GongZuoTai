package com.example.baseadsproject.core.utils;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.net.Uri;

/**
 * 用系统默认浏览器打开链接。
 * <p>
 * 不指定 Chrome。指定包名时，部分系统会先弹出“是否允许打开 Chrome”；
 * 调用方若在用户点选前退出，这次启动会被取消，点“本次允许”也没有反应，拒绝后也不会再换浏览器。
 */
public class ExternalBrowser {
    public boolean open(Activity activity, String url) {
        return open(activity, Uri.parse(url));
    }

    public boolean open(Activity activity, Uri uri) {
        Intent view = new Intent(Intent.ACTION_VIEW, uri)
                .addCategory(Intent.CATEGORY_BROWSABLE)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        return start(activity, view);
    }

    /** 已经有默认浏览器时，离开当前页就可以关闭自己。没有默认项时系统会弹出选择框，不能先关。 */
    public boolean hasDefaultBrowser(Activity activity, Uri uri) {
        Intent view = new Intent(Intent.ACTION_VIEW, uri).addCategory(Intent.CATEGORY_BROWSABLE);
        ResolveInfo info = activity.getPackageManager().resolveActivity(view, PackageManager.MATCH_DEFAULT_ONLY);
        if (info == null || info.activityInfo == null || info.activityInfo.packageName == null) return false;
        if ("android".equals(info.activityInfo.packageName)) return false;
        String name = info.activityInfo.name;
        return name == null || !name.contains("Resolver");
    }

    private boolean start(Activity activity, Intent intent) {
        try {
            activity.startActivity(intent);
            return true;
        } catch (ActivityNotFoundException | SecurityException error) {
            return false;
        }
    }
}
