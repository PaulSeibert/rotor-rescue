#!/usr/bin/env python3
"""SPEC 14.40: the copper lists of tests/w3wrap.agk, read the way the copper reads them.

    python3 tools/check_wrap.py [build/agk/PROFILE/w3wrap ...]   (default: every profile's w3wrap output)

The scenario saves chip RAM (dump-mem) with world 3's game lists: mission 7 (a whole list), 8 and 9 patched from it
(p7/p8/p9), and 8 and 9 again as whole lists from world 1 (w8/w9), each twice a picture apart (a, b).

This file knows nothing of the game's slots, strides or colour tables. It finds each game list by its head (the 16
sprite pointer MOVEs, $0120-$013E, ACE's raw list top) and decodes it as the copper does until WAIT $FFFF,$FFFE:
  - every WAIT's mask must be $FFFE (a colour written into a mask is the PAL-wrap bug on OCS);
  - the vertical count passes 255 at the WAIT $FFDF (each later WAIT counts from 256);
  - a display line's colour is the first COLOR00 MOVE straight after its first WAIT at x 0, plus on AGA the three
    entries after it (BPLCON3, COLOR00 low nibbles, BPLCON3).
A world 3 game list has such a colour on each of display lines TOP+24 .. TOP+255 (232 lines). PASS when every list
found is complete with no bad mask, each mission's patched lists equal its whole lists line by line, and mission 7's
lists are complete. Exit 0 on PASS, 1 on FAIL.
"""
import glob
import os
import struct
import sys

TOP = 44                 # the view's first line (game line 0 = display line 44)
FIRST, LAST = TOP + 24, TOP + 255
SPRITE_HEAD = [0x120 + 2 * i for i in range(16)]


def lists_in(mem):
    """Offsets of every copper list head (16 sprite pointer MOVEs in a row, 4-aligned)."""
    out = []
    pat = struct.pack(">H", 0x120)
    i = mem.find(pat)
    while i >= 0:
        if i % 4 == 0 and all(struct.unpack_from(">H", mem, i + 4 * k)[0] == SPRITE_HEAD[k] for k in range(16)):
            out.append(i)
        i = mem.find(pat, i + 2)
    return out


def decode(mem, start, cap=4000):
    """{display line: (colour words...)}, bad masks, entries read, reached the end."""
    lines, bad, v_hi, end = {}, 0, 0, False
    n = 0
    for n in range(cap):
        a = start + 4 * n
        if a + 4 > len(mem):
            break
        w1, w2 = struct.unpack_from(">HH", mem, a)
        if (w1, w2) == (0xFFFF, 0xFFFE):
            end = True
            break
        if not w1 & 1:
            continue                      # a MOVE
        if w2 & 1:
            continue                      # a SKIP
        if w2 != 0xFFFE:
            bad += 1
            continue
        if w1 == 0xFFDF:
            v_hi = 256
            continue
        if w1 & 0xFE:
            continue                      # not at x 0
        line = v_hi + (w1 >> 8)
        if line in lines:
            continue
        nxt = [struct.unpack_from(">HH", mem, a + 4 * k) for k in range(1, 5)]
        if nxt[0][0] != 0x180:
            continue
        lines[line] = tuple(nxt)          # COLOR00 and the 3 entries after it (AGA's low nibbles; OCS compares them too)
    return lines, bad, n, end


def colours(lines, aga):
    out = {}
    for line, nxt in lines.items():
        out[line] = (nxt[0][1],) + ((nxt[1], nxt[2][1], nxt[3]) if aga else ())
    return out


def game_lists(path):
    mem = open(path, "rb").read()
    size = len(mem)
    while size > 0x40000 and mem[:size // 2] == mem[size // 2:size]:
        size //= 2                        # (a 512 KB chip RAM shows four times in a 2 MB dump: the mirrors are not lists)
    mem = mem[:size]
    found = []
    for off in lists_in(mem):
        lines, bad, n, end = decode(mem, off)
        span = [ln for ln in lines if FIRST <= ln <= LAST]
        if end and len(span) >= 150:      # a world 3 game list (a title or world 1 list has no 150 such lines)
            found.append((off, lines, bad))
    return found


def check(d):
    fails = []
    aga = "a1200" in d
    got = {}
    for name in ("p7a", "p7b", "p8a", "p8b", "p9a", "p9b", "w8a", "w8b", "w9a", "w9b"):
        p = os.path.join(d, name + ".bin")
        if not os.path.exists(p):
            fails.append(f"{name}: no dump")
            continue
        gl = game_lists(p)
        got[name] = gl
        print(f"  {name}: {len(gl)} game list(s) at " + ", ".join(f"${o:06X}" for o, _, _ in gl))
        if len(gl) != 2:
            fails.append(f"{name}: {len(gl)} world 3 game lists, expected 2")
        for off, lines, bad in gl:
            span = [ln for ln in lines if FIRST <= ln <= LAST]
            miss = [ln for ln in range(FIRST, LAST + 1) if ln not in lines]
            print(f"    ${off:06X}: lines={len(span)} bad masks={bad}" + (f" missing display lines {miss[0]}-{miss[-1]}" if miss else ""))
            if len(span) != LAST - FIRST + 1 or bad:
                fails.append(f"{name} ${off:06X}: lines={len(span)} bad masks={bad}")
    for m in ("8", "9"):
        refs = [colours(l, aga) for k in ("w" + m + "a", "w" + m + "b") for _, l, _ in got.get(k, [])]
        if not refs:
            continue
        ref = refs[0]
        for r in refs[1:]:
            if r != ref:
                fails.append(f"w{m}: the whole lists differ from each other")
        for k in ("p" + m + "a", "p" + m + "b"):
            for off, l, _ in got.get(k, []):
                c = colours(l, aga)
                diff = [ln for ln in range(FIRST, LAST + 1) if c.get(ln) != ref.get(ln)]
                print(f"    {k} ${off:06X} vs whole mission {m}: {len(diff)} lines differ"
                      + (f" (display {diff[0]}-{diff[-1]}, game {diff[0] - TOP}-{diff[-1] - TOP})" if diff else ""))
                if diff:
                    fails.append(f"{k} ${off:06X}: {len(diff)} lines differ from the whole list")
    return fails


def main(argv):
    dirs = argv or sorted(glob.glob("build/agk/*/w3wrap"))
    if not dirs:
        print("check_wrap: no build/agk/*/w3wrap output (run agk test --only w3wrap first)")
        return 1
    total = 0
    for d in dirs:
        print(d)
        f = check(d)
        for x in f:
            print("  FAIL " + x)
        total += len(f)
    print("check_wrap: PASS" if not total else f"check_wrap: {total} FAIL")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
