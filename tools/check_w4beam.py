#!/usr/bin/env python3
"""W4 beam spike: reads screenshots (320x256 game coordinates) and says where the copper's spans really landed.

  check_w4beam.py probe SHOT.png [--csv]     tests/beamprobe.agk's picture: on lines 24-160 four edges at hp = 0x44 + k * step
                                             (step per 8-line band, 2..32 colour clocks): colours red, green, blue, then the sky.
  check_w4beam.py beams SHOT.png             a beam picture: per line the core's and halo's left and right edges, the 4 px grid check
  check_w4beam.py rows SHOT.png Y0 Y1        the colour runs of lines Y0..Y1 (to look at a line)

The probe's answer, per band: the WAIT-to-pixel latency (px) and the span widths the copper actually kept against the ones asked for.
Python 3, no third-party modules (a PNG reader is below).
"""
import struct
import sys
import zlib

HP0 = 0x40
STEPS = [2, 4, 6, 8, 10, 12, 14, 16, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44]   # (main.c's s_pBeamProbeStep)
PLANES6_FROM = 88   # game line where the far range's 6 planes begin


def read_png(path):
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos, idat, ihdr = 8, b"", None
    while pos < len(data):
        ln, typ = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", body)
        elif typ == b"IDAT":
            idat += body
        pos += 12 + ln
    w, h, depth, ctype, _, _, interlace = ihdr
    assert depth == 8 and interlace == 0 and ctype in (2, 6), "8-bit RGB(A), not interlaced"
    bpp = 3 if ctype == 2 else 4
    raw = zlib.decompress(idat)
    stride = w * bpp
    rows, prev = [], bytearray(stride)
    p = 0
    for _ in range(h):
        f = raw[p]
        line = bytearray(raw[p + 1:p + 1 + stride])
        p += 1 + stride
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if f == 1:
                line[i] = (line[i] + a) & 255
            elif f == 2:
                line[i] = (line[i] + b) & 255
            elif f == 3:
                line[i] = (line[i] + ((a + b) >> 1)) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if pa <= pb and pa <= pc else b if pb <= pc else c
                line[i] = (line[i] + pr) & 255
        rows.append(line)
        prev = line
    px = [[(r[x * bpp], r[x * bpp + 1], r[x * bpp + 2]) for x in range(w)] for r in rows]
    return w, h, px


def klass(c):
    """The probe's colours by their dominant channel (AGA's hi-only MOVE leaves the sky's low nibbles in them)."""
    r, g, b = c
    if r > 200 and g < 60 and b < 60:
        return "R"
    if g > 200 and r < 60 and b < 60:
        return "G"
    if b > 200 and r < 60 and g < 60:
        return "B"
    return "."


def runs(row):
    out, start, cur = [], 0, klass(row[0])
    for x in range(1, len(row)):
        k = klass(row[x])
        if k != cur:
            out.append((cur, start, x - start))
            start, cur = x, k
    out.append((cur, start, len(row) - start))
    return out


def probe(path, csv=False):
    w, h, px = read_png(path)
    print("line step(cck) | red start, green start, blue start, blue end (px) | gaps (px) | asked gaps (px)")
    bands = {}
    for i in range(137):
        y = 24 + i
        step = STEPS[(i >> 3) if i < 64 else 8 + ((i - 64) >> 3)]
        rs = {k: (s, n) for k, s, n in runs(px[y]) if k != "."}
        if not all(k in rs for k in "RGB"):
            continue
        r, g, b = rs["R"], rs["G"], rs["B"]
        asked = [(0x44 + k * step - HP0) * 2 for k in range(4)]   # px of each WAIT's position
        obs = [r[0], g[0], b[0], b[0] + b[1]]
        bands.setdefault((i >> 3, step, y >= PLANES6_FROM), []).append((obs, asked, y))
    print("band lines     planes step | latency px per edge (observed start - asked WAIT x) | observed gaps | asked gaps")
    for (band, step, six), lst in sorted(bands.items()):
        obs = [sorted(o[0][k] for o in lst)[len(lst) // 2] for k in range(4)]
        asked = lst[0][1]
        lat = [obs[k] - asked[k] for k in range(4)]
        og = [obs[k + 1] - obs[k] for k in range(3)]
        ag = [asked[k + 1] - asked[k] for k in range(3)]
        ys = [o[2] for o in lst]
        print("%2d   %3d-%3d    %d    %2d  | %-22s | %-14s | %s   (%d lines read)" % (
            band, min(ys), max(ys), 6 if six else 3, step, lat, og, ag, len(lst)))
    return bands


CHAIN = "RGBYCM"


def klass6(c):
    """The chain probe's six colours: red, green, blue, yellow, cyan, magenta (dominant channels; AGA leaves low nibbles)."""
    r, g, b = c
    hi = lambda v: v > 200
    lo = lambda v: v < 60
    if hi(r) and lo(g) and lo(b):
        return "R"
    if lo(r) and hi(g) and lo(b):
        return "G"
    if lo(r) and lo(g) and hi(b):
        return "B"
    if hi(r) and hi(g) and lo(b):
        return "Y"
    if lo(r) and hi(g) and hi(b):
        return "C"
    if hi(r) and lo(g) and hi(b):
        return "M"
    return "."


def cprobe(path, offset_lines=0):
    """tests/beamprobe.agk's chain probe: one WAIT (byte 0x44 + 2 * (line index & 15)) and seven MOVEs a line."""
    w, h, px = read_png(path)
    print("line idx planes | WAIT byte -> px asked | first colour at | widths of R G B Y C M (px)")
    firsts = {}
    for i in range(137):
        y = 24 + i
        row = px[y]
        out, start, cur = [], 0, klass6(row[0])
        for x in range(1, w):
            k = klass6(row[x])
            if k != cur:
                out.append((cur, start, x - start))
                start, cur = x, k
        out.append((cur, start, w - start))
        runs_ = {k: (s, n) for k, s, n in out if k in CHAIN}
        if "R" not in runs_:
            continue
        hp = 0x44 + ((i & 15) << 1)
        asked = (hp - HP0) * 2
        widths = [runs_[k][1] if k in runs_ else 0 for k in CHAIN]
        firsts.setdefault((y >= PLANES6_FROM, hp), []).append((runs_["R"][0], widths))
        if i % 16 == 0 or y in (88, 100, 128):
            print("%3d %3d    %d    |  0x%02X  -> %3d px      |  %3d (%+d)       | %s" % (
                y, i, 6 if y >= PLANES6_FROM else 3, hp, asked, runs_["R"][0], runs_["R"][0] - asked, widths))
    print()
    print("per WAIT byte (lines of the same byte, median): first colour's x and the median width of the chained colours")
    for (six, hp), lst in sorted(firsts.items()):
        xs = sorted(v[0] for v in lst)
        ws = sorted(v[1][1] for v in lst if v[1][1])   # (the second colour's: green)
        print("  planes %d  WAIT 0x%02X (px %3d)  lands at %3d  [%d lines]  width of a chained colour %s" % (
            6 if six else 3, hp, (hp - HP0) * 2, xs[len(xs) // 2], len(lst), ws[len(ws) // 2] if ws else "?"))


def rows(path, y0, y1):
    w, h, px = read_png(path)
    for y in range(y0, y1 + 1):
        print(y, " ".join("%s%d@%d" % (k, n, s) for k, s, n in runs(px[y]) if k != "."))


def beams(path):
    w, h, px = read_png(path)
    # a beam's pixels are bluish-white on the night's dark sky: B high, B >= R
    def lit(c):
        return c[2] > 150 and c[2] >= c[0] and c[1] > 120
    n = 0
    for y in range(24, 161, 4):
        xs = [x for x in range(w) if lit(px[y][x])]
        if xs:
            n += 1
            # groups of lit pixels
            groups, s, p = [], xs[0], xs[0]
            for x in xs[1:]:
                if x != p + 1:
                    groups.append((s, p))
                    s = x
                p = x
            groups.append((s, p))
            print(y, " ".join("%d-%d(%d)" % (a, b, b - a + 1) for a, b in groups))
    print("lines with beam pixels (of every 4th):", n)


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "probe":
        probe(sys.argv[2], "--csv" in sys.argv)
    elif len(sys.argv) >= 3 and sys.argv[1] == "cprobe":
        cprobe(sys.argv[2])
    elif len(sys.argv) >= 3 and sys.argv[1] == "beams":
        beams(sys.argv[2])
    elif len(sys.argv) >= 5 and sys.argv[1] == "rows":
        rows(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    else:
        print(__doc__)
        sys.exit(1)
