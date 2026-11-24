"""Round 4: pick the half pairs of the LR (ridge) and RL (valley) fills: first combos whose composed fill has no arch and a seam score <= 0.7.
python w3pick2.py -> prints w3rock.LRPAIRS"""
import w3rock as R, w3arch as A, w3struct as S

res = {}
for fam in ("LR", "RL"):
    a, b = ("L", "R") if fam == "LR" else ("R", "L")
    res[fam] = []
    used = set()
    for v in range(2):
        seed = 500 + 13 * v + len(fam) * 31
        for ia in range(4):
            for ib in range(4):
                if (ia, ib) in used or (len(res[fam]) and (ia == res[fam][0][0] or ib == res[fam][0][1])):
                    continue
                p = R.fill(fam, seed, 126, crop=(R.FILLS4[a][ia], R.FILLS4[b][ib]))
                n = len(A.arches(p[21:], True)) + len(A.arches(p[21:], False))
                sm = max([S.seam_metrics(p, j)["score"] for j in R.JOINS.get((fam, seed), [])] or [0.0])
                if n == 0 and sm <= 0.7:
                    res[fam].append((ia, ib))
                    used.add((ia, ib))
                    break
            else:
                continue
            break
print("LRPAIRS = %r" % res)
