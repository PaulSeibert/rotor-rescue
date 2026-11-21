"""Shared helpers for the World 3 "Highlands" style pass (Windows Python: needs Pillow + numpy).

Palettes (12-bit 0xRGB, pens 1-7 dark to light), the game's fixed PF1 pens, the HUD strip, line-dithered copper gradients,
blue noise, text-art reading, and pen-array <-> RGB helpers. The layout below is STYLE-world3.md section 2.
"""
import os, sys, math
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W3 = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(W3, "..", ".."))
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
    dict(key="m7", name="Foothills", mood="alpine dawn",
         sky_top=0x236, H=0xFDC, V=0x98A, snowline=176,
         far=[0x345, 0x456, 0x568, 0x78A, 0x9AC, 0xDDE, 0xFFF],
         strip=[0x112, 0x435, 0x765, 0xC96, 0x9AC, 0xDDE, 0xFFF],
         ceil=[0x223, 0x435, 0x987, 0xCAA, 0xEDD, 0xFEE, 0xFFF],
         dots=[0x9AC, 0xEDE, 0xFFF], aga=("3366AA", "FFDDC0", "9988AA")),
    dict(key="m8", name="High Pass", mood="bright noon",
         sky_top=0x27D, H=0xBEF, V=0x7AC, snowline=190,
         far=[0x568, 0x79A, 0x8AC, 0xABD, 0xCDE, 0xDEF, 0xFFF],
         strip=[0x123, 0x445, 0x876, 0xCB8, 0x8CF, 0xDEF, 0xFFF],
         ceil=[0x234, 0x546, 0x78A, 0x9BD, 0xCDE, 0xEEF, 0xFFF],
         dots=[0xBDF, 0xFFF, 0xFFE], aga=("2277DD", "BBEEFF", "77AACC")),
    dict(key="m9", name="Cliff Ledges", mood="snow-storm dusk",
         sky_top=0x112, H=0x99A, V=0x234, snowline=200,
         far=[0x233, 0x344, 0x456, 0x568, 0x79A, 0xBCD, 0xEEF],
         strip=[0x011, 0x223, 0x445, 0xA87, 0x689, 0xBCD, 0xEEF],
         ceil=[0x011, 0x223, 0x445, 0x556, 0x778, 0x99A, 0xCA9],
         dots=[0x445, 0x889, 0xBBB], aga=("112233", "8899AA", "223344")),
]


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


# ---- a 5x7 pixel font for the HUD strip of the mock-ups ---------------------------------------------------------------
_F = {
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    " ": "00000 00000 00000 00000 00000 00000 00000", "-": "00000 00000 00000 11111 00000 00000 00000",
}


def draw_text(img, x, y, s, ink_rows, shadow=0x001):
    """img: HxWx3 uint8; ink_rows: 7 12-bit colours (one per glyph row, the HUD's copper ink ramp)."""
    for ch in s:
        g = _F.get(ch.upper(), _F[" "])
        for r, row in enumerate(g.split()):
            for c, b in enumerate(row):
                if b == "1":
                    xx, yy = x + c, y + r
                    if 0 <= xx + 1 < 320 and 0 <= yy + 1 < 256:
                        img[yy + 1, xx + 1] = rgb12(shadow)
        for r, row in enumerate(g.split()):
            for c, b in enumerate(row):
                if b == "1":
                    img[y + r, x + c] = rgb12(ink_rows[r])
        x += 6


def hud(img, line1, line2, route=None):
    for y in range(24):
        img[y, :] = rgb12(HUD_BG[y])
    ink = [HUD_INK[i] for i in (0, 1, 2, 3, 4, 5, 6)]
    draw_text(img, 8, 3, line1, ink)
    draw_text(img, 8, 13, line2[0], ink)
    draw_text(img, 320 - 8 - 6 * len(line2[1]), 13, line2[1], ink)
    if route is not None:
        for i, (rx, col) in enumerate(route):
            img[15, rx] = rgb12(col)
