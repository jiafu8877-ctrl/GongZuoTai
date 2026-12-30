#!/usr/bin/env python3
"""Publish this app's privacy policy to Lantern8688.github.io/{pinyin}.html.

Filename = 应用名拼音首字母，如 认彩虹 → rch.html
→ https://Lantern8688.github.io/rch.html

Collision: rch.html 已占用则 rch2.html（与 wuai2 同规则）。
Push 需要对该仓库的写权限。
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

PAGES_BASE = "https://Lantern8688.github.io"
PAGES_REPO = "https://github.com/Lantern8688/Lantern8688.github.io.git"
PAGES_REPO_SSH = "git@github.com:Lantern8688/Lantern8688.github.io.git"

WRAPPER_HEAD = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>隐私政策</title>
<style>
  body { font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", sans-serif; color: #1C2433; line-height: 1.7; padding: 12px 16px 28px; margin: 0; font-size: 14px; }
  h1 { font-size: 20px; margin: 4px 0 8px; }
  h2 { font-size: 16px; margin: 18px 0 8px; color: #162440; }
  p, li { margin: 6px 0; }
  ul { padding-left: 20px; }
  table { width: 100%; border-collapse: collapse; margin: 10px 0; font-size: 13px; }
  td, th { border: 1px solid #CBD5E1; padding: 6px 8px; vertical-align: top; }
  th { background: #F1F5F9; text-align: left; }
</style>
</head>
<body>
"""

WRAPPER_TAIL = "\n</body>\n</html>\n"

# GB2312 区间首字母（常用）
_GB_RANGES = (
    (0xB0A1, 0xB0C4, "a"),
    (0xB0C5, 0xB2C0, "b"),
    (0xB2C1, 0xB4ED, "c"),
    (0xB4EE, 0xB6E9, "d"),
    (0xB6EA, 0xB7A1, "e"),
    (0xB7A2, 0xB8C0, "f"),
    (0xB8C1, 0xB9FD, "g"),
    (0xB9FE, 0xBBF6, "h"),
    (0xBBF7, 0xBFA5, "j"),
    (0xBFA6, 0xC0AB, "k"),
    (0xC0AC, 0xC2E7, "l"),
    (0xC2E8, 0xC4C2, "m"),
    (0xC4C3, 0xC5B5, "n"),
    (0xC5B6, 0xC5BD, "o"),
    (0xC5BE, 0xC6D9, "p"),
    (0xC6DA, 0xC8BA, "q"),
    (0xC8BB, 0xC8F5, "r"),
    (0xC8F6, 0xCBF9, "s"),
    (0xCBFA, 0xCDD9, "t"),
    (0xCDDA, 0xCEF3, "w"),
    (0xCEF4, 0xD1B8, "x"),
    (0xD1B9, 0xD4D0, "y"),
    (0xD4D1, 0xD7F9, "z"),
)

# 区间表对多音/生僻字会偏，应用名常见字钉死
_FIX = {
    "认": "r", "彩": "c", "虹": "h",
    "工": "g", "作": "z", "台": "t",
    "造": "z", "景": "j",
    "星": "x", "空": "k", "记": "j",
}


def han_initial(ch: str) -> str:
    if ch in _FIX:
        return _FIX[ch]
    if ("A" <= ch <= "Z") or ("a" <= ch <= "z"):
        return ch.lower()
    if "0" <= ch <= "9":
        return ch
    if not ("\u4e00" <= ch <= "\u9fff"):
        return ""
    try:
        raw = ch.encode("gb2312")
    except UnicodeEncodeError:
        return "x"
    if len(raw) != 2:
        return "x"
    code = (raw[0] << 8) + raw[1]
    for lo, hi, letter in _GB_RANGES:
        if lo <= code <= hi:
            return letter
    return "x"


def pinyin_abbrev(name: str) -> str:
    letters = "".join(han_initial(c) for c in name.strip())
    letters = re.sub(r"[^a-z0-9]", "", letters.lower())
    return letters or "app"


def extract_body(html: str) -> str:
    m = re.search(r"<body[^>]*>(.*)</body>", html, re.S | re.I)
    if not m:
        raise SystemExit("assets/index.html 没有 <body>")
    return m.group(1).strip()


def wrap_page(body: str) -> str:
    return WRAPPER_HEAD + body + WRAPPER_TAIL


def url_exists(url: str) -> bool:
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return 200 <= resp.status < 400
    except urllib.error.HTTPError as e:
        return e.code != 404
    except Exception:
        return False


def pick_slug(abbrev: str) -> str:
    slug = abbrev
    n = 2
    while url_exists(f"{PAGES_BASE}/{slug}.html"):
        slug = f"{abbrev}{n}"
        n += 1
        if n > 30:
            raise SystemExit(f"too many collisions for {abbrev}")
    return slug


def git(cwd: str, *args: str) -> None:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    subprocess.check_call(["git", *args], cwd=cwd, env=env)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--app-name", required=True)
    ap.add_argument(
        "--slug",
        help="强制文件名（不含 .html）。提其他平台时第一包 xxxx.html → 这里传 xxxx2。",
    )
    ap.add_argument("--push", action="store_true", help="clone Pages 仓并提交")
    args = ap.parse_args()

    root = os.path.abspath(args.project)
    src = os.path.join(root, "app/src/main/assets/index.html")
    if not os.path.isfile(src):
        raise SystemExit(f"missing {src}")

    abbrev = pinyin_abbrev(args.app_name)
    if args.slug:
        slug = args.slug.strip()
        if slug.lower().endswith(".html"):
            slug = slug[: -len(".html")]
        if url_exists(f"{PAGES_BASE}/{slug}.html"):
            raise SystemExit(
                f"{PAGES_BASE}/{slug}.html 已占用，禁止覆盖。换 {slug} 的下一个序号。"
            )
    else:
        slug = pick_slug(abbrev)
    html = wrap_page(extract_body(open(src, encoding="utf-8").read()))

    out_dir = os.path.join(root, "DELIVER")
    os.makedirs(out_dir, exist_ok=True)
    local = os.path.join(out_dir, f"{slug}.html")
    open(local, "w", encoding="utf-8").write(html)
    public = f"{PAGES_BASE}/{slug}.html"
    print(f"abbrev  {abbrev}")
    print(f"file    {slug}.html")
    print(f"local   {local}")
    print(f"public  {public}")

    note = os.path.join(out_dir, "privacy-url.txt")
    open(note, "w", encoding="utf-8").write(public + "\n")

    if not args.push:
        print("skip push (pass --push after write access is granted)")
        return

    tmp = tempfile.mkdtemp(prefix="pages-")
    try:
        try:
            git(tmp, "clone", "--depth", "1", PAGES_REPO, "repo")
        except subprocess.CalledProcessError:
            git(tmp, "clone", "--depth", "1", PAGES_REPO_SSH, "repo")
        repo = os.path.join(tmp, "repo")
        dest = os.path.join(repo, f"{slug}.html")
        shutil.copy2(local, dest)
        git(repo, "add", f"{slug}.html")
        git(repo, "status", "--porcelain")
        git(
            repo,
            "commit",
            "-m",
            f"Add privacy policy {slug}.html ({args.app_name})",
        )
        try:
            git(repo, "push", "origin", "HEAD")
        except subprocess.CalledProcessError:
            git(repo, "remote", "set-url", "origin", PAGES_REPO_SSH)
            git(repo, "push", "origin", "HEAD")
        print(f"pushed {public}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        sys.exit(e.returncode)
