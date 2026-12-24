import java.util.Properties

plugins {
    alias(libs.plugins.android.application)
}

// 签名信息放在项目根目录 keystore.properties（不要提交到仓库），不存在时 release 输出未签名包。
// 需要的键：storeFile、storePassword、keyAlias、keyPassword
val keystoreProps = Properties().apply {
    val file = rootProject.file("keystore.properties")
    if (file.exists()) file.inputStream().use { load(it) }
}

android {
    namespace = "com.example.baseadsproject"
    // 本机已有完整 NDK 27，避免卡在下载未完成的 28。
    ndkVersion = "27.0.12077973"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.sports.ballhelperapk"
        minSdk = 24
        targetSdk = 36
        versionCode = 1
        versionName = "1.0.6"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    // 渠道：google 上架 Google Play（打 AAB），other 为其他渠道（打 APK）
    //   Google Play：./gradlew :app:bundleGoogleRelease   → build/outputs/bundle/googleRelease/*.aab
    //   其他渠道：   ./gradlew :app:assembleOtherRelease  → build/outputs/apk/other/release/*.apk
    // 代码中可通过 BuildConfig.CHANNEL 区分渠道
    flavorDimensions += "channel"
    productFlavors {
        create("google") {
            dimension = "channel"
            buildConfigField("String", "CHANNEL", "\"google\"")
        }
        create("other") {
            dimension = "channel"
            buildConfigField("String", "CHANNEL", "\"other\"")
        }
    }

    signingConfigs {
        if (!keystoreProps.isEmpty) {
            create("release") {
                storeFile = rootProject.file(keystoreProps.getProperty("storeFile"))
                storePassword = keystoreProps.getProperty("storePassword")
                keyAlias = keystoreProps.getProperty("keyAlias")
                keyPassword = keystoreProps.getProperty("keyPassword")
            }
        }
    }

    buildTypes {
        release {
            // R8：代码压缩 + 混淆 + 优化 + 资源压缩；自定义 keep 规则位于 src/main/keepRules/
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "src/main/keepRules/rules.keep",
                "src/main/keepRules/app-rules.keep",
                "src/main/keepRules/runtime-api.keep",
            )
            // 只打包主流真机 ABI，去掉 x86/x86_64（模拟器用 debug 包）
            ndk {
                abiFilters += listOf("arm64-v8a", "armeabi-v7a")
            }
            if (!keystoreProps.isEmpty) {
                signingConfig = signingConfigs.getByName("release")
            }
        }
        // 使用与 release 相同的 R8/native 设置做设备回归；独立包名避免覆盖用户现有安装。
        // 仅测试包用本机 debug 签名，正式 release 的签名/包名不变。
        create("verification") {
            initWith(getByName("release"))
            proguardFile("src/verification/keepRules/verification.keep")
            applicationIdSuffix = ".verification"
            signingConfig = signingConfigs.getByName("debug")
            matchingFallbacks += listOf("release")
            // 测试变体同时支持模拟器，正式 release 仍仅打包两个 ARM ABI。
            ndk {
                abiFilters.clear()
                abiFilters += listOf("arm64-v8a", "armeabi-v7a", "x86_64", "x86")
            }
        }
    }

    // -PprotectionTests=true 时测试实际混淆后的 verification 变体；平时仍使用 debug。
    testBuildType = if (providers.gradleProperty("protectionTests").orNull == "true")
        "verification" else "debug"

    packaging {
        resources {
            // 运行时用不到的许可证 / 调试元数据
            excludes += setOf("/META-INF/{AL2.0,LGPL2.1}", "DebugProbesKt.bin", "kotlin-tooling-metadata.json")
        }
    }

    // 依赖信息块（加密的依赖清单，供 Google Play 做 SDK 安全/合规检查）：
    //   AAB（Google Play）写入；APK（其他渠道）不写入，减小体积且不暴露依赖清单。
    // 两个开关分别作用于 bundle 与 apk 产物，按打包命令自动区分，无需额外判断。
    dependenciesInfo {
        includeInBundle = true
        includeInApk = false
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }


    externalNativeBuild {
        cmake {
            path = file("src/main/cpp/CMakeLists.txt")
            version = "3.22.1"
        }
    }

    buildFeatures {
        viewBinding = false // 代码中未使用，关闭以减少生成类与编译时间
        buildConfig = true
    }
}

dependencies {
    implementation(libs.activity.ktx)
    implementation(libs.appcompat)
    implementation(libs.constraintlayout)
    implementation(libs.material)
    testImplementation(libs.junit)
    androidTestImplementation(libs.espresso.core)
    androidTestImplementation(libs.ext.junit)


    implementation("com.google.code.gson:gson:2.14.0")

}

// v22 自定义运行源码集不属于 Android 默认 main：先编译本变体宿主，再按宿主 ABI 编译 runtime。
// assets 的生成任务依赖宿主 javac，不应把宿主 javac 反过来依赖本任务，否则形成构建环。
// 仅生成的加密资产并入 APK；不能再 implementation 一个含同名业务实现的 JAR/AAR。
androidComponents.onVariants { variant ->
    val capitalized = variant.name.replaceFirstChar { it.uppercase() }
    val hostCompile = providers.provider { tasks.named<JavaCompile>("compile${capitalized}JavaWithJavac").get() }
    val runtimeTask = tasks.register<BundleRuntimeTask>("bundle${capitalized}Runtime") {
        dependsOn("compile${capitalized}JavaWithJavac")
        // 改目录结构时连同此路径、verify-runtime.py、文档和测试一起改。
        runtimeSource.set(layout.projectDirectory.dir("src/runtime/java"))
        hostClasses.set(hostCompile.flatMap { it.destinationDirectory })
        hostClasspath.from(hostCompile.map { it.classpath })
        androidJar.set(androidComponents.sdkComponents.bootClasspath.map { it.first() })
        // Build Tools 路径当前固定 37.0.0，升级 SDK 后确认该目录中的 D8 可用。
        d8Jar.set(androidComponents.sdkComponents.sdkDirectory.map { it.file("build-tools/36.0.0/lib/d8.jar") })
        packerSource.set(rootProject.layout.projectDirectory.file("tools/runtime/PackPayload.java"))
        obfuscationRules.set(rootProject.layout.projectDirectory.file("tools/runtime/runtime-r8.pro"))
        obfuscate.set(variant.buildType != "debug")
        javaHome.set(System.getProperty("java.home"))
        workDirectory.set(layout.buildDirectory.dir("runtime/${variant.name}"))
        assetOutput.set(layout.buildDirectory.dir("generated/runtimeAssets/${variant.name}"))
    }
    variant.sources.assets?.addGeneratedSourceDirectory(runtimeTask, BundleRuntimeTask::getAssetOutput)
}

// The original v21 tests are retained as historical sources; the new suite tests the loader boundary.
android.sourceSets.getByName("androidTest").java.setSrcDirs(listOf("src/runtimeTest/java"))
