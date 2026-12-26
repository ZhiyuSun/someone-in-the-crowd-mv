#!/usr/bin/env python3
"""Covers for Bilibili, WeChat Channels, Xiaohongshu and Douyin, all cut from one 4K frame of the last chord.

    python covers.py            needs `python render.py prep` first; writes to out/covers/

The Chinese line is set in Noto Sans CJK Black. If fontconfig cannot find it, point MV_CJK_FONT at a font file.
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.environ["MV_SCALE"] = "2"  # before the engine is loaded: this one frame is drawn at 3840x2160
sys.path.insert(0, str(ROOT / "mv"))

import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

from paths import OUT, TITLE_FONT, WORK  # noqa: E402

MOMENT = 253.3  # seconds
INK, YELLOW, WHITE = (18, 16, 58), (255, 222, 64), (255, 252, 244)
SUBTITLE = "《爱乐之城》自制动画MV"
ONE = [[("SOMEONE", YELLOW), (" IN THE CROWD", WHITE)]]
TWO = [[("SOMEONE", YELLOW)], [("IN THE CROWD", WHITE)]]
# platform, width, height, title lines, title width, top margin, line gap, size of the Chinese line
COVERS = [
    ("bilibili", 1920, 1080, ONE, 1560, 72, 34, 72),
    ("bilibili", 1440, 1080, ONE, 1230, 156, 26, 58),
    ("shipinhao", 1080, 1260, TWO, 800, 48, 30, 56),
    ("shipinhao", 1920, 1080, ONE, 1560, 72, 34, 72),
    ("xiaohongshu", 1080, 1440, TWO, 880, 66, 34, 62),
    ("douyin", 1080, 1440, TWO, 880, 66, 34, 62),
    ("douyin", 1920, 1080, ONE, 1560, 72, 34, 72),
]


def base():
    path = WORK / "cover_base.png"
    if not path.exists():
        import act4
        import core

        cv2.imwrite(str(path), core.finish2(act4.chord(MOMENT), round(MOMENT * 30)))
    return Image.open(path).convert("RGB")


def chinese_font():
    if os.environ.get("MV_CJK_FONT"):
        return os.environ["MV_CJK_FONT"], 0
    query = ["fc-match", "-f", "%{family}|%{file}|%{index}", "Noto Sans CJK SC:style=Black"]
    try:
        family, path, index = subprocess.run(query, capture_output=True, text=True, check=True).stdout.split("|")
    except (OSError, ValueError, subprocess.CalledProcessError):
        family = ""
    if "CJK" not in family:
        sys.exit("Noto Sans CJK not found. Install it, or set MV_CJK_FONT to a Chinese font file.")
    return path, int(index) & 0xFFFF


def latin(size):
    return ImageFont.truetype(str(TITLE_FONT), size)


def width_of(line, font, tracking):
    return sum(font.getlength(ch) + tracking for text, _ in line for ch in text) - tracking


def fit(line, width, tracking):
    size = 20
    while width_of(line, latin(size + 2), (size + 2) * tracking) < width:
        size += 2
    return size


def cover(picture, cjk, w, h, lines, width, top, gap, cn_size, out):
    """title lines are all set to the same width, then the Chinese line, on sky darkened just enough to read them"""
    bw, bh = picture.size
    s = min(bw / w, bh / h)
    cw, ch_ = w * s, h * s
    box = (int((bw - cw) / 2), int((bh - ch_) / 2), int((bw + cw) / 2), int((bh + ch_) / 2))
    im = picture.crop(box).resize((w, h), Image.LANCZOS)
    glyphs, y = [], top
    for line in lines:
        size = fit(line, width, 0.02)
        font = latin(size)
        y += -font.getbbox("H", anchor="ls")[1]
        x = w / 2 - width_of(line, font, size * 0.02) / 2
        for text, colour in line:
            for ch in text:
                glyphs.append((x, y, ch, font, colour, max(5, size // 18)))
                x += font.getlength(ch) + size * 0.02
        y += gap
    font = ImageFont.truetype(cjk[0], cn_size, index=cjk[1])
    y += int(cn_size * 0.86)
    x = w / 2 - sum(font.getlength(ch) for ch in SUBTITLE) / 2
    for ch in SUBTITLE:
        glyphs.append((x, y, ch, font, WHITE, max(4, cn_size // 10)))
        x += font.getlength(ch)

    rows = np.arange(h)[:, None, None] / (y + cn_size * 0.9)
    k = np.clip(1 - rows**2.4, 0, 1) * 0.78
    im = Image.fromarray((np.asarray(im).astype(np.float32) * (1 - k) + np.array(INK, np.float32) * k).astype(np.uint8))
    shadow = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(shadow)
    for x, y, ch, font, _, stroke in glyphs:
        d.text((x + 3, y + 6), ch, font=font, fill=255, anchor="ls", stroke_width=stroke + 3)
    im = Image.composite(Image.new("RGB", (w, h), INK), im, shadow.filter(ImageFilter.GaussianBlur(11)))
    d = ImageDraw.Draw(im)
    for x, y, ch, font, _, stroke in glyphs:
        d.text((x, y), ch, font=font, fill=INK, anchor="ls", stroke_width=stroke, stroke_fill=INK)
    for x, y, ch, font, colour, _ in glyphs:
        d.text((x, y), ch, font=font, fill=colour, anchor="ls")
    im.save(out, quality=95, subsampling=0)
    print(out)


def main():
    if not (WORK / "ground.npy").exists():
        sys.exit("Run `python render.py prep` first.")
    folder = OUT / "covers"
    folder.mkdir(parents=True, exist_ok=True)
    picture, cjk = base(), chinese_font()
    for platform, w, h, *layout in COVERS:
        cover(picture, cjk, w, h, *layout, folder / f"cover_{platform}_{w}x{h}.jpg")


if __name__ == "__main__":
    main()
