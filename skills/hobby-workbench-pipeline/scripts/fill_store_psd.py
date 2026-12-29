#!/usr/bin/env python3
"""Fill store qualification PSDs with doc_psd_replacer and save images to Downloads.

Discovers the tool at $DOC_PSD_REPLACER, else $HOME/Downloads/doc_psd_replacer.
Uses 我的PSD模版, the tool's comma fill order, incremental replace, and the same
save path as 「存当前图」 (轻量高清). Does not write back into the user's template library.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any


PLATFORM_TEMPLATES = {
    "vivo": [
        ("软著-通用模版", "软著vivo"),
        ("2023_5_17VIVO授权书模板", "vivo授权书"),
        ("单机承诺函模板vivo", "承诺函vivo"),
    ],
    "xiaomi": [
        ("软著-通用模版", "软著小米"),
        ("授权书小米", "小米授权书"),
        ("单机承诺函_小米", "承诺函小米"),
    ],
}

# Human prompts keyed by (template name, card index starting at 1).
# Live card titles still come from the tool; these only explain what to type.
PROMPTS: dict[tuple[str, int], str] = {
    ("软著-通用模版", 1): "软著证书上的软件名称。只填名称本身，例如 测试测试软件。前面的「软  件 名  称：」和中间空格由工作流按模板原样保留。",
    ("软著-通用模版", 2): "软著证书上的简称。只填简称内容，例如 测试。方括号和「简称：」由工作流按模板原样保留。",
    ("软著-通用模版", 3): "软著证书上的著作权人。只填公司全称，例如 测试科技发展有限公司。前面的「著  作 权  人：」和中间空格由工作流按模板原样保留。",
    ("软著-通用模版", 4): "软著证书上的开发完成日期。只填日期本身，例如 2022年03月31日。",
    ("软著-通用模版", 5): "软著证书上的首次发表日期。只填日期本身。",
    ("软著-通用模版", 6): "软著证书右下角的登记日期。只填日期本身。",
    ("软著-通用模版", 7): "软著证书上的登记号。只填登记号本身，例如 2019SR0429798。前面的「登   记   号：」和中间空格由工作流按模板原样保留。",
    ("2023_5_17VIVO授权书模板", 1): "vivo 授权书上的授权方公司全称。正文、授权方签字盖章、授权方印章会一起改。",
    ("2023_5_17VIVO授权书模板", 2): "vivo 授权书上的被授权方公司全称。正文、被授权方盖章、被授权方印章会一起改。",
    ("2023_5_17VIVO授权书模板", 3): "vivo 授权书里的应用名称。",
    ("2023_5_17VIVO授权书模板", 4): "vivo 授权书的开始日期 / 落款日期。同一天出现的几处会一起改。",
    ("2023_5_17VIVO授权书模板", 5): "vivo 授权书的合作结束日期。",
    ("2023_5_17VIVO授权书模板", 6): "vivo 授权书里的软件著作权登记号。",
    ("单机承诺函模板vivo", 1): "vivo 单机承诺函的公司全称。正文和公章文字会一起改。",
    ("单机承诺函模板vivo", 2): "vivo 单机承诺函里的应用名称。工具卡片名可能仍显示上次的自定义查找，填的是应用名。",
    ("单机承诺函模板vivo", 3): "vivo 单机承诺函里的应用包名。",
    ("单机承诺函模板vivo", 4): "vivo 单机承诺函的落款日期。",
    ("授权书小米", 1): "小米授权书开头「致××（被授权公司）」里的被授权公司全称。",
    ("授权书小米", 2): "小米授权书里的应用名称。",
    ("授权书小米", 3): "小米授权书里的软件著作权登记号。",
    ("授权书小米", 4): "小米授权书的授权开始日期。签发日期同一天，会一起改。",
    ("授权书小米", 5): "小米授权书的授权结束日期。",
    ("授权书小米", 6): "小米授权书落款的授权方公司全称。公章文字会一起改。",
    ("单机承诺函_小米", 1): "小米单机承诺函正文里的公司全称。",
    ("单机承诺函_小米", 2): "小米单机承诺函里的应用名称。",
    ("单机承诺函_小米", 3): "小米单机承诺函里的应用包名。",
    ("单机承诺函_小米", 4): "小米单机承诺函公章上的公司全称。",
    ("单机承诺函_小米", 5): "小米单机承诺函的落款日期。",
}


def find_tool_root() -> Path:
    env = os.environ.get("DOC_PSD_REPLACER", "").strip()
    candidates = []
    if env:
        candidates.append(Path(env).expanduser())
    candidates.append(Path.home() / "Downloads" / "doc_psd_replacer")
    for path in candidates:
        if (path / "desktop_app.py").is_file() and (path / "saved_psd_templates" / "index.json").is_file():
            return path.resolve()
    raise SystemExit(
        "找不到 doc_psd_replacer。把它放在 $HOME/Downloads/doc_psd_replacer，"
        "或设置环境变量 DOC_PSD_REPLACER。"
    )


def tool_python(tool_root: Path) -> Path:
    venv_py = tool_root / ".venv" / "bin" / "python"
    if venv_py.is_file():
        return venv_py
    return Path(sys.executable)


def reexec_in_tool_venv(tool_root: Path) -> None:
    venv_root = (tool_root / ".venv").resolve()
    if Path(sys.prefix).resolve() == venv_root:
        return
    py = tool_python(tool_root)
    if not py.is_file():
        raise SystemExit(f"doc_psd_replacer 缺少虚拟环境：{venv_root}")
    os.execv(str(py), [str(py), str(Path(__file__).resolve()), *sys.argv[1:]])


def copy_library(tool_root: Path, work: Path) -> tuple[Path, Path]:
    src_tpl = tool_root / "saved_psd_templates"
    dst_tpl = work / "saved_psd_templates"
    shutil.copytree(src_tpl, dst_tpl)
    src_mem = tool_root / "template_memory.json"
    dst_mem = work / "template_memory.json"
    if src_mem.is_file():
        shutil.copy2(src_mem, dst_mem)
    else:
        dst_mem.write_text("{}", encoding="utf-8")
    return dst_tpl, dst_mem


def prompt_for(template_name: str, index: int, title: str, current: str) -> str:
    base = PROMPTS.get((template_name, index))
    if base:
        return base
    return f"工具卡片「{title}」。按当前模板这一格的写法填写。当前值：{current}"


def _colon_prefix(current: str) -> str | None:
    idx = current.find("：")
    if idx < 0:
        idx = current.find(":")
    if idx < 0:
        return None
    end = idx + 1
    while end < len(current) and current[end] == " ":
        end += 1
    return current[:end]


def wrap_ruanzhu_value(index: int, current: str, user_value: str) -> str:
    """Keep 软著 label text and inner spaces; user only supplies the content."""
    raw = user_value
    if raw == "":
        return raw
    if index == 1:
        prefix = _colon_prefix(current) or "软  件 名  称： "
        if raw.startswith(prefix) or raw.startswith("软") and "称" in raw[:12]:
            return raw
        return prefix + raw
    if index == 2:
        if raw.startswith("[") and raw.endswith("]"):
            return raw
        prefix = "[简称："
        suffix = "]"
        if current.startswith("[") and "：" in current and current.endswith("]"):
            colon = current.find("：")
            prefix = current[: colon + 1]
            suffix = "]"
        return prefix + raw + suffix
    if index == 3:
        prefix = _colon_prefix(current) or "著  作 权  人： "
        if raw.startswith(prefix) or (raw.startswith("著") and "人" in raw[:12]):
            return raw
        return prefix + raw
    if index == 7:
        prefix = _colon_prefix(current) or "登   记   号： "
        if raw.startswith(prefix) or (raw.startswith("登") and "号" in raw[:12]):
            return raw
        return prefix + raw
    return raw


def wrap_ruanzhu_line(cards: list[dict[str, Any]], comma_line: str) -> str:
    from core.template_library import parse_comma_bulk_values

    values = parse_comma_bulk_values(comma_line)
    wrapped = []
    for i, value in enumerate(values):
        card = cards[i] if i < len(cards) else None
        if card is None:
            wrapped.append(value)
            continue
        wrapped.append(wrap_ruanzhu_value(card["n"], card["current"], value))
    return "，".join(wrapped)


class ToolSession:
    def __init__(self, tool_root: Path, work: Path):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        sys.path.insert(0, str(tool_root))
        from PySide6.QtWidgets import QApplication
        import desktop_app
        from core.session_manager import SessionManager
        from core.memory_store import TemplateMemoryStore

        self.qt_app = QApplication.instance() or QApplication([])
        self.desktop_app = desktop_app
        tpl_dir, mem_path = copy_library(tool_root, work)
        self.mgr = SessionManager(
            base_dir=str(work / "sessions"),
            templates_dir=str(tpl_dir),
            builtin_templates_dir=str(tool_root / "builtin_templates"),
        )
        self.mem = TemplateMemoryStore(
            store_path=str(mem_path),
            builtin_memory_path=str(tool_root / "builtin_templates" / "builtin_memory.json"),
        )
        self.win = desktop_app.MainWindow(
            manager=self.mgr,
            memory_store=self.mem,
            auto_popup_batch=False,
        )
        self.templates = {t.name: t for t in self.mgr.template_library.list_templates()}

    def close(self) -> None:
        try:
            if self.win._batch_dialog is not None:
                self.win._batch_dialog.close()
        except Exception:
            pass
        self.win.close()

    def open_template(self, name: str):
        tpl = self.templates.get(name)
        if tpl is None:
            known = "、".join(sorted(self.templates))
            raise SystemExit(f"我的PSD模版里没有「{name}」。现有：{known}")
        info, opened = self.mgr.open_saved_template(tpl.template_id)
        self.win._on_saved_template_opened((info, opened))
        self.qt_app.processEvents()
        self.win.open_smart_batch_dialog()
        self.qt_app.processEvents()
        dlg = self.win._batch_dialog
        if dlg is None or not dlg.group_widgets:
            raise SystemExit(f"打开「{name}」后没有可填字段。")
        return dlg

    def cards(self, template_name: str) -> list[dict[str, Any]]:
        dlg = self.open_template(template_name)
        out = []
        for i, gw in enumerate(dlg.group_widgets, start=1):
            first = gw["targets"][0]
            current = first.extracted_value or ""
            out.append(
                {
                    "n": i,
                    "title": gw["title"],
                    "prompt": prompt_for(template_name, i, gw["title"], current),
                    "current": current,
                    "replace_mode": first.replace_mode,
                    "count": len(gw["targets"]),
                }
            )
        dlg.close()
        self.win._batch_dialog = None
        return out

    def fill_and_save(self, template_name: str, comma_line: str, dest: Path) -> dict[str, Any]:
        from core.image_compress import save_image_optimized
        from core.models import ReplaceRequest, ReplacementItem
        from core.template_library import parse_comma_bulk_values

        dlg = self.open_template(template_name)
        if template_name == "软著-通用模版":
            cards = []
            for i, gw in enumerate(dlg.group_widgets, start=1):
                first = gw["targets"][0]
                cards.append({"n": i, "current": first.extracted_value or ""})
            comma_line = wrap_ruanzhu_line(cards, comma_line)
        values = parse_comma_bulk_values(comma_line)
        if len(values) != len(dlg.group_widgets):
            titles = "，".join(gw["title"] for gw in dlg.group_widgets)
            raise SystemExit(
                f"「{template_name}」要 {len(dlg.group_widgets)} 项，你给了 {len(values)} 项。\n"
                f"顺序：{titles}\n"
                f"格式：xx，xx，xx"
            )
        dlg.edit_comma_bulk.setText(comma_line)
        filled = dlg.apply_comma_bulk_input(run_now=False)
        if filled <= 0:
            raise SystemExit(f"「{template_name}」没有填进任何内容。")
        dlg._submit(run_now=False)
        self.qt_app.processEvents()

        items = [
            ReplacementItem(
                slot_id=s.slot_id,
                new_text=self.win.drafts.get(s.slot_id, s.applied_text),
                selected=True,
                color_override=self.win.slot_color_overrides.get(s.slot_id),
            )
            for s in self.win.slots
            if self.win.selected.get(s.slot_id, False)
        ]
        if not items:
            raise SystemExit(f"「{template_name}」替换项是空的。")
        # GUI「自动推荐」在有 Photoshop 时走原生引擎。脚本为了不弹窗会设 offscreen，
        # 工具因此会跳过 Photoshop、掉进缺 aggdraw 的内置引擎。这里显式走 Photoshop。
        from core.psd_handler import _find_photoshop_app

        engine = "photoshop" if _find_photoshop_app() else (self.win.combo_engine.currentData() or "auto")
        req = ReplaceRequest(
            items=items,
            render_engine=engine,
            image_format=self.win.combo_format.currentData() or "png",
        )
        resp = self.mgr.apply_incremental_replace(self.win.session_id, req)
        self.win._on_replace_done(resp)
        self.qt_app.processEvents()
        if not resp.all_verified:
            raise SystemExit(f"「{template_name}」替换后回读没有全部通过：{resp.message}")
        self.win._ensure_overlays_baked_before_save()
        self.win._sync_images_from_session()
        if not self.win.image_paths:
            raise SystemExit(f"「{template_name}」没有生成预览图。")
        src = Path(self.win.image_paths[self.win.current_page_idx])
        dest.parent.mkdir(parents=True, exist_ok=True)
        saved = save_image_optimized(src, dest, preset="balanced")
        return {
            "template": template_name,
            "saved": str(saved.output_path),
            "width": saved.width,
            "height": saved.height,
            "bytes": saved.file_size_bytes,
            "replaced": resp.replaced_count,
        }


def print_form(platform: str, payload: list[dict[str, Any]]) -> None:
    print(f"平台：{platform}")
    print("五图已经出完。下面只列当前平台这三张 PSD 的填写项，另一边的不要填。")
    print("每一项前面是这一格填什么。填的格式跟工具一样：xx，xx，xx")
    print("软著的软件名称、简称、著作权人、登记号只填内容本身。标签和中间空格按模板原样保留，不要删。")
    print()
    for block in payload:
        print(f"## {block['template']}  →  存成 {block['save_as']}")
        print(f"工具顺序：{block['order']}")
        for card in block["cards"]:
            print(f"{card['n']}. {card['prompt']}")
            print(f"   工具字段：{card['title']}")
            print(f"   当前模板：{card['current']}")
        blanks = "，".join(["xx"] * len(block["cards"]))
        print(f"请按上面顺序发一行值：{blanks}")
        print()


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Fill store PSD templates and save images to Downloads")
    p.add_argument("--platform", required=True, choices=("vivo", "xiaomi"))
    p.add_argument("--form", action="store_true", help="Print the live fill form and exit")
    p.add_argument("--ruanzhu", default="", help="软著 comma line")
    p.add_argument("--auth", default="", help="授权书 comma line")
    p.add_argument("--promise", default="", help="承诺函 comma line")
    p.add_argument("--out-dir", default="", help="Default: $HOME/Downloads")
    p.add_argument("--json", action="store_true", help="Print machine-readable result")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    tool_root = find_tool_root()
    reexec_in_tool_venv(tool_root)

    work = Path(tempfile.mkdtemp(prefix="fill_store_psd_"))
    session = ToolSession(tool_root, work)
    try:
        mapping = PLATFORM_TEMPLATES[args.platform]
        if args.form:
            payload = []
            for template_name, save_as in mapping:
                cards = session.cards(template_name)
                payload.append(
                    {
                        "template": template_name,
                        "save_as": save_as,
                        "order": "，".join(c["title"] for c in cards),
                        "cards": cards,
                    }
                )
            if args.json:
                print(json.dumps(payload, ensure_ascii=False, indent=2))
            else:
                print_form(args.platform, payload)
            return

        lines = {
            mapping[0][0]: args.ruanzhu.strip(),
            mapping[1][0]: args.auth.strip(),
            mapping[2][0]: args.promise.strip(),
        }
        missing = [name for name, line in lines.items() if not line]
        if missing:
            raise SystemExit("还缺这些模板的填写行：" + "、".join(missing))

        out_dir = Path(args.out_dir).expanduser() if args.out_dir else (Path.home() / "Downloads")
        results = []
        for template_name, save_as in mapping:
            dest = out_dir / f"{save_as}.jpg"
            results.append(session.fill_and_save(template_name, lines[template_name], dest))
        if args.json:
            print(json.dumps(results, ensure_ascii=False, indent=2))
        else:
            print("已按「存当前图」保存到下载：")
            for row in results:
                print(f"- {row['saved']}  ({row['width']}×{row['height']})")
    finally:
        session.close()
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
