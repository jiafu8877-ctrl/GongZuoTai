#!/usr/bin/env python3
"""Create a minimal A-side Android stub so inject can run.

Detects this computer's Studio / SDK / NDK first (unless the user overrode).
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


def write_hub(project: Path, a_ns: str) -> Path:
    d = java_dir(project, a_ns)
    d.mkdir(parents=True, exist_ok=True)
    path = d / "HubActivity.java"
    if path.is_file():
        print("keep existing", path)
        return path
    path.write_text(
        f"""package {a_ns};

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
""",
        encoding="utf-8",
    )
    print("wrote", path)
    return path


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
    write_hub(project, a_ns)
    write_strings(project, args.app_name)
    write_local_properties(project, env.get("sdk_dir"))
    print("ENV compileSdk", env.get("compile_sdk"), "ndk", env.get("ndk_version"))
    print("next: write A-side HubActivity body, then inject_yjvehicle_b.py")


if __name__ == "__main__":
    main()
