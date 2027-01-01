#!/usr/bin/env python3
"""SPEC 14.42: the storm's cost per picture, from the probe's "AGK pl" lines of twin runs with the same ticks (tools/gen_stormflash.py).

    python3 tools/storm_pl.py FULL NOFLASH [NORAIN [STILL]]   (agk run -o folders of w4cost, w4cost1, w4cost2, w4cost3)

A probe value is the raster line at the picture's swap counted from its start (313 a frame): the same picture in two runs differs only by
what the runs do differently. FULL - NOFLASH on the strike's pictures is the flash (8 flash pictures and the put-back); NOFLASH - NORAIN
over every picture is the rain. A point is 1 % of the frame: 3.13 lines.
"""
import re
import sys


def pl(d):
    out = {}
    s = open(d + '/serial.txt', errors='replace').read()
    for m in re.finditer(r'AGK pl f=([0-9A-F]{4})((?: [0-9A-F]{4}){16})', s):
        f0 = int(m.group(1), 16)
        for i, v in enumerate(m.group(2).split()):
            out[(f0 + i) & 0xFFFF] = int(v, 16)
    strikes = [int(x) for x in re.findall(r'AGK stormpl strike f=(\d+)', s)]
    loads = [(int(a), int(b)) for a, b in re.findall(r'AGK perf frames=\d+ dropped=\d+ load=(\d+) maxload=(\d+)', s)]
    dropped = sum(int(x) for x in re.findall(r'AGK perf frames=\d+ dropped=(\d+)', s))
    return out, strikes, loads, dropped


def pts(lines):
    return lines * 100.0 / 313


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    A, sA, lA, dA = pl(argv[0])
    B, sB, lB, dB = pl(argv[1])
    print(f'{argv[0]}\n  pictures probed {len(A)} / twin {len(B)}; strikes {sA} / twin {sB}; dropped frames {dA} / {dB}; '
          f'max 50-frame maxload {max((m for _, m in lA), default=0)} / {max((m for _, m in lB), default=0)}')
    worst_all = []
    for s in sA:
        row = []
        for f in range(s - 2, s + 12):
            row.append('%+d' % (A[f] - B[f]) if f in A and f in B else '.')
        w = [A[f] - B[f] for f in range(s, s + 10) if f in A and f in B]
        print(f'  strike at picture {s}: pictures {s - 2}..{s + 11} vs the twin (lines): {" ".join(row)}')
        if w:
            worst_all.append(max(w))
            print(f'    flash pictures {s}..{s + 9}: worst +{max(w)} lines = +{pts(max(w)):.1f} points, mean +{sum(w) / len(w):.1f} lines '
                  f'(+{pts(sum(w) / len(w)):.1f}); the run\'s own worst picture there {max(A[f] for f in range(s, s + 10) if f in A)} lines '
                  f'({pts(max(A[f] for f in range(s, s + 10) if f in A)):.0f} %)')
    win = {f for s in sA for f in range(s - 1, s + 11)}
    other = [A[f] - B[f] for f in A if f in B and f not in win]
    if other:
        print(f'  outside the flashes: {len(other)} pictures, mean {sum(other) / len(other):+.2f} lines, max |diff| {max(abs(x) for x in other)}')
    def versus(X, Y, nx, ny, what):
        common = sorted(f for f in X if f in Y)
        d = [X[f] - Y[f] for f in common]
        d.sort()
        med = d[len(d) // 2]
        print(f'{nx} vs {ny} ({what}): {len(common)} pictures, mean {sum(d) / len(d):+.2f} lines = {pts(sum(d) / len(d)):+.2f} points, '
              f'median {med:+d}, worst {d[-1]:+d} lines = {pts(d[-1]):+.1f} points')
    if len(argv) > 2:
        C, sC, lC, dC = pl(argv[2])
        print(f'  no rain: strikes {sC}, dropped {dC}, max 50-frame maxload {max((m for _, m in lC), default=0)}')
        versus(B, C, argv[1], argv[2], 'the rain')
    if len(argv) > 3:
        D, sD, lD, dD = pl(argv[3])
        print(f'  still rain: strikes {sD}, dropped {dD}, max 50-frame maxload {max((m for _, m in lD), default=0)}')
        versus(D, C, argv[3], argv[2], 'the rain\'s sprite DMA, not moved')
        versus(B, D, argv[1], argv[3], 'the rain\'s CPU update')
    if worst_all:
        print(f'flash worst picture +{pts(max(worst_all)):.1f} points (budget +8)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
