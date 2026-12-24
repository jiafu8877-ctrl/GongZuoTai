package com.example.baseadsproject.runtime;
import android.app.Activity;
import com.example.baseadsproject.WebPageController;
import com.example.baseadsproject.core.runtime.RuntimeSession;
/**
 * 内存 DEX 的唯一稳定反射入口，创建原网页控制器并以宿主接口返回。
 * <p>
 * 当前约定是 RuntimeSession open(Activity)，不直接创建或替换 ClassLoader。
 * <p>
 * 维护边界：类完整名称与方法名由 RuntimeLoader 字符串调用；不能单独重命名或将它复制回 main 源码集。
 */
public class RuntimeEntry {
    public RuntimeSession open(Activity activity){return new WebPageController(activity);}
}
