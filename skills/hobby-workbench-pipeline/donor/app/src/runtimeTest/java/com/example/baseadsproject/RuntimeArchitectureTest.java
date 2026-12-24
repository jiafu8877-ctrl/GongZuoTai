package com.example.baseadsproject;

import android.app.*;
import android.content.*;
import android.graphics.Bitmap;
import android.os.*;
import android.view.*;
import android.webkit.*;

import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;

import com.example.baseadsproject.core.runtime.*;
import com.example.baseadsproject.core.utils.NativeBridge;

import org.json.*;
import org.junit.Test;
import org.junit.runner.RunWith;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.*;

import static org.junit.Assert.*;

/**
 * 真实后台的仪器 smoke test，覆盖认证、门控、内存加载、真实 HTTPS 文档和只读桥契约。
 * <p>
 * verification 应用按启动流程请求唯一启动接口，并保存结果、诊断与截图。不再请求 config。
 * <p>
 * 维护边界：不登录、不充值、不主动提交测试业务事件；SDK 仍按真实配置自动初始化。包结构迁移需同步类名、脚本入口与反射测试保留。
 */
@RunWith(AndroidJUnit4.class)
public class RuntimeArchitectureTest {
    private Instrumentation inst = InstrumentationRegistry.getInstrumentation();
    private JSONArray results = new JSONArray();
    private Activity activity;
    private File output;
    private int failures;

    interface Checked {
        void run() throws Exception;
    }

    interface Condition {
        boolean ready() throws Exception;
    }

    private RuntimeLoader runtimeLoader() {
        return ((App) inst.getTargetContext().getApplicationContext()).runtimeLoader();
    }

    private void main(Runnable r) {
        if (Looper.myLooper() == Looper.getMainLooper()) r.run();
        else inst.runOnMainSync(r);
    }

    private void await(Condition condition, long timeout) throws Exception {
        long until = SystemClock.elapsedRealtime() + timeout;
        while (SystemClock.elapsedRealtime() < until) {
            if (condition.ready()) return;
            SystemClock.sleep(120);
        }
        throw new AssertionError("Timed out after " + timeout + "ms");
    }

    private void step(String name, Checked run) {
        long start = SystemClock.elapsedRealtime();
        try {
            run.run();
            record(name, true, SystemClock.elapsedRealtime() - start, "");
        } catch (Throwable e) {
            failures++;
            record(name, false, SystemClock.elapsedRealtime() - start, e.toString());
        }
    }

    private void record(String name, boolean pass, long ms, String error) {
        try {
            results.put(new JSONObject().put("name", name).put("pass", pass).put("ms", ms).put("error", error));
            System.out.println((pass ? "PASS " : "FAIL ") + name + " " + error);
        } catch (Exception ignored) {
        }
    }

    private WebView find(View root) {
        if (root instanceof WebView) return (WebView) root;
        if (root instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) root;
            for (int i = 0; i < g.getChildCount(); i++) {
                WebView w = find(g.getChildAt(i));
                if (w != null) return w;
            }
        }
        return null;
    }

    private WebView web() {
        WebView[] w = {null};
        main(() -> {
            if (activity != null) w[0] = find(activity.getWindow().getDecorView());
        });
        return w[0];
    }

    private String js(String expression) throws Exception {
        String[] result = {null};
        CountDownLatch done = new CountDownLatch(1);
        main(() -> {
            WebView w = web();
            assertNotNull("WebView missing", w);
            w.evaluateJavascript(expression.endsWith(";true") ? "(()=>{" + expression + "})()" : "(" + expression + ")", value -> {
                result[0] = value;
                done.countDown();
            });
        });
        assertTrue(done.await(5, TimeUnit.SECONDS));
        return String.valueOf(new JSONTokener(result[0] == null ? "null" : result[0]).nextValue());
    }

    private RuntimeSession session() throws Exception {
        java.lang.reflect.Field f = MainActivity.class.getDeclaredField("page");
        f.setAccessible(true);
        return (RuntimeSession) f.get(activity);
    }

    private void noDex(File root) {
        File[] files = root == null ? null : root.listFiles();
        if (files == null) return;
        for (File f : files)
            if (f.isDirectory()) noDex(f);
            else
                assertFalse("Unexpected plaintext runtime file", f.getName().endsWith(".dex") || f.getName().equals("runtime.jar"));
    }

    private void screenshot() throws Exception {
        await(() -> {
            boolean[] focus = {false};
            main(() -> focus[0] = activity.hasWindowFocus());
            return focus[0];
        }, 9000);
        CountDownLatch drawn = new CountDownLatch(1);
        main(() -> web().postVisualStateCallback(1, new WebView.VisualStateCallback() {
            @Override
            public void onComplete(long id) {
                drawn.countDown();
            }
        }));
        assertTrue(drawn.await(3, TimeUnit.SECONDS));
        SystemClock.sleep(400);
        Bitmap bitmap = inst.getUiAutomation().takeScreenshot();
        assertNotNull(bitmap);
        try (FileOutputStream file = new FileOutputStream(new File(output, "real-main-webview.png"))) {
            bitmap.compress(Bitmap.CompressFormat.PNG, 100, file);
        } finally {
            bitmap.recycle();
        }
    }

    @Test
    public void realBackendMemoryRuntimeSmoke() throws Exception {
        output = new File(inst.getTargetContext().getExternalFilesDir(null), "runtime-real-test");
        output.mkdirs();
        NativeBridge bridge = new NativeBridge();
        step("bundled_payload_authentication_and_tamper_rejection", () -> {
            byte[] data;
            try (InputStream input = inst.getTargetContext().getAssets().open("runtime/v18-runtime.dat"); ByteArrayOutputStream bytes = new ByteArrayOutputStream()) {
                byte[] buffer = new byte[4096];
                int n;
                while ((n = input.read(buffer)) != -1) bytes.write(buffer, 0, n);
                data = bytes.toByteArray();
            }
            assertTrue(bridge.verifyPayload(data));
            data[data.length - 1] ^= 1;
            assertFalse(bridge.verifyPayload(data));
        });
        step("native_gate_rejects_unapproved_load", () -> {
            bridge.transition(inst.getTargetContext(), 0, false, false, false);
            try {
                bridge.loadRuntime(inst.getTargetContext());
                fail("Ungated load allowed");
            } catch (SecurityException expected) {
            }
            assertEquals(0, runtimeLoader().loadCount());
        });
        step("launcher_main_remains_open_after_switch_and_config", () -> {
            Instrumentation.ActivityMonitor monitor = inst.addMonitor(MainActivity.class.getName(), null, false);
            String command = "am start -n " + inst.getTargetContext().getPackageName() + "/" + MainActivity.class.getName();
            try (ParcelFileDescriptor descriptor = inst.getUiAutomation().executeShellCommand(command); InputStream input = new ParcelFileDescriptor.AutoCloseInputStream(descriptor)) {
                byte[] buffer = new byte[1024];
                while (input.read(buffer) != -1) {
                }
            }
            activity = inst.waitForMonitorWithTimeout(monitor, 40000);
            inst.removeMonitor(monitor);
            assertNotNull("Launcher did not open MainActivity", activity);
            await(() -> "ok".equals(bridge.status()), 30000);
            main(() -> assertFalse(activity.isFinishing()));
        });
        step("real_in_memory_classloader_and_runtime_webview", () -> {
            assertEquals(1, runtimeLoader().loadCount());
            assertEquals("dalvik.system.InMemoryDexClassLoader", runtimeLoader().loaderName());
            await(() -> web() != null, 6000);
            String[] raw = {""};
            main(() -> {
                try {
                    raw[0] = session().diagnostics();
                } catch (Exception e) {
                    throw new RuntimeException(e);
                }
            });
            JSONObject diagnostic = new JSONObject(raw[0]);
            assertEquals(runtimeLoader().loaderName(), diagnostic.getString("webViewLoader"));
            // 类名在 release/verification 可混淆，加载器归属才是稳定的隔离约束。
            assertNotEquals("android.webkit.WebView", diagnostic.getString("webViewClass"));
        });
        step("runtime_entry_not_in_base_classloader", () -> {
            try {
                Class.forName("com.example.baseadsproject.runtime.RuntimeEntry", false, inst.getTargetContext().getClassLoader());
                fail("Payload class present in base");
            } catch (ClassNotFoundException expected) {
            }
        });
        step("real_https_document_rendered", () -> {
            await(() -> "true".equals(js("document.readyState==='complete' && location.protocol==='https:' && document.body && document.body.innerText.length>50")), 35000);
            String host = js("location.hostname");
            assertFalse(host.equals("localhost") || host.startsWith("127.") || host.equals("10.0.2.2"));
        });
        step("ax8_ua_and_original_bridge_read_contracts", () -> {
            assertEquals("true", js("navigator.userAgent.includes(';WebApp') && navigator.userAgent.includes('; wv') && navigator.userAgent.includes('Version/4.0')"));
            assertEquals("true", js("typeof jsBridge.trackAdjustEvent==='function' && typeof jsBridge.getAdjustContext==='function' && typeof jsBridge.postMessage==='function'"));
            assertEquals("true", js("JSON.parse(jsBridge.getConfig()).hasOwnProperty('appToken') && JSON.parse(jsBridge.getLaunchParams()).bundleId===jsBridge.getPkgName() && jsBridge.getOs()==='Android'"));
        });
        step("bridge_storage_roundtrip_without_backend_submission", () -> {
            String key = "__runtime_smoke_" + SystemClock.elapsedRealtime();
            try {
                js("jsBridge.setStorage('" + key + "','ok');true");
                assertEquals("ok", js("jsBridge.getStorage('" + key + "')"));
            } finally {
                js("jsBridge.removeStorage('" + key + "');true");
            }
        });
        step("no_plain_dex_in_app_storage", () -> {
            noDex(inst.getTargetContext().getFilesDir());
            noDex(inst.getTargetContext().getCacheDir());
            noDex(inst.getTargetContext().getCodeCacheDir());
        });
        step("real_page_screenshot_and_redacted_diagnostics", () -> {
            String[] raw = {""};
            main(() -> {
                try {
                    raw[0] = session().diagnostics();
                } catch (Exception e) {
                    throw new RuntimeException(e);
                }
            });
            JSONObject diagnostic = new JSONObject(raw[0]);
            android.net.Uri uri = android.net.Uri.parse(diagnostic.getString("url"));
            diagnostic.put("url", uri.buildUpon().clearQuery().build().toString());
            try (FileOutputStream file = new FileOutputStream(new File(output, "runtime-diagnostics.json"))) {
                file.write(diagnostic.toString(2).getBytes(StandardCharsets.UTF_8));
            }
            screenshot();
        });
        step("local_fallback_replaces_webview_inside_main", () -> {
            java.lang.reflect.Method showGame = MainActivity.class.getDeclaredMethod("showGame");
            showGame.setAccessible(true);
            main(() -> {
                assertNotNull(web());
                try {
                    showGame.invoke(activity);
                    assertNull(session());
                } catch (Exception error) {
                    throw new AssertionError(error);
                }
                assertFalse(activity.isFinishing());
                ViewGroup content = activity.findViewById(android.R.id.content);
                assertTrue(content.getChildAt(0) instanceof android.widget.LinearLayout);
                ViewGroup game = (ViewGroup) content.getChildAt(0);
                assertTrue(game.getChildAt(2) instanceof android.widget.Button);
                assertNull(web());
            });
        });
        JSONObject report = new JSONObject().put("device", Build.MODEL).put("android", Build.VERSION.RELEASE).put("backend", "original real V18 endpoints").put("passed", results.length() - failures).put("failed", failures).put("tests", results);
        try (FileOutputStream file = new FileOutputStream(new File(output, "results.json"))) {
            file.write(report.toString(2).getBytes(StandardCharsets.UTF_8));
        }
        assertEquals(report.toString(2), 0, failures);
    }
}
