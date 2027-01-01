#!/usr/bin/env python3
"""SPEC 14.42: the storm flash's copper lists and pictures, checked against the twin run with the flash off.

    python3 tools/check_storm.py RUN TWIN [NORAIN]   (agk run -o folders of tests/storm/w4flash.agk, w4flash1.agk, w4flash2.agk)

Both runs save chip RAM and pictures at the same ticks (tools/gen_stormflash.py). This file knows nothing of the game's slots, offsets
or tables: it finds the world 4 game lists the way tools/check_wrap.py does (the sprite-pointer head, then decoding the list as the
copper does) and compares each list of RUN with the twin's list at the same address, entry by entry:
  - every entry's first word (a WAIT's position, a MOVE's register) is the same, and the lists have the same length: nothing moved;
  - a differing second word is ONLY the value of a line's COLOR00 MOVE (display lines 68-299; on AGA its low-nibble COLOR00 too) or of a
    MOVE to colours 9-15 (the pens): the flash never lands in a WAIT's mask, a BPLCON3, a pointer;
  - all of a list's flashed words are at ONE level: run = lift(twin, f) for one f of SPEC 14.41's sequences (normal 115 230 159 108 69 41
    20 8, reduced 64 90 128 90 61 36 18 8), the lift a + (15 - a) f / 256 a nibble (AGA lines: each 8-bit channel toward 255). No list
    holds two levels (a torn flash);
  - the levels follow the sequence picture by picture (one list shows F(n + 1), the other holds F(n)), and after the flash both lists
    are word for word the twin's (the put-back, AGA's low nibbles included);
  - pictures: at a peak every pixel that differs from the twin is the sky or a pen at the shown level, or a sprite colour at the
    chopper's cap (at most 141 / 256); colour 17's pixels (0x111, the outline) are the twin's; after the flash the picture is the twin's;
  - the rain (with NORAIN): against the twin with no rain every differing pixel is colour 25 (0xBEF), the rain's only pen.
Exit 0 on PASS, 1 on FAIL.
"""
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_wrap as cw   # (the copper decoding: list heads, WAITs, the $FFDF wrap)
sys.path.insert(0, os.path.expanduser('~/amiga-game-kit/harness'))
from agk.image import Image

SEQ = {0: [115, 230, 159, 108, 69, 41, 20, 8], 1: [64, 90, 128, 90, 61, 36, 18, 8]}   # SPEC 14.41
CAP = 141                                                                              # SPEC 14.42: the chopper's lift ceiling
LEVELS = sorted({0} | set(SEQ[0]) | set(SEQ[1]))
PEN_REGS = set(range(0x192, 0x1A0, 2))


def mix(a, b, f):
    return (a * (256 - f) + b * f + 128) >> 8


def lift12(c, f):
    return mix((c >> 8) & 15, 15, f) << 8 | mix((c >> 4) & 15, 15, f) << 4 | mix(c & 15, 15, f)


def lift24(hi, lo, f):
    oh = ol = 0
    for s in (0, 4, 8):
        v = mix(((hi >> s) & 15) << 4 | ((lo >> s) & 15), 255, f)
        oh |= (v >> 4) << s
        ol |= (v & 15) << s
    return oh, ol


def entries(mem, off, cap=4000):
    out = []
    for n in range(cap):
        a = off + 4 * n
        w = struct.unpack_from('>HH', mem, a)
        out.append(w)
        if w == (0xFFFF, 0xFFFE):
            break
    return out


def load(path):
    mem = open(path, 'rb').read()
    size = len(mem)
    while size > 0x40000 and mem[:size // 2] == mem[size // 2:size]:
        size //= 2
    return mem[:size]


def targets(E, aga):
    """Indices of the flash's targets in a decoded list: each display line's first COLOR00 after its WAIT at x 0 (AGA: + the low one),
    the pens. Found by decoding (WAITs, the wrap), as check_wrap does."""
    line_hi, line_lo, pens = [], [], []
    v_hi, seen = 0, set()
    for k, (w1, w2) in enumerate(E):
        if w1 & 1:
            if w2 & 1 or w2 != 0xFFFE:
                continue
            if w1 == 0xFFDF:
                v_hi = 256
                continue
            if w1 & 0xFE:
                continue
            line = v_hi + (w1 >> 8)
            if line in seen or not (cw.FIRST <= line <= cw.LAST):
                continue
            if k + 1 < len(E) and E[k + 1][0] == 0x180:
                seen.add(line)
                line_hi.append(k + 1)
                if aga:
                    line_lo.append(k + 3)
        elif w1 in PEN_REGS:
            pens.append(k)
    return line_hi, line_lo, pens


def level_of(Er, Et, aga):
    """Every f with run = lift(twin, f) on every target (a set: at f = 8 most nibbles do not move, so 0 and 8 can both fit), the
    best f's match count when none fits, and the target counts."""
    hi, lo, pens = targets(Et, aga)
    fits, best = set(), (-1, 0)
    n = len(hi) + len(pens)
    for f in LEVELS:
        ok = 0
        for i, k in enumerate(hi):
            if aga:
                ok += (Er[k][1], Er[lo[i]][1]) == lift24(Et[k][1], Et[lo[i]][1], f)
            else:
                ok += Er[k][1] == lift12(Et[k][1], f)
        ok += sum(Er[k][1] == lift12(Et[k][1], f) for k in pens)
        if ok == n:
            fits.add(f)
        if ok > best[1]:
            best = (f, ok)
    return fits, best, n, len(hi), len(pens)


def coppc(path):
    if not os.path.exists(path):
        return None
    m = re.search(r'COPPC\s*:\s*0x([0-9A-Fa-f]+)', open(path, errors='replace').read())
    return int(m.group(1), 16) if m else None


def F(seq, k):
    return seq[k - 1] if 1 <= k <= len(seq) else 0


def compare_moment(name, run, twin, aga, fails):
    pr, pt = os.path.join(run, name + 'm.bin'), os.path.join(twin, name + 'm.bin')
    if not (os.path.exists(pr) and os.path.exists(pt)):
        fails.append(f'{name}: no dump')
        return None
    mr, mt = load(pr), load(pt)
    lr = {o for o, _, _ in cw.game_lists(pr)}
    lt = {o for o, _, _ in cw.game_lists(pt)}
    if lr != lt or len(lr) != 2:
        fails.append(f'{name}: game lists run {sorted(lr)} twin {sorted(lt)} (want the same 2)')
        return None
    pc = coppc(os.path.join(run, name + 'r.txt'))
    out = {}
    for off in sorted(lr):
        Er, Et = entries(mr, off), entries(mt, off)
        if len(Er) != len(Et):
            fails.append(f'{name} ${off:06X}: {len(Er)} entries, twin {len(Et)}')
            continue
        hi, lo, pens = targets(Et, aga)
        allowed = set(hi) | set(lo) | set(pens)
        moved = [k for k in range(len(Er)) if Er[k][0] != Et[k][0]]
        foreign = [k for k in range(len(Er)) if Er[k][1] != Et[k][1] and k not in allowed]
        if moved:
            fails.append(f'{name} ${off:06X}: {len(moved)} first words differ (entry {moved[0]}: {Er[moved[0]][0]:04X} vs {Et[moved[0]][0]:04X})')
        if foreign:
            k = foreign[0]
            fails.append(f'{name} ${off:06X}: {len(foreign)} values outside the sky/haze/pen MOVEs differ (entry {k}: reg {Et[k][0]:04X}, '
                         f'{Er[k][1]:04X} vs {Et[k][1]:04X})')
        fits, best, n, nline, npen = level_of(Er, Et, aga)
        if not fits:
            fails.append(f'{name} ${off:06X}: not one level (best f={best[0]}: {best[1]} of {n} targets): a torn or wrong flash')
        if npen != 14 or nline != cw.LAST - cw.FIRST + 1:
            fails.append(f'{name} ${off:06X}: {nline} line colours and {npen} pens (want 232 and 14)')
        same = Er == Et
        out[off] = (fits, same)
        here = pc is not None and off <= pc < off + 4 * len(Er)
        print(f'    {name} ${off:06X}: level {sorted(fits) or "NONE"}{" (COPPC here)" if here else ""}; {n} targets, foreign {len(foreign)}, '
              f'moved {len(moved)}, word for word the twin\'s: {same}')
    return out


def pixels(name, run, twin, aga, levels, fails, restore=False):
    pr, pt = os.path.join(run, name + '.screen.png'), os.path.join(twin, name + '.screen.png')
    if not (os.path.exists(pr) and os.path.exists(pt)):
        fails.append(f'{name}: no picture')
        return
    A, B = Image.load_png(pr), Image.load_png(pt)
    diff = [(x, y) for y in range(B.height) for x in range(B.width) if A.pixel(x, y) != B.pixel(x, y)]
    n17r = sum(1 for y in range(A.height) for x in range(A.width) if A.pixel(x, y) == (0x11, 0x11, 0x11))
    n17t = sum(1 for y in range(B.height) for x in range(B.width) if B.pixel(x, y) == (0x11, 0x11, 0x11))
    if restore:
        print(f'    {name}: {len(diff)} pixels differ from the twin (want 0); 0x111 {n17r} / {n17t}')
        if diff:
            fails.append(f'{name}: {len(diff)} pixels differ from the twin after the flash')
        return

    def up12(p, f):
        c = ((p[0] >> 4) << 8) | ((p[1] >> 4) << 4) | (p[2] >> 4)
        d = lift12(c, f)
        return ((d >> 8) * 17, ((d >> 4) & 15) * 17, (d & 15) * 17)

    def up24(p, f):
        return tuple(mix(v, 255, f) for v in p)

    best = None
    for f in sorted({l for l in levels if l}):
        sky = chop = bad = 0
        for x, y in diff:
            a, b = A.pixel(x, y), B.pixel(x, y)
            if a == up12(b, f) or (aga and a == up24(b, f)):
                sky += 1
            elif a == up12(b, min(f, CAP)):
                chop += 1
            else:
                bad += 1
        if best is None or bad < best[3]:
            best = (f, sky, chop, bad)
    f, sky, chop, bad = best if best else (0, 0, 0, len(diff))
    print(f'    {name}: {len(diff)} pixels differ; at f={f}: sky/pens {sky}, chopper/rain at the cap {min(f, CAP)}: {chop}, unexplained {bad}; '
          f'0x111 {n17r} / {n17t}')
    if bad:
        fails.append(f'{name}: {bad} pixels are neither the shown level nor the chopper cap')
    if f > CAP and chop < 40:   # (at or under the cap the chopper's lift is the sky's: nothing tells them apart)
        fails.append(f'{name}: only {chop} chopper pixels lifted at the cap')
    if n17r != n17t or n17t < 40:
        fails.append(f'{name}: colour 17 (0x111) pixels {n17r}, twin {n17t}')


def rain(run, norain, fails):
    """The rain against the twin with no rain (w4flash2), at b0 (no flash): every pixel that differs is colour 25 (0xBEF, pen 1 of
    sprite pair 4-5: SPEC 11's shared canopy colour) in the run, and there is rain to see."""
    pr, pn = os.path.join(run, 'b0.screen.png'), os.path.join(norain, 'b0.screen.png')
    if not (os.path.exists(pr) and os.path.exists(pn)):
        fails.append('rain: no b0 picture in the run or the no-rain twin')
        return
    A, B = Image.load_png(pr), Image.load_png(pn)
    diff = [(x, y) for y in range(B.height) for x in range(B.width) if A.pixel(x, y) != B.pixel(x, y)]
    bad = [p for p in diff if A.pixel(*p) != (0xBB, 0xEE, 0xFF)]
    print(f'    rain b0: {len(diff)} pixels differ from the no-rain twin, {len(bad)} of them not 0xBEF')
    if bad:
        x, y = bad[0]
        fails.append(f'rain: {len(bad)} pixels not colour 25 (first at {x},{y}: {A.pixel(x, y)})')
    if len(diff) < 100:
        fails.append(f'rain: only {len(diff)} rain pixels')


def main(argv):
    if len(argv) not in (2, 3):
        print(__doc__)
        return 1
    run, twin = argv[:2]
    norain = argv[2] if len(argv) > 2 else None
    aga = 'a1200' in run
    fails = []
    print(f'check_storm: {run} vs {twin} ({"AGA" if aga else "OCS/ECS"})')
    lv = {}
    for name in ('b0', 's0', 's1', 's2', 's7', 's8', 's9', 's12', 'r2', 'r12'):
        lv[name] = compare_moment(name, run, twin, aga, fails)
    for name in ('b0', 's12', 'r12'):   # (before and after a flash: both lists the twin's, every word: the put-back, AGA's low nibbles too)
        if lv.get(name) and not all(same for _, same in lv[name].values()):
            fails.append(f'{name}: a list is not word for word the twin\'s')
    for strike, names, seq in (('normal', ('s0', 's1', 's2', 's7', 's8', 's9', 's12'), SEQ[0]), ('reduced', ('r2', 'r12'), SEQ[1])):
        ok_d = []
        for d in (-1, 0, 1, 2):   # (the moment a wait-serial resumes, in pictures: the same for every moment of a strike)
            good = True
            for name in names:
                n = int(name[1:])
                got = list((lv.get(name) or {}).values())
                if len(got) != 2:
                    good = False
                    break
                a, b = F(seq, n + d), F(seq, n + d + 1)   # (one list holds picture n's level, the other picture n + 1's)
                (fa, _), (fb, _) = got
                if not ((a in fa and b in fb) or (b in fa and a in fb)):
                    good = False
                    break
            if good:
                ok_d.append(d)
        print(f'  {strike} strike: the levels follow the sequence with picture offset {ok_d}')
        if len(ok_d) < 1:
            fails.append(f'{strike} strike: the lists\' levels do not follow {seq}')
    for name in ('s1', 'r2'):
        levels = sorted({f for fs, _ in (lv.get(name) or {}).values() for f in fs})
        pixels(name, run, twin, aga, levels, fails)
    for name in ('b0', 's12'):
        pixels(name, run, twin, aga, [], fails, restore=True)
    if norain:
        rain(run, norain, fails)
    for x in fails:
        print('  FAIL ' + x)
    print('check_storm: PASS' if not fails else f'check_storm: {len(fails)} FAIL')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
