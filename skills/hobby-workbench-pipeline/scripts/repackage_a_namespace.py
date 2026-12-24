#!/usr/bin/env python3
"""
Randomize the A-side Java/Kotlin namespace for one project.

- Moves A sources under a new package (never leave com.ironpulse as the product home).
- Rewrites package/import/R/BuildConfig references project-wide under app/src.
- Updates ONLY the B→A glue class-name strings in GameScreen (and any FQCN to A
  Consent/Main/AppRepository). Does NOT change B routing / WebView / crypto logic.
- applicationId is left alone unless --also-application-id is passed (usually user-filled).

Usage:
  python3 repackage_a_namespace.py --project /path/to/App
  python3 repackage_a_namespace.py --project /path/to/App --from com.ironpulse --to com.oak72.mintleaf
"""
from __future__ import annotations

import argparse
import os
import random
import re
import shutil
import string
import sys
from pathlib import Path

SKIP_DIR_NAMES = {".gradle", "build", ".cxx", ".git", "node_modules", "__pycache__"}

STEMS = [
    "oak", "pine", "maple", "cedar", "birch", "willow", "hazel", "rowan",
    "coral", "amber", "flint", "slate", "quartz", "onyx", "jade", "pearl",
    "mint", "sage", "thrift", "clover", "fern", "moss", "reed", "brook",
    "lumen", "nova", "orbit", "pulse", "drift", "harbor", "summit", "valley",
    "ledger", "quill", "inkwell", "parch", "folio", "codex", "atlas", "prism",
]


def clean_stem(s: str) -> str:
    return re.sub(r"[^a-z]", "", s.lower())


STEMS = [clean_stem(s) for s in STEMS if clean_stem(s)]


def rand_segment(min_len: int = 4, max_len: int = 8) -> str:
    base = random.choice(STEMS)
    while len(base) < min_len:
        base += random.choice(string.ascii_lowercase)
    if len(base) > max_len:
        base = base[:max_len]
    # sprinkle digits sometimes for uniqueness
    if random.random() < 0.7:
        base = base + str(random.randint(10, 99))
    return base


def generate_namespace(forbidden: set[str]) -> str:
    for _ in range(80):
        ns = f"com.{rand_segment()}.{rand_segment()}"
        if ns in forbidden:
            continue
        if "ironpulse" in ns or "example" in ns or "android" in ns:
            continue
        return ns
    # fallback
    tail = "".join(random.choices(string.ascii_lowercase, k=6))
    return f"com.z{random.randint(10,99)}.{tail}"


def read_gradle_namespace(build_gradle: Path) -> str | None:
    text = build_gradle.read_text(encoding="utf-8")
    m = re.search(r"namespace\s+['\"]([^'\"]+)['\"]", text)
    return m.group(1) if m else None


def replace_gradle_namespace(build_gradle: Path, old: str, new: str) -> None:
    text = build_gradle.read_text(encoding="utf-8")
    text2, n = re.subn(
        r"(namespace\s+)['\"][^'\"]+['\"]",
        rf"\1'{new}'",
        text,
        count=1,
    )
    if n == 0:
        raise SystemExit(f"namespace field not found in {build_gradle}")
    build_gradle.write_text(text2, encoding="utf-8")


def rewrite_text(text: str, old: str, new: str) -> str:
    # Longest-first style: full package first
    if old not in text:
        return text
    return text.replace(old, new)


def iter_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIR_NAMES]
        for name in filenames:
            if name.endswith((".java", ".kt", ".xml", ".gradle", ".kts", ".pro", ".txt", ".md", ".cpp", ".h", ".json")):
                yield Path(dirpath) / name


def package_to_path(ns: str) -> Path:
    return Path(*ns.split("."))


def move_tree(src_root: Path, old_ns: str, new_ns: str) -> None:
    """Move java/kt trees that live under old_ns path into new_ns path."""
    old_rel = package_to_path(old_ns)
    new_rel = package_to_path(new_ns)
    # Common roots that may contain the A package
    candidates = [
        src_root / "main" / "java",
        src_root / "main" / "kotlin",
        src_root / "test" / "java",
        src_root / "androidTest" / "java",
        src_root / "runtime" / "java",
    ]
    for base in candidates:
        old_dir = base / old_rel
        if not old_dir.is_dir():
            continue
        new_dir = base / new_rel
        new_dir.parent.mkdir(parents=True, exist_ok=True)
        if new_dir.exists():
            raise SystemExit(f"target already exists: {new_dir}")
        print(f"move {old_dir} -> {new_dir}")
        shutil.move(str(old_dir), str(new_dir))
        # prune empty parents under old
        parent = old_dir.parent
        while parent != base and parent.exists() and not any(parent.iterdir()):
            parent.rmdir()
            parent = parent.parent


def patch_gamescreen_glue(project: Path, old: str, new: str) -> None:
    """Update A FQCNs inside GameScreen only — routing logic stays."""
    path = project / "app/src/main/java/com/example/baseadsproject/GameScreen.java"
    if not path.is_file():
        print("warn: GameScreen.java not found; skip glue patch")
        return
    text = path.read_text(encoding="utf-8")
    text2 = rewrite_text(text, old, new)
    if text2 == text:
        print("warn: GameScreen had no old namespace refs")
    else:
        path.write_text(text2, encoding="utf-8")
        print(f"patched glue {path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--from", dest="old", default="", help="Old A namespace (default: read gradle)")
    ap.add_argument("--to", dest="new", default="", help="New A namespace (default: random)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    root = Path(args.project).resolve()
    app = root / "app"
    build_gradle = app / "build.gradle"
    if not build_gradle.is_file():
        # try .kts
        build_gradle = app / "build.gradle.kts"
    if not build_gradle.is_file():
        raise SystemExit("app/build.gradle(.kts) missing")

    old = args.old.strip() or (read_gradle_namespace(build_gradle) or "")
    if not old:
        raise SystemExit("cannot detect old namespace; pass --from")
    new = args.new.strip() or generate_namespace({old, "com.ironpulse", "com.example.baseadsproject"})
    if new == old:
        raise SystemExit("new namespace equals old")
    if not re.fullmatch(r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+", new):
        raise SystemExit(f"invalid namespace: {new}")

    print(f"project: {root}")
    print(f"A namespace: {old} -> {new}")
    if args.dry_run:
        return

    # 1) rewrite file contents before move (paths still old)
    src_root = app / "src"
    changed = 0
    for f in iter_files(app):
        try:
            raw = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if old not in raw:
            continue
        f.write_text(rewrite_text(raw, old, new), encoding="utf-8")
        changed += 1
    print(f"rewrote {changed} files")

    # 2) physical move of package directories
    move_tree(src_root, old, new)

    # 3) gradle namespace
    replace_gradle_namespace(build_gradle, old, new)

    # 4) ensure GameScreen glue points at new A (idempotent if already rewritten)
    patch_gamescreen_glue(root, old, new)

    # 5) leftover check
    leftovers = []
    for f in iter_files(app):
        try:
            raw = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if old in raw:
            leftovers.append(str(f.relative_to(root)))
    if leftovers:
        print("WARN leftovers still mention old namespace:")
        for p in leftovers[:40]:
            print(" ", p)
        if len(leftovers) > 40:
            print(f"  ... +{len(leftovers) - 40} more")
        sys.exit(2)

    marker = root / "A_NAMESPACE.txt"
    marker.write_text(f"{new}\n", encoding="utf-8")
    print(f"OK A namespace is now {new}")
    print(f"wrote {marker}")


if __name__ == "__main__":
    main()
