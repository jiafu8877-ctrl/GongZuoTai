#!/usr/bin/env python3
"""Replace app name / company / address in assets/index.html and terms.txt."""
from __future__ import annotations

import argparse
import os
import re
import sys


def read(path: str) -> str:
    return open(path, "r", encoding="utf-8").read()


def write(path: str, text: str) -> None:
    open(path, "w", encoding="utf-8").write(text)


def detect_from_index(html: str) -> tuple[str | None, str | None, str | None]:
    app = None
    m = re.search(r"本应用\(([^)]+)\)", html)
    if m:
        app = m.group(1).strip()
    if not app:
        m = re.search(r"^<p>([^\n(<(]+)\(以及下文提到的", html, re.M)
        if m:
            app = m.group(1).strip()
    if not app:
        m = re.search(r"<p>([^<(]+)\(以及下文提到的", html)
        if m:
            app = m.group(1).strip()

    company = None
    m = re.search(r"公司名称：([^<\n]+)", html)
    if m:
        company = m.group(1).strip()
    if not company:
        m = re.search(r"是由\s*([^\s<]+(?:\s+[^\s<]+)*?)\s*提供", html)
        if m:
            company = m.group(1).strip()

    address = None
    m = re.search(r"注册地址：([^<\n]+)", html)
    if m:
        address = m.group(1).strip()
    return app, company, address


def replace_app(text: str, old: str, new: str) -> str:
    if not old or old == new:
        return text
    return text.replace(old, new)


def replace_company(text: str, old: str, new: str) -> str:
    if not old or old == new:
        return text
    return text.replace(old, new)


def replace_address(text: str, old: str | None, new: str) -> str:
    # Footer lines
    text = re.sub(r"(注册地址：)([^<\n]+)", rf"\g<1>{new}", text)
    text = re.sub(r"(办公地址：)([^<\n]+)", rf"\g<1>{new}", text)
    # 「注册地址（旧址）」 / 注册地址（旧址)
    text = re.sub(r"注册地址（[^）]*）", f"注册地址（{new}）", text)
    text = re.sub(r"注册地址\([^)]*\)", f"注册地址（{new}）", text)
    if old and old != new and old in text:
        text = text.replace(old, new)
    return text


def patch_file(path: str, app_old: str, app_new: str, co_old: str, co_new: str, addr_old: str | None, addr_new: str) -> None:
    text = read(path)
    text = replace_app(text, app_old, app_new)
    text = replace_company(text, co_old, co_new)
    text = replace_address(text, addr_old, addr_new)
    write(path, text)
    print(f"patched {path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--app-name", required=True)
    ap.add_argument("--company", required=True)
    ap.add_argument("--address", required=True)
    ap.add_argument("--old-app-name", default="")
    ap.add_argument("--old-company", default="")
    ap.add_argument("--old-address", default="")
    args = ap.parse_args()

    root = os.path.abspath(args.project)
    index = os.path.join(root, "app/src/main/assets/index.html")
    terms = os.path.join(root, "app/src/main/assets/terms.txt")
    for p in (index, terms):
        if not os.path.isfile(p):
            raise SystemExit(f"missing {p}")

    html = read(index)
    d_app, d_co, d_addr = detect_from_index(html)
    app_old = args.old_app_name or d_app
    co_old = args.old_company or d_co
    addr_old = args.old_address or d_addr
    if not app_old:
        raise SystemExit("cannot detect old app name; pass --old-app-name")
    if not co_old:
        raise SystemExit("cannot detect old company; pass --old-company")

    print(f"old app={app_old!r} -> {args.app_name!r}")
    print(f"old company={co_old!r} -> {args.company!r}")
    print(f"old address={addr_old!r} -> {args.address!r}")

    patch_file(index, app_old, args.app_name, co_old, args.company, addr_old, args.address)
    patch_file(terms, app_old, args.app_name, co_old, args.company, addr_old, args.address)

    # quick residual check
    for p in (index, terms):
        t = read(p)
        for label, old in (("app", app_old), ("company", co_old)):
            if old and old != args.app_name and old != args.company and old in t:
                # address may substring-match; only warn on app/company
                if label == "app" and old in t:
                    print(f"WARN residual old {label} in {p}", file=sys.stderr)
                if label == "company" and old in t:
                    print(f"WARN residual old {label} in {p}", file=sys.stderr)


if __name__ == "__main__":
    main()
