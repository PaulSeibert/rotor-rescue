#!/usr/bin/env python3
"""M10 arena budget for the 6c2 art plan (estimate, formula only; no art, no network, no credits).

Formulas are the converter's (STYLE-world4 section 7): tile 16x24x3 planes = 144 B, fill = stored rows x 6 B,
masked BOB = rows x frames x words x 2 x 6, plain BOB = rows x frames x words x 2 x 3.
Real numbers must come from `make_world4_disk.py --report` once the art exists.
Run: python3 arena_budget.py
"""
ARENA_TARGET = 63488
M10_NOW = 63486          # converter report on w4-converter rebase: 2 B under

def masked(w, h, frames=1):
    words = (w + 15) // 16
    return h * frames * words * 2 * 6

def plain(w, h, frames=1):
    words = (w + 15) // 16
    return h * frames * words * 2 * 3

TILE = 144
def fill(rows):
    return rows * 6

# what leaves the block (read from src/world4_art.h offsets: SLBASE 720, SLHEAD 848, CRANE 4,032)
FREED = {"crane BOB 56x84": 4032, "tower base BOB": 720, "tower head BOB x5": 848}

ADDS = {
    "crane baked: 3 tops + 3 fills (99 stored rows)": 3 * TILE + 3 * fill(99),
    "crane boom tile on alley col 60 (optional)": TILE,
    "T1 mast head top + mast fill (rows 38-125)": TILE + fill(88),
    "T0/T2 shared lamp tile": TILE,
    "tell variants (T1 + lamp)": 2 * TILE,
    "burn frame B (penthouse 48x30 plain)": plain(48, 30),
    "hangar door tile": TILE,
    "splash 16x16 x5 masked": masked(16, 16, 5),
    "window-blink + beacon tables (estimate)": 380,
    "tile/fill table entries (estimate)": 40,
}
ALT_SPLASH = {"splash 24x24 x5 masked (World 2's size)": masked(24, 24, 5),
              "splash 24x24 x3 masked": masked(24, 24, 3)}

def total(d, skip=()):
    return sum(v for k, v in d.items() if k not in skip)

def show(title, adds, skip=()):
    freed = total(FREED)
    add = total(adds, skip)
    now = M10_NOW - freed + add
    print("%-34s adds %5d  freed %5d  M10 %6d  margin %+6d of %d" % (title, add, freed, now, ARENA_TARGET - now, ARENA_TARGET))

if __name__ == "__main__":
    print("freed:", FREED, "=", total(FREED))
    for k, v in ADDS.items():
        print("  add %-52s %5d" % (k, v))
    minimal = ("burn frame B (penthouse 48x30 plain)", "hangar door tile", "splash 16x16 x5 masked",
               "window-blink + beacon tables (estimate)", "crane boom tile on alley col 60 (optional)")
    show("reuse-only / minimal (crane+towers)", ADDS, minimal)
    show("full (16 px splash)", ADDS)
    d = dict(ADDS); d.pop("splash 16x16 x5 masked")
    for k, v in ALT_SPLASH.items():
        d2 = dict(d); d2[k] = v
        show("full with " + k, d2)
