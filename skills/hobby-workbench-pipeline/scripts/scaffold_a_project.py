#!/usr/bin/env python3
"""Create a minimal A-side Android stub so inject can run.

Detects this computer's Studio / SDK / NDK first (unless the user overrode).
When --platform xiaomi is specified, also scaffolds the ad-free offline utility
foundation inside the random a_namespace:
  - BootGuard.java    (15s crash-streak guard + safeMode + private crash log)
  - SettingsStore.java (synchronized SharedPreferences + listeners)
  - DataHub.java      (double-checked singleton holding store + local files)
  - DesignTokens.java (9-step typography, 4-step radii, Light 3-theme & Dark Pro palettes)

Does not download packages. Does not assemble.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detect_android_env import detect, write_env  # noqa: E402

SKILL_ROOT = Path(__file__).resolve().parent.parent


def die(msg: str) -> None:
    sys.stderr.write(msg.rstrip() + "\n")
    sys.exit(1)


def java_dir(project: Path, ns: str) -> Path:
    return project / "app/src/main/java" / Path(*ns.split("."))


def write_if_missing(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file():
        print("keep existing", path)
        return path
    path.write_text(content, encoding="utf-8")
    print("wrote", path)
    return path


def write_hub(project: Path, a_ns: str, platform: str) -> Path:
    d = java_dir(project, a_ns)
    if platform == "xiaomi":
        body = f"""package {a_ns};

import android.app.Activity;
import android.os.Bundle;
import android.widget.FrameLayout;

/**
 * Xiaomi A-side utility host.
 * Keep this class name (HubActivity) for B-side GameScreen routing.
 * Replace the UI body with the skeleton-card navigation & offline utility screens.
 */
public class HubActivity extends Activity {{
    @Override
    protected void onCreate(Bundle savedInstanceState) {{
        super.onCreate(savedInstanceState);
        BootGuard.install(this);
        DataHub.get(this).settings().recordLaunch();

        FrameLayout root = new FrameLayout(this);
        root.setId(android.R.id.content);
        setContentView(root);

        root.post(() -> BootGuard.markStable(this));
    }}
}}
"""
    else:
        body = f"""package {a_ns};

import android.app.Activity;
import android.os.Bundle;
import android.widget.FrameLayout;

/** A-side host. Replace the body with the station canvas; keep this class name. */
public class HubActivity extends Activity {{
    @Override
    protected void onCreate(Bundle savedInstanceState) {{
        super.onCreate(savedInstanceState);
        FrameLayout root = new FrameLayout(this);
        root.setId(android.R.id.content);
        setContentView(root);
    }}
}}
"""
    return write_if_missing(d / "HubActivity.java", body)


def write_xiaomi_foundation(project: Path, a_ns: str) -> None:
    """Scaffold ad-free Xiaomi offline utility core classes under a_namespace."""
    d = java_dir(project, a_ns)

    boot_guard = f"""package {a_ns};

import android.content.Context;
import android.content.SharedPreferences;
import android.util.Log;
import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * 15-second startup crash guard.
 * Tracks rapid crash streaks in private SharedPreferences and writes local
 * diagnostic traces without uploading anything.
 */
public final class BootGuard {{
    private static final String PREF = "boot_guard";
    private static final String KEY_LAST_START = "last_start_at";
    private static final String KEY_STREAK = "crash_streak";
    private static final long WINDOW_MS = 15_000L;

    private static volatile boolean installed = false;
    private static volatile boolean safeMode = false;

    private BootGuard() {{}}

    public static void install(Context context) {{
        if (installed) return;
        synchronized (BootGuard.class) {{
            if (installed) return;
            Context app = context.getApplicationContext();
            try {{
                SharedPreferences sp = app.getSharedPreferences(PREF, Context.MODE_PRIVATE);
                safeMode = sp.getInt(KEY_STREAK, 0) >= 1;
                sp.edit().putLong(KEY_LAST_START, System.currentTimeMillis()).apply();
            }} catch (Throwable ignored) {{
            }}

            final Thread.UncaughtExceptionHandler prev = Thread.getDefaultUncaughtExceptionHandler();
            Thread.setDefaultUncaughtExceptionHandler((thread, throwable) -> {{
                try {{
                    SharedPreferences sp = app.getSharedPreferences(PREF, Context.MODE_PRIVATE);
                    long last = sp.getLong(KEY_LAST_START, 0L);
                    if (last > 0L && System.currentTimeMillis() - last < WINDOW_MS) {{
                        sp.edit().putInt(KEY_STREAK, sp.getInt(KEY_STREAK, 0) + 1).apply();
                    }}
                }} catch (Throwable ignored) {{
                }}
                try {{
                    File dir = app.getExternalFilesDir("crash");
                    if (dir == null) dir = new File(app.getFilesDir(), "crash");
                    if (!dir.exists()) dir.mkdirs();
                    String stamp = new SimpleDateFormat("yyyyMMdd_HHmmss", Locale.CHINA).format(new Date());
                    File out = new File(dir, "crash_" + stamp + ".txt");
                    String body = "thread=" + thread.getName() + "\\n" + Log.getStackTraceString(throwable);
                    try (FileOutputStream fos = new FileOutputStream(out)) {{
                        fos.write(body.getBytes(StandardCharsets.UTF_8));
                    }}
                }} catch (Throwable ignored) {{
                }}
                if (prev != null) {{
                    prev.uncaughtException(thread, throwable);
                }}
            }});
            installed = true;
        }}
    }}

    public static boolean isSafeMode() {{
        return safeMode;
    }}

    public static void markStable(Context context) {{
        try {{
            SharedPreferences sp = context.getApplicationContext()
                    .getSharedPreferences(PREF, Context.MODE_PRIVATE);
            if (sp.getInt(KEY_STREAK, 0) != 0) {{
                sp.edit().putInt(KEY_STREAK, 0).apply();
            }}
            safeMode = false;
        }} catch (Throwable ignored) {{
        }}
    }}
}}
"""

    settings_store = f"""package {a_ns};

import android.content.Context;
import android.content.SharedPreferences;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * Thread-safe local settings store with observer callbacks.
 * Keeps standard launch/privacy/theme keys; extend with app-specific keys.
 */
public final class SettingsStore {{
    public interface Listener {{
        void onSettingsChanged();
    }}

    private static final String PREF_NAME = "app_local_settings";
    public static final String KEY_PRIVACY = "privacy_accepted";
    public static final String KEY_LAUNCH_COUNT = "launch_count";
    public static final String KEY_LAST_LAUNCH_AT = "last_launch_at";
    public static final String KEY_THEME_ID = "theme_id";

    private final SharedPreferences prefs;
    private final Object lock = new Object();
    private final CopyOnWriteArrayList<Listener> listeners = new CopyOnWriteArrayList<>();

    public SettingsStore(Context context) {{
        this.prefs = context.getApplicationContext()
                .getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE);
    }}

    public void addListener(Listener listener) {{
        if (listener != null) listeners.addIfAbsent(listener);
    }}

    public void removeListener(Listener listener) {{
        if (listener != null) listeners.remove(listener);
    }}

    private void notifyChanged() {{
        for (Listener l : listeners) {{
            l.onSettingsChanged();
        }}
    }}

    public void recordLaunch() {{
        synchronized (lock) {{
            int count = prefs.getInt(KEY_LAUNCH_COUNT, 0) + 1;
            prefs.edit()
                    .putInt(KEY_LAUNCH_COUNT, count)
                    .putLong(KEY_LAST_LAUNCH_AT, System.currentTimeMillis())
                    .apply();
        }}
    }}

    public int getLaunchCount() {{
        return prefs.getInt(KEY_LAUNCH_COUNT, 0);
    }}

    public String getThemeId(String fallback) {{
        return prefs.getString(KEY_THEME_ID, fallback);
    }}

    public void setThemeId(String themeId) {{
        synchronized (lock) {{
            prefs.edit().putString(KEY_THEME_ID, themeId).apply();
        }}
        notifyChanged();
    }}

    public boolean getBool(String key, boolean defVal) {{
        return prefs.getBoolean(key, defVal);
    }}

    public void putBool(String key, boolean value) {{
        synchronized (lock) {{
            prefs.edit().putBoolean(key, value).apply();
        }}
        notifyChanged();
    }}

    public int getInt(String key, int defVal) {{
        return prefs.getInt(key, defVal);
    }}

    public void putInt(String key, int value) {{
        synchronized (lock) {{
            prefs.edit().putInt(key, value).apply();
        }}
        notifyChanged();
    }}

    public float getFloat(String key, float defVal) {{
        return prefs.getFloat(key, defVal);
    }}

    public void putFloat(String key, float value) {{
        synchronized (lock) {{
            prefs.edit().putFloat(key, value).apply();
        }}
        notifyChanged();
    }}

    public String getString(String key, String defVal) {{
        return prefs.getString(key, defVal);
    }}

    public void putString(String key, String value) {{
        synchronized (lock) {{
            prefs.edit().putString(key, value).apply();
        }}
        notifyChanged();
    }}
}}
"""

    data_hub = f"""package {a_ns};

import android.content.Context;
import java.io.File;

/**
 * Single offline data hub for the app (SettingsStore + local storage dir).
 * Attach app-specific repositories (projects, presets, history, logs) here.
 */
public final class DataHub {{
    private static volatile DataHub instance;

    private final Context appContext;
    private final SettingsStore settings;
    private final File workspaceDir;

    private DataHub(Context context) {{
        this.appContext = context.getApplicationContext();
        this.settings = new SettingsStore(this.appContext);
        this.workspaceDir = new File(this.appContext.getFilesDir(), "workspace");
        if (!this.workspaceDir.exists()) {{
            this.workspaceDir.mkdirs();
        }}
    }}

    public static DataHub get(Context context) {{
        DataHub cur = instance;
        if (cur == null) {{
            synchronized (DataHub.class) {{
                cur = instance;
                if (cur == null) {{
                    cur = new DataHub(context);
                    instance = cur;
                }}
            }}
        }}
        return cur;
    }}

    public Context appContext() {{
        return appContext;
    }}

    public SettingsStore settings() {{
        return settings;
    }}

    public File workspaceDir() {{
        return workspaceDir;
    }}
}}
"""

    design_tokens = f"""package {a_ns};

import android.content.Context;

/**
 * Unified typography scale (9 levels), corner radii (4 levels),
 * and Light 3-Theme / Dark Pro color palettes for Xiaomi offline utilities.
 */
public final class DesignTokens {{
    private DesignTokens() {{}}

    // 9-step typography scale (sp)
    public static final float TYPE_DISPLAY = 28f;
    public static final float TYPE_H1 = 24f;
    public static final float TYPE_H2 = 20f;
    public static final float TYPE_H3 = 18f;
    public static final float TYPE_TITLE = 16f;
    public static final float TYPE_BODY = 15f;
    public static final float TYPE_SUBTITLE = 13.5f;
    public static final float TYPE_LABEL = 14f;
    public static final float TYPE_CAPTION = 12f;

    // 4-step corner radii (dp)
    public static final int RADIUS_SM = 8;
    public static final int RADIUS_MD = 12;
    public static final int RADIUS_LG = 16;
    public static final int RADIUS_XL = 20;

    // System unread badge red
    public static final int BADGE_RED = 0xFFFF3B30;

    // Light Clean 3-theme accents (Forest / Ocean / Violet)
    public static final String THEME_FOREST = "forest";
    public static final String THEME_OCEAN = "ocean";
    public static final String THEME_VIOLET = "violet";

    public static final int LIGHT_BG = 0xFFF2F5F2;
    public static final int LIGHT_SURFACE = 0xFFFFFFFF;
    public static final int LIGHT_BORDER = 0xFFE3EAE4;
    public static final int LIGHT_TEXT_PRIMARY = 0xFF14231A;
    public static final int LIGHT_TEXT_SECONDARY = 0xFF6B7A70;
    public static final int LIGHT_ACCENT_FOREST = 0xFF16A34A;
    public static final int LIGHT_ACCENT_FOREST_SOFT = 0xFFE7F6EC;
    public static final int LIGHT_ACCENT_OCEAN = 0xFF2563EB;
    public static final int LIGHT_ACCENT_OCEAN_SOFT = 0xFFE7EEFD;
    public static final int LIGHT_ACCENT_VIOLET = 0xFF7C3AED;
    public static final int LIGHT_ACCENT_VIOLET_SOFT = 0xFFF1E9FE;

    // Dark Pro workspace palette
    public static final int DARK_BG = 0xFF0D0C16;
    public static final int DARK_SURFACE = 0xFF161522;
    public static final int DARK_CARD = 0xFF1E1D30;
    public static final int DARK_BORDER = 0xFF2B2A42;
    public static final int DARK_TEXT_PRIMARY = 0xFFF3F2FA;
    public static final int DARK_TEXT_SECONDARY = 0xFF8E90A8;
    public static final int DARK_ACCENT_VIOLET = 0xFF7B5CFF;
    public static final int DARK_ACCENT_VIOLET_SOFT = 0xFF262046;
    public static final int DARK_DANGER = 0xFFFF5A6E;
    public static final int DARK_WARNING = 0xFFFFC15E;

    public static int lightAccent(String themeId) {{
        if (THEME_OCEAN.equals(themeId)) return LIGHT_ACCENT_OCEAN;
        if (THEME_VIOLET.equals(themeId)) return LIGHT_ACCENT_VIOLET;
        return LIGHT_ACCENT_FOREST;
    }}

    public static int lightAccentSoft(String themeId) {{
        if (THEME_OCEAN.equals(themeId)) return LIGHT_ACCENT_OCEAN_SOFT;
        if (THEME_VIOLET.equals(themeId)) return LIGHT_ACCENT_VIOLET_SOFT;
        return LIGHT_ACCENT_FOREST_SOFT;
    }}

    public static int dp(Context context, float value) {{
        return Math.round(value * context.getResources().getDisplayMetrics().density);
    }}
}}
"""

    write_if_missing(d / "BootGuard.java", boot_guard)
    write_if_missing(d / "SettingsStore.java", settings_store)
    write_if_missing(d / "DataHub.java", data_hub)
    write_if_missing(d / "DesignTokens.java", design_tokens)


def write_strings(project: Path, app_name: str) -> None:
    path = project / "app/src/main/res/values/strings.xml"
    if path.is_file():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<resources>\n"
        f'    <string name="app_name">{app_name}</string>\n'
        "</resources>\n",
        encoding="utf-8",
    )


def write_local_properties(project: Path, sdk_dir: str | None) -> None:
    path = project / "local.properties"
    if not sdk_dir:
        return
    sdk = sdk_dir.replace("\\", "/")
    path.write_text(f"sdk.dir={sdk}\n", encoding="utf-8")
    print("wrote", path)


def main() -> None:
    ap = argparse.ArgumentParser(description="Scaffold A-side stub using this computer's Studio SDK/NDK")
    ap.add_argument("--project", required=True)
    ap.add_argument("--a-namespace", required=True)
    ap.add_argument("--app-name", required=True)
    ap.add_argument("--platform", choices=["xiaomi", "vivo", "generic"], default="generic")
    ap.add_argument("--compile-sdk", type=int, default=None)
    ap.add_argument("--ndk", default=None)
    ap.add_argument("--sdk-dir", default=None)
    args = ap.parse_args()
    a_ns = args.a_namespace.strip()
    if not re.fullmatch(r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+", a_ns):
        die(f"bad a-namespace: {a_ns}")
    project = Path(args.project).resolve()
    project.mkdir(parents=True, exist_ok=True)
    env = detect(compile_sdk=args.compile_sdk, ndk=args.ndk, sdk_dir=args.sdk_dir)
    write_env(project / "DELIVER" / "ENV.json", env)
    if env["missing"]:
        die(
            "本机缺："
            + ", ".join(env["missing"])
            + "\n装好 Android Studio（用这台电脑现有的 SDK/NDK，不要另下一套）后再跑脚手架。"
        )
    if args.platform == "xiaomi":
        write_xiaomi_foundation(project, a_ns)
    write_hub(project, a_ns, args.platform)
    write_strings(project, args.app_name)
    write_local_properties(project, env.get("sdk_dir"))
    print("ENV compileSdk", env.get("compile_sdk"), "ndk", env.get("ndk_version"))
    print("next: write A-side HubActivity body, then inject_yjvehicle_b.py")


if __name__ == "__main__":
    main()
