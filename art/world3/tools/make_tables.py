"""python make_tables.py : prints the tile list, byte tables (the converter formula) and palette tables used in docs/STYLE-world3.md.
Converter formula (verified against world 2: radar 5,616 B, windsock 480 B, rope 1,440, hook 144, man_climb 288):
masked BOB = rows x frames x ceil(w/16) x 2 x 6; pad = rows x (w/8) x 3; tiles = rows x 6 per 16-px column; fills 126 x 6."""
import w3lib as L, w3tiles as T, w3bobs as BO
bank = T.build_bank(); cb = T.build_ceil_bank()
tb = sum(t["arr"].shape[0] * 6 for t in bank)
print("top tiles", len(bank), "bytes", tb)
NF = len(T.build_fills())
print("fills %d x %d = %d (round 2: 8 = 6,048)" % (NF, 126 * 6, NF * 126 * 6))
print("  if the converter stores fill rows 21-125 only (rows 0-20 are never visible: highest rock row 6 + the 15-row flat tile): %d x %d = %d" % (NF, 105 * 6, NF * 105 * 6))
print("ceiling tiles", len(cb), "bytes", len(cb) * 41 * 6)


def mb(w, h, f):
    return h * f * ((w + 15) // 16) * 2 * 6


def pad(w):
    return 46 * (w // 8) * 3


items = dict(lodge4=mb(52, 32, 4), lodge3=mb(52, 32, 3), nest=mb(30, 24, 3), portal=mb(46, 40, 1), heli_1facing_4fr=mb(36, 22, 4),
             cairn=mb(10, 18, 2), windsock=mb(10, 20, 2), radar4=mb(33, 39, 4), radar2=mb(33, 39, 2), truck=mb(40, 18, 4),
             aagun=mb(24, 20, 3), lamps=mb(5, 5, 2), flakes=mb(8, 8, 3), puff=mb(16, 12, 4), rope=mb(8, 40, 3), hook=mb(8, 12, 1),
             man_climb=mb(16, 12, 2))
for k, v in items.items():
    print("  %-18s %6d" % (k, v))
for w in (48, 56, 64, 80, 96):
    print("  pad %d: %d" % (w, pad(w)))
FILL_DELTA = (NF - 8) * 126 * 6          # round 2's subtotals (37,802 / 50,414 / 48,446) held 8 fills
sub = dict(m7=37802 + FILL_DELTA, m8=50414 + FILL_DELTA, m9=48446 + FILL_DELTA)
bob = dict(
    m7=items["lodge3"] + pad(64) + items["lamps"] + items["nest"] + items["windsock"] + items["truck"] + items["aagun"] + items["puff"],
    m8=items["lodge3"] + pad(96) + items["lamps"] + items["nest"] + items["windsock"] + items["radar4"] + items["portal"] + items["puff"],
    m9=items["lodge3"] + pad(96) + items["lamps"] + items["nest"] + items["windsock"] + items["heli_1facing_4fr"] + items["cairn"] +
    items["flakes"] + items["puff"] + items["rope"] + items["man_climb"])
lev = dict(m7=0, m8=2808 + 984, m9=0)       # round 3: the lodge lever (3 frames: intact, shot, burn) is in the BOB set itself
for m in ("m7", "m8", "m9"):
    un = sub[m] + bob[m]
    print(m, "BOB set", bob[m], "arena unlevered", un, "%.1f KB" % (un / 1024.0), "levers", lev[m], "levered", un - lev[m], "%.1f KB" % ((un - lev[m]) / 1024.0))
STORED = NF * 21 * 6                        # round 4 (as agreed after round 3): the converter stores fill rows 21-125 only
for m in ("m7", "m8", "m9"):
    un = sub[m] + bob[m] - lev[m] - STORED
    print(m, "arena, levers + fill rows 21-125 only: %d B = %.2f KB (binary) = %.1f KB (decimal); WinUAE cap 72,704 B; headroom %d B" % (un, un / 1024.0, un / 1000.0, 72704 - un))
for M in L.MISSIONS:
    print(M["key"], M["name"], M["mood"])
    for k in ("far", "strip", "ceil"):
        print("  %-5s %s" % (k, " ".join("%03X" % c for c in M[k])))
