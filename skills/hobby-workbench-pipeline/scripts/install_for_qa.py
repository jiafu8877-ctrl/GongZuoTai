#!/usr/bin/env python3
"""Install debug APK for review / store shots. Never assembleOtherRelease.

Device policy:
  1. If an adb device (usb/wifi phone) is connected → install there.
  2. Else start an existing AVD emulator and install there.
  3. If no AVD → stop and tell the user; do not invent a new system image download.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import detect_android_env as env  # noqa: E402


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    print("+", " ".join(cmd))
    return subprocess.run(cmd, **kw)


def adb_bin(sdk: Path) -> str:
    p = sdk / "platform-tools" / "adb"
    return str(p) if p.is_file() else "adb"


def emulator_bin(sdk: Path) -> str | None:
    for rel in ("emulator/emulator", "emulator/emulator.exe"):
        p = sdk / rel
        if p.is_file():
            return str(p)
    return None


def adb_devices(adb: str) -> list[str]:
    out = subprocess.check_output([adb, "devices"], text=True, errors="replace")
    serials = []
    for line in out.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "device":
            serials.append(parts[0])
    return serials


def physical_serials(adb: str) -> list[str]:
    serials = []
    for s in adb_devices(adb):
        if s.startswith("emulator-"):
            continue
        serials.append(s)
    return serials


def list_avds(emu: str) -> list[str]:
    out = subprocess.check_output([emu, "-list-avds"], text=True, errors="replace")
    return [ln.strip() for ln in out.splitlines() if ln.strip()]


def wait_boot(adb: str, serial: str, timeout: int = 180) -> None:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            boot = subprocess.check_output(
                [adb, "-s", serial, "shell", "getprop", "sys.boot_completed"],
                text=True,
                errors="replace",
            ).strip()
            if boot == "1":
                return
        except subprocess.CalledProcessError:
            pass
        time.sleep(3)
    raise SystemExit(f"emulator {serial} did not boot in {timeout}s")


def pick_target(adb: str, sdk: Path, prefer_serial: str | None) -> str:
    if prefer_serial:
        return prefer_serial
    phys = physical_serials(adb)
    if phys:
        print(f"qa device (phone): {phys[0]}")
        return phys[0]
    all_dev = adb_devices(adb)
    emus = [s for s in all_dev if s.startswith("emulator-")]
    if emus:
        print(f"qa device (running emulator): {emus[0]}")
        return emus[0]
    emu = emulator_bin(sdk)
    if not emu:
        raise SystemExit("no phone on adb, and SDK emulator binary missing")
    avds = list_avds(emu)
    if not avds:
        raise SystemExit(
            "no phone on adb, and no AVD. Create one in Android Studio Device Manager, then retry."
        )
    name = avds[0]
    print(f"starting AVD {name}")
    subprocess.Popen(
        [emu, "-avd", name, "-netdelay", "none", "-netspeed", "full"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    t0 = time.time()
    serial = None
    while time.time() - t0 < 120:
        emus = [s for s in adb_devices(adb) if s.startswith("emulator-")]
        if emus:
            serial = emus[0]
            break
        time.sleep(2)
    if not serial:
        raise SystemExit("AVD started but adb never saw emulator-*")
    wait_boot(adb, serial)
    print(f"qa device (emulator): {serial}")
    return serial


def java_home(detected: dict) -> str:
    j = detected.get("java_home") or ""
    if j and Path(j, "bin", "java").is_file():
        return j
    studio = detected.get("studio_path") or ""
    for rel in (
        "Contents/jbr/Contents/Home",
        "jbr",
        "jre",
    ):
        p = Path(studio) / rel
        if (p / "bin" / "java").is_file():
            return str(p)
    raise SystemExit("cannot find Studio JBR; set JAVA_HOME")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--serial")
    ap.add_argument("--flavor", default="other", help="product flavor; default other")
    args = ap.parse_args()
    root = Path(args.project).resolve()
    if not (root / "gradlew").is_file():
        raise SystemExit(f"no gradlew in {root}")
    detected = env.detect()
    sdk = Path(detected["sdk_dir"])
    adb = adb_bin(sdk)
    serial = pick_target(adb, sdk, args.serial)

    pkg = None
    gradle = root / "app" / "build.gradle.kts"
    if gradle.is_file():
        import re

        m = re.search(r'applicationId\s*=\s*"([^"]+)"', gradle.read_text(encoding="utf-8"))
        if m:
            pkg = m.group(1)
    # 不要先卸载。小米 USB 安装在卸载后再装会弹窗并 INSTALL_FAILED_USER_RESTRICTED。
    # install*Debug 本身是覆盖装（-r）。

    jhome = java_home(detected)
    envp = os.environ.copy()
    envp["JAVA_HOME"] = jhome
    envp["ANDROID_HOME"] = str(sdk)
    envp["ANDROID_SDK_ROOT"] = str(sdk)
    envp["ANDROID_SERIAL"] = serial
    local_props = root / "local.properties"
    if not local_props.is_file():
        local_props.write_text(f"sdk.dir={sdk}\n", encoding="utf-8")
    task = f":app:install{args.flavor.capitalize()}Debug"
    gradlew = str(root / "gradlew")
    os.chmod(gradlew, os.stat(gradlew).st_mode | 0o111)
    r = run(
        [gradlew, task, f"-Pandroid.injected.invoked.from.ide=true"],
        cwd=str(root),
        env=envp,
    )
    if r.returncode != 0:
        raise SystemExit(r.returncode)
    if pkg:
        run(
            [
                adb,
                "-s",
                serial,
                "shell",
                "am",
                "start",
                "-n",
                f"{pkg}/com.example.baseadsproject.MainActivity",
            ]
        )
    print(f"installed on {serial}")
    print(f"JAVA_HOME={jhome}")
    print(f"task={task}")


if __name__ == "__main__":
    main()
