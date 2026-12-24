package com.example.baseadsproject.core.utils;

/**
 * 唯一固定名称的 JNI 注册外壳，负责加载 libjs.so 并声明 invoke。
 * <p>
 * JNI_OnLoad 使用斜杠分隔的本类完整路径和固定方法描述符执行 RegisterNatives。
 * <p>
 * 维护边界：迁移 Java 包必须同步 native-lib.cpp 的 FindClass 字符串；改库名须同步 CMake、System.loadLibrary 与相关导出表配置。
 */
public class NativeEntry {
    static {
        System.loadLibrary("js");
    }

    NativeEntry() {
    }

    // 1=外跳，3/4=原加密常量；5=状态迁移，6=认证/内存加载，7=状态，10=载荷认证测试。
    // flags 位 0=isHttp、位 1=sameHost，仅操作 1 使用。
    // 类初始化块必须是 static，用来加载 libjs。
    public native Object invoke(int operation, int flags, Object first, Object second, Object third);
}
