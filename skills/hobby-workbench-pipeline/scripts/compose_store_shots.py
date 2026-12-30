#!/usr/bin/env python3
"""Compose 1080×1920 store shots as 铁道模型-style posters.

排版壳锁死：顶 Chip + 大标题/副文 + 中间真机框。
背景跟应用内容主题走：应用里在干什么，外面就画什么世界。
比分/走位 → 球场；配比 → 虹；铁道 → 工程纸。禁止套上一包的底。
硬规则：
- 五张同一构图，换标题、副文和框里的真机页
- 禁止纯色底加几个字、两侧竖条、白卡片挡场景、白边描字
- 海报标题区禁止应用名称；Chip 写品类/台名
- 字体用本机中文字体，禁止写死 PingFang
"""
from __future__ import annotations

import argparse
import math
import random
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
    path = _font_file()
    if path is None:
        return ImageFont.load_default()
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


def vgrad(stops: list[tuple[float, tuple[int, int, int]]]) -> Image.Image:
    col = Image.new("RGB", (1, H))
    px = col.load()
    stops = sorted(stops, key=lambda s: s[0])
    for y in range(H):
        t = y / (H - 1)
        if t <= stops[0][0]:
            px[0, y] = stops[0][1]
            continue
        if t >= stops[-1][0]:
            px[0, y] = stops[-1][1]
            continue
        for i in range(1, len(stops)):
            t0, c0 = stops[i - 1]
            t1, c1 = stops[i]
            if t0 <= t <= t1:
                u = 0 if t1 == t0 else (t - t0) / (t1 - t0)
                px[0, y] = lerp(c0, c1, u)
                break
    return col.resize((W, H), Image.Resampling.BILINEAR)


def grain(im: Image.Image, amount: int = 14, mix: float = 0.05) -> Image.Image:
    noise = Image.effect_noise(im.size, amount).convert("RGB")
    return Image.blend(im.convert("RGB"), noise, mix)


def stamp_cloud(
    layer: Image.Image,
    cx: int,
    cy: int,
    w: int,
    h: int,
    color: tuple[int, int, int, int],
) -> None:
    im = Image.new("RGBA", (w + 48, h + 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((8, h // 3, int(w * 0.58), h + 8), fill=color)
    d.ellipse((int(w * 0.22), 6, int(w * 0.82), int(h * 0.9)), fill=color)
    d.ellipse((int(w * 0.48), h // 5, w + 16, h + 4), fill=color)
    im = im.filter(ImageFilter.GaussianBlur(7))
    layer.alpha_composite(im, (cx - w // 2, cy - h // 2))


def rainbow_arc(
    size: tuple[int, int],
    cx: int,
    cy: int,
    r0: int,
    band: int,
    alpha: int,
    start: int,
    end: int,
    blur: int = 2,
) -> Image.Image:
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i, col in enumerate(RAINBOW):
        r = r0 - i * band
        if r < 40:
            break
        a = max(20, alpha - i * 6)
        d.arc((cx - r, cy - r, cx + r, cy + r), start, end, fill=col + (a,), width=max(6, band - 3))
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return layer


def tree(d: ImageDraw.ImageDraw, x: int, y: int, h: int, leaf: tuple, trunk: tuple) -> None:
    tw = max(3, h // 12)
    d.rectangle((x - tw, y - h // 3, x + tw, y), fill=trunk)
    d.ellipse((x - h // 2, y - h, x + int(h * 0.45), y - h // 5), fill=leaf)
    d.ellipse((x - int(h * 0.28), y - int(h * 0.92), x + h // 2, y - h // 6), fill=leaf)


def house(d: ImageDraw.ImageDraw, x: int, y: int, s: float = 1.0) -> None:
    w, h = int(86 * s), int(54 * s)
    wall = (255, 226, 196, 230)
    roof = (214, 92, 78, 240)
    d.rectangle((x, y - h, x + w, y), fill=wall)
    d.polygon([(x - 10, y - h), (x + w // 2, y - h - int(36 * s)), (x + w + 10, y - h)], fill=roof)
    d.rectangle((x + int(34 * s), y - int(32 * s), x + int(54 * s), y - 6), fill=(120, 170, 210, 220))


def figure_umbrella(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    # small person + rainbow umbrella, matching the in-app motif
    for i, col in enumerate(RAINBOW):
        d.pieslice((x - 22 + i, y - 54, x + 22 - i, y - 18), 180, 360, fill=col + (200,))
    d.line((x, y - 22, x, y - 4), fill=(70, 70, 70, 220), width=2)
    d.ellipse((x - 5, y - 8, x + 5, y + 2), fill=(50, 50, 50, 220))
    d.line((x, y + 2, x, y + 18), fill=(50, 50, 50, 220), width=3)
    d.line((x, y + 8, x - 8, y + 14), fill=(50, 50, 50, 200), width=2)
    d.line((x, y + 8, x + 8, y + 14), fill=(50, 50, 50, 200), width=2)
    d.line((x, y + 18, x - 6, y + 28), fill=(50, 50, 50, 200), width=2)
    d.line((x, y + 18, x + 6, y + 28), fill=(50, 50, 50, 200), width=2)


def puddle(layer: Image.Image, x: int, y: int, w: int, h: int) -> None:
    blob = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(blob)
    d.ellipse((0, 0, w - 1, h - 1), fill=(90, 150, 190, 70))
    cx, cy = w // 2, h // 2
    for i, col in enumerate(RAINBOW):
        r = w // 2 - 6 - i * 3
        if r < 8:
            break
        d.arc((cx - r, cy - r // 2, cx + r, cy + r // 2), 200, 340, fill=col + (70,), width=2)
    blob = blob.filter(ImageFilter.GaussianBlur(1))
    layer.alpha_composite(blob, (x, y))


def birds(d: ImageDraw.ImageDraw, rng: random.Random, color: tuple[int, int, int, int]) -> None:
    for _ in range(4):
        x = rng.randint(80, W - 120)
        y = rng.randint(220, 520)
        d.arc((x, y, x + 16, y + 10), 200, 350, fill=color, width=2)
        d.arc((x + 12, y, x + 28, y + 10), 190, 340, fill=color, width=2)


def tracked_text(
    d: ImageDraw.ImageDraw,
    text: str,
    y: int,
    fnt: ImageFont.ImageFont,
    fill,
    tracking: float = 1.6,
) -> tuple[float, float, float]:
    widths = [d.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * max(0, len(text) - 1)
    x = (W - total) / 2
    cx = x
    for ch, w in zip(text, widths):
        d.text((cx, y), ch, fill=fill, font=fnt)
        cx += w + tracking
    return x, y, total


def wrap_title(text: str, max_w: int, start: int = 54) -> tuple[list[str], ImageFont.ImageFont]:
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    for size in range(start, 38, -2):
        fnt = font(size, bold=True)
        if probe.textlength(text, font=fnt) <= max_w:
            return [text], fnt
    fnt = font(44, bold=True)
    mid = max(2, len(text) // 2)
    # break near middle, prefer punctuation
    cut = mid
    for i, ch in enumerate(text):
        if ch in "，、·  ":
            if abs(i - mid) < abs(cut - mid):
                cut = i + 1
    if cut < 2 or cut > len(text) - 1:
        cut = mid
    return [text[:cut].rstrip("，、· "), text[cut:].lstrip("，、· ")], fnt


def resolve_motif(name: str) -> str:
    n = (name or "").strip().lower()
    if not n:
        raise SystemExit("--motif 必须从本包应用内容抽，禁止空着落到彩虹")
    # 记竿/钓鱼先于「体育→球场」，避免生名里带体育落到球场
    if any(k in n for k in ("fish", "钓", "鱼", "竿", "铅坠", "浮漂", "记竿", "配铅")):
        return "fish"
    # 先认内容主题：比分/体育就是运动场，不要先落到虹
    if any(
        k in n
        for k in (
            "pitch",
            "court",
            "grass",
            "比分",
            "计分",
            "得分",
            "走位",
            "体育",
            "运动",
            "球场",
            "球门",
            "篮球",
            "足球",
            "乒乓",
            "网球",
            "羽毛球",
            "排球",
            "跑道",
        )
    ) or ( "球" in n and "虹" not in n):
        return "pitch"
    if any(k in n for k in ("rainbow", "虹", "chroma", "彩", "配比", "blend")):
        return "rainbow"
    if any(k in n for k in ("night", "dark", "星", "夜", "月")):
        return "night"
    if any(k in n for k in ("water", "湖", "海", "舟", "kayak", "船")):
        return "water"
    if any(k in n for k in ("wood", "木", "榫", "craft", "桌")):
        return "wood"
    if any(k in n for k in ("rail", "铁道", "铁轨", "轨距", "高架", "工程纸")):
        return "rail"
    if any(k in n for k in ("paper", "纸", "笔记", "手帐")):
        return "paper"
    raise SystemExit(
        f"--motif {name!r} 对不上本包内容主题。"
        "从 INTAKE 品类/画布/对象抄（比分→pitch，虹→rainbow，铁道→rail，记竿→fish）。"
        "新品类先补 scene，禁止拿纸纹或海军菱格凑。"
    )


# --- scenes -----------------------------------------------------------------


def scene_rainbow(index: int) -> tuple[Image.Image, dict]:
    """After-rain worlds. Five shots = five weathers, same category, not one template."""
    variants = (
        {  # 1 雨后放晴
            "sky": [(0.0, (78, 158, 214)), (0.22, (132, 196, 232)), (0.48, (255, 232, 186)), (1.0, (255, 244, 214))],
            "sun": (930, 110, 78, (255, 220, 130)),
            "title": (28, 42, 62),
            "sub": (196, 72, 58),
            "hill1": (122, 176, 118, 120),
            "hill2": (74, 142, 92, 170),
            "hill3": (255, 244, 214, 255),
            "leaf": (70, 138, 86, 210),
            "rain": False,
            "double": False,
            "dusk": False,
            "arc": (W // 2, 920, 680, 30, 190, 196, 346),
        },
        {  # 2 云开
            "sky": [(0.0, (96, 168, 214)), (0.3, (186, 216, 232)), (0.55, (255, 236, 210)), (1.0, (246, 232, 196))],
            "sun": (160, 150, 54, (255, 236, 180)),
            "title": (36, 52, 74),
            "sub": (186, 78, 64),
            "hill1": (110, 166, 124, 110),
            "hill2": (68, 132, 96, 165),
            "hill3": (246, 236, 210, 255),
            "leaf": (62, 128, 90, 210),
            "rain": False,
            "double": False,
            "dusk": False,
            "arc": (420, 980, 580, 24, 150, 210, 350),
        },
        {  # 3 双虹薄阴
            "sky": [(0.0, (118, 164, 196)), (0.28, (176, 200, 214)), (0.52, (232, 214, 186)), (1.0, (236, 226, 200))],
            "sun": None,
            "title": (40, 54, 72),
            "sub": (168, 70, 58),
            "hill1": (108, 158, 122, 115),
            "hill2": (70, 124, 90, 168),
            "hill3": (236, 226, 200, 255),
            "leaf": (58, 118, 82, 210),
            "rain": True,
            "double": True,
            "dusk": False,
            "arc": (W // 2 + 40, 940, 600, 26, 150, 200, 338),
        },
        {  # 4 金晖
            "sky": [(0.0, (92, 140, 196)), (0.26, (255, 176, 110)), (0.5, (255, 214, 150)), (1.0, (255, 228, 176))],
            "sun": (120, 260, 90, (255, 186, 90)),
            "title": (62, 42, 36),
            "sub": (184, 78, 48),
            "hill1": (168, 128, 72, 130),
            "hill2": (128, 96, 58, 175),
            "hill3": (255, 228, 176, 255),
            "leaf": (118, 128, 64, 210),
            "rain": False,
            "double": False,
            "dusk": False,
            "arc": (700, 1020, 560, 24, 140, 188, 332),
        },
        {  # 5 黄昏
            "sky": [(0.0, (32, 40, 78)), (0.28, (86, 58, 120)), (0.5, (196, 92, 86)), (1.0, (48, 44, 58))],
            "sun": (900, 240, 64, (255, 198, 140)),
            "title": (255, 246, 232),
            "sub": (255, 186, 150),
            "hill1": (58, 72, 70, 140),
            "hill2": (36, 48, 52, 190),
            "hill3": (40, 38, 48, 255),
            "leaf": (40, 64, 52, 220),
            "rain": False,
            "double": False,
            "dusk": True,
            "arc": (W // 2 - 30, 980, 620, 22, 90, 200, 340),
        },
    )
    v = variants[max(0, min(4, index - 1))]
    rng = random.Random(17 + index * 91)
    sky = vgrad(v["sky"]).convert("RGBA")

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    if v["sun"]:
        sx, sy, sr, sc = v["sun"]
        gd.ellipse((sx - sr * 2, sy - sr * 2, sx + sr * 2, sy + sr * 2), fill=sc + (40,))
        gd.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=sc + (160,))
        gd.ellipse((sx - int(sr * 0.55), sy - int(sr * 0.55), sx + int(sr * 0.55), sy + int(sr * 0.55)), fill=(255, 248, 220, 200))
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    sky = Image.alpha_composite(sky, glow)

    clouds = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ca = 55 if not v["dusk"] else 28
    stamp_cloud(clouds, 200, 250, 300, 100, (255, 255, 255, ca + 10))
    stamp_cloud(clouds, 720, 300, 260, 88, (255, 255, 255, ca))
    stamp_cloud(clouds, 480, 180, 220, 72, (255, 255, 255, ca - 8))
    if v["rain"]:
        stamp_cloud(clouds, 400, 240, 360, 120, (220, 228, 236, 70))
    sky = Image.alpha_composite(sky, clouds)
    # 太阳/月亮画在云之后，避免被盖成一块淡色
    if v["sun"]:
        sx, sy, sr, sc = v["sun"]
        disc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(disc)
        dd.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=sc + (200,))
        dd.ellipse(
            (sx - int(sr * 0.58), sy - int(sr * 0.58), sx + int(sr * 0.58), sy + int(sr * 0.58)),
            fill=(255, 248, 220, 230),
        )
        sky = Image.alpha_composite(sky, disc.filter(ImageFilter.GaussianBlur(1)))

    cx, cy, r0, band, alpha, start, end = v["arc"]
    sky = Image.alpha_composite(sky, rainbow_arc((W, H), cx, cy, r0, band, alpha, start, end, blur=3))
    if v["double"]:
        sky = Image.alpha_composite(
            sky, rainbow_arc((W, H), cx, cy + 20, int(r0 * 1.18), band - 4, max(40, alpha // 3), start - 4, end + 4, blur=4)
        )

    hills = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hills)
    hd.polygon(
        [(0, 1580), (140, 1460), (300, 1540), (480, 1400), (700, 1500), (900, 1420), (1080, 1520), (1080, 1920), (0, 1920)],
        fill=v["hill1"],
    )
    hd.polygon(
        [(0, 1700), (200, 1588), (420, 1680), (640, 1560), (860, 1660), (1080, 1580), (1080, 1920), (0, 1920)],
        fill=v["hill2"],
    )
    trunk = (92, 70, 48, 220) if not v["dusk"] else (40, 32, 28, 220)
    for tx, ty, th in ((90, 1688, 70), (210, 1660, 92), (980, 1640, 80), (880, 1690, 56)):
        tree(hd, tx, ty, th, v["leaf"], trunk)
    house(hd, 760, 1678, 0.95)
    figure_umbrella(hd, 160, 1668)
    hd.polygon(
        [(0, 1820), (280, 1740), (560, 1810), (840, 1730), (1080, 1788), (1080, 1920), (0, 1920)],
        fill=v["hill3"],
    )
    sky = Image.alpha_composite(sky, hills)
    puddle(sky, 70, 1808, 220, 56)
    puddle(sky, 780, 1816, 180, 44)

    overlay = ImageDraw.Draw(sky)
    bird_c = (40, 50, 70, 90) if not v["dusk"] else (255, 220, 190, 70)
    birds(overlay, rng, bird_c)
    if v["rain"]:
        for _ in range(55):
            x = rng.randint(20, W - 20)
            y = rng.randint(80, 900)
            overlay.line((x, y, x + 4, y + 22), fill=(255, 255, 255, 50), width=2)
    if v["dusk"]:
        for _ in range(28):
            x, y = rng.randint(40, W - 40), rng.randint(40, 420)
            r = rng.choice((1, 1, 2))
            overlay.ellipse((x, y, x + r, y + r), fill=(255, 236, 200, rng.randint(90, 180)))

    rgb = grain(sky.convert("RGB"), 12, 0.035)
    ink = {
        "title": v["title"],
        "sub": v["sub"],
        "shadow": (0, 0, 0, 70) if v["dusk"] else (36, 64, 92, 55),
        "bar": RAINBOW,
    }
    return rgb, ink


def scene_night(index: int) -> tuple[Image.Image, dict]:
    bases = [
        [(0.0, (8, 16, 36)), (0.45, (18, 42, 72)), (1.0, (6, 18, 28))],
        [(0.0, (10, 14, 40)), (0.5, (24, 36, 70)), (1.0, (8, 22, 32))],
        [(0.0, (12, 10, 36)), (0.5, (40, 28, 64)), (1.0, (10, 16, 30))],
        [(0.0, (6, 20, 40)), (0.5, (16, 48, 70)), (1.0, (8, 24, 36))],
        [(0.0, (14, 12, 32)), (0.45, (50, 24, 48)), (1.0, (10, 14, 26))],
    ]
    sky = vgrad(bases[index - 1]).convert("RGBA")
    rng = random.Random(3 + index * 13)
    d = ImageDraw.Draw(sky)
    for _ in range(70):
        x, y = rng.randint(10, W - 10), rng.randint(10, 900)
        r = rng.choice((1, 1, 1, 2))
        d.ellipse((x, y, x + r, y + r), fill=(220, 230, 255, rng.randint(80, 200)))
    moon = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)
    mx, my, mr = (860, 180, 70) if index % 2 else (180, 200, 62)
    md.ellipse((mx - mr * 2, my - mr * 2, mx + mr * 2, my + mr * 2), fill=(180, 210, 255, 28))
    md.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=(236, 242, 255, 200))
    moon = moon.filter(ImageFilter.GaussianBlur(6))
    sky = Image.alpha_composite(sky, moon)
    water = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(water)
    for i in range(18):
        y = 1480 + i * 24
        a = 18 + i
        wd.arc((80, y, W - 80, y + 80), 0, 180, fill=(90, 170, 200, a), width=3)
    sky = Image.alpha_composite(sky, water.filter(ImageFilter.GaussianBlur(2)))
    rgb = grain(sky.convert("RGB"), 10, 0.04)
    return rgb, {
        "title": (236, 242, 255),
        "sub": (140, 200, 220),
        "shadow": (0, 0, 0, 80),
        "bar": [(236, 242, 255), (140, 200, 220), (180, 210, 255), (90, 170, 200)],
    }


def scene_water(index: int) -> tuple[Image.Image, dict]:
    skies = [
        [(0.0, (96, 168, 214)), (0.4, (186, 216, 230)), (1.0, (40, 110, 140))],
        [(0.0, (255, 176, 110)), (0.4, (255, 214, 160)), (1.0, (36, 96, 128))],
        [(0.0, (70, 130, 186)), (0.45, (140, 186, 214)), (1.0, (28, 80, 110))],
        [(0.0, (120, 186, 214)), (0.4, (230, 236, 220)), (1.0, (46, 118, 132))],
        [(0.0, (28, 36, 72)), (0.4, (90, 70, 120)), (1.0, (16, 40, 58))],
    ]
    sky = vgrad(skies[index - 1]).convert("RGBA")
    d = ImageDraw.Draw(sky)
    for i in range(5):
        y = 90 + i * 32
        d.arc((-80, y, W + 80, y + 70), 0, 180, fill=(255, 255, 255, 22), width=2)
    for i in range(22):
        y = 980 + i * 42
        a = 28 + (i % 5) * 6
        d.arc((-80, y, W + 80, y + 90), 0, 180, fill=(255, 255, 255, a), width=3)
    boat = [(140, 1810), (280, 1778), (420, 1810), (390, 1840), (170, 1840)]
    d.polygon(boat, fill=(186, 92, 58, 210))
    d.polygon([(280, 1778), (286, 1640), (298, 1778)], fill=(236, 220, 196, 220))
    rgb = grain(sky.convert("RGB"), 11, 0.03)
    dusk = index == 5
    return rgb, {
        "title": (255, 246, 232) if dusk else (24, 48, 72),
        "sub": (255, 196, 150) if dusk else (36, 110, 140),
        "shadow": (0, 0, 0, 70),
        "bar": [(40, 110, 140), (96, 168, 214), (186, 92, 58), (255, 214, 160)],
    }


def _fish_shape(d: ImageDraw.ImageDraw, x: int, y: int, s: float, fill, face: int = 1) -> None:
    body = [
        (x, y),
        (x + int(38 * s) * face, y - int(14 * s)),
        (x + int(78 * s) * face, y),
        (x + int(38 * s) * face, y + int(14 * s)),
    ]
    d.polygon(body, fill=fill)
    tail = [
        (x, y),
        (x - int(22 * s) * face, y - int(16 * s)),
        (x - int(22 * s) * face, y + int(16 * s)),
    ]
    d.polygon(tail, fill=fill)
    d.ellipse(
        (x + int(58 * s) * face - 4, y - 4, x + int(58 * s) * face + 4, y + 4),
        fill=(20, 32, 40, 180),
    )


def scene_fish(index: int) -> tuple[Image.Image, dict]:
    """Five fishing waters: stream dawn, lake noon, seawall overcast, dock dusk, rainy night."""
    variants = (
        {  # 1 溪流晨
            "sky": [(0.0, (255, 186, 120)), (0.38, (255, 220, 176)), (1.0, (46, 118, 128))],
            "water": (36, 108, 118, 230),
            "bank": (92, 118, 72, 230),
            "reed": (58, 96, 54, 220),
            "title": (28, 48, 42),
            "sub": (36, 110, 96),
            "sun": (860, 70, 980, 190, (255, 214, 130, 90)),
            "rain": False,
            "dock": False,
            "wall": False,
        },
        {  # 2 湖湾午
            "sky": [(0.0, (92, 168, 214)), (0.4, (176, 214, 232)), (1.0, (32, 96, 128))],
            "water": (28, 92, 124, 230),
            "bank": (70, 112, 78, 220),
            "reed": (48, 92, 58, 220),
            "title": (22, 44, 64),
            "sub": (28, 96, 128),
            "sun": (120, 80, 230, 190, (255, 236, 180, 70)),
            "rain": False,
            "dock": False,
            "wall": False,
        },
        {  # 3 海堤阴
            "sky": [(0.0, (132, 150, 164)), (0.42, (168, 180, 186)), (1.0, (28, 72, 92))],
            "water": (24, 70, 90, 235),
            "bank": (96, 104, 108, 230),
            "reed": (70, 86, 78, 200),
            "title": (28, 40, 48),
            "sub": (36, 88, 108),
            "sun": None,
            "rain": False,
            "dock": False,
            "wall": True,
        },
        {  # 4 码头昏
            "sky": [(0.0, (255, 120, 64)), (0.36, (214, 92, 78)), (1.0, (22, 48, 72))],
            "water": (18, 52, 78, 235),
            "bank": (72, 58, 48, 230),
            "reed": (64, 72, 52, 200),
            "title": (255, 236, 214),
            "sub": (255, 186, 120),
            "sun": (800, 90, 960, 250, (255, 160, 80, 80)),
            "rain": False,
            "dock": True,
            "wall": False,
        },
        {  # 5 夜雨码头
            "sky": [(0.0, (18, 28, 52)), (0.4, (28, 42, 72)), (1.0, (10, 28, 42))],
            "water": (12, 32, 48, 240),
            "bank": (36, 40, 48, 230),
            "reed": (32, 48, 44, 200),
            "title": (236, 244, 255),
            "sub": (140, 200, 220),
            "sun": (860, 60, 940, 140, (230, 230, 210, 50)),
            "rain": True,
            "dock": True,
            "wall": False,
        },
    )
    v = variants[index - 1]
    sky = vgrad(v["sky"]).convert("RGBA")
    d = ImageDraw.Draw(sky)
    if v["sun"]:
        x0, y0, x1, y1, col = v["sun"]
        d.ellipse((x0, y0, x1, y1), fill=col)

    water_y = 980
    water = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(water)
    wd.rectangle((0, water_y, W, H), fill=v["water"])
    for i in range(18):
        y = water_y + 24 + i * 48
        a = 22 + (i % 5) * 8
        wd.arc((-60, y, W + 60, y + 70), 0, 180, fill=(255, 255, 255, a), width=3)
    sky = Image.alpha_composite(sky, water)

    shore = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shore)
    if v["wall"]:
        sd.polygon([(-20, H), (220, H), (180, 860), (-20, 900)], fill=v["bank"])
        sd.rectangle((0, 860, 168, 980), fill=(120, 126, 130, 230))
        for x in range(8, 160, 28):
            sd.rectangle((x, 872, x + 16, 968), outline=(90, 96, 100, 180), width=2)
    else:
        sd.polygon([(-20, H), (260, H), (200, 900), (-20, 940)], fill=v["bank"])
    if v["dock"]:
        sd.rectangle((0, 900, 210, 948), fill=(92, 68, 48, 235))
        for x in (18, 78, 138, 188):
            sd.rectangle((x, 948, x + 16, 1180), fill=(72, 52, 36, 230))
        sd.ellipse((168, 868, 198, 898), fill=(255, 214, 120, 160 if index == 5 else 90))
    for i, x in enumerate((40, 78, 118, 980, 1020, 1054)):
        h = 160 + (i % 3) * 36
        sd.line((x, water_y + 40, x + 8, water_y + 40 - h), fill=v["reed"], width=5)
        sd.polygon(
            [(x + 8, water_y + 40 - h), (x + 28, water_y + 10 - h), (x + 4, water_y + 20 - h)],
            fill=v["reed"],
        )
    sky = Image.alpha_composite(sky, shore)

    gear = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gear)
    # 左侧真竿 + 线 + 漂，框外仍能看出在钓鱼
    gd.line((48, 1860, 210, 1180), fill=(92, 62, 36, 240), width=10)
    gd.line((210, 1180, 268, 1040), fill=(70, 48, 28, 240), width=6)
    gd.line((268, 1040, 430, 1128), fill=(230, 236, 240, 200), width=2)
    gd.ellipse((418, 1114, 446, 1154), fill=(214, 64, 52, 240))
    gd.rectangle((426, 1104, 438, 1118), fill=(236, 236, 232, 240))
    gd.ellipse((424, 1188, 440, 1204), fill=(48, 52, 58, 230))
    gd.line((432, 1154, 432, 1188), fill=(220, 226, 230, 180), width=2)
    _fish_shape(gd, 860, 1280, 1.15, (186, 206, 120, 210), face=-1)
    _fish_shape(gd, 980, 1460, 0.9, (120, 168, 176, 200), face=-1)
    _fish_shape(gd, 760, 1620, 1.0, (214, 168, 72, 200), face=1)
    sky = Image.alpha_composite(sky, gear)

    if v["rain"]:
        rain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rain)
        rng = random.Random(11 + index)
        for _ in range(90):
            x = rng.randint(0, W)
            y = rng.randint(80, H - 40)
            rd.line((x, y, x - 8, y + 28), fill=(210, 226, 240, 90), width=2)
        sky = Image.alpha_composite(sky, rain)

    rgb = grain(sky.convert("RGB"), 12, 0.04)
    return rgb, {
        "title": v["title"],
        "sub": v["sub"],
        "shadow": (0, 0, 0, 70),
        "bar": [(40, 110, 140), (96, 168, 214), (214, 64, 52), (186, 206, 120)],
    }


def scene_wood(index: int) -> tuple[Image.Image, dict]:
    tops = [(92, 58, 36), (110, 70, 42), (78, 50, 32), (120, 78, 48), (64, 40, 28)]
    bots = [(48, 30, 18), (56, 34, 20), (40, 26, 16), (64, 40, 22), (32, 20, 12)]
    sky = vgrad([(0.0, tops[index - 1]), (1.0, bots[index - 1])]).convert("RGBA")
    d = ImageDraw.Draw(sky)
    rng = random.Random(8 + index)
    for y in range(0, H, 5):
        off = int(10 * math.sin(y / 38 + index))
        col = (40 + rng.randint(0, 20), 24 + rng.randint(0, 10), 14, 50)
        d.line((0, y, W, y + off), fill=col, width=2)
    d.ellipse((860, 80, 1040, 260), fill=(255, 186, 90, 40))
    rgb = grain(sky.convert("RGB"), 18, 0.08)
    return rgb, {
        "title": (255, 236, 214),
        "sub": (232, 176, 120),
        "shadow": (0, 0, 0, 90),
        "bar": [(196, 140, 80), (120, 78, 48), (64, 40, 28), (232, 176, 120)],
    }


def scene_pitch(index: int) -> tuple[Image.Image, dict]:
    """Five hours on a grass pitch: dawn, noon, overcast, dusk, night flood."""
    skies = [
        [(0.0, (255, 176, 110)), (0.42, (255, 214, 170)), (1.0, (186, 210, 140))],
        [(0.0, (98, 168, 220)), (0.38, (186, 222, 255)), (1.0, (120, 168, 88))],
        [(0.0, (148, 168, 176)), (0.4, (176, 188, 180)), (1.0, (90, 124, 78))],
        [(0.0, (255, 120, 64)), (0.35, (255, 168, 90)), (0.7, (48, 92, 54))],
        [(0.0, (18, 28, 48)), (0.45, (28, 48, 40)), (1.0, (16, 36, 24))],
    ]
    sky = vgrad(skies[index - 1]).convert("RGBA")
    d = ImageDraw.Draw(sky)
    if index in (1, 4):
        d.ellipse((820, 70, 980, 230), fill=(255, 210, 120, 70))
    if index == 5:
        d.ellipse((860, 60, 940, 140), fill=(230, 230, 210, 40))
        for x in (80, 1000):
            d.polygon([(x, 420), (x + 18, 420), (x + 10, 900)], fill=(240, 230, 180, 28))
    grass = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grass)
    y0 = 1680
    gd.polygon([( -40, H), (W + 40, H), (W - 80, y0), (120, y0)], fill=(46, 122, 62, 235))
    for i in range(8):
        yy = y0 + i * 140
        col = (56, 140, 72, 80) if i % 2 == 0 else (36, 100, 52, 70)
        gd.rectangle((0, yy, W, yy + 140), fill=col)
    gd.ellipse((W // 2 - 90, 1760, W // 2 + 90, 1900), outline=(244, 247, 238, 160), width=4)
    gd.line((80, 1720, W - 80, 1720), fill=(244, 247, 238, 140), width=3)
    gd.rectangle((W // 2 - 160, 1688, W // 2 + 160, 1760), outline=(244, 247, 238, 150), width=3)
    grass = grass.filter(ImageFilter.GaussianBlur(1))
    sky = Image.alpha_composite(sky, grass)
    rgb = grain(sky.convert("RGB"), 14, 0.05)
    pitch_bar = [(46, 122, 62), (196, 92, 24), (244, 247, 238), (232, 176, 90)]
    inks = [
        {"title": (32, 42, 28), "sub": (196, 92, 24), "shadow": (40, 30, 20, 50), "bar": pitch_bar},
        {"title": (24, 40, 28), "sub": (196, 92, 24), "shadow": (20, 40, 20, 50), "bar": pitch_bar},
        {"title": (28, 36, 32), "sub": (180, 80, 28), "shadow": (20, 20, 20, 50), "bar": pitch_bar},
        {"title": (255, 236, 214), "sub": (255, 186, 120), "shadow": (20, 10, 0, 80), "bar": pitch_bar},
        {"title": (236, 244, 220), "sub": (232, 176, 90), "shadow": (0, 0, 0, 90), "bar": pitch_bar},
    ]
    return rgb, inks[index - 1]


def scene_paper(index: int) -> tuple[Image.Image, dict]:
    papers = [
        [(0.0, (246, 238, 220)), (1.0, (228, 214, 186))],
        [(0.0, (236, 242, 232)), (1.0, (210, 222, 200))],
        [(0.0, (242, 228, 232)), (1.0, (224, 206, 210))],
        [(0.0, (232, 236, 244)), (1.0, (206, 214, 228))],
        [(0.0, (248, 236, 214)), (1.0, (222, 200, 168))],
    ]
    sky = vgrad(papers[index - 1]).convert("RGBA")
    blobs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blobs)
    pal = [c + (36,) for c in RAINBOW]
    rng = random.Random(21 + index)
    for col in pal:
        x, y = rng.randint(40, W - 200), rng.randint(80, 700)
        bd.ellipse((x, y, x + rng.randint(120, 220), y + rng.randint(80, 150)), fill=col)
    blobs = blobs.filter(ImageFilter.GaussianBlur(24))
    sky = Image.alpha_composite(sky, blobs)
    d = ImageDraw.Draw(sky)
    d.rectangle((40, 40, W - 40, H - 40), outline=(180, 160, 130, 50), width=2)
    rgb = grain(sky.convert("RGB"), 16, 0.06)
    return rgb, {
        "title": (52, 40, 32),
        "sub": (168, 86, 58),
        "shadow": (80, 60, 40, 40),
        "bar": [(168, 86, 58), (180, 160, 130), (52, 40, 32), (210, 222, 200)],
    }


def scene_poster(motif: str, index: int) -> tuple[Image.Image, dict]:
    """只给铁道/工程品类：深蓝工程纸菱格。禁止套到虹/球/木。"""
    kind = resolve_motif(motif)
    tints = {
        "rail": ((10, 36, 82), (6, 18, 44), (56, 150, 220)),
        "rainbow": ((10, 36, 82), (6, 18, 44), (56, 150, 220)),
        "pitch": ((8, 40, 32), (4, 18, 16), (90, 176, 86)),
        "wood": ((42, 28, 18), (18, 12, 8), (210, 150, 88)),
        "night": ((10, 18, 48), (4, 8, 22), (120, 170, 220)),
        "water": ((8, 36, 64), (4, 16, 32), (80, 180, 210)),
        "fish": ((8, 36, 64), (4, 16, 32), (80, 180, 210)),
        "paper": ((24, 32, 48), (10, 14, 24), (180, 196, 214)),
    }
    top, bot, accent = tints.get(kind, tints["rail"])
    shift = (index - 3) * 3
    top = tuple(max(0, min(255, c + shift)) for c in top)
    bot = tuple(max(0, min(255, c + shift // 2)) for c in bot)
    sky = vgrad([(0.0, top), (1.0, bot)]).convert("RGBA")
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    step = 56
    a = 28
    for x in range(-H, W + H, step):
        gd.line((x, 0, x + H, H), fill=(255, 255, 255, a), width=1)
        gd.line((x, H, x + H, 0), fill=(255, 255, 255, a), width=1)
    sky = Image.alpha_composite(sky, grid)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((180, 520, 900, 1680), fill=accent + (28,))
    sky = Image.alpha_composite(sky, glow.filter(ImageFilter.GaussianBlur(48)))
    rgb = grain(sky.convert("RGB"), 10, 0.03)
    return rgb, {
        "title": (255, 255, 255),
        "sub": (186, 210, 230),
        "chip": (236, 244, 255),
        "accent": accent,
        "shadow": (0, 0, 0, 90),
        "bar": [accent],
    }


def with_poster_ink(ink: dict) -> dict:
    out = dict(ink)
    t = out["title"]
    lum = 0.299 * t[0] + 0.587 * t[1] + 0.114 * t[2]
    bars = out.get("bar") or [t]
    out.setdefault("accent", tuple(bars[0][:3]))
    out.setdefault("chip", (236, 244, 255) if lum > 160 else t)
    out["_light_bg"] = lum < 160
    return out


def world(motif: str, index: int) -> tuple[Image.Image, dict]:
    kind = resolve_motif(motif)
    if kind == "rainbow":
        im, ink = scene_rainbow(index)
    elif kind == "night":
        im, ink = scene_night(index)
    elif kind == "water":
        im, ink = scene_water(index)
    elif kind == "fish":
        im, ink = scene_fish(index)
    elif kind == "wood":
        im, ink = scene_wood(index)
    elif kind == "pitch":
        im, ink = scene_pitch(index)
    elif kind == "rail":
        im, ink = scene_poster(motif, index)
    else:
        im, ink = scene_paper(index)
    return im, with_poster_ink(ink)


def paint_intro(base: Image.Image, title: str, sub: str, ink: dict, chip: str) -> Image.Image:
    layer = base.convert("RGBA")
    title_lines, title_f = wrap_title(title, max_w=960, start=56)
    sub_f = font(26, bold=False)
    chip_f = font(22, bold=True)
    dtmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    line_h = int(title_f.size * 1.12)

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    title_top = 118
    for i, line in enumerate(title_lines):
        tracked_text(sd, line, title_top + i * line_h + 2, title_f, ink["shadow"], tracking=1.2)
    sw = dtmp.textlength(sub, font=sub_f)
    sy = title_top + len(title_lines) * line_h + 8
    sd.text(((W - sw) / 2, sy + 1), sub, fill=ink["shadow"], font=sub_f)
    layer = Image.alpha_composite(layer, shadow.filter(ImageFilter.GaussianBlur(4)))

    d = ImageDraw.Draw(layer)
    if chip:
        cw = dtmp.textlength(chip, font=chip_f) + 52
        ch = 44
        cx0 = (W - cw) / 2
        cy0 = 46
        pill = (20, 24, 32, 38) if ink.get("_light_bg") else (255, 255, 255, 28)
        d.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + ch), radius=22, fill=pill)
        d.ellipse((cx0 + 10, cy0 + 10, cx0 + 34, cy0 + 34), fill=ink["accent"] + (230,))
        d.text((cx0 + 42, cy0 + 8), chip, fill=ink["chip"] + (255,), font=chip_f)

    for i, line in enumerate(title_lines):
        tracked_text(d, line, title_top + i * line_h, title_f, ink["title"] + (255,), tracking=1.2)
    d.text(((W - sw) / 2, sy), sub, fill=ink["sub"] + (255,), font=sub_f)
    return layer.convert("RGB")


def strip_chrome(src: Image.Image, crop_top: float) -> Image.Image:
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
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), radius=r, fill=255)
    im.putalpha(mask)
    return im


def fit_phone(src: Image.Image, box_w: int, box_h: int) -> Image.Image:
    sw, sh = src.size
    scale = min(box_w / sw, box_h / sh)
    nw, nh = max(1, int(sw * scale)), max(1, int(sh * scale))
    src = src.resize((nw, nh), Image.Resampling.LANCZOS)
    sample = src.getpixel((2, 2))
    bg = sample[:3] if isinstance(sample, tuple) else (231, 241, 250)
    canvas = Image.new("RGB", (box_w, box_h), bg)
    canvas.paste(src, ((box_w - nw) // 2, (box_h - nh) // 2))
    return canvas


def compose(
    shot: Path,
    title: str,
    sub: str,
    dest: Path,
    crop_top: float,
    motif: str,
    index: int,
    chip: str,
) -> None:
    canvas, ink = world(motif, index)
    canvas = paint_intro(canvas, title, sub, ink, chip)

    bezel = 14
    raw = strip_chrome(Image.open(shot), crop_top)
    sw, sh = raw.size
    max_w, max_h = 720, 1480
    scale = min(max_w / sw, max_h / sh)
    inner_w, inner_h = max(1, int(sw * scale)), max(1, int(sh * scale))
    frame_w, frame_h = inner_w + bezel * 2, inner_h + bezel * 2
    pad_x = (W - frame_w) // 2
    top = 268
    radius = 52

    phone = rounded(fit_phone(raw, inner_w, inner_h), radius - 10)
    base = canvas.convert("RGBA")

    shadow = Image.new("RGBA", (frame_w + 80, frame_h + 80), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (24, 36, frame_w + 24, frame_h + 28), radius=radius, fill=(0, 0, 0, 110)
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    base.alpha_composite(shadow, (pad_x - 24, top - 12))

    shell = Image.new("RGBA", (frame_w + 16, frame_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shell)
    sd.rounded_rectangle((0, 0, frame_w - 1, frame_h - 1), radius=radius, fill=(18, 22, 28, 255))
    # 侧键，像真机不是白卡片
    sd.rounded_rectangle((frame_w - 4, 220, frame_w + 8, 300), radius=3, fill=(18, 22, 28, 255))
    sd.rounded_rectangle((frame_w - 4, 330, frame_w + 8, 430), radius=3, fill=(18, 22, 28, 255))
    base.alpha_composite(shell, (pad_x, top))
    base.alpha_composite(phone, (pad_x + bezel, top + bezel))
    dest.parent.mkdir(parents=True, exist_ok=True)
    base.convert("RGB").save(dest, "PNG", optimize=True)
    print("wrote", dest, dest.stat().st_size)


def crop_for(path: Path, index: int) -> float:
    # 真机框里保留界面；只裁掉底部小横条。海报标题区另外禁止写应用名。
    return 0.0


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument(
        "--style",
        choices=["classic", "bento"],
        default="classic",
        help="classic=铁道模型排版壳（vivo）；bento=小米 5 屏暗色微光 Bento 科技海报（需 --bento-spec 或 --shot/--title/--sub）。",
    )
    p.add_argument(
        "--bento-spec",
        default="",
        help="bento 模式 JSON 配置文件路径（含 accent / chip / app_name / 5 张 slides 及 cards）。",
    )
    p.add_argument(
        "--accent",
        default="#7B5CFF",
        help="bento 模式主色十六进制（如 #7B5CFF 或 #16A34A），不传 --bento-spec 时生效。",
    )
    p.add_argument(
        "--app-name",
        default="",
        help="本包商店应用名，仅用于海报违禁自检（禁止印进标题区）。",
    )
    p.add_argument(
        "--motif",
        default="",
        help="classic 模式本包内容主题：比分/pitch、虹/rainbow、木/wood、铁道/rail。从 INTAKE 抄，classic 模式必填。",
    )
    p.add_argument("--shot", action="append", default=[])
    p.add_argument("--title", action="append", default=[])
    p.add_argument("--sub", action="append", default=[])
    p.add_argument("--chip", default="", help="顶栏 Chip，品类/台名，禁止商店应用名")
    args = p.parse_args()

    chosen = _font_file()
    if chosen is None:
        raise SystemExit(
            "这台电脑没有可用中文字体，无法合成商店图。"
            "请安装 Noto Sans CJK、Source Han Sans、微软雅黑或 PingFang。"
        )
    print("store-shot font", chosen)
    out = Path(args.out)

    if args.style == "bento":
        from bento_poster import render_bento_slide, render_from_spec

        banned = ["认彩虹", "CAST", "cast"]
        if args.app_name:
            banned.append(args.app_name)
        if args.bento_spec:
            render_from_spec(Path(args.bento_spec), out, font, banned_names=banned)
            return
        if not (len(args.shot) == len(args.title) == len(args.sub)) or not args.shot:
            raise SystemExit("bento 模式请传 --bento-spec <json> 或成套的 --shot / --title / --sub")
        chip = args.chip or "实用工具"
        for i, (s, t, u) in enumerate(zip(args.shot, args.title, args.sub), 1):
            slide = {
                "shot": s,
                "title": t,
                "sub": u,
                "chip": chip,
                "module": f"核心功能 · 0{i}",
                "kicker": u,
                "badge": chip,
                "cards": [],
            }
            render_bento_slide(
                slide,
                index=i,
                dest=out / f"feature-{i:02d}.png",
                font_fn=font,
                default_accent=args.accent,
                default_chip=chip,
                banned_names=banned,
            )
        return

    if not args.motif:
        raise SystemExit("classic 模式必须传 --motif（从本包应用内容抽，禁止空着落到彩虹）")
    if not args.chip:
        raw = args.motif
        if "比分" in raw:
            args.chip = "比分台"
        elif "计分" in raw:
            args.chip = "计分台"
        elif "走位" in raw:
            args.chip = "走位台"
        else:
            args.chip = {
                "rainbow": "配比台",
                "pitch": "球场台",
                "wood": "木作台",
                "night": "夜空台",
                "water": "水面台",
                "fish": "记竿台",
                "rail": "铁道台",
                "paper": "工作台",
            }[resolve_motif(args.motif)]
    if not (len(args.shot) == len(args.title) == len(args.sub)):
        raise SystemExit("--shot / --title / --sub must be same count")
    banned = ["认彩虹", "CAST", "cast"]
    if args.app_name:
        banned.append(args.app_name)
    for t, u in zip(args.title, args.sub):
        blob = t + u + (args.chip or "")
        for b in banned:
            if b.lower() in blob.lower():
                raise SystemExit(f"store shot copy must not include app name: {b!r} in {t!r}/{u!r}/{args.chip!r}")
    print("store-shot motif", resolve_motif(args.motif), "from", args.motif)
    for i, (s, t, u) in enumerate(zip(args.shot, args.title, args.sub), 1):
        compose(
            Path(s),
            t,
            u,
            out / f"feature-{i:02d}.png",
            crop_for(Path(s), i),
            args.motif,
            i,
            args.chip,
        )


if __name__ == "__main__":
    main()
