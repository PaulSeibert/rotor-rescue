"""Round 4 measurements of the 16 fills and the composed strips: seam metric per fill, fall-line density by altitude, a row-ledge profile.

    python w3metrics.py            # prints a table (the check_world3 gates use the same functions)
"""
import numpy as np
import w3tiles as T, w3rock as R, w3struct as S


def vertical_edges(p, y0, y1):
    """density of vertical-edge pixels (pen changes along x) = fall lines, rows y0..y1"""
    return float((p[y0:y1, 1:] != p[y0:y1, :-1]).mean())


def horizontal_edges(p, y0, y1):
    return float((p[y0 + 1:y1, :] != p[y0:y1 - 1, :]).mean())


def fill_table(fills=None):
    fills = fills or T.build_fills()
    rows = []
    for i, (fam, v, p) in enumerate(fills):
        seed = 500 + 13 * v + len(fam) * 31
        js = R.JOINS.get((fam, seed), [])
        ms = [S.seam_metrics(p, j) for j in js]
        m = max(ms, key=lambda r: r["score"]) if ms else None
        j = js[0] if js else None
        top = vertical_edges(p, 21, 56)
        low = vertical_edges(p, 90, 126)
        rows.append((i, fam, v, j, m, top, low, horizontal_edges(p, 21, 126)))
    return rows


def row_ledge_profile(strip, r0=60, r1=126):
    """the composed terrain strip: for every row boundary the share of rock columns whose pen changes from the row above (horizontal-edge
    energy E[y]); returns (z-score of the worst row in r0..r1 against the other rows, its row, E array).  A fill join that lines up at the same
    row in neighbouring columns (the round-3 two-window ledge) shows as a row of the profile standing out of the distribution."""
    a = strip.astype(int)
    E = np.zeros(a.shape[0])
    for y in range(1, a.shape[0]):
        m = (a[y] > 0) & (a[y - 1] > 0)
        E[y] = float(((a[y] != a[y - 1]) & m).sum()) / max(1, int(m.sum()))
    seg = E[r0:r1]
    z = (seg - seg.mean()) / (seg.std() + 1e-6)
    k = int(np.argmax(z))
    return float(z[k]), r0 + k, E


if __name__ == "__main__":
    rows = fill_table()
    for i, fam, v, j, m, top, low, hz in rows:
        ms = "join row %3d seam %.2f (tone %.2f z %.2f jump %.2f dirn %.2f)" % (j, m["score"], m["tone"], m["ledge_z"], m["jump"], m["dirn"]) if m else "no join (one full-height window)"
        print("%2d %-2s%d  fall-lines top %.3f low %.3f  hor %.3f  %s" % (i, fam, v, top, low, hz, ms))
    print("mean fall-line density: rows 21-55 %.3f, rows 90-125 %.3f" % (np.mean([r[5] for r in rows]), np.mean([r[6] for r in rows])))
    import w3scenes as SC
    for mi in range(3):
        ter = SC.build(mi, with_far=False)["terrain"]
        z, row, E = row_ledge_profile(ter.strip)
        print("mission %d: worst row-ledge z %.2f at strip row %d (E %.3f, mean %.3f)" % (mi + 7, z, row, E[row], E[60:126].mean()))
