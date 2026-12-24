#!/usr/bin/env python3
"""Copy a finished app to <name>2 and strip the first package's signing.

Does not rewrite A-side code. Writes a fresh INTAKE on the copy that only
asks for store-identity fields.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys

IGNORE_DIR_NAMES = {
    "build",
    ".gradle",
    ".idea",
    "captures",
    "__pycache__",
    ".cxx",
}
IGNORE_FILE_SUFFIXES = (
    ".apk",
    ".aab",
    ".keystore",
    ".jks",
    ".apk.idsig",
)
SIGNING_FILES = ("keystore.properties",)


def next_dir_name(src_name: str) -> str:
    m = re.search(r"^(.*?)(\d+)$", src_name)
    if m:
        return f"{m.group(1)}{int(m.group(2)) + 1}"
    return f"{src_name}2"


def next_slug(slug: str) -> str:
    slug = slug.strip()
    if slug.lower().endswith(".html"):
        slug = slug[: -len(".html")]
    m = re.search(r"^(.*?)(\d+)$", slug)
    if m:
        return f"{m.group(1)}{int(m.group(2)) + 1}"
    return f"{slug}2"


def read_privacy_slug(src: str) -> str:
    note = os.path.join(src, "DELIVER", "privacy-url.txt")
    if os.path.isfile(note):
        text = open(note, encoding="utf-8").read().strip()
        base = os.path.basename(text.rstrip("/"))
        if base.endswith(".html"):
            return base[: -len(".html")]
    intake = os.path.join(src, "DELIVER", "INTAKE.md")
    if os.path.isfile(intake):
        text = open(intake, encoding="utf-8").read()
        m = re.search(r"Lantern8688\.github\.io/([A-Za-z0-9]+)\.html", text)
        if m:
            return m.group(1)
    return os.path.basename(os.path.abspath(src))


def frozen_app_id(src: str) -> str:
    intake = os.path.join(src, "DELIVER", "INTAKE.md")
    if os.path.isfile(intake):
        text = open(intake, encoding="utf-8").read()
        m = re.search(r"com\.[A-Za-z]+\.(?:you|he|she)keyboard", text)
        if m:
            return m.group(0)
    gradle = os.path.join(src, "app", "build.gradle")
    if os.path.isfile(gradle):
        text = open(gradle, encoding="utf-8").read()
        m = re.search(r'applicationId\s+"([^"]+)"', text)
        if m:
            return m.group(1)
    return ""


def ignore_copy(_dir: str, names: list[str]) -> set[str]:
    skip = set()
    for n in names:
        if n in IGNORE_DIR_NAMES:
            skip.add(n)
            continue
        if n in SIGNING_FILES:
            skip.add(n)
            continue
        if n.endswith(IGNORE_FILE_SUFFIXES):
            skip.add(n)
    return skip


def strip_signing(dest: str) -> list[str]:
    removed = []
    for root, dirs, files in os.walk(dest):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIR_NAMES]
        for name in files:
            path = os.path.join(root, name)
            if name in SIGNING_FILES or name.endswith((".keystore", ".jks")):
                os.remove(path)
                removed.append(os.path.relpath(path, dest))
    return removed


def write_intake(
    dest: str,
    src_name: str,
    dest_name: str,
    app_id: str,
    privacy_slug: str,
) -> None:
    deliver = os.path.join(dest, "DELIVER")
    os.makedirs(deliver, exist_ok=True)
    body = f"""# 开工对照表（只认这一张）· {dest_name}

从已完成的「{src_name}」整份复制。A 面不改。签名已从本目录删掉。

```
项            状态   备注
包名          缺     不提供则沿用第一包：{app_id or "（第一包未读到，必须你给）"}
公司名称      缺     协议运营主体
公司地址      缺
应用名称      缺     桌面名 = 店详 = 首页标题
kGateUrl      缺     只密封本目录
kEntryUrl     缺
签名文件名称  缺     齐了才 keytool，文件放本目录 app/；不要用第一包那份
icon          缺     同时当 icon_logo（两份一样）
launch        缺

已生成（无需你补）
来源工程       {src_name}
本目录         {dest}
默认包名       {app_id or "缺"}
隐私公开页     将发 https://Lantern8688.github.io/{privacy_slug}.html（不覆盖第一包）
五图           沿用第一包  同一套应用做过图就不要再做
商店包         用户自打
```
"""
    open(os.path.join(deliver, "INTAKE.md"), "w", encoding="utf-8").write(body)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="Finished first-store project")
    ap.add_argument("--dest", help="Override copy path; default is <src>2 next to it")
    args = ap.parse_args()

    src = os.path.abspath(args.src)
    if not os.path.isdir(src):
        raise SystemExit(f"missing source {src}")

    parent = os.path.dirname(src)
    src_name = os.path.basename(src.rstrip(os.sep))
    dest = os.path.abspath(args.dest) if args.dest else os.path.join(parent, next_dir_name(src_name))
    dest_name = os.path.basename(dest.rstrip(os.sep))
    if os.path.exists(dest):
        raise SystemExit(f"dest already exists: {dest}")

    shutil.copytree(src, dest, ignore=ignore_copy)
    removed = strip_signing(dest)
    slug = next_slug(read_privacy_slug(src))
    app_id = frozen_app_id(src)
    write_intake(dest, src_name, dest_name, app_id, slug)

    print(f"src     {src}")
    print(f"dest    {dest}")
    print(f"appId   {app_id or '(unread — user must give 包名)'}")
    print(f"privacy https://Lantern8688.github.io/{slug}.html")
    if removed:
        print("stripped signing:")
        for rel in removed:
            print(f"  {rel}")
    else:
        print("stripped signing: (none found; copy has no keystore)")
    print("A-side left as-is. Do not edit the source project.")


if __name__ == "__main__":
    try:
        main()
    except OSError as e:
        sys.exit(str(e))
