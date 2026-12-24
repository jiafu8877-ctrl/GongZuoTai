#!/usr/bin/env python3
"""Copy user icon (and icon_logo=same) plus launch into all mipmap densities."""
from __future__ import annotations

import argparse
import os
import shutil

DENSITIES = ("mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi")


def copy_into(src: str, project: str, name: str) -> None:
    if not os.path.isfile(src):
        raise SystemExit(f"missing image: {src}")
    root = os.path.abspath(project)
    if not os.path.isdir(root):
        raise SystemExit(f"project not found: {root}")
    for d in DENSITIES:
        dest_dir = os.path.join(project, "app/src/main/res", f"mipmap-{d}")
        os.makedirs(dest_dir, exist_ok=True)
        ext = os.path.splitext(src)[1] or ".png"
        dest = os.path.join(dest_dir, name + ext)
        shutil.copy2(src, dest)
        print(f"copied {dest}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--icon", help="Used for both icon and icon_logo")
    ap.add_argument("--launch")
    args = ap.parse_args()
    root = os.path.abspath(args.project)
    if args.icon:
        copy_into(args.icon, root, "icon")
        copy_into(args.icon, root, "icon_logo")
    if args.launch:
        copy_into(args.launch, root, "launch")


if __name__ == "__main__":
    main()
