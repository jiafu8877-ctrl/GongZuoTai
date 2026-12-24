#!/usr/bin/env python3
"""Compose 1080×1920 store shots.

硬规则：
- 图上标题/副文禁止出现应用名称
- 裁掉状态栏（时间、电量、信号）和底部横条
- 背景跟本品类，禁止单调纯色/通用深蓝
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FONT = "/System/Library/Fonts/PingFang.ttc"
RAINBOW = [
    (226, 61, 40),
    (240, 138, 36),
    (232, 197, 71),
    (63, 163, 106),
    (42, 159, 191),
    (59, 91, 219),
    (123, 63, 168),
]


def font(size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(FONT, size=size, index=index)
    except OSError:
        return ImageFont.truetype(FONT, size=size)


def parse_color(s: str) -> tuple[int, int, int]:
    s = s.strip().lstrip("#")
    if len(s) == 6:
        return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    raise SystemExit(f"bad color {s}")


def lerp(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))  # type: ignore[return-value]


def vgrad(top: tuple[int, int, int], bot: tuple[int, int, int]) -> Image.Image:
    im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):
        c = lerp(top, bot, y / (H - 1))
        for x in range(W):
            px[x, y] = c
    return im


def strip_chrome(src: Image.Image, hide_app_header: bool) -> Image.Image:
    """Cut MIUI status bar + home indicator. Home shot also cuts the app-name header."""
    src = src.convert("RGB")
    w, h = src.size
    top = int(h * (0.118 if hide_app_header else 0.048))
    bot = h  # keep tab bar; home indicator is already thin
    if bot - top < 200:
        return src
    return src.crop((0, top, w, bot))


def rounded(im: Image.Image, r: int) -> Image.Image:
    im = im.convert("RGBA")
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, im.size[0] - 1, im.size[1] - 1), radius=r, fill=255
    )
    im.putalpha(mask)
    return im


def fit_phone(src: Image.Image, box_w: int, box_h: int) -> Image.Image:
    """Contain the whole UI so bottom tabs are not sliced off."""
    sw, sh = src.size
    scale = min(box_w / sw, box_h / sh)
    nw, nh = max(1, int(sw * scale)), max(1, int(sh * scale))
    src = src.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (box_w, box_h), (231, 241, 250))
    canvas.paste(src, ((box_w - nw) // 2, (box_h - nh) // 2))
    return canvas


def rainbow_world() -> Image.Image:
    """雨后世界：青空、两侧虹带、远山、暖地，不是空底。"""
    sky = vgrad((88, 168, 214), (255, 236, 196))
    layer = sky.convert("RGBA")
    draw = ImageDraw.Draw(layer, "RGBA")

    # 太阳
    draw.ellipse((820, 40, 980, 200), fill=(255, 214, 120, 70))
    draw.ellipse((850, 70, 950, 170), fill=(255, 236, 170, 160))

    # 两侧竖虹（装饰框）
    for i, col in enumerate(RAINBOW):
        x0 = 18 + i * 9
        draw.rounded_rectangle((x0, 220, x0 + 8, H - 90), radius=4, fill=col + (200,))
        x1 = W - 26 - i * 9
        draw.rounded_rectangle((x1, 220, x1 + 8, H - 90), radius=4, fill=col + (200,))

    # 大虹：横跨上半，给标题卡让位
    cx, cy, r0 = W // 2, 430, 520
    band = 22
    for i, col in enumerate(RAINBOW):
        r = r0 - i * band
        draw.arc((cx - r, cy - r, cx + r, cy + r), 200, 340, fill=col + (155,), width=band - 3)

    # 远山
    hill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hill)
    hd.polygon(
        [(0, 1680), (180, 1540), (360, 1620), (540, 1480), (760, 1580), (960, 1500), (1080, 1600), (1080, 1920), (0, 1920)],
        fill=(90, 158, 110, 90),
    )
    hd.polygon(
        [(0, 1780), (220, 1660), (480, 1760), (700, 1640), (900, 1740), (1080, 1680), (1080, 1920), (0, 1920)],
        fill=(62, 132, 88, 140),
    )
    hd.polygon(
        [(0, 1860), (300, 1768), (620, 1840), (1080, 1760), (1080, 1920), (0, 1920)],
        fill=(255, 244, 210, 255),
    )
    layer = Image.alpha_composite(layer, hill)

    # 光斑
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-80, 860, 280, 1280), fill=(255, 255, 255, 35))
    gd.ellipse((780, 980, 1220, 1420), fill=(255, 180, 90, 28))
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    layer = Image.alpha_composite(layer, glow)
    return layer.convert("RGB")


def title_card(base: Image.Image, title: str, sub: str) -> Image.Image:
    """标题做卡片，不要白边描字。禁止应用名。"""
    card_w, card_h = 920, 168
    x, y = (W - card_w) // 2, 36
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((x, y, x + card_w, y + card_h), radius=28, fill=(255, 251, 247, 230))
    # 虹色彩条压在卡片顶
    strip_h = 8
    for i, col in enumerate(RAINBOW):
        x0 = x + int(card_w * i / 7)
        x1 = x + int(card_w * (i + 1) / 7)
        d.rectangle((x0, y, x1, y + strip_h), fill=col + (255,))

    try:
        title_f = font(52, 8)
    except OSError:
        title_f = font(52, 1)
    sub_f = font(26, 0)
    tw = d.textlength(title, font=title_f)
    sw = d.textlength(sub, font=sub_f)
    d.text(((W - tw) / 2, y + 36), title, fill=(36, 48, 68), font=title_f)
    d.text(((W - sw) / 2, y + 108), sub, fill=(226, 75, 59), font=sub_f)
    return Image.alpha_composite(base.convert("RGBA"), card).convert("RGB")


def compose(
    shot: Path,
    title: str,
    sub: str,
    dest: Path,
    hide_app_header: bool,
) -> None:
    canvas = title_card(rainbow_world(), title, sub)
    pad_x = 88
    top = 228
    bot = 56
    frame_w = W - pad_x * 2
    frame_h = H - top - bot
    radius = 48
    inner_w, inner_h = frame_w - 14, frame_h - 14
    phone = strip_chrome(Image.open(shot), hide_app_header)
    phone = fit_phone(phone, inner_w, inner_h)
    if phone.size != (inner_w, inner_h):
        phone = phone.resize((inner_w, inner_h), Image.Resampling.LANCZOS)
    phone = rounded(phone, radius - 6)

    base = canvas.convert("RGBA")
    shadow = Image.new("RGBA", (frame_w + 48, frame_h + 48), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (18, 22, frame_w + 18, frame_h + 18), radius=radius, fill=(40, 70, 90, 70)
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    base.alpha_composite(shadow, (pad_x - 18, top - 8))

    shell = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
    ImageDraw.Draw(shell).rounded_rectangle(
        (0, 0, frame_w - 1, frame_h - 1), radius=radius, fill=(255, 251, 247, 255)
    )
    base.alpha_composite(shell, (pad_x, top))
    base.alpha_composite(phone, (pad_x + 7, top + 7))
    dest.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(dest, "PNG", optimize=True)
    print("wrote", dest)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--motif", default="rainbow")
    p.add_argument("--shot", action="append", default=[])
    p.add_argument("--title", action="append", default=[])
    p.add_argument("--sub", action="append", default=[])
    args = p.parse_args()
    if not (len(args.shot) == len(args.title) == len(args.sub)):
        raise SystemExit("--shot / --title / --sub must be same count")
    banned = ("认彩虹", "CAST", "cast")
    for t, u in zip(args.title, args.sub):
        blob = t + u
        for b in banned:
            if b.lower() in blob.lower():
                raise SystemExit(f"store shot copy must not include app name: {b!r} in {t!r}/{u!r}")
    out = Path(args.out)
    for i, (s, t, u) in enumerate(zip(args.shot, args.title, args.sub), 1):
        hide = i == 1 or "home" in Path(s).name.lower()
        # 我的页顶上也有应用名，同样裁掉状态栏即可；名称在资料卡里，换第五张用记录/对照避免应用名
        compose(Path(s), t, u, out / f"feature-{i:02d}.png", hide_app_header=hide)


if __name__ == "__main__":
    main()
