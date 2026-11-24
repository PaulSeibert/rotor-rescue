"""Round 4 helper: score every candidate (source, x0, hs) per flank family and print the shortlist.

    python w3pool.py [FAM ...]          # default L R F; writes pool_<FAM>.txt next to this file (candidates ranked)

A candidate is ONE source window of `hs` safe rows + a mirrored continuation (w3rock.assemble), then the round-4 structure pass.
Score = arches (w3arch) x 6 + seam score (w3struct.seam_metrics at the join row, 0 when there is no join) x 4 + flat paint x 40 + penalties for
edge density outside 0.30-0.60 or a mean tone wrong for the flank.  The chosen specs live in w3rock.FILLS4.
"""
import os, sys
import numpy as np
import w3lib as L, w3rock as R, w3arch as A, w3struct as S

# source -> number of safe rows (rows 0..hs-1 are free of floors, root flares and arch shapes: looked at in the source sheet)
SOURCES = {"rk_env_a_0": 96, "rk_env_b_0": 105, "rk_env_d_0": 96, "rk_env_d_1": 105, "rk_env_d_2": 96, "rk_env_d_3": 96,
           "rk_r3a_0": 90, "rk_r3a_1": 80, "rk_r3a_2": 90, "rk_r3a_3": 80, "rk_env_b_1": 70, "rk_env_c_0": 70, "rk_env_a_1": 70}


def edge_density(p):
    a = (p[:, 1:] != p[:, :-1]).mean()
    b = (p[1:, :] != p[:-1, :]).mean()
    return float((a + b) / 2.0)


def solid_frac(p, k=5):
    n = c = 0
    for y in range(0, p.shape[0] - k + 1, 2):
        for x in range(0, 16 - k + 1, 2):
            w = p[y:y + k, x:x + k]
            n += 1
            c += int(w.min() == w.max())
    return c / float(n)


def score(fam, spec):
    p = R.fill(fam, 77, 126, crop=spec)
    sm = max([S.seam_metrics(p, j)["score"] for j in R.JOINS.get((fam, 77), [])] or [0.0])
    ar = len(A.arches(p, True)) + len(A.arches(p, False))
    ed = edge_density(p)
    mean = float(p[p <= 4].mean())
    want = {"L": (2.4, 3.1), "R": (1.7, 2.5), "F": (2.0, 2.8)}[fam]
    pen = 0.0
    if not 0.30 <= ed <= 0.60:
        pen += 3 * min(abs(ed - 0.30), abs(ed - 0.60))
    if not want[0] <= mean <= want[1]:
        pen += 2 * min(abs(mean - want[0]), abs(mean - want[1]))
    sf = solid_frac(p[21:])
    return 6.0 * ar + 4.0 * sm + pen * 4 + 40.0 * sf, ar, ed, mean, sm, sf


if __name__ == "__main__":
    fams = sys.argv[1:] or ["L", "R", "F"]
    for fam in fams:
        rows = []
        for name, hs in SOURCES.items():
            for x0 in range(0, 113, 8):
                s, ar, ed, mean, sm, sf = score(fam, (name, x0, 0, hs))
                rows.append((s, name, x0, hs, ar, ed, mean, sm, sf))
        rows.sort()
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pool_%s.txt" % fam), "w") as f:
            for r in rows:
                f.write("%.2f %s x0=%d hs=%d arches=%d edge=%.2f mean=%.2f seam=%.2f solid=%.2f\n" % r)
        print(fam, "best:")
        for r in rows[:14]:
            print("  %.2f %s x0=%d hs=%d arches=%d edge=%.2f mean=%.2f seam=%.2f solid=%.2f" % r)
