#!/usr/bin/env python3
"""Write or patch assets/index.html and terms.txt from bundled JieCiXi templates."""
from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import date

SKILL_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LEGAL_DIR = os.path.join(SKILL_ROOT, "legal")


def read(path: str) -> str:
    return open(path, "r", encoding="utf-8").read()


def write(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


def pending(value: str) -> str:
    v = (value or "").strip()
    return v if v else "（待补充）"


def fill(text: str, mapping: dict[str, str]) -> str:
    for key, val in mapping.items():
        text = text.replace("{{" + key + "}}", val)
    leftover = sorted(set(re.findall(r"\{\{[A-Z_]+\}\}", text)))
    if leftover:
        raise SystemExit("unfilled placeholders: " + ", ".join(leftover))
    return text


def mapping_from_args(args: argparse.Namespace) -> dict[str, str]:
    today = args.date or date.today().isoformat()
    # 2026-12-24 → 2026年12月24日
    pretty = today
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", today)
    if m:
        pretty = f"{int(m.group(1))}年{int(m.group(2))}月{int(m.group(3))}日"
    return {
        "APP_NAME": pending(args.app_name),
        "COMPANY": pending(args.company),
        "ADDRESS": pending(args.address),
        "EMAIL": pending(args.email),
        "PHONE": pending(args.phone),
        "DATE": pretty,
        "TOOL_KIND": pending(args.tool_kind) if args.tool_kind else "单机动手工具",
        "FEATURES": args.features
        or "本品类工作台操作、方案或配方回看、本机消息、意见反馈。记录默认只保存在本机。",
        "LOCAL_ITEMS": args.local_items or "本机操作记录、收藏、方案备注",
        "PERMS_USE": args.perms_use or "台面功能不依赖上传，",
        "RIGHTS_EDIT": args.rights_edit or "可在台面继续调整，在方案或记录里改备注或删除，",
        "DISCLAIMER": args.disclaimer
        or "操作结果只供个人观察参考，不构成专业测量、鉴定或商业承诺。",
    }


def write_from_templates(project: str, mapping: dict[str, str]) -> None:
    assets = os.path.join(project, "app/src/main/assets")
    for name in ("index.html", "terms.txt"):
        src = os.path.join(LEGAL_DIR, name)
        if not os.path.isfile(src):
            raise SystemExit(f"missing bundled template {src}")
        dst = os.path.join(assets, name)
        write(dst, fill(read(src), mapping))
        print(f"wrote {dst}")


def detect_from_index(html: str) -> tuple[str | None, str | None, str | None]:
    app = None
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
    address = None
    m = re.search(r"注册地址：([^<\n]+)", html)
    if m:
        address = m.group(1).strip()
    return app, company, address


def replace_address(text: str, old: str | None, new: str) -> str:
    text = re.sub(r"(注册地址：)([^<\n]+)", rf"\g<1>{new}", text)
    text = re.sub(r"(办公地址：)([^<\n]+)", rf"\g<1>{new}", text)
    text = re.sub(r"注册地址（[^）]*）", f"注册地址（{new}）", text)
    text = re.sub(r"注册地址\([^)]*\)", f"注册地址（{new}）", text)
    if old and old != new and old in text:
        text = text.replace(old, new)
    return text


def patch_existing(path: str, app_old: str, app_new: str, co_old: str, co_new: str, addr_old: str | None, addr_new: str) -> None:
    text = read(path)
    if app_old and app_old != app_new:
        text = text.replace(app_old, app_new)
    if co_old and co_old != co_new:
        text = text.replace(co_old, co_new)
    text = replace_address(text, addr_old, addr_new)
    write(path, text)
    print(f"patched {path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--app-name", required=True)
    ap.add_argument("--company", default="")
    ap.add_argument("--address", default="")
    ap.add_argument("--email", default="")
    ap.add_argument("--phone", default="")
    ap.add_argument("--date", default="")
    ap.add_argument("--tool-kind", default="")
    ap.add_argument("--features", default="")
    ap.add_argument("--local-items", default="")
    ap.add_argument("--perms-use", default="")
    ap.add_argument("--rights-edit", default="")
    ap.add_argument("--disclaimer", default="")
    ap.add_argument("--from-template", action="store_true", help="Always rewrite from bundled legal/")
    ap.add_argument("--old-app-name", default="")
    ap.add_argument("--old-company", default="")
    ap.add_argument("--old-address", default="")
    args = ap.parse_args()

    root = os.path.abspath(args.project)
    index = os.path.join(root, "app/src/main/assets/index.html")
    terms = os.path.join(root, "app/src/main/assets/terms.txt")
    mapping = mapping_from_args(args)

    use_template = args.from_template or not os.path.isfile(index) or "{{APP_NAME}}" in (
        read(index) if os.path.isfile(index) else ""
    )
    if use_template or not os.path.isfile(terms):
        write_from_templates(root, mapping)
        return

    html = read(index)
    d_app, d_co, d_addr = detect_from_index(html)
    app_old = args.old_app_name or d_app
    co_old = args.old_company or d_co
    addr_old = args.old_address or d_addr
    if not app_old:
        write_from_templates(root, mapping)
        return
    patch_existing(index, app_old, args.app_name, co_old or "", args.company, addr_old, args.address)
    patch_existing(terms, app_old, args.app_name, co_old or "", args.company, addr_old, args.address)


if __name__ == "__main__":
    main()
