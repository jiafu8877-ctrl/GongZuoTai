#!/usr/bin/env python3
"""Pull / push / append the factory type ledger on GitHub.

Config (first match wins):
  1. env GITHUB_TOKEN + GITHUB_REPO (owner/repo)
  2. repo-root .github-remote.json  (gitignored)

Usage:
  python3 scripts/sync_ledger.py pull
  python3 scripts/sync_ledger.py push
  python3 scripts/sync_ledger.py status
  python3 scripts/sync_ledger.py connect --owner USER --repo REPO --token ghp_xxx
  python3 scripts/sync_ledger.py init-remote
  python3 scripts/sync_ledger.py append --json '{"desktop_name":"...","category":"..."}'
  python3 scripts/sync_ledger.py append --from-batch /path/to/batch-spec.yaml
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
LEDGER_PATH = ROOT / "ledger" / "apps.json"
REMOTE_PATH = ROOT / ".github-remote.json"
LEDGER_FILE = "ledger/apps.json"
TZ = timezone(timedelta(hours=8))

FORBIDDEN_GEOMETRY = {
    "scale_compare",
    "cross_section",
    "plan_view",
    "ray_trace",
    "fill_level",
    "time_orbit",
    "drag_compose",
}
FORBIDDEN_CATEGORY_NEEDLES = (
    "恐龙",
    "陶艺",
    "陶瓷",
    "露营",
    "帐篷",
    "光学",
    "透镜",
    "折射",
    "咖啡",
    "手冲",
    "行星",
    "轨道",
    "水族",
    "造景",
)


def die(msg: str, code: int = 1) -> None:
    sys.stderr.write(msg.rstrip() + "\n")
    sys.exit(code)


def now_iso() -> str:
    return datetime.now(TZ).replace(microsecond=0).isoformat()


def load_local() -> dict[str, Any]:
    if not LEDGER_PATH.exists():
        die(f"missing {LEDGER_PATH}")
    return json.loads(LEDGER_PATH.read_text(encoding="utf-8"))


def save_local(data: dict[str, Any]) -> None:
    data["updated_at"] = now_iso()
    LEDGER_PATH.parent.mkdir(parents=True, exist_ok=True)
    LEDGER_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def load_remote_cfg() -> dict[str, str]:
    env_token = os.environ.get("GITHUB_TOKEN", "").strip()
    env_repo = os.environ.get("GITHUB_REPO", "").strip()
    cfg: dict[str, str] = {}
    if REMOTE_PATH.exists():
        cfg = json.loads(REMOTE_PATH.read_text(encoding="utf-8"))
    if env_token:
        cfg["token"] = env_token
    if env_repo:
        if "/" not in env_repo:
            die("GITHUB_REPO must be owner/repo")
        owner, repo = env_repo.split("/", 1)
        cfg["owner"] = owner
        cfg["repo"] = repo
    cfg.setdefault("owner", "jiafu8877-ctrl")
    cfg.setdefault("repo", "GongZuoTai")
    cfg.setdefault("branch", "main")
    return cfg


def save_remote_cfg(cfg: dict[str, str]) -> None:
    REMOTE_PATH.write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def require_cfg() -> dict[str, str]:
    cfg = load_remote_cfg()
    missing = [k for k in ("owner", "repo", "token") if not cfg.get(k)]
    if missing:
        die(
            "GitHub 未连接。缺: "
            + ", ".join(missing)
            + "\n先跑: python3 scripts/sync_ledger.py connect --owner USER --repo REPO --token ghp_xxx"
        )
    return cfg


def api(cfg: dict[str, str], method: str, path: str, body: Any | None = None) -> Any:
    url = "https://api.github.com" + path
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("Authorization", "Bearer " + cfg["token"])
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "canvas-factory-ledger")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        die(f"GitHub API {method} {path} -> {e.code}\n{err}")
    except urllib.error.URLError as e:
        die(f"无法访问 GitHub: {e}")


def github_get_optional(cfg: dict[str, str], path: str) -> Any | None:
    url = "https://api.github.com" + path
    req = urllib.request.Request(url, method="GET")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("Authorization", "Bearer " + cfg["token"])
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "canvas-factory-ledger")
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        err = e.read().decode("utf-8", errors="replace")
        die(f"GitHub API GET {path} -> {e.code}\n{err}")
    except urllib.error.URLError as e:
        die(f"无法访问 GitHub: {e}")


def contents_path(cfg: dict[str, str]) -> str:
    return f"/repos/{cfg['owner']}/{cfg['repo']}/contents/{LEDGER_FILE}"


def pull(cfg: dict[str, str]) -> dict[str, Any]:
    info = github_get_optional(cfg, contents_path(cfg) + f"?ref={cfg.get('branch', 'main')}")
    if info is None:
        die("远程还没有 ledger/apps.json。先跑 init-remote。")
    raw = base64.b64decode(info["content"].replace("\n", "")).decode("utf-8")
    data = json.loads(raw)
    save_local(data)
    print(f"pulled {len(data.get('apps', []))} apps from {cfg['owner']}/{cfg['repo']}")
    return data


def push(cfg: dict[str, str], message: str) -> None:
    data = load_local()
    info = github_get_optional(cfg, contents_path(cfg) + f"?ref={cfg.get('branch', 'main')}")
    payload: dict[str, Any] = {
        "message": message,
        "content": base64.b64encode(
            (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        ).decode("ascii"),
        "branch": cfg.get("branch", "main"),
    }
    if info and info.get("sha"):
        payload["sha"] = info["sha"]
    api(cfg, "PUT", contents_path(cfg), payload)
    print(f"pushed {len(data.get('apps', []))} apps -> {cfg['owner']}/{cfg['repo']}")


def ensure_repo(cfg: dict[str, str]) -> None:
    info = github_get_optional(cfg, f"/repos/{cfg['owner']}/{cfg['repo']}")
    if info is not None:
        print(f"repo exists: {info.get('html_url')}")
        return
    created = api(
        cfg,
        "POST",
        "/user/repos",
        {
            "name": cfg["repo"],
            "private": True,
            "description": "Canvas factory type ledger (generated app categories)",
            "auto_init": True,
        },
    )
    print(f"created {created.get('html_url')}")


def occupied(data: dict[str, Any]) -> tuple[set[str], set[str]]:
    cats, geos = set(), set()
    for app in data.get("apps", []):
        if app.get("category"):
            cats.add(app["category"].strip())
        if app.get("geometry_class"):
            geos.add(app["geometry_class"].strip())
    geos |= set(data.get("forbidden_geometry") or []) | FORBIDDEN_GEOMETRY
    return cats, geos


def validate_entry(data: dict[str, Any], entry: dict[str, Any], *, is_original: bool = False) -> None:
    cat = (entry.get("category") or "").strip()
    geo = (entry.get("geometry_class") or "").strip()
    if not cat or not geo:
        die("append 需要 category 和 geometry_class")
    cats, geos = occupied(data)
    if cat in cats:
        die(f"品类已占用: {cat}")
    if geo in geos:
        die(f"几何课已占用: {geo}")
    if not is_original:
        if geo in FORBIDDEN_GEOMETRY:
            die(f"几何课属于原机七课，禁止再用: {geo}")
        for needle in FORBIDDEN_CATEGORY_NEEDLES:
            if needle in cat:
                die(f"品类近义原机七包，禁止: {cat} （命中「{needle}」）")
    ia = entry.get("ia") or "workbench_5"
    batch = entry.get("batch_id") or ""
    siblings = [a for a in data.get("apps", []) if a.get("batch_id") == batch]
    if ia == "workbench_5":
        n5 = 1 + sum(1 for a in siblings if a.get("ia") == "workbench_5")
        if n5 > 2:
            die(f"批次 {batch} 的 workbench_5 将超过 2")
    tools = entry.get("tools") or []
    if len(tools) != 3:
        die("必须恰好 3 个工具 Chip")


def normalize_entry(raw: dict[str, Any]) -> dict[str, Any]:
    batch = (raw.get("batch_id") or "adhoc").strip()
    slot = (raw.get("slot") or "A").strip()
    desktop = (raw.get("desktop_name") or raw.get("home_title") or "").strip()
    home = (raw.get("home_title") or desktop).strip()
    return {
        "id": raw.get("id") or f"{batch}-{slot}",
        "batch_id": batch,
        "slot": slot,
        "desktop_name": desktop,
        "home_title": home,
        "category": (raw.get("category") or "").strip(),
        "geometry_class": (raw.get("geometry_class") or "").strip(),
        "ia": raw.get("ia") or "workbench_5",
        "tools": list(raw.get("tools") or []),
        "accent": raw.get("accent") or "",
        "theme": raw.get("theme") or "",
        "status": raw.get("status") or "generated",
        "generated_at": raw.get("generated_at") or now_iso()[:10],
        "submit_week": raw.get("submit_week"),
        "application_id": raw.get("application_id") or "",
        "note": raw.get("note") or "",
    }


def append_entry(entry: dict[str, Any], *, push_remote: bool) -> None:
    data = load_local()
    norm = normalize_entry(entry)
    validate_entry(data, norm, is_original=norm["status"] == "original_machine")
    data.setdefault("apps", []).append(norm)
    save_local(data)
    print(f"appended {norm['id']}  {norm['category']} / {norm['geometry_class']} / {norm['ia']}")
    if push_remote:
        cfg = require_cfg()
        push(cfg, f"ledger: add {norm['category']} ({norm['id']})")


def parse_batch_yaml(path: Path) -> list[dict[str, Any]]:
    """Minimal YAML reader for this repo's batch-spec.yaml slots."""
    text = path.read_text(encoding="utf-8")
    batch_id = ""
    m = re.search(r"^batch_id:\s*[\"']?([^\"'\n#]+)", text, re.M)
    if m:
        batch_id = m.group(1).strip()
    chunks = re.split(r"\n  - id:", text)
    entries: list[dict[str, Any]] = []
    for i, chunk in enumerate(chunks[1:], 1):
        slot = chunk.split("\n", 1)[0].strip().strip("\"'")
        body = chunk if "\n" not in chunk else chunk.split("\n", 1)[1]

        def field(name: str) -> str:
            mm = re.search(rf"^\s*{name}:\s*[\"']?([^\"'\n#]*)", body, re.M)
            return (mm.group(1) if mm else "").strip()

        tools_raw = re.search(r"tools:\s*\[([^\]]*)\]", body)
        tools: list[str] = []
        if tools_raw:
            tools = [t.strip().strip("\"'") for t in tools_raw.group(1).split(",") if t.strip()]
        desktop = field("desktop_name")
        category = field("category")
        geo = field("geometry_class")
        if not desktop and not category:
            continue
        entries.append(
            {
                "batch_id": batch_id or path.stem,
                "slot": slot or chr(64 + i),
                "desktop_name": desktop,
                "home_title": field("home_title") or desktop,
                "category": category,
                "geometry_class": geo,
                "ia": field("ia") or "workbench_5",
                "tools": tools,
                "accent": field("accent"),
                "theme": field("theme"),
                "submit_week": field("submit_week"),
                "application_id": field("application_id"),
                "status": "generated",
            }
        )
    if not entries:
        die(f"没从 {path} 读到有效 slot（需要 desktop_name 和 category）")
    return entries


def cmd_status(_: argparse.Namespace) -> None:
    data = load_local()
    apps = data.get("apps", [])
    cats, geos = occupied(data)
    print(f"local apps: {len(apps)}")
    print("categories:")
    for c in sorted(cats):
        print(f"  - {c}")
    print("geometry:")
    for g in sorted(geos):
        print(f"  - {g}")
    cfg = load_remote_cfg()
    if cfg.get("owner") and cfg.get("repo"):
        print(f"remote: {cfg['owner']}/{cfg['repo']}  token={'yes' if cfg.get('token') else 'no'}")
    else:
        print("remote: not connected")


def cmd_connect(args: argparse.Namespace) -> None:
    cfg = load_remote_cfg()
    cfg["owner"] = args.owner
    cfg["repo"] = args.repo
    cfg["token"] = args.token
    cfg["branch"] = args.branch or "main"
    save_remote_cfg(cfg)
    me = api(cfg, "GET", "/user")
    print(f"connected as {me.get('login')} -> {cfg['owner']}/{cfg['repo']}")


def cmd_init_remote(_: argparse.Namespace) -> None:
    cfg = require_cfg()
    ensure_repo(cfg)
    load_local()
    push(cfg, "ledger: initialize type ledger")


def cmd_pull(_: argparse.Namespace) -> None:
    pull(require_cfg())


def cmd_push(_: argparse.Namespace) -> None:
    push(require_cfg(), "ledger: sync from workbench")


def cmd_append(args: argparse.Namespace) -> None:
    if args.from_batch:
        items = parse_batch_yaml(Path(args.from_batch))
        for item in items:
            append_entry(item, push_remote=False)
        if not args.local_only:
            push(require_cfg(), f"ledger: batch {items[0]['batch_id']}")
        return
    if not args.json:
        die("append 需要 --json 或 --from-batch")
    entry = json.loads(args.json)
    append_entry(entry, push_remote=not args.local_only)


def main() -> None:
    p = argparse.ArgumentParser(description="Canvas factory GitHub ledger")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    c = sub.add_parser("connect")
    c.add_argument("--owner", required=True)
    c.add_argument("--repo", required=True)
    c.add_argument("--token", required=True)
    c.add_argument("--branch", default="main")
    sub.add_parser("init-remote")
    sub.add_parser("pull")
    sub.add_parser("push")
    a = sub.add_parser("append")
    a.add_argument("--json")
    a.add_argument("--from-batch")
    a.add_argument("--local-only", action="store_true")
    args = p.parse_args()
    {
        "status": cmd_status,
        "connect": cmd_connect,
        "init-remote": cmd_init_remote,
        "pull": cmd_pull,
        "push": cmd_push,
        "append": cmd_append,
    }[args.cmd](args)


if __name__ == "__main__":
    main()
