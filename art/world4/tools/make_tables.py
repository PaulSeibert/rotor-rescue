"""python make_tables.py : the chip table of STYLE-world4.md, by the converter formula (BOB = rows x frames x ceil(w/16) x 2 x 6; tile = rows x 6 per column;
fill = rows x 6; ring = 352 x 126 x 3 planes measured in the world 3 spike as 17,922 with creep)."""
import w4lib as L, w4bank as B, w4bobs as BO, w4bobs2 as B2, w4bobs3 as B3, w4city as C


def bob(a, frames=1):
    h, w = a.shape
    return h * frames * ((w + 15) // 16) * 2 * 6


tops, fills = C.bank()
parts = {}
parts["terrain ring 352 x 126 x 3 planes (W3 spike, with creep)"] = 17922
parts["top tiles (%d x 24 rows x 6)" % len(tops)] = len(tops) * 24 * 6
STORED = {"WATER": 8, "SHIP": 86}      # rows stored per fill: the water fill is only ever seen at rows 118-125, the ship at rows 40-125
parts["fills (%d: %d x 105 rows, WATER 8 rows, SHIP 86 rows; x 6)" % (len(fills), len(fills) - 2)] = sum(STORED.get(n, 105) * 6 for n in fills)
parts["map (224 columns x 2 bytes)"] = 448
parts["far skyline 320 x 42 x 3"] = 5040
parts["copper list growth (W3 spike)"] = 2100
base = sum(parts.values())
pad = 1104
lamps = 120
sets = {
    "M10": {"penthouse x3 frames": bob(B3.penthouse("open"), 3), "searchlight base": bob(B3.sl_base()), "heads x5": bob(B3.sl_head(1), 5), "crane": bob(B3.crane()),
            "pool x2": bob(B3.pool(), 2), "flare": bob(B3.flare()), "AA nest x3 (W3 copy)": bob(BO.aa_nest(0), 3), "pad 64 (W2 kit)": pad, "lamps": lamps,
            "beam copper (measured: 137 + 87 lines x 32 B)": 7168, "haze wisps (2 shapes x 4 sprites x 8 rows + 4 repositions)": 450},
    "M11": {"penthouse x3": bob(B3.penthouse("open"), 3), "fire x4 stages": bob(B3.fire(1), 4), "smoke": bob(B3.smoke_col()), "beacon x2": bob(B3.beacon(0), 2),
            "enemy helicopter x4 (W3 copy)": bob(B2.enemy_heli(0), 4), "pad 64": pad, "lamps": lamps, "haze wisps": 450, "windsock (W2)": 480, "rope x3 + man x2 (W2)": 1440 + 288},
    "M12": {"penthouse x3": bob(B3.penthouse("open"), 3), "gunship 80x40 x4": bob(B3.gunship(0), 4), "rotor x2": bob(B3.gunship_rotor(0), 2), "pool x2": bob(B3.pool(), 2),
            "AA nest x3": bob(BO.aa_nest(0), 3), "pad 64": pad, "lamps": lamps, "haze wisps": 450},
}
print("bands and terrain:")
for k, v in parts.items():
    print("  %-60s %7d" % (k, v))
print("  %-60s %7d" % ("SUBTOTAL", base))
for m, d in sets.items():
    tot = sum(d.values())
    print(m)
    for k, v in d.items():
        print("  %-60s %7d" % (k, v))
    print("  %-60s %7d" % ("BOB set", tot))
    print("  %-60s %7d  (%.1f KB)  vs 62 KB target 63,488: %+d, WinUAE cap 72,704: %+d" % ("ARENA", base + tot, (base + tot) / 1024.0, base + tot - 63488, base + tot - 72704))
