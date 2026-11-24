"""Round 3 helper: score every candidate rock slice (source, x0, y0) per flank family and print the shortlist.

    python w3pool.py [FAM ...]          # default L R F; writes pool_<FAM>.txt next to this file (candidates ranked)

Score = arches (w3arch, dark + light humps in the finished fill) x 6 + solid-window repairs needed x 0.05 + penalty when the edge density
is outside 0.30-0.55 or the mean tone is wrong for the flank.  The chosen slices live in w3rock.CANDS (the shortlist is a guide; the final
pick is also looked at).
"""
import os, sys
import numpy as np
import w3lib as L, w3rock as R, w3arch as A

SOURCES = ["rk_env_a_0", "rk_env_b_0", "rk_env_d_0", "rk_env_d_1", "rk_env_d_2", "rk_env_d_3",
           "rk_r3a_0", "rk_r3a_1", "rk_r3a_2", "rk_r3a_3"]


HW = 63            # round 3: a fill is two stacked 63-row windows taken from the SAFE rows (0-95) of the sources


def edge_density(p):
    a = (p[:, 1:] != p[:, :-1]).mean()
    b = (p[1:, :] != p[:-1, :]).mean()
    return float((a + b) / 2.0)


def solid_frac(p, k=5):
    """fraction of k x k windows holding one pen (flat paint: the strata-ledge repair has to break these)"""
    n = c = 0
    for y in range(0, p.shape[0] - k + 1, 2):
        for x in range(0, 16 - k + 1, 2):
            w = p[y:y + k, x:x + k]
            n += 1
            c += int(w.min() == w.max())
    return c / float(n)


def pre(fam, name, x0, y0):
    s = R.src(name)
    ys = [(y0 + i) % 128 for i in range(HW)]
    t = R.despeckle(s[ys][:, x0:x0 + 16])
    return R.tone_map(t, fam, HW)


def score(fam, name, x0, y0):
    p = R.fill(fam, 77, HW, crop=(name, x0, y0))
    sf = solid_frac(pre(fam, name, x0, y0))
    ar = len(A.arches(p, True)) + len(A.arches(p, False))
    ed = edge_density(p)
    mean = float(p[p <= 4].mean())
    want = {"L": (2.4, 3.1), "R": (1.7, 2.5), "F": (2.0, 2.8)}[fam]
    pen = 0.0
    if not 0.30 <= ed <= 0.55:
        pen += 3 * min(abs(ed - 0.30), abs(ed - 0.55))
    if not want[0] <= mean <= want[1]:
        pen += 2 * min(abs(mean - want[0]), abs(mean - want[1]))
    return 6.0 * ar + pen * 4 + 40.0 * sf, ar, ed, mean, p, sf


if __name__ == "__main__":
    fams = sys.argv[1:] or ["L", "R", "F"]
    for fam in fams:
        rows = []
        for name in SOURCES:
            for x0 in range(0, 113, 8):
                for y0 in (0, 16, 32):
                    s, ar, ed, mean, p, sf = score(fam, name, x0, y0)
                    rows.append((s, name, x0, y0, ar, ed, mean, sf))
        rows.sort()
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pool_%s.txt" % fam), "w") as f:
            for r in rows:
                f.write("%.2f %s x0=%d y0=%d arches=%d edge=%.2f mean=%.2f solid=%.2f\n" % r)
        print(fam, "best:")
        for r in rows[:12]:
            print("  %.2f %s x0=%d y0=%d arches=%d edge=%.2f mean=%.2f solid=%.2f" % r)
