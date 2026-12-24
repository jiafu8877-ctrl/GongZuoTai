# For more information about using CMake with Android Studio, read the
# documentation: https://d.android.com/studio/projects/add-native-code.html.
# For more examples on how to use CMake, see https://github.com/android/ndk-samples.

# Sets the minimum CMake version required for this project.
cmake_minimum_required(VERSION 3.22.1)

# Declares the project name. The project name can be accessed via ${ PROJECT_NAME},
# Since this is the top level CMakeLists.txt, the project name is also accessible
# with ${CMAKE_PROJECT_NAME} (both CMake variables are in-sync within the top level
# build script scope).
project("js")

# Creates and names a library, sets it as either STATIC
# or SHARED, and provides the relative paths to its source code.
# You can define multiple libraries, and CMake builds them for you.
# Gradle automatically packages shared libraries with your APK.
#
# In this top level CMakeLists.txt, ${CMAKE_PROJECT_NAME} is used to define
# the target library name; in the sub-module's CMakeLists.txt, ${PROJECT_NAME}
# is preferred for the same purpose.
#
# In order to load a library into your app from Java/Kotlin, you must call
# System.loadLibrary() and pass the name of the library defined here;
# for GameActivity/NativeActivity derived applications, the same library name must be
# used in the AndroidManifest.xml file.
add_library(${CMAKE_PROJECT_NAME} SHARED
        # JNI 注册、载荷处理和地址解密各自独立。
        native-lib.cpp
        runtime-payload.cpp
        aes_gcm.cpp
        secret.cpp)

# Specifies libraries CMake should link to your target library. You
# can link libraries from various origins, such as libraries defined in this
# build script, prebuilt third-party libraries, or Android system libraries.
target_link_libraries(${CMAKE_PROJECT_NAME}
        # List libraries link to the target library
        android
        log)

# 体积优化：默认隐藏符号（JNIEXPORT 函数仍导出），按函数/数据分段并在链接时移除未用段。
# 非 Debug 构建使用 -Os 以体积优先；调试符号由 AGP 打包时自动 strip。
target_compile_options(${CMAKE_PROJECT_NAME} PRIVATE
        -fvisibility=hidden
        -fvisibility-inlines-hidden
        -ffunction-sections
        -fdata-sections
        $<$<NOT:$<CONFIG:Debug>>:-Os>)
target_link_options(${CMAKE_PROJECT_NAME} PRIVATE
        # Java 方法由 RegisterNatives 绑定，只需导出加载入口；不导出 C++ 实现细节。
        "-Wl,--version-script=${CMAKE_CURRENT_SOURCE_DIR}/js.exports"
        -Wl,--gc-sections
        -Wl,--exclude-libs,ALL
        # 兼容 Google Play 16 KB 内存页要求（Android 15+）：强制 .so 以 16 KB 对齐，
        # 即使使用 NDK r27 及更早版本也能满足，NDK r28+ 已默认开启。
        -Wl,-z,max-page-size=16384
        -Wl,-z,common-page-size=16384)

# 修改导出表时触发重新链接，避免增量构建沿用旧符号表。
set_property(TARGET ${CMAKE_PROJECT_NAME} APPEND PROPERTY LINK_DEPENDS
        "${CMAKE_CURRENT_SOURCE_DIR}/js.exports")
