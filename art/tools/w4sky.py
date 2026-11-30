"""World 4's sky and haze gradients (SPEC 14.9; docs/STYLE-world4.md sections 2-3): the colour of COLOR00 on each of the 232 lines 24-255.

One curve for the whole picture, not two: the sky's stops (top, mid, H) and the haze's (H, V) are joined by a monotone cubic (PCHIP) per channel, so the slope is
continuous at the mid stop and at the horizon H (a soft glow, no kink and no plateau of two equal lines where the sky ends and the haze starts).
  * AGA: the curve in 24 bits, rounded to the nearest 8-bit level per channel (256 steps a channel: no dither).
  * OCS: the same curve in 12 bits, one colour a line. The line a copper can write is a single 12-bit colour, so the banding is hidden by choosing the lines:
    vector error diffusion down the picture over the eight floor/ceil corners of the ideal colour, the error measured in luma and chroma with the weights the eye
    has (green and luma first, blue last): the dither lands on blue and on the luma axis, not on a single channel, so a band edge softens into a two-line
    texture instead of the hue streaks (a green or a magenta line in a navy sky) that per-channel thresholds make.
Pure Python, no numpy needed for the maths (the converter's other parts need it). `python w4sky.py` prints the numbers the unit check asserts.
"""
import math

SKY_LINES, HAZE_LINES = 106, 126
LINES = SKY_LINES + HAZE_LINES
KNEE = 0.55            # where the sky's mid stop sits in the sky's lines (as w4lib.grad3)


def expand12(c):
    """0xRGB -> (r, g, b) in 0..255 (each nibble x 17)"""
    return tuple(((c >> s) & 15) * 17.0 for s in (8, 4, 0))


def split24(c):
    return tuple(float((c >> s) & 255) for s in (16, 8, 0))


def aga_mid(M):
    """the AGA sky's mid stop: the OCS mid (12 bits, x 17) shifted by the AGA top and H against their OCS values, weighted by where the mid sits (STYLE-world4 section 3
    gives the AGA top, H and V only; the picture must be the same as OCS, so the mid is the OCS mid with the AGA tint)"""
    top, h, v = [int(x, 16) for x in M["aga"]]
    ot, om, oh = expand12(M["sky_top"]), expand12(M["sky_mid"]), expand12(M["H"])
    at, ah = split24(top), split24(h)
    return tuple(max(0.0, min(255.0, om[i] + (1 - KNEE) * (at[i] - ot[i]) + KNEE * (ah[i] - oh[i]))) for i in range(3))


def pchip(xs, ys, x):
    """monotone cubic Hermite interpolation (Fritsch-Carlson) of one channel"""
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0       # a local extremum (the horizon glow): flat there
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    for i in range(n - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / h[i]
            t2, t3 = t * t, t * t * t
            return ((2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h[i] * m[i] +
                    (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h[i] * m[i + 1])
    return ys[-1]


def stops(M, aga):
    """(x, (r, g, b) 0..255) of top, mid, H, V: x is the line index 0..231 (the sky's last line 105 is H, the haze's last 231 is V)"""
    kx = int(round(SKY_LINES * KNEE)) - 1
    if aga:
        top, h, v = [int(x, 16) for x in M["aga"]]
        cols = [split24(top), aga_mid(M), split24(h), split24(v)]
    else:
        cols = [expand12(M[k]) for k in ("sky_top", "sky_mid", "H", "V")]
    return [0, kx, SKY_LINES - 1, LINES - 1], cols


def ideal(M, aga):
    """the 232 ideal colours, (r, g, b) floats 0..255"""
    xs, cols = stops(M, aga)
    out = []
    for line in range(LINES):
        out.append(tuple(max(0.0, min(255.0, pchip(xs, [c[k] for c in cols], float(line)))) for k in range(3)))
    return out


def aga24(M):
    """-> 232 x 0x00RRGGBB, the curve rounded to 8 bits a channel"""
    out = []
    for r, g, b in ideal(M, True):
        out.append((int(round(r)) << 16) | (int(round(g)) << 8) | int(round(b)))
    return out


# the weights of the choice: error in luma first, then the two chroma axes twice as dear (a fine line texture is allowed to be luma, never a hue: the
# dark navy sky shows a one-level red or green line as a coloured stripe); a nibble step is 17 / 255 of full scale. The METRIC the checks quote
# (`line_error`, weights 1 / 0.45 / 0.45) is not the choice's: the choice is judged by a fixed ruler
W_Y, W_CB, W_CR = 1.0, 2.0, 2.0
M_Y, M_CB, M_CR = 1.0, 0.45, 0.45


def _yuv(d):
    """a colour DIFFERENCE (r, g, b) in 12-bit levels -> (luma, blue-luma, red-luma)"""
    r, g, b = d
    y = 0.299 * r + 0.587 * g + 0.114 * b
    return y, b - y, r - y


def _cost(d):
    y, cb, cr = _yuv(d)
    return W_Y * y * y + W_CB * cb * cb + W_CR * cr * cr


def _metric(d):
    y, cb, cr = _yuv(d)
    return M_Y * y * y + M_CB * cb * cb + M_CR * cr * cr


def _chroma(d):
    y, cb, cr = _yuv(d)
    return cb * cb + cr * cr


def ocs12(M):
    """-> 232 x 0xRGB: one 12-bit colour a line, vector error diffusion down the picture (see the module note)"""
    ide = ideal(M, False)
    err = (0.0, 0.0, 0.0)
    out = []
    for r, g, b in ide:
        t = (r / 17.0 + err[0], g / 17.0 + err[1], b / 17.0 + err[2])
        base = [int(math.floor(v)) for v in t]
        best = None
        for mask in range(8):
            cand = [max(0, min(15, base[k] + ((mask >> k) & 1))) for k in range(3)]
            d = tuple(cand[k] - t[k] for k in range(3))
            c = _cost(d)
            if best is None or c < best[0]:
                best = (c, cand)
        cand = best[1]
        err = tuple(t[k] - cand[k] for k in range(3))
        # the error that cannot be reached (a clipped channel) is dropped, not carried
        err = tuple(max(-1.0, min(1.0, e)) for e in err)
        out.append((cand[0] << 8) | (cand[1] << 4) | cand[2])
    return out


def gradients(M):
    """-> (sky OCS 106 words, haze OCS 126 words, sky AGA 106 x 0x00RRGGBB, haze AGA 126): the file's four gradient parts"""
    o = ocs12(M)
    a = aga24(M)
    return o[:SKY_LINES], o[SKY_LINES:], a[:SKY_LINES], a[SKY_LINES:]


def line_error(M, words, chroma=False):
    """per line, the weighted colour error (luma / chroma cost, in 12-bit levels squared) of the OCS words against the ideal curve; chroma=True: the hue error alone"""
    ide = ideal(M, False)
    out = []
    for w, (r, g, b) in zip(words, ide):
        c = ((w >> 8) & 15, (w >> 4) & 15, w & 15)
        d = (c[0] - r / 17.0, c[1] - g / 17.0, c[2] - b / 17.0)
        out.append(_chroma(d) if chroma else _metric(d))
    return out


if __name__ == "__main__":
    import sys
    sys.path.insert(0, "..")
    MS = dict(sky_top=0x002, sky_mid=0x225, H=0x965, V=0x321, aga=("001122", "BB7755", "332211"))
    for k in ("sky_top", "sky_mid", "H", "V"):
        MS[k] = expand12(MS[k]) and MS[k]
    o = ocs12(MS)
    print(" ".join("%03X" % v for v in o[:40]))
    a = aga24(MS)
    print(" ".join("%06X" % v for v in a[:10]), "...", "%06X" % a[SKY_LINES - 1], "%06X" % a[SKY_LINES], "%06X" % a[-1])
