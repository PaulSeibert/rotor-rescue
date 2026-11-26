"""Shared helpers for the World 3 "Highlands" style pass (Windows Python: needs Pillow + numpy).

Palettes (12-bit 0xRGB, pens 1-7 dark to light), the game's fixed PF1 pens, the HUD strip, line-dithered copper gradients,
blue noise, text-art reading, and pen-array <-> RGB helpers. The layout below is STYLE-world3.md section 2.
"""
import os, sys, math
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W4 = os.path.normpath(os.path.join(HERE, ".."))
W3 = W4
ROOT = os.environ.get("W4_ROOT", "//wsl.localhost/Ubuntu-24.04/home/amiga/games/first-w4style")
RAW = os.path.join(W3, "raw")
OUT = os.path.join(W3, "out")
W2ART = os.path.join(ROOT, "art", "world2")

# ---- layout (game lines) ------------------------------------------------------------------------------------------
HUD_END = 24                      # HUD lines 0-23
CEIL_Y, CEIL_H = 44, 41           # cloud-ceiling strip lines 44-84 (rows 0-2 and 38-40 empty)
FAR_Y, FAR_H = 88, 42             # far range lines 88-129 (rows 0-2 and 39-41 empty); /4
STRIP_Y, STRIP_H = 130, 126       # terrain strip lines 130-255, 1:1; row 0 empty of rock
GROUND_Y = 236                    # lowest floor (the game's GROUND_Y); strip rows 106-125 are always rock
SUMMIT_Y = 134                    # highest allowed rock top (strip row 4)


def h12(s):
    return int(s, 16)


def rgb12(c):
    return (((c >> 8) & 15) * 17, ((c >> 4) & 15) * 17, (c & 15) * 17)


def to12(rgb):
    r, g, b = rgb[:3]
    return ((r + 8) // 17 << 8) | ((g + 8) // 17 << 4) | ((b + 8) // 17)


def nearest(rgb, pal_rgb):
    best, bi = None, 0
    for i, p in enumerate(pal_rgb):
        d = 3 * (rgb[0] - p[0]) ** 2 + 4 * (rgb[1] - p[1]) ** 2 + 2 * (rgb[2] - p[2]) ** 2
        if best is None or d < best:
            best, bi = d, i
    return bi


def zoom(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


# ---- palettes ------------------------------------------------------------------------------------------------------
PF1 = [0x111, 0x564, 0x998, 0xFEC, 0xD42, 0xFC3, 0x36B]      # outline, olive, stone, cream, red, yellow, blue (pens 1-7)
CHAR2PF1 = {"K": 1, "O": 2, "S": 3, "W": 4, "R": 5, "Y": 6, "B": 7}
CHOPPER = {"K": 0x111, "D": 0x445, "M": 0x778, "L": 0xAAB, "W": 0xEEE, "R": 0xD22, "r": 0x811, "B": 0x38D, "G": 0xBEF,
           "O": 0xF70, "Y": 0xFE4}

HUD_BG = [0x88A, 0x558, 0x346, 0x235, 0x235, 0x234, 0x224, 0x224, 0x224, 0x124, 0x123, 0x123,
          0x123, 0x113, 0x113, 0x113, 0x113, 0x112, 0x112, 0x112, 0x112, 0x112, 0x99B, 0x001]
HUD_INK = [0xFFF, 0xFFE, 0xFFD, 0xFEB, 0xFD9, 0xFC7, 0xEB6, 0xDA5]

MISSIONS = [
    dict(key="m10", name="Night Docks", mood="sodium night",
         sky_top=0x002, sky_mid=0x225, H=0x965, V=0x321,
         far=[0x324, 0x435, 0x546, 0x657, 0xA85, 0xFC6, 0xFFD],
         strip=[0x011, 0x123, 0x234, 0x456, 0xC93, 0xFC6, 0xFFD],
         beam=(0xBDF, 0x7AD), wisp=(0xCA8, 0xA76, 0x865), aga=("001122", "BB7755", "332211")),
    dict(key="m11", name="Burning Block", mood="blue hour, fire",
         sky_top=0x024, sky_mid=0x37A, H=0xD86, V=0x532,
         far=[0x335, 0x446, 0x557, 0x768, 0xC74, 0xFB5, 0xFED],
         strip=[0x012, 0x124, 0x236, 0x469, 0xD63, 0xFB5, 0xFED],
         beam=(0xCEF, 0x8BD), wisp=(0xFB9, 0xD86, 0xA65), aga=("002244", "DD8866", "553322")),
    dict(key="m12", name="Last Light", mood="pink-orange last light",
         sky_top=0x426, sky_mid=0xB57, H=0xFA7, V=0x634,
         far=[0x635, 0x746, 0x857, 0xA68, 0xE85, 0xFDA, 0xFFE],
         strip=[0x213, 0x324, 0x535, 0x946, 0xE74, 0xFDA, 0xFFE],
         beam=(0xFEF, 0xDBD), wisp=(0xFDA, 0xF97, 0xC76), aga=("442266", "FFAA77", "663344")),
]
M10, M11, M12 = MISSIONS


def grad3(c0, c1, c2, n, knee=0.55):
    """three-stop line gradient c0 -> c1 (first `knee` of the lines) -> c2"""
    k = int(round(n * knee))
    a = grad12(c0, c1, k)
    b = grad12(c1, c2, n - k)
    return a + b


# ---- blue noise (the world 2 void-and-cluster map, 64 x 64, tileable) ------------------------------------------------
_BN = np.load(os.path.join(HERE, "bn64.npy"))


def bn(x, y):
    return float(_BN[int(y) % 64, int(x) % 64])


def hash01(*a):
    h = 2166136261
    for v in a:
        h = ((h ^ (int(v) & 0xFFFFFFFF)) * 16777619) & 0xFFFFFFFF
        h ^= h >> 13
        h = (h * 0x5bd1e995) & 0xFFFFFFFF
    return (h & 0xFFFFFF) / float(0x1000000)


# ---- line-dithered copper gradient --------------------------------------------------------------------------------
def grad12(c0, c1, n):
    """n lines of 12-bit colours from c0 to c1; the A500 look: each line is one 12-bit colour, neighbouring lines alternate
    between two adjacent levels in proportion (per channel thresholds differ so no hue fringe)."""
    out = []
    thr = [(0.0625, 0.5625, 0.3125, 0.8125), (0.4375, 0.9375, 0.1875, 0.6875), (0.25, 0.75, 0.0, 0.5)]
    a = [(c0 >> 8) & 15, (c0 >> 4) & 15, c0 & 15]
    b = [(c1 >> 8) & 15, (c1 >> 4) & 15, c1 & 15]
    for i in range(n):
        t = i / max(1, n - 1)
        ch = []
        for k in range(3):
            v = a[k] + (b[k] - a[k]) * t
            f = math.floor(v)
            ch.append(min(15, f + (1 if (v - f) > thr[k][i % 4] else 0)))
        out.append((ch[0] << 8) | (ch[1] << 4) | ch[2])
    return out


# ---- text art ------------------------------------------------------------------------------------------------------
def read_art(path):
    """-> (colors {char: 0xRGB}, [frame arrays of chars (h x w list of str)])"""
    colors, frames, cur = {}, [], None
    mode = None
    for line in open(path, encoding="utf8"):
        line = line.rstrip("\n").rstrip("\r")
        if line.startswith("#"):
            continue
        if line.strip() == "colors":
            mode = "c"; continue
        if line.strip() == "frame":
            mode = "f"; cur = []; frames.append(cur); continue
        if mode == "c" and line.strip():
            k, v = line.split()[:2]
            if v != "transparent":
                colors[k] = int(v, 16)
        elif mode == "f" and line:
            cur.append(line)
    return colors, frames


def pf1_pens(frame):
    """text-art frame (PF1 chars) -> pen array 0..7"""
    h, w = len(frame), len(frame[0])
    a = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x in range(w):
            a[y, x] = CHAR2PF1.get(frame[y][x], 0)
    return a


def chars_rgba(frame, colors):
    h, w = len(frame), len(frame[0])
    a = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            c = frame[y][x]
            if c in colors:
                a[y, x, :3] = rgb12(colors[c]); a[y, x, 3] = 255
    return a


def pen_rgba(pens, pal):
    lut = np.zeros((8, 4), np.uint8)
    for i, c in enumerate(pal):
        lut[i + 1, :3] = rgb12(c); lut[i + 1, 3] = 255
    return lut[pens]


# ---- the HUD strip of the mock-ups: the game's real font (w4font.FONT = the kit's g_pAgkFont8, 8x8 cells, letter in rows 0-6,
# ---- shadow one pixel right and down), the game's text positions (main.c: line 1 at x 0 y 3, line 2 at y 14 = RADAR_Y, skill at x 264)
from w4font import FONT as _FONT


def draw_text(img, x, y, s, ink_rows, shadow=0x001):
    """img: HxWx3 uint8; ink_rows: 8 12-bit colours (one per glyph row, the HUD's copper ink ramp); cell pitch 8"""
    for ch in s:
        g = _FONT.get(ch, _FONT[" "])
        for r in range(8):
            for c in range(8):
                if g[r] >> (7 - c) & 1:
                    xx, yy = x + c + 1, y + r + 1
                    if 0 <= xx < img.shape[1] and 0 <= yy < img.shape[0]:
                        img[yy, xx] = rgb12(shadow)
        for r in range(8):
            for c in range(8):
                if g[r] >> (7 - c) & 1:
                    xx = x + c
                    if 0 <= xx < img.shape[1]:
                        img[y + r, xx] = rgb12(ink_rows[r])
        x += 8


def hud(img, line1, line2, route=None):
    for y in range(24):
        img[y, :] = rgb12(HUD_BG[y])
    ink = HUD_INK
    draw_text(img, 0, 3, line1, ink)
    draw_text(img, 0, 14, line2[0], ink)
    draw_text(img, 264, 14, line2[1], ink)
    if route is not None:
        for i, (rx, col) in enumerate(route):
            img[15, rx] = rgb12(col)
