#!/usr/bin/env python3
"""Inject YJVehicle B-side + legal shell into a newly generated A-side project.

Order (factory):
  1. Create a NEW Android project and write all A-side station code.
  2. Run this script so B / Consent / 我的四项 are copied in and wired.
  3. Wire until the user can pack it; do not run gradle.

Does NOT clone YJVehicle as the app. A sources stay. B is overlaid and adapted.

  python3 inject_yjvehicle_b.py \\
    --project "$HOME/Downloads/榫卯尺寸台" \\
    --a-namespace com.oak72.joinery \\
    --app-name 榫卯尺寸台 \\
    --application-id com.DfjaksdkFjwidaDwl.youkeyboard
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
BUNDLED_DONOR = SKILL_ROOT / "donor"
LEGAL_DIR = SKILL_ROOT / "legal"


def die(msg: str, code: int = 1) -> None:
    sys.stderr.write(msg.rstrip() + "\n")
    sys.exit(code)


def default_donor() -> Path:
    env = os.environ.get("YJVEHICLE_ROOT")
    if env:
        p = Path(env)
        if not (p / "app/src/main/java/com/example/baseadsproject").is_dir():
            die(f"YJVEHICLE_ROOT 不是可用 donor: {p}")
        return p
    if (BUNDLED_DONOR / "app/src/main/java/com/example/baseadsproject").is_dir():
        return BUNDLED_DONOR
    die(
        f"仓库 donor 缺失: {BUNDLED_DONOR}\n"
        "clone GongZuoTai 并确认 skills/hobby-workbench-pipeline/donor 在。不要去猜 Downloads/YJVehicle。"
    )
    return BUNDLED_DONOR  # noqa: unreachable — keeps type checkers quiet


DEFAULT_DONOR = default_donor()
B_NS = "com.example.baseadsproject"
DONOR_A = "com.vela91.night"
SKIP_A_FILES = {
    "HubActivity.java",
    "SkyMusic.java",
    "SkyChartView.java",
    "SkyData.java",
    "SkyArtView.java",
    "SkyPrefs.java",  # copied separately into A ns as SkyPrefs
    "Glyph.java",
    "RadiantView.java",
    "MoonDiscView.java",
    "MeteorSkyView.java",
}
LEGAL_FILES = [
    "ConsentActivity.java",
    "LegalDocumentActivity.java",
    "LegalDocs.java",
    "FeedbackActivity.java",
    "SkyPrefs.java",
]
LEGAL_RES = [
    "res/layout/activity_consent.xml",
    "res/drawable/consent_agree.xml",
    "res/drawable/consent_card.xml",
]


def copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def copy_tree(src: Path, dst: Path, *, skip_names: set[str] | None = None) -> int:
    skip_names = skip_names or set()
    n = 0
    if not src.is_dir():
        die(f"missing {src}")
    for p in src.rglob("*"):
        if p.is_dir():
            continue
        rel = p.relative_to(src)
        if any(part in {".gradle", "build", ".cxx"} for part in rel.parts):
            continue
        if p.name in skip_names:
            continue
        copy_file(p, dst / rel)
        n += 1
    return n


def rewrite_package(text: str, old: str, new: str) -> str:
    return text.replace(old, new)


def java_dir(root: Path, ns: str) -> Path:
    return root / "app/src/main/java" / Path(*ns.split("."))


def patch_gamescreen(project: Path, a_ns: str) -> None:
    path = project / "app/src/main/java/com/example/baseadsproject/GameScreen.java"
    if not path.is_file():
        die(f"GameScreen missing after copy: {path}")
    text = path.read_text(encoding="utf-8")
    text = text.replace(f"{DONOR_A}.SkyPrefs", f"{a_ns}.SkyPrefs")
    text = text.replace(f'"{DONOR_A}.ConsentActivity"', f'"{a_ns}.ConsentActivity"')
    text = text.replace(f'"{DONOR_A}.HubActivity"', f'"{a_ns}.HubActivity"')
    if DONOR_A in text:
        die(f"GameScreen still mentions {DONOR_A}")
    path.write_text(text, encoding="utf-8")
    print("patched GameScreen glue ->", a_ns)


def write_mine_legal(a_dir: Path, a_ns: str) -> None:
    path = a_dir / "MineLegal.java"
    path.write_text(
        f"""package {a_ns};

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.TextView;

/** YJVehicle「我的」四项。台的我的页必须调用 attach。 */
public final class MineLegal {{
    private MineLegal() {{}}

    public static void attach(Activity host, LinearLayout menu) {{
        menu.addView(row(host, "隐私政策", v -> LegalDocumentActivity.open(host, LegalDocs.TYPE_PRIVACY)));
        menu.addView(row(host, "用户协议", v -> LegalDocumentActivity.open(host, LegalDocs.TYPE_USER)));
        menu.addView(row(host, "撤销已同意的协议", v -> revoke(host)));
        menu.addView(row(host, "意见反馈", v -> host.startActivity(new Intent(host, FeedbackActivity.class))));
    }}

    public static void revoke(Activity host) {{
        new AlertDialog.Builder(host)
                .setMessage("撤销后将回到隐私同意页。")
                .setNegativeButton("取消", null)
                .setPositiveButton("确认撤销", (d, w) -> {{
                    SkyPrefs.setAccepted(host, false);
                    ConsentActivity.startFresh(host);
                }}).show();
    }}

    private static TextView row(Activity host, String title, View.OnClickListener click) {{
        TextView tv = new TextView(host);
        tv.setText(title);
        tv.setTextSize(16);
        float d = host.getResources().getDisplayMetrics().density;
        int p = (int) (16 * d + 0.5f);
        tv.setPadding(p, p, p, p);
        tv.setOnClickListener(click);
        return tv;
    }}
}}
""",
        encoding="utf-8",
    )
    print("wrote", path)


def merge_manifest(project: Path, donor: Path, a_ns: str, app_name: str) -> None:
    src = (donor / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
    text = src.replace(DONOR_A, a_ns)
    dst = project / "app/src/main/AndroidManifest.xml"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text, encoding="utf-8")
    print("manifest launcher = B MainActivity; Hub/Consent =", a_ns)


def ensure_gradle_from_donor(project: Path, donor: Path, application_id: str) -> None:
    """B 编译依赖 YJVehicle 的 cmake / runtime / flavors / keep。缺就从 donor 补。"""
    pairs = [
        ("build.gradle.kts", "build.gradle.kts"),
        ("settings.gradle.kts", "settings.gradle.kts"),
        ("gradle/libs.versions.toml", "gradle/libs.versions.toml"),
        ("buildSrc/build.gradle.kts", "buildSrc/build.gradle.kts"),
        ("buildSrc/src/main/java/BundleRuntimeTask.java", "buildSrc/src/main/java/BundleRuntimeTask.java"),
        ("tools/runtime/PackPayload.java", "tools/runtime/PackPayload.java"),
        ("tools/runtime/runtime-r8.pro", "tools/runtime/runtime-r8.pro"),
        ("gradle.properties", "gradle.properties"),
        ("gradle/wrapper/gradle-wrapper.properties", "gradle/wrapper/gradle-wrapper.properties"),
    ]
    for rel, _ in pairs:
        s = donor / rel
        if s.is_file():
            copy_file(s, project / rel)
    wrapper_jar = donor / "gradle/wrapper/gradle-wrapper.jar"
    if wrapper_jar.is_file():
        copy_file(wrapper_jar, project / "gradle/wrapper/gradle-wrapper.jar")
    for gw in ("gradlew", "gradlew.bat"):
        s = donor / gw
        if s.is_file():
            copy_file(s, project / gw)
            (project / gw).chmod(0o755)

    kts = (donor / "app/build.gradle.kts").read_text(encoding="utf-8")
    kts = re.sub(
        r'applicationId\s*=\s*"[^"]+"',
        f'applicationId = "{application_id}"',
        kts,
        count=1,
    )
    # Keep B namespace for R + JNI.
    if 'namespace = "com.example.baseadsproject"' not in kts:
        kts = re.sub(r'namespace\s*=\s*"[^"]+"', 'namespace = "com.example.baseadsproject"', kts, count=1)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from detect_android_env import apply_sdk_ndk_to_gradle, detect, load_project_env, write_env

    env = load_project_env(project)
    if env is None:
        env = detect()
        write_env(project / "DELIVER" / "ENV.json", env)
    if env.get("missing"):
        die("本机缺：" + ", ".join(env["missing"]) + "。先装 Android Studio 并用这台电脑现有 SDK/NDK。")
    kts = apply_sdk_ndk_to_gradle(kts, env)
    (project / "app").mkdir(parents=True, exist_ok=True)
    (project / "app/build.gradle.kts").write_text(kts, encoding="utf-8")
    sdk_dir = env.get("sdk_dir")
    if sdk_dir and not (project / "local.properties").is_file():
        (project / "local.properties").write_text(
            f"sdk.dir={str(sdk_dir).replace(chr(92), '/')}\n", encoding="utf-8"
        )
    print("gradle overlay; compileSdk", env.get("compile_sdk"), "ndk", env.get("ndk_version"))
    # Remove groovy gradle if present so AGP does not see two files.
    groovy = project / "app/build.gradle"
    if groovy.is_file():
        groovy.unlink()
    print("applicationId =", application_id)


def rewrite_a_r_imports(project: Path, a_ns: str) -> int:
    """A 代码若 import 自己的 R，改成 B namespace 的 R（清单 namespace 锁死）。"""
    n = 0
    old = f"import {a_ns}.R;"
    new = f"import {B_NS}.R;"
    root = project / "app/src"
    if not root.is_dir():
        return 0
    for p in root.rglob("*"):
        if p.suffix not in {".java", ".kt"}:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if old not in text:
            continue
        p.write_text(text.replace(old, new), encoding="utf-8")
        n += 1
    return n


def copy_legal(donor: Path, project: Path, a_ns: str) -> None:
    src_dir = java_dir(donor, DONOR_A)
    dst_dir = java_dir(project, a_ns)
    dst_dir.mkdir(parents=True, exist_ok=True)
    for name in LEGAL_FILES:
        src = src_dir / name
        if not src.is_file():
            die(f"donor missing {src}")
        text = rewrite_package(src.read_text(encoding="utf-8"), DONOR_A, a_ns)
        (dst_dir / name).write_text(text, encoding="utf-8")
    for rel in LEGAL_RES:
        s = donor / "app/src/main" / rel
        if s.is_file():
            copy_file(s, project / "app/src/main" / rel)
    for asset in ("index.html", "terms.txt"):
        bundled = LEGAL_DIR / asset
        s = bundled if bundled.is_file() else donor / "app/src/main/assets" / asset
        if s.is_file():
            copy_file(s, project / "app/src/main/assets" / asset)
    print("legal shell ->", a_ns)


def copy_b(donor: Path, project: Path) -> None:
    n = copy_tree(
        donor / "app/src/main/java/com/example/baseadsproject",
        project / "app/src/main/java/com/example/baseadsproject",
    )
    n += copy_tree(
        donor / "app/src/runtime/java",
        project / "app/src/runtime/java",
    )
    n += copy_tree(donor / "app/src/main/cpp", project / "app/src/main/cpp")
    n += copy_tree(donor / "app/src/main/keepRules", project / "app/src/main/keepRules")
    if (donor / "app/src/verification").is_dir():
        n += copy_tree(donor / "app/src/verification", project / "app/src/verification")
    if (donor / "app/src/runtimeTest").is_dir():
        n += copy_tree(donor / "app/src/runtimeTest", project / "app/src/runtimeTest")
    # B layouts / splash / xml
    for rel in [
        "res/layout/activity_main.xml",
        "res/layout/activity_splash.xml",
        "res/layout/activity_game.xml",
        "res/xml/backup_rules.xml",
        "res/xml/data_extraction_rules.xml",
        "res/raw/runtime_resources.xml",
        "res/values/themes.xml",
        "res/values-night/themes.xml",
        "res/values/colors.xml",
        "res/values-zh/strings.xml",
    ]:
        s = donor / "app/src/main" / rel
        if s.is_file():
            copy_file(s, project / "app/src/main" / rel)
            n += 1
    anim = donor / "app/src/main/res/anim"
    if anim.is_dir():
        n += copy_tree(anim, project / "app/src/main/res/anim")
    print(f"copied B files: {n}")


def require_hub(project: Path, a_ns: str) -> None:
    hub = java_dir(project, a_ns) / "HubActivity.java"
    hub_kt = java_dir(project, a_ns) / "HubActivity.kt"
    if not hub.is_file() and not hub_kt.is_file():
        die(
            f"A 面还没有 {a_ns}.HubActivity。\n"
            "先新建工程并生成台的宿主类，类名必须是 HubActivity，再跑注入。"
        )


def overlay_app_name(project: Path, app_name: str, donor: Path | None = None) -> None:
    strings = project / "app/src/main/res/values/strings.xml"
    needed = ("loading", "config_load_failed", "retry", "page_load_failed", "local_game", "reconnect")
    text = strings.read_text(encoding="utf-8") if strings.is_file() else ""
    missing = [k for k in needed if f'name="{k}"' not in text]
    if missing and donor is not None:
        src = donor / "app/src/main/res/values/strings.xml"
        if src.is_file():
            text = src.read_text(encoding="utf-8").replace("{{APP_NAME}}", app_name)
    if not text:
        text = (
            '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
            f'    <string name="app_name" translatable="false">{app_name}</string>\n'
            '    <string name="loading">Loading…</string>\n'
            '    <string name="config_load_failed">Failed to load configuration. Please check your network and try again.</string>\n'
            '    <string name="retry">Retry</string>\n'
            '    <string name="page_load_failed">Failed to load the page. Please check your network and try again.</string>\n'
            '    <string name="local_game">Local game</string>\n'
            '    <string name="reconnect">Reconnect</string>\n'
            "</resources>\n"
        )
    text2, n = re.subn(
        r'(<string name="app_name"[^>]*>)[^<]+',
        rf"\1{app_name}",
        text,
        count=1,
    )
    strings.parent.mkdir(parents=True, exist_ok=True)
    strings.write_text(text2 if n else text, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="Inject YJVehicle B + legal into a new A project")
    ap.add_argument("--project", required=True)
    ap.add_argument("--donor", default=str(DEFAULT_DONOR))
    ap.add_argument("--a-namespace", required=True)
    ap.add_argument("--app-name", required=True)
    ap.add_argument("--application-id", required=True)
    args = ap.parse_args()

    project = Path(args.project).resolve()
    donor = Path(args.donor).resolve()
    a_ns = args.a_namespace.strip()
    if not donor.is_dir():
        die(f"donor not found: {donor}")
    if not re.fullmatch(r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+", a_ns):
        die(f"bad a-namespace: {a_ns}")
    if a_ns in {B_NS, DONOR_A, "com.ironpulse"}:
        die("a-namespace cannot be B / YJVehicle A / ironpulse")

    project.mkdir(parents=True, exist_ok=True)
    require_hub(project, a_ns)
    copy_b(donor, project)
    copy_legal(donor, project, a_ns)
    write_mine_legal(java_dir(project, a_ns), a_ns)
    ensure_gradle_from_donor(project, donor, args.application_id)
    merge_manifest(project, donor, a_ns, args.app_name)
    patch_gamescreen(project, a_ns)
    overlay_app_name(project, args.app_name, donor)
    n = rewrite_a_r_imports(project, a_ns)
    print(f"rewrote R imports: {n}")

    note = project / "INJECT_B.md"
    note.write_text(
        f"""# B 面注入结果

donor: {donor}
A namespace: {a_ns}
applicationId: {args.application_id}

Gradle namespace 锁死为 {B_NS}（JNI / R）。
GameScreen → {a_ns}.ConsentActivity / {a_ns}.HubActivity。
「我的」必须调用 {a_ns}.MineLegal.attach(this, menu)。

下一步：接上即可，不要 gradle 打包。用户手动 assembleOtherRelease 之后再截商店五图。
""",
        encoding="utf-8",
    )
    print("OK wrote", note)
    print("next: user packs manually; then store shots")


if __name__ == "__main__":
    main()
