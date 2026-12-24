#!/usr/bin/env python3
"""Compose 1080×1920 store shots.

构图锁死（对标商店营销图）：上介绍、中真机框、本品类场景底。
硬规则：
- 图上标题/副文/角标禁止出现应用名称
- 裁掉状态栏（时间、电量、信号）和底部横条
- 背景跟本品类，禁止空底/通用深蓝
"""
from __future__ import annotations

import argparse
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detect_android_env import cjk_font_candidates  # noqa: E402

W, H = 1080, 1920
RAINBOW = [
    (226, 61, 40),
    (240, 138, 36),
    (232, 197, 71),
    (63, 163, 106),
    (42, 159, 191),
    (59, 91, 219),
    (123, 63, 168),
]


@lru_cache(maxsize=1)
def _font_file() -> Path | None:
    for p in cjk_font_candidates():
        try:
            ImageFont.truetype(str(p), size=16, index=0)
            return p
        except OSError:
            continue
        except Exception:
            continue
    return None


def font(size: int, index: int | None = None, *, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Load a CJK font this computer actually has. Do not hardcode PingFang."""
    path = _font_file()
    if path is None:
        return ImageFont.load_default()
    # ttc collections: try semibold/medium first when bold, else regular slots.
    if index is not None:
        order = [index, 0]
    elif bold:
        order = [8, 6, 5, 3, 1, 0]
    else:
        order = [2, 0, 4, 1]
    last_err: Exception | None = None
    for i in order:
        try:
            return ImageFont.truetype(str(path), size=size, index=i)
        except Exception as e:
            last_err = e
            continue
    try:
        return ImageFont.truetype(str(path), size=size)
    except Exception:
        if last_err:
            sys.stderr.write(f"font fallback default: {path} ({last_err})\n")
        return ImageFont.load_default()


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


def strip_chrome(src: Image.Image, crop_top: float) -> Image.Image:
    """Cut MIUI status bar + home indicator. Optional extra top crop for app-name headers."""
    src = src.convert("RGB")
    w, h = src.size
    top = int(h * crop_top)
    bot = h - int(h * 0.016)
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
    """Scale the whole UI into the phone. Do not slice tabs or side labels."""
    sw, sh = src.size
    scale = min(box_w / sw, box_h / sh)
    nw, nh = max(1, int(sw * scale)), max(1, int(sh * scale))
    src = src.resize((nw, nh), Image.Resampling.LANCZOS)
    sample = src.getpixel((2, 2))
    bg = sample[:3] if isinstance(sample, tuple) else (231, 241, 250)
    canvas = Image.new("RGB", (box_w, box_h), bg)
    canvas.paste(src, ((box_w - nw) // 2, (box_h - nh) // 2))
    return canvas


def rainbow_world() -> Image.Image:
    """雨后世界：上半留青空给标题，虹带围着真机框，禁止空底。"""
    sky = vgrad((118, 186, 226), (255, 238, 204))
    layer = sky.convert("RGBA")
    draw = ImageDraw.Draw(layer, "RGBA")

    # 太阳偏上右，避开标题正中
    draw.ellipse((860, 24, 1040, 204), fill=(255, 214, 120, 55))
    draw.ellipse((890, 54, 1010, 174), fill=(255, 236, 170, 140))

    # 淡圈（对应深色应用里的涟漪，改成雨后光晕）
    for r in (220, 340, 460, 580):
        draw.ellipse((540 - r, 980 - r, 540 + r, 980 + r), outline=(255, 255, 255, 38), width=3)

    # 大虹围着手机，不压标题区
    cx, cy, r0 = W // 2, 980, 620
    band = 26
    for i, col in enumerate(RAINBOW):
        r = r0 - i * band
        draw.arc((cx - r, cy - r, cx + r, cy + r), 198, 342, fill=col + (170,), width=band - 4)

    # 两侧竖虹
    for i, col in enumerate(RAINBOW):
        x0 = 10 + i * 8
        draw.rounded_rectangle((x0, 280, x0 + 7, H - 70), radius=3, fill=col + (170,))
        x1 = W - 17 - i * 8
        draw.rounded_rectangle((x1, 280, x1 + 7, H - 70), radius=3, fill=col + (170,))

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

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-80, 860, 280, 1280), fill=(255, 255, 255, 35))
    gd.ellipse((780, 980, 1220, 1420), fill=(255, 180, 90, 28))
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    layer = Image.alpha_composite(layer, glow)
    return layer.convert("RGB")


def paint_intro(base: Image.Image, title: str, sub: str) -> Image.Image:
    """上介绍：大标题 + 副文，浮在场景底上。禁止应用名，禁止白边描字。"""
    layer = base.convert("RGBA")
    d = ImageDraw.Draw(layer)
    title_f = font(58, bold=True)
    sub_f = font(28, bold=False)

    # 七色点，代替带应用名的角标
    dots_y = 48
    gap = 22
    total = 7 * gap
    x0 = (W - total) // 2 + 6
    for i, col in enumerate(RAINBOW):
        x = x0 + i * gap
        d.ellipse((x, dots_y, x + 12, dots_y + 12), fill=col + (255,))

    tw = d.textlength(title, font=title_f)
    sw = d.textlength(sub, font=sub_f)
    tx, ty = (W - tw) / 2, 78
    sx, sy = (W - sw) / 2, 156

    # 轻阴影，保证压在天空上也能读，不是描边字
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.text((tx, ty + 2), title, fill=(36, 64, 92, 50), font=title_f)
    sd.text((sx, sy + 1), sub, fill=(36, 64, 92, 40), font=sub_f)
    shadow = shadow.filter(ImageFilter.GaussianBlur(4))
    layer = Image.alpha_composite(layer, shadow)
    d = ImageDraw.Draw(layer)
    d.text((tx, ty), title, fill=(28, 42, 62, 255), font=title_f)
    d.text((sx, sy), sub, fill=(214, 72, 58, 255), font=sub_f)
    return layer.convert("RGB")


def compose(
    shot: Path,
    title: str,
    sub: str,
    dest: Path,
    crop_top: float,
) -> None:
    canvas = paint_intro(rainbow_world(), title, sub)

    # 真机框跟裁过系统栏的画面同比例，避免左右被切
    bezel = 16
    raw = strip_chrome(Image.open(shot), crop_top)
    sw, sh = raw.size
    max_w, max_h = 760, 1600
    scale = min(max_w / sw, max_h / sh)
    inner_w, inner_h = max(1, int(sw * scale)), max(1, int(sh * scale))
    frame_w, frame_h = inner_w + bezel * 2, inner_h + bezel * 2
    pad_x = (W - frame_w) // 2
    top = 232
    radius = 56

    phone = fit_phone(raw, inner_w, inner_h)
    phone = rounded(phone, radius - 10)

    base = canvas.convert("RGBA")
    shadow = Image.new("RGBA", (frame_w + 60, frame_h + 60), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (20, 26, frame_w + 20, frame_h + 20), radius=radius, fill=(40, 70, 90, 80)
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    base.alpha_composite(shadow, (pad_x - 20, top - 10))

    shell = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
    ImageDraw.Draw(shell).rounded_rectangle(
        (0, 0, frame_w - 1, frame_h - 1), radius=radius, fill=(255, 251, 247, 255)
    )
    # 细一圈珊瑚边，贴合本品类主色
    ImageDraw.Draw(shell).rounded_rectangle(
        (2, 2, frame_w - 3, frame_h - 3), radius=radius - 2, outline=(226, 90, 70, 70), width=3
    )
    base.alpha_composite(shell, (pad_x, top))
    base.alpha_composite(phone, (pad_x + bezel, top + bezel))
    dest.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(dest, "PNG", optimize=True)
    print("wrote", dest, dest.stat().st_size)


def crop_for(path: Path, index: int) -> float:
    name = path.name.lower()
    if index == 1 or "home" in name:
        return 210 / 1600  # 裁到芯片行上沿，去掉应用名顶栏、保住主虹分段
    if "mine" in name:
        return 0.145  # 我的资料卡里有应用名，裁掉称呼行
    return 0.050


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
    chosen = _font_file()
    if chosen is None:
        raise SystemExit(
            "这台电脑没有可用中文字体，无法合成商店图。"
            "请安装 Noto Sans CJK、Source Han Sans、微软雅黑或 PingFang。"
        )
    print("store-shot font", chosen)
    out = Path(args.out)
    for i, (s, t, u) in enumerate(zip(args.shot, args.title, args.sub), 1):
        compose(Path(s), t, u, out / f"feature-{i:02d}.png", crop_for(Path(s), i))


if __name__ == "__main__":
    main()
