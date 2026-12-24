#!/usr/bin/env python3
"""Detect Android Studio / SDK / NDK / JDK on this computer.

Defaults (user did not override):
  Studio = newest installed Android Studio on this machine
  SDK    = the SDK that Studio is using (not a fresh download)
  NDK    = highest *complete* NDK already in that SDK
  compileSdk / targetSdk = highest installed platforms/android-N

Only apply --compile-sdk / --ndk / --sdk-dir when the user named them.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def _ver_tuple(s: str) -> tuple[int, ...]:
    nums = [int(x) for x in re.findall(r"\d+", s)]
    return tuple(nums) if nums else (0,)


def _is_complete_ndk(root: Path) -> bool:
    if not root.is_dir():
        return False
    if not (root / "source.properties").is_file():
        return False
    # Half-downloaded packages often lack llvm.
    llvm = root / "toolchains" / "llvm" / "prebuilt"
    if llvm.is_dir() and any(llvm.iterdir()):
        return True
    prebuilt = root / "toolchains"
    return prebuilt.is_dir() and any(prebuilt.iterdir())


def _ndk_revision(root: Path) -> str:
    props = root / "source.properties"
    if props.is_file():
        text = props.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"Pkg\.Revision\s*=\s*(\S+)", text)
        if m:
            return m.group(1).strip()
    return root.name


def studio_candidates() -> list[Path]:
    out: list[Path] = []
    home = Path.home()
    if sys.platform == "darwin":
        apps = Path("/Applications")
        if apps.is_dir():
            out.extend(sorted(apps.glob("Android Studio*.app")))
    elif sys.platform == "win32":
        for key in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            base = os.environ.get(key)
            if not base:
                continue
            root = Path(base) / "Android"
            if root.is_dir():
                out.extend(sorted(root.glob("Android Studio*")))
    else:
        for p in (Path("/opt/android-studio"), home / "android-studio", Path("/usr/local/android-studio")):
            if (p / "bin").is_dir() or (p / "product-info.json").is_file():
                out.append(p)
    return [p for p in out if p.exists()]


def studio_version(app: Path) -> str:
    info = app / "Contents" / "Resources" / "product-info.json"
    if not info.is_file():
        info = app / "product-info.json"
    if info.is_file():
        try:
            data = json.loads(info.read_text(encoding="utf-8"))
            return str(data.get("version") or data.get("buildNumber") or "")
        except json.JSONDecodeError:
            pass
    plist = app / "Contents" / "Info.plist"
    if plist.is_file():
        try:
            tree = ET.parse(plist)
            keys = list(tree.getroot().iter())
            for i, node in enumerate(keys):
                if node.tag == "key" and (node.text or "") == "CFBundleShortVersionString":
                    nxt = keys[i + 1] if i + 1 < len(keys) else None
                    if nxt is not None and nxt.text:
                        return nxt.text
        except ET.ParseError:
            pass
    return app.name


def newest_studio() -> Path | None:
    cands = studio_candidates()
    if not cands:
        return None
    return max(cands, key=lambda p: (_ver_tuple(studio_version(p)), str(p)))


def studio_jbr(studio: Path | None) -> Path | None:
    if studio is None:
        return None
    for rel in (
        "Contents/jbr/Contents/Home",
        "Contents/jbr",
        "jbr",
        "jre",
    ):
        p = studio / rel
        if (p / "bin" / "java").is_file() or (p / "bin" / "java.exe").is_file():
            return p
    return None


def _read_sdk_from_other_xml(xml_path: Path) -> Path | None:
    try:
        text = xml_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    m = re.search(r'name="android\.sdk\.path"[^>]*value="([^"]+)"', text)
    if not m:
        m = re.search(r"ANDROID_SDK_DIRECTORY[^>]*>([^<]+)", text)
    if not m:
        return None
    p = Path(m.group(1).replace("$USER_HOME$", str(Path.home())))
    return p if p.is_dir() else None


def studio_sdk_dir(studio: Path | None) -> Path | None:
    home = Path.home()
    config_roots = [
        home / "Library/Application Support/Google",
        home / "Library/Application Support/Google/AndroidStudio",
        Path(os.environ.get("APPDATA", "")) / "Google" if os.environ.get("APPDATA") else None,
        home / ".config/Google",
    ]
    xmls: list[Path] = []
    for root in config_roots:
        if root is None or not root.is_dir():
            continue
        xmls.extend(root.glob("AndroidStudio*/options/other.xml"))
        xmls.extend(root.glob("AndroidStudio*/options/jdk.table.xml"))
    # Prefer config matching newest studio version.
    xmls = sorted(xmls, key=lambda p: _ver_tuple(p.as_posix()), reverse=True)
    for xml in xmls:
        found = _read_sdk_from_other_xml(xml)
        if found:
            return found
    return None


def conventional_sdk_dirs() -> list[Path]:
    home = Path.home()
    out = []
    env = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if env:
        out.append(Path(env))
    out.extend(
        [
            home / "Library/Android/sdk",
            home / "Android/Sdk",
            Path(os.environ.get("LOCALAPPDATA", "")) / "Android" / "Sdk" if os.environ.get("LOCALAPPDATA") else None,
            Path(os.environ.get("USERPROFILE", "")) / "AppData/Local/Android/Sdk" if os.environ.get("USERPROFILE") else None,
        ]
    )
    return [p for p in out if p is not None]


def pick_sdk(studio: Path | None, override: str | None) -> Path | None:
    if override:
        p = Path(override).expanduser()
        return p if p.is_dir() else p
    s = studio_sdk_dir(studio)
    if s:
        return s
    for p in conventional_sdk_dirs():
        if p.is_dir() and ((p / "platform-tools").is_dir() or (p / "platforms").is_dir()):
            return p
    return None


def installed_compile_sdks(sdk: Path | None) -> list[int]:
    if sdk is None:
        return []
    plats = sdk / "platforms"
    if not plats.is_dir():
        return []
    found = []
    for d in plats.iterdir():
        m = re.fullmatch(r"android-(\d+)", d.name)
        if m and (d / "android.jar").is_file():
            found.append(int(m.group(1)))
    return sorted(found)


def installed_ndks(sdk: Path | None) -> list[tuple[str, Path]]:
    if sdk is None:
        return []
    rows: list[tuple[str, Path]] = []
    seen: set[str] = set()
    for folder in (sdk / "ndk",):
        if not folder.is_dir():
            continue
        for d in folder.iterdir():
            if not _is_complete_ndk(d):
                continue
            rev = _ndk_revision(d)
            if rev in seen:
                continue
            seen.add(rev)
            rows.append((rev, d))
    bundle = sdk / "ndk-bundle"
    if _is_complete_ndk(bundle):
        rev = _ndk_revision(bundle)
        if rev not in seen:
            rows.append((rev, bundle))
    rows.sort(key=lambda x: _ver_tuple(x[0]))
    return rows


def adb_path(sdk: Path | None) -> Path | None:
    names = ("adb.exe", "adb") if sys.platform == "win32" else ("adb",)
    search = []
    if sdk:
        search.append(sdk / "platform-tools")
    search.append(Path("/opt/homebrew/bin"))
    search.append(Path("/usr/local/bin"))
    for folder in search:
        for n in names:
            p = folder / n
            if p.is_file():
                return p
    return None


_CJK_NAME = re.compile(
    r"noto.*cjk|source.?han|wqy|wenquanyi|pingfang|heiti|stheiti|songti|"
    r"kaiti|yuanti|yahei|msyh|simhei|simsun|simkai|simfang|hiragino|"
    r"arial.?unicode|dengxian|fangsong|uming|ukai|droid.?sans.?fallback|"
    r"noto.?sans.?sc|noto.?serif.?sc|plum.?medium|sourcehansans",
    re.I,
)


def cjk_font_candidates() -> list[Path]:
    """Fonts this computer already has. Prefer known CJK families; never hardcode one path."""
    home = Path.home()
    preferred = [
        Path("/System/Library/Fonts/PingFang.ttc"),
        Path("/System/Library/Fonts/STHeiti Light.ttc"),
        Path("/System/Library/Fonts/Hiragino Sans GB.ttc"),
        Path("/Library/Fonts/Arial Unicode.ttf"),
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/msyhbd.ttc"),
        Path("C:/Windows/Fonts/msyh.ttf"),
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("C:/Windows/Fonts/simsun.ttc"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"),
        Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"),
        Path("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"),
        Path("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"),
        Path("/usr/share/fonts/opentype/source-han-sans/SourceHanSansCN-Regular.otf"),
        Path("/usr/share/fonts/opentype/source-han-sans-sc/SourceHanSansSC-Regular.otf"),
    ]
    scan_dirs = [
        home / "Library/Fonts",
        Path("/Library/Fonts"),
        Path("/System/Library/Fonts"),
        Path("/System/Library/Fonts/Supplemental"),
        Path("C:/Windows/Fonts"),
        Path("/usr/share/fonts"),
        home / ".fonts",
        home / ".local/share/fonts",
    ]
    out: list[Path] = [p for p in preferred if p.is_file()]
    stack: list[tuple[Path, int]] = [(d, 0) for d in scan_dirs if d.is_dir()]
    while stack:
        folder, depth = stack.pop()
        try:
            children = list(folder.iterdir())
        except OSError:
            continue
        for f in children:
            if f.is_dir() and depth < 3:
                stack.append((f, depth + 1))
                continue
            if f.suffix.lower() in {".ttc", ".ttf", ".otf"} and _CJK_NAME.search(f.name):
                out.append(f)
    seen: set[Path] = set()
    uniq = []
    for p in out:
        try:
            rp = p.resolve()
        except OSError:
            continue
        if rp in seen:
            continue
        seen.add(rp)
        uniq.append(rp)
    return uniq


def detect(
    *,
    compile_sdk: int | None = None,
    ndk: str | None = None,
    sdk_dir: str | None = None,
) -> dict:
    studio = newest_studio()
    sdk = pick_sdk(studio, sdk_dir)
    platforms = installed_compile_sdks(sdk)
    ndks = installed_ndks(sdk)
    default_api = platforms[-1] if platforms else None
    default_ndk = ndks[-1][0] if ndks else None
    api = compile_sdk if compile_sdk is not None else default_api
    ndk_ver = ndk if ndk else default_ndk
    jbr = studio_jbr(studio)
    java = None
    if jbr:
        java = str(jbr)
    elif os.environ.get("JAVA_HOME"):
        java = os.environ["JAVA_HOME"]
    adb = adb_path(sdk)
    fonts = [str(p) for p in cjk_font_candidates()]
    missing = []
    if studio is None:
        missing.append("Android Studio")
    if sdk is None:
        missing.append("Android SDK")
    if api is None:
        missing.append("platforms/android-*")
    if ndk_ver is None:
        missing.append("complete NDK (toolchains present)")
    return {
        "studio_path": str(studio) if studio else None,
        "studio_version": studio_version(studio) if studio else None,
        "sdk_dir": str(sdk) if sdk else None,
        "compile_sdk": api,
        "target_sdk": api,
        "min_sdk": 24,
        "ndk_version": ndk_ver,
        "ndk_installed": [r for r, _ in ndks],
        "platforms_installed": platforms,
        "java_home": java,
        "adb": str(adb) if adb else None,
        "cjk_fonts": fonts,
        "user_overrides": {
            k: v
            for k, v in {
                "compile_sdk": compile_sdk,
                "ndk": ndk,
                "sdk_dir": sdk_dir,
            }.items()
            if v is not None
        },
        "missing": missing,
    }


def write_env(path: Path, env: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(env, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = path.with_suffix(".md")
    lines = [
        "# 本机 Android 环境（检测，未指定则用 Studio 现用 SDK/NDK）",
        "",
        f"- Studio：{env.get('studio_path') or '未找到'}  ({env.get('studio_version') or '?'})",
        f"- SDK：{env.get('sdk_dir') or '未找到'}",
        f"- compileSdk / targetSdk：{env.get('compile_sdk')}",
        f"- ndkVersion：{env.get('ndk_version')}",
        f"- minSdk：{env.get('min_sdk')}",
        f"- Java：{env.get('java_home') or '未找到'}",
        f"- adb：{env.get('adb') or '未找到'}",
        f"- 已装 platform：{env.get('platforms_installed')}",
        f"- 已装完整 NDK：{env.get('ndk_installed')}",
        f"- 用户覆盖：{env.get('user_overrides') or '无'}",
    ]
    if env.get("missing"):
        lines.append(f"- **缺**：{', '.join(env['missing'])}")
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_env(path: Path) -> dict | None:
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def load_project_env(project: Path) -> dict | None:
    return read_env(project / "DELIVER" / "ENV.json")


def apply_sdk_ndk_to_gradle(gradle_kts: str, env: dict) -> str:
    api = env.get("compile_sdk")
    ndk = env.get("ndk_version")
    text = gradle_kts
    if api is not None:
        text = re.sub(r"compileSdk\s*=\s*\d+", f"compileSdk = {int(api)}", text)
        text = re.sub(r"targetSdk\s*=\s*\d+", f"targetSdk = {int(api)}", text)
    if ndk:
        if re.search(r'ndkVersion\s*=\s*"[^"]+"', text):
            text = re.sub(r'ndkVersion\s*=\s*"[^"]+"', f'ndkVersion = "{ndk}"', text, count=1)
        else:
            text = re.sub(
                r"(android\s*\{)",
                f'\\1\n    ndkVersion = "{ndk}"',
                text,
                count=1,
            )
    return text


def main() -> None:
    ap = argparse.ArgumentParser(description="Detect Studio/SDK/NDK on this computer")
    ap.add_argument("--compile-sdk", type=int, default=None, help="only if the user named it")
    ap.add_argument("--ndk", default=None, help="only if the user named it")
    ap.add_argument("--sdk-dir", default=None, help="only if the user named it")
    ap.add_argument("--out", default=None, help="write JSON (and .md) here")
    ap.add_argument("--project", default=None, help="also write PROJECT/DELIVER/ENV.json")
    args = ap.parse_args()
    env = detect(compile_sdk=args.compile_sdk, ndk=args.ndk, sdk_dir=args.sdk_dir)
    print(json.dumps(env, ensure_ascii=False, indent=2))
    if args.out:
        write_env(Path(args.out), env)
    if args.project:
        write_env(Path(args.project) / "DELIVER" / "ENV.json", env)
    if env["missing"]:
        sys.stderr.write("missing: " + ", ".join(env["missing"]) + "\n")
        sys.exit(2)


if __name__ == "__main__":
    main()
