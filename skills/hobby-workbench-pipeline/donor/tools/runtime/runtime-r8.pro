# Release / verification 打包 runtime DEX 时使用。Debug 走 D8，不读取这些规则。
# 宿主通过类名和方法名反射进入，名称必须保持原样。
# 不能开优化。R8 会把 RuntimeWebView 收窄成精确类型再调用 WebView 方法，
# InMemoryDexClassLoader 校验时认为它不是 WebView，整类 VerifyError，启动只能进游戏页。
-dontoptimize
# 不能改名。载荷和宿主分开混淆，短类名会撞车；父 ClassLoader 先找到宿主里的同名类，构造网页控制器失败。
-dontobfuscate

-keep class com.example.baseadsproject.runtime.RuntimeEntry {
    public <init>();
    public com.example.baseadsproject.core.runtime.RuntimeSession open(android.app.Activity);
}

-keepclassmembers class * {
    @android.webkit.JavascriptInterface <methods>;
}

-keepattributes Signature,InnerClasses,EnclosingMethod,*Annotation*,JavascriptInterface
