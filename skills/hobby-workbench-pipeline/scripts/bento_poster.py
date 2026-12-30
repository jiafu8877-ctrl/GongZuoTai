#!/usr/bin/env python3
"""Xiaomi 5-screen Bento tech poster renderer (1080x1920, pure Python + Pillow).

Absorbs the high-conversion dark-glow Bento layout (01..05, 2-line dual-color title,
alternating tilted phone mockup, floating UI bento cards, geometric rings & sparkles)
while fixing three flaws found in competitor batches:
  1. Never prints the store app name in poster copy (safe to reuse across store clones).
  2. Enforces China Ad-Law word filter (blocks 一键 / 极致 / 第一 / 100% / 完美 etc.).
  3. Strips top Android status bar by default to avoid leaking sequential timestamps.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any, Callable

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920

AD_LAW_BANNED = (
    "一键", "第一", "唯一", "顶级", "极致", "绝对", "国家级", "世界级",
    "首选", "领先", "填补空白", "永久", "万能", "保证", "100%", "全网",
    "全国", "首家", "最佳", "完美", "专家", "权威", "王牌", "驰名",
    "史上", "独家", "顶尖", "终极", "必备", "超级", "极速", "无与伦比",
    "专业级",
)


def parse_hex(color: str, fallback: tuple[int, int, int] = (123, 92, 255)) -> tuple[int, int, int]:
    s = (color or "").strip().lstrip("#")
    if len(s) == 8:
        s = s[2:]
    if len(s) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", s):
        return fallback
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(a[0] + (b[0] - a[0]) * t),
        int(a[1] + (b[1] - a[1]) * t),
        int(a[2] + (b[2] - a[2]) * t),
    )


def check_copy_guard(texts: list[str], banned_names: list[str]) -> None:
    joined = "\n".join(t for t in texts if t)
    for w in AD_LAW_BANNED:
        if w in joined:
            raise SystemExit(
                f"广告法违禁词拦截：{w!r} 出现在宣传图文本中，请改成实操描述（如把「一键」改为「快速/直接」）。"
            )
    for name in banned_names:
        n = (name or "").strip()
        if n and len(n) >= 2 and n.lower() in joined.lower():
            raise SystemExit(
                f"海报标题区禁止出现应用名称：{n!r}（请用模块/品类短词替代，方便换店沿用五图）。"
            )


def _bg_layer(accent: tuple[int, int, int], index: int) -> Image.Image:
    # Deep dark base tinted subtly toward accent
    top_col = mix((10, 10, 18), accent, 0.10)
    bot_col = mix((8, 9, 15), accent, 0.06)
    col = Image.new("RGB", (1, H))
    px = col.load()
    for y in range(H):
        px[0, y] = mix(top_col, bot_col, y / (H - 1))
    base = col.resize((W, H), Image.Resampling.BILINEAR).convert("RGBA")

    # Ambient radial glows
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    hi = mix(accent, (255, 255, 255), 0.18)
    if index == 3:
        gd.ellipse((-120, 260, 620, 1060), fill=accent + (88,))
        gd.ellipse((460, 960, 1260, 1780), fill=hi + (62,))
    elif index == 5:
        gd.ellipse((140, 180, 940, 940), fill=accent + (82,))
        gd.ellipse((-80, 1180, 560, 1880), fill=hi + (54,))
    else:
        gd.ellipse((360, 180, 1220, 1080), fill=accent + (92,))
        gd.ellipse((-160, 1140, 600, 1880), fill=hi + (58,))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    base = Image.alpha_composite(base, glow)

    # Geometric concentric arcs + subtle sparkles
    deco = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    ring_col = mix(accent, (255, 255, 255), 0.35)
    # Bottom corner concentric radar rings
    rx, ry = (960, 1760) if index == 3 else (120, 1780)
    for step in range(4):
        r = 160 + step * 72
        alpha = max(18, 72 - step * 14)
        dd.ellipse((rx - r, ry - r, rx + r, ry + r), outline=ring_col + (alpha,), width=3)

    # Upper-right decorative radar emblem
    ex, ey = (890, 470) if index != 3 else (890, 420)
    dd.ellipse((ex - 118, ey - 118, ex + 118, ey + 118), outline=ring_col + (52,), width=2)
    dd.ellipse((ex - 84, ey - 84, ex + 84, ey + 84), fill=accent + (26,), outline=ring_col + (78,), width=2)

    # 4-point sparkles
    stars = [(750, 390, 12), (970, 610, 9), (140, 1280, 10), (960, 1340, 8)]
    if index == 3:
        stars = [(810, 320, 12), (970, 560, 9), (740, 1460, 10), (120, 1520, 8)]
    for sx, sy, sr in stars:
        dd.line((sx - sr, sy, sx + sr, sy), fill=ring_col + (155,), width=2)
        dd.line((sx, sy - sr, sx, sy + sr), fill=ring_col + (155,), width=2)

    base = Image.alpha_composite(base, deco)
    # Fine film grain
    noise = Image.effect_noise((W, H), 10).convert("RGB")
    rgb = Image.blend(base.convert("RGB"), noise, 0.028)
    return rgb.convert("RGBA")


def _draw_tool_mark(d: ImageDraw.ImageDraw, x: int, y: int, size: int, accent: tuple[int, int, int]) -> None:
    hi = mix(accent, (255, 255, 255), 0.25)
    d.rounded_rectangle((x, y, x + size, y + size), radius=size // 4, fill=accent + (255,))
    pad = size // 4
    d.rounded_rectangle(
        (x + pad, y + pad, x + size - pad, y + size - pad),
        radius=size // 6,
        outline=(255, 255, 255, 235),
        width=4,
    )
    cx, cy = x + size // 2, y + size // 2
    r = max(4, size // 10)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=hi + (255,))


def _draw_card_box(
    layer: Image.Image,
    rect: tuple[int, int, int, int],
    accent: tuple[int, int, int],
    radius: int = 24,
    fill_alpha: int = 225,
) -> ImageDraw.ImageDraw:
    d = ImageDraw.Draw(layer, "RGBA")
    bg = mix((18, 19, 30), accent, 0.09) + (fill_alpha,)
    border = mix(accent, (255, 255, 255), 0.35) + (110,)
    d.rounded_rectangle(rect, radius=radius, fill=bg, outline=border, width=2)
    return d


def _draw_bento_card(
    layer: Image.Image,
    card: dict[str, Any],
    x: int,
    y: int,
    w: int,
    accent: tuple[int, int, int],
    font_fn: Callable[..., ImageFont.FreeTypeFont],
) -> int:
    ctype = (card.get("type") or "metric").lower()
    hi = mix(accent, (255, 255, 255), 0.32)
    f_title = font_fn(24, bold=True)
    f_body = font_fn(21, bold=False)
    f_big = font_fn(34, bold=True)
    f_small = font_fn(19, bold=False)

    if ctype == "grid":
        items = [str(it) for it in (card.get("items") or [])][:6]
        cols = 2
        rows = max(1, (len(items) + 1) // 2)
        cell_h = 92
        gap = 12
        total_h = rows * cell_h + (rows - 1) * gap
        d = ImageDraw.Draw(layer, "RGBA")
        cell_w = (w - gap) // cols
        for idx, label in enumerate(items):
            r, c = divmod(idx, cols)
            cx0 = x + c * (cell_w + gap)
            cy0 = y + r * (cell_h + gap)
            active = idx == int(card.get("active", 0))
            bg = (mix((26, 26, 44), accent, 0.32) if active else mix((20, 21, 34), accent, 0.08)) + (225,)
            bd = (hi if active else mix(accent, (255, 255, 255), 0.25)) + (165 if active else 90,)
            d.rounded_rectangle((cx0, cy0, cx0 + cell_w, cy0 + cell_h), radius=20, fill=bg, outline=bd, width=2)
            # Icon dot/badge on top-left
            d.rounded_rectangle((cx0 + 16, cy0 + 14, cx0 + 44, cy0 + 42), radius=8, fill=accent + (210 if active else 110,))
            d.ellipse((cx0 + 25, cy0 + 23, cx0 + 35, cy0 + 33), fill=(255, 255, 255, 235))
            d.text((cx0 + 16, cy0 + 52), label[:6], fill=(246, 248, 255, 245), font=f_body)
        return total_h

    if ctype == "pills":
        items = [str(it) for it in (card.get("items") or [])][:4]
        active = int(card.get("active", 0))
        h = 68
        d = _draw_card_box(layer, (x, y, x + w, y + h), accent, radius=22)
        gap = 8
        inner_w = w - 20
        pw = max(54, (inner_w - gap * max(0, len(items) - 1)) // max(1, len(items)))
        idle_fill = mix((28, 29, 44), accent, 0.14) + (235,)
        for idx, it in enumerate(items):
            px0 = x + 10 + idx * (pw + gap)
            py0 = y + 12
            is_act = idx == active
            pfill = accent + (245,) if is_act else idle_fill
            d.rounded_rectangle((px0, py0, px0 + pw, y + h - 12), radius=16, fill=pfill)
            tw = d.textlength(it[:5], font=f_small)
            d.text((px0 + (pw - tw) / 2, py0 + 10), it[:5], fill=(255, 255, 255, 250 if is_act else 200), font=f_small)
        return h

    if ctype == "slider":
        title = str(card.get("title") or "参数微调")
        val = str(card.get("value") or "60%")
        ratio = max(0.08, min(0.95, float(card.get("ratio", 0.6))))
        h = 116
        d = _draw_card_box(layer, (x, y, x + w, y + h), accent, radius=22)
        d.text((x + 20, y + 18), title[:12], fill=(242, 244, 252, 240), font=f_title)
        vw = d.textlength(val, font=f_body)
        d.text((x + w - 20 - vw, y + 20), val, fill=hi + (255,), font=f_body)
        bar_x0, bar_x1, bar_y = x + 20, x + w - 20, y + 76
        d.rounded_rectangle((bar_x0, bar_y - 6, bar_x1, bar_y + 6), radius=6, fill=mix((42, 44, 64), accent, 0.2) + (255,))
        kx = int(bar_x0 + (bar_x1 - bar_x0) * ratio)
        d.rounded_rectangle((bar_x0, bar_y - 6, kx, bar_y + 6), radius=6, fill=accent + (245,))
        d.ellipse((kx - 13, bar_y - 13, kx + 13, bar_y + 13), fill=(255, 255, 255, 255), outline=accent + (255,), width=4)
        return h

    if ctype == "toggle":
        rows = card.get("rows") or [{"label": str(card.get("title") or "已启用"), "on": True}]
        row_h = 62
        h = 18 + len(rows[:3]) * row_h
        d = _draw_card_box(layer, (x, y, x + w, y + h), accent, radius=22)
        for idx, r in enumerate(rows[:3]):
            ry = y + 14 + idx * row_h
            lbl = str(r.get("label") if isinstance(r, dict) else r)
            on = bool(r.get("on", True)) if isinstance(r, dict) else True
            d.text((x + 20, ry + 12), lbl[:10], fill=(242, 245, 252, 240), font=f_body)
            tx1 = x + w - 20
            tx0 = tx1 - 66
            ty0, ty1 = ry + 10, ry + 44
            d.rounded_rectangle((tx0, ty0, tx1, ty1), radius=17, fill=(accent + (245,) if on else (56, 60, 78, 255)))
            kx = tx1 - 17 if on else tx0 + 17
            d.ellipse((kx - 12, ty0 + 5, kx + 12, ty1 - 5), fill=(255, 255, 255, 250))
        return h

    if ctype == "swatches":
        sws = card.get("swatches") or [
            {"label": "森林绿", "color": "#16A34A"},
            {"label": "海洋蓝", "color": "#2563EB"},
            {"label": "暮光紫", "color": "#7C3AED"},
        ]
        h = 148
        d = _draw_card_box(layer, (x, y, x + w, y + h), accent, radius=22)
        gap = 12
        cw = (w - 32 - gap * (len(sws[:3]) - 1)) // max(1, len(sws[:3]))
        for idx, sw in enumerate(sws[:3]):
            cx0 = x + 16 + idx * (cw + gap)
            c = parse_hex(str(sw.get("color", "#16A34A")))
            tile_bg = mix((24, 26, 38), c, 0.16) + (240,)
            d.rounded_rectangle((cx0, y + 16, cx0 + cw, y + h - 16), radius=16, fill=tile_bg, outline=c + (175,), width=2)
            mx = cx0 + cw // 2
            d.ellipse((mx - 22, y + 32, mx + 22, y + 76), fill=c + (255,))
            lbl = str(sw.get("label", ""))[:4]
            lw = d.textlength(lbl, font=f_small)
            d.text((mx - lw / 2, y + 92), lbl, fill=(238, 242, 250, 245), font=f_small)
        return h

    # Default: metric / text card
    title = str(card.get("title") or "")
    value = str(card.get("value") or "")
    sub = str(card.get("sub") or "")
    h = 132 if value else 112
    d = _draw_card_box(layer, (x, y, x + w, y + h), accent, radius=22)
    cy = y + 18
    if title:
        d.text((x + 20, cy), title[:14], fill=(185, 192, 214, 230), font=f_small)
        cy += 30
    if value:
        d.text((x + 20, cy), value[:14], fill=hi + (255,), font=f_big)
        cy += 44
    if sub:
        d.text((x + 20, cy), sub[:18], fill=(224, 228, 242, 210), font=f_small)
    return h


def _build_phone(shot: Path, target_w: int, target_h: int, crop_status: bool) -> Image.Image:
    raw = Image.open(shot).convert("RGB")
    rw, rh = raw.size
    top_cut = int(rh * (0.042 if crop_status else 0.0))
    bot_cut = rh - int(rh * 0.016)
    if bot_cut - top_cut > 240:
        raw = raw.crop((0, top_cut, rw, bot_cut))

    bezel = 16
    inner_w, inner_h = target_w - bezel * 2, target_h - bezel * 2
    # Fit screen maintaining aspect ratio, filling top/bottom cleanly with edge sample
    sw, sh = raw.size
    scale = min(inner_w / sw, inner_h / sh)
    nw, nh = max(1, int(sw * scale)), max(1, int(sh * scale))
    resized = raw.resize((nw, nh), Image.Resampling.LANCZOS)
    sample = resized.getpixel((4, 4))
    screen = Image.new("RGB", (inner_w, inner_h), sample)
    screen.paste(resized, ((inner_w - nw) // 2, (inner_h - nh) // 2))

    # Rounded screen mask
    rad = 46
    screen_rgba = screen.convert("RGBA")
    mask = Image.new("L", (inner_w, inner_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, inner_w - 1, inner_h - 1), radius=rad - 8, fill=255)
    screen_rgba.putalpha(mask)

    # Phone chassis with subtle metallic border & punch-hole camera
    phone = Image.new("RGBA", (target_w + 16, target_h + 16), (0, 0, 0, 0))
    pd = ImageDraw.Draw(phone)
    pd.rounded_rectangle((8, 8, target_w + 8, target_h + 8), radius=rad, fill=(18, 20, 28, 255), outline=(120, 128, 152, 165), width=3)
    # Side hardware buttons
    pd.rounded_rectangle((target_w + 5, 220, target_w + 13, 300), radius=3, fill=(92, 98, 118, 220))
    pd.rounded_rectangle((target_w + 5, 330, target_w + 13, 435), radius=3, fill=(92, 98, 118, 220))
    phone.alpha_composite(screen_rgba, (8 + bezel, 8 + bezel))
    # Subtle punch-hole camera dot (only if status bar was stripped, looks super authentic)
    cx = 8 + target_w // 2
    cy = 8 + bezel + 18
    pd.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=(12, 14, 20, 240))
    return phone


def render_bento_slide(
    slide: dict[str, Any],
    index: int,
    dest: Path,
    font_fn: Callable[..., ImageFont.FreeTypeFont],
    default_accent: str = "#7B5CFF",
    default_chip: str = "效率工具",
    banned_names: list[str] | None = None,
    crop_status: bool = True,
) -> None:
    accent = parse_hex(str(slide.get("accent") or default_accent))
    hi = mix(accent, (255, 255, 255), 0.34)
    chip = str(slide.get("chip") or default_chip).strip()
    module = str(slide.get("module") or f"模块 · STEP {index:02d}").strip()
    kicker = str(slide.get("kicker") or "").strip()
    raw_title = str(slide.get("title") or "").strip()
    sub = str(slide.get("sub") or "").strip()
    badge = str(slide.get("badge") or chip).strip()
    cards = list(slide.get("cards") or [])

    # Guardrail check
    all_texts = [chip, module, kicker, raw_title, sub, badge]
    for c in cards:
        if isinstance(c, dict):
            all_texts.extend(str(c.get(k, "")) for k in ("title", "value", "sub"))
            for it in c.get("items") or []:
                all_texts.append(str(it))
            for r in c.get("rows") or []:
                all_texts.append(str(r.get("label", "") if isinstance(r, dict) else r))
    check_copy_guard(all_texts, banned_names or [])

    canvas = _bg_layer(accent, index)
    d = ImageDraw.Draw(canvas)

    # 1. Top Bar: left tool mark + chip (NO app name), right 0X + module
    _draw_tool_mark(d, 58, 56, 56, accent)
    f_chip = font_fn(30, bold=True)
    d.text((130, 68), chip[:10], fill=(244, 246, 252, 245), font=f_chip)

    num_str = f"{index:02d}"
    f_num = font_fn(48, bold=False)
    nw = d.textlength(num_str, font=f_num)
    d.text((W - 58 - nw, 46), num_str, fill=(240, 244, 252, 225), font=f_num)
    f_mod = font_fn(21, bold=False)
    mw = d.textlength(module, font=f_mod)
    d.text((W - 58 - mw, 102), module, fill=(182, 190, 212, 200), font=f_mod)

    # 2. Kicker + 2-Line Dual-Color Hero Title + Subtitle
    ky = 152
    if kicker:
        d.rounded_rectangle((58, ky + 9, 72, ky + 23), radius=3, fill=hi + (255,))
        d.text((84, ky), kicker[:34], fill=(208, 216, 236, 220), font=font_fn(24, bold=False))

    lines = [ln.strip() for ln in raw_title.split("\n") if ln.strip()]
    if len(lines) == 1 and len(lines[0]) >= 6:
        mid = len(lines[0]) // 2
        lines = [lines[0][:mid], lines[0][mid:]]
    f_hero = font_fn(96, bold=True)
    ty = 204
    for li, ln in enumerate(lines[:2]):
        col = hi + (255,) if li == 0 else (252, 253, 255, 255)
        d.text((56, ty + li * 112), ln, fill=col, font=f_hero)

    sub_y = ty + len(lines[:2]) * 112 + 16
    if sub:
        d.text((58, sub_y), sub[:36], fill=(190, 198, 220, 215), font=font_fn(27, bold=False))

    # 3. Tilted Phone Mockup + Floating Bento Cards (alternating rhythm)
    shot = Path(slide["shot"])
    cards_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if index == 5:
        # Slide 5: centered upright phone + top pills + flanking side cards
        phone = _build_phone(shot, 540, 1100, crop_status=crop_status)
        angle = 0.0
        px, py = (W - phone.width) // 2, 675
        cy = sub_y + 52
        top_cards = cards[:1]
        side_cards = cards[1:3]
        for tc in top_cards:
            cy += _draw_bento_card(cards_layer, tc, 58, cy, W - 116, accent, font_fn) + 18
        if len(side_cards) >= 1:
            _draw_bento_card(cards_layer, side_cards[0], 30, 770, 224, accent, font_fn)
        if len(side_cards) >= 2:
            _draw_bento_card(cards_layer, side_cards[1], W - 254, 770, 224, accent, font_fn)
    else:
        phone = _build_phone(shot, 512, 1080, crop_status=crop_status)
        if index == 3:
            angle = -3.8
            px, py = 26, 580
            card_x, card_w = 646, 378
        else:
            angle = 3.8
            px, py = 466, 580
            card_x, card_w = 56, 382

        cy = sub_y + 68
        for c in cards[:4]:
            ch = _draw_bento_card(cards_layer, c, card_x, cy, card_w, accent, font_fn)
            cy += ch + 20
            if cy > 1640:
                break
    canvas = Image.alpha_composite(canvas, cards_layer)

    # Composite rotated phone with soft drop shadow
    rotated = phone.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True) if angle else phone
    sh_alpha = rotated.getchannel("A")
    shadow = Image.new("RGBA", rotated.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 150), mask=sh_alpha)
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    canvas.alpha_composite(shadow, (px - 10, py + 24))
    canvas.alpha_composite(rotated, (px, py))

    # 4. Bottom-left Frosted Summary Pill
    if badge:
        f_b = font_fn(25, bold=True)
        d2 = ImageDraw.Draw(canvas)
        bw = int(d2.textlength(badge[:12], font=f_b)) + 74
        bh = 58
        bx0, by0 = 58, H - 106
        d2.rounded_rectangle(
            (bx0, by0, bx0 + bw, by0 + bh),
            radius=29,
            fill=mix((20, 22, 34), accent, 0.16) + (215,),
            outline=hi + (115,),
            width=2,
        )
        d2.rounded_rectangle((bx0 + 22, by0 + 21, bx0 + 36, by0 + 37), radius=4, fill=hi + (255,))
        d2.text((bx0 + 48, by0 + 14), badge[:12], fill=(246, 248, 255, 245), font=f_b)

    dest.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(dest, "PNG", optimize=True)
    print("wrote bento", dest, dest.stat().st_size)


def render_from_spec(
    spec_path: Path,
    out_dir: Path,
    font_fn: Callable[..., ImageFont.FreeTypeFont],
    banned_names: list[str] | None = None,
) -> None:
    data = json.loads(spec_path.read_text(encoding="utf-8"))
    slides = data.get("slides") or []
    if len(slides) != 5:
        raise SystemExit(f"bento spec 需要 5 张 slides，当前为 {len(slides)}")
    default_accent = str(data.get("accent") or "#7B5CFF")
    default_chip = str(data.get("chip") or "实用工具")
    crop_status = bool(data.get("crop_status", True))
    extra_banned = list(banned_names or [])
    if data.get("app_name"):
        extra_banned.append(str(data["app_name"]))
    for i, sl in enumerate(slides, 1):
        render_bento_slide(
            sl,
            index=i,
            dest=out_dir / f"feature-{i:02d}.png",
            font_fn=font_fn,
            default_accent=default_accent,
            default_chip=default_chip,
            banned_names=extra_banned,
            crop_status=crop_status,
        )
