"""Round 4: choose the FILLS4 specs: for every slot (family, variant) the first shortlisted spec whose finished fill (rows 21-125) has no
arch, a seam score <= 0.7, and a source / x0 not used yet.  python w3pick.py  prints the dict to paste into w3rock.py."""
import re, os
import numpy as np
import w3rock as R, w3arch as A, w3struct as S, w3pool as P

HERE = os.path.dirname(os.path.abspath(__file__))
SKY = {"rk_env_a_0": 64, "rk_env_a_1": 0, "rk_env_b_1": 0, "rk_env_c_0": 0, "rk_env_c_1": 0}      # sources with sky: only left of x0 < limit
NAMES = {"L": 0, "R": 1, "F": 2}


def shortlist(fam, n=40):
    out = []
    for line in open(os.path.join(HERE, "pool_%s.txt" % fam)):
        m = re.match(r"([\d.]+) (\w+) x0=(\d+) hs=(\d+)", line)
        sc, name, x0, hs = float(m.group(1)), m.group(2), int(m.group(3)), int(m.group(4))
        if name in SKY and x0 >= SKY[name]:
            continue
        out.append((name, x0, hs))
        if len(out) >= n:
            break
    return out


def arches_of(p):
    return len(A.arches(p[21:], True)) + len(A.arches(p[21:], False))


if __name__ == "__main__":
    used = set()
    res = {}
    for fam in "LRF":
        res[fam] = []
        sl = shortlist(fam)
        for v in range(4):
            seed = 500 + 13 * v + len(fam) * 31
            for (name, x0, hs) in sl:
                if (name, x0) in used or any(u[0] == name and abs(u[1] - x0) < 16 for u in used):
                    continue
                if sum(1 for u in used if u[0] == name) >= 2:
                    continue
                y0 = 0
                if hs == 105:
                    y0 = (7 * (len(used) + 1)) % 23
                spec = (name, x0, y0, hs)
                p = R.fill(fam, seed, 126, crop=spec)
                js = R.JOINS.get((fam, seed), [])
                sm = max([S.seam_metrics(p, j)["score"] for j in js] or [0.0])
                if arches_of(p) == 0 and sm <= 0.7:
                    res[fam].append(spec)
                    used.add((name, x0))
                    break
    for fam in "LRF":
        print('    "%s": %r,' % (fam, res[fam]))
