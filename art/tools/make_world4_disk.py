#!/usr/bin/env python3
"""World 4 (Harbour City, missions 10-12): the display art on the floppy (SPEC 14, docs/STYLE-world4.md sections 7-13b).

Reads the CURRENT outputs of the art pass (`art/world4/tools`: palettes `w4lib.MISSIONS`, the tile bank and fills `w4bank`, the column
planner `w4city.City` with the style pass's own maps `w4maps.MAPS`, the far skyline `w4city.far_band`, the BOBs `w4bobs*`, the haze wisps
`w4city.wisp_shape`) and writes, for the game:
  disk/data/w4_m10.bin, w4_m11.bin, w4_m12.bin (a subdirectory of disk/: a directory on the floppy, SPEC 14.2)
                      ONE FILE PER MISSION (SPEC 14.2, v1.49): a self-contained block, each part 8-byte aligned and every offset relative to the start
                      of the file; the engine loads the whole packed file (`agkLoadFile("data/w4_m10.bin.pk", pArena, WORLD4_M10_BYTES)`, as
                      world3.bin.pk) into the shared world arena at the mission card, replacing the previous one, never adding. A file never exceeds
                      the arena (69,832 B: the old single world4.bin, 114,880 B, could not load). M12's file alone carries the gunship
  src/world4_art.h    the shared layout constants, per mission its file name, size, part offsets and counts, the palettes and gradient ends
  src/world4_map.h    the shared map constants (columns, flags)
  src/world4_m10_map.h, world4_m11_map.h, world4_m12_map.h
                      per mission: the column heights, flags and the building list (224 columns = 3584 px, the style pass's maps); the engine
                      includes only the missions it has (the pilot: M10)

The strip is rebuilt from this converter's own column plan (a tile, a fill, the tile's top row) and the converter REFUSES to write when that
is not the art's raster. New art drops in: re-run it (`--art DIR` points at another `art/world4`). `--check` exits 1 when disk/ or src/ is
stale (a leftover disk/world4.bin counts as stale and is removed when writing). `--report` prints the arena bytes per mission against the STYLE
numbers and each file's packed size. `--full-bank` stores the whole 34-tile / 21-fill bank in every
mission (the STYLE formula) instead of the tiles and fills the mission's map uses. Needs Windows Python with Pillow and numpy (as the art tools).
"""
import os
import struct
import sys

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import w4sky as SKY   # noqa: E402  (SPEC 14.9)
os.environ.setdefault("W4_ROOT", root)      # the style tools read art/chopper.txt and art/world2 from here (before w4lib is imported)
STYLE_WTS = [os.path.join(os.path.expanduser("~"), "games", "first-w4style", "art", "world4"),
             "//wsl.localhost/Ubuntu-24.04/home/amiga/games/first-w4style/art/world4"]


def find_art(argv):
    if "--art" in argv:
        return os.path.abspath(argv[argv.index("--art") + 1])
    mine = os.path.join(root, "art", "world4")
    if os.path.isdir(os.path.join(mine, "tools")):
        return mine
    for p in STYLE_WTS:
        if os.path.isdir(os.path.join(p, "tools")):
            return p
    raise SystemExit("make_world4_disk: no art/world4 (pass --art DIR)")


class Art:
    """the style pass's modules, imported from `art/tools`"""

    def __init__(self, art):
        sys.path.insert(0, os.path.join(art, "tools"))
        import w4lib as L
        import w4bank as B
        import w4city as C
        import w4maps as MP
        import w4bobs as BO
        import w4bobs2 as B2
        import w4bobs3 as B3
        import w4scene as S
        import w4bake as K
        self.K = K
        self.L, self.B, self.C, self.MP, self.BO, self.B2, self.B3, self.S = L, B, C, MP, BO, B2, B3, S
        self.dir = art


BAKE = True      # job 6c3, ON by default (`--no-bake` builds the plain plan, check_bake.py's red run): M10's crane, towers and hangar door as strip tiles (art/world4/tools/w4bake.py) instead of BOBs, penthouse frame B, the splash


# ------------------------------------------------------------------------------------------------ constants (the layout)
STRIP_ROWS = 126                 # the ring: lines 130-255
STRIP_COLS = 224                 # the style pass's maps: 3584 px
TOP_ROWS, SURF = 24, 12          # a top tile is 16 x 24, its parapet row is tile row 12
FILL_ROW0 = 21                   # a fill's first stored row ...
FILL_ROW0_OF = {"WATER": 118, "SHIP": 40}   # ... except these two (STYLE 13b: the water is only ever seen at rows 118-125, the ship at 40-125)
FAR_W, FAR_LOOP, FAR_H = 640, 320, 42        # the far skyline: a 320 px loop stored twice (as World 3's renderer wants it)
SKY_LINES, HAZE_LINES = 106, 126             # sky lines 24-129, haze lines 130-255
PAD_W, PAD_ROWS = 64, 46
WISP_SPR_ROWS, WISP_SPR_BYTES = 8, 40        # a 16 px sprite: 2 control words, 8 rows of (DATA, DATB), 2 end words
PEAK = 100

# per mission: (key, index, raw far skyline, its x shift, the style pass's map seed)  -- as check_world4.py builds them
MISSION_SPECS = [("m10", 0, "far_a_0", 0, 40), ("m11", 1, "far_a_1", 40, 41), ("m12", 2, "far_a_0", 80, 42)]

# column flags (g_pW4Flags*)
F_PAD, F_WATER, F_PIER, F_RAIL, F_RUIN, F_SHIP, F_BOAT, F_STREET = 1, 2, 4, 8, 16, 32, 64, 128
TOP_FLAG = {"pad_bed": F_PAD, "pad_post": F_PAD, "pad_chev_r": F_PAD, "pad_chev_l": F_PAD, "pad_h_l": F_PAD, "pad_h_r": F_PAD, "water_a": F_WATER, "water_b": F_WATER, "water_d": F_WATER, "buoy": F_WATER, "pile": F_WATER, "pier_a": F_PIER,
            "roof_rail": F_RAIL, "ruin_a": F_RUIN, "ruin_b": F_RUIN, "ruin_c": F_RUIN, "ship_bow": F_SHIP, "ship_deck": F_SHIP,
            "ship_bridge": F_SHIP, "ship_stern": F_SHIP, "boat_a": F_BOAT, "boat_b": F_BOAT, "street": F_STREET, "street_lamp": F_STREET,
            "quayL": F_STREET, "quayR": F_STREET}

# STYLE-world4 section 13b constants that are not converter data (copper lists, the engine's ring, the shared kit): the same ones as make_tables.py
STYLE_RING, STYLE_COPPER, STYLE_BEAMS_M10, STYLE_WISP_COPPER, STYLE_LAMPS = 17922, 2100, 7168, 130, 120
BEAM_LINES_M10, BEAM_CAP, BEAM_LINE_BYTES = (137, 87), 100, 32   # the mock-up's two beams (STYLE 6: 7,168 B); the lever "beams capped at 100 lines" is APPLIED (W4_BEAM_MAX_LINES)
BEAMS_M10_CAPPED = sum(min(n, BEAM_CAP) for n in BEAM_LINES_M10) * BEAM_LINE_BYTES   # 5,984 B
STYLE_KIT_M11 = 480 + 1440 + 288          # windsock, 3 rope frames and 2 climber frames (worlds 1-2's own art, in their files)
STYLE_ARENA = {"m10": 63110, "m11": 57694, "m12": 60910}
TARGET_A500, CAP_WINUAE = 63488, 72704
ARENA_BYTES = 69832                       # the world arena (src/main.c, SPEC 13.4): one mission file loads into it whole
OBSOLETE = [os.path.join("disk", "world4.bin")] + [os.path.join("disk", "world4_%s.bin" % k) for k in ("m10", "m11", "m12")] + [os.path.join("disk", "world4", "%s.bin" % k) for k in ("m10", "m11", "m12")]   # the single three-block file of v1.48 and the flat per-mission files of the first v1.49 cut (they put a header block in the floppy's root, SPEC 14.2); a stale copy is removed, never packed into the ADF
REAL_RING_W3, REAL_GRAD_W3 = 18306, 2784  # World 3's measured ring and gradients (SPEC 13.4): what the engine really allocates beside the file


# ------------------------------------------------------------------------------------------------ planar helpers
def planar_rows(pens):
    """pens: (rows, w) uint8, w a multiple of 8 -> bytes a row at a time: plane 0's row, plane 1's, plane 2's (as agk's converter and World 3)"""
    import numpy as np
    out = bytearray()
    for r in range(pens.shape[0]):
        for pl in range(3):
            out += np.packbits(((pens[r] >> pl) & 1).astype(np.uint8)).tobytes()
    return bytes(out)


def unplanar_rows(data, rows, w):
    """the inverse of planar_rows -> (rows, w) uint8 pens"""
    import numpy as np
    bpr = w // 8
    a = np.zeros((rows, w), np.uint8)
    for r in range(rows):
        for pl in range(3):
            chunk = np.frombuffer(data, np.uint8, bpr, (r * 3 + pl) * bpr)
            a[r] |= (np.unpackbits(chunk)[:w] << pl).astype(np.uint8)
    return a


def mask_rows(pens):
    import numpy as np
    out = bytearray()
    for r in range(pens.shape[0]):
        out += np.packbits((pens[r] > 0).astype(np.uint8)).tobytes() * 3
    return bytes(out)


def pad_to_words(a):
    import numpy as np
    rows, w = a.shape
    w2 = (w + 15) // 16 * 16
    if w2 == w:
        return a
    b = np.zeros((rows, w2), np.uint8)
    b[:, :w] = a
    return b


def hexes(vals, width=3):
    return ", ".join(f"0x{v:0{width}X}" for v in vals)


# ------------------------------------------------------------------------------------------------ the style pass's planner, with the fill recorded
def plan_city(A, key, idx, seed):
    C = A.C

    class PlanCity(C.City):
        def __init__(self, segs, seed=1):
            self.fillname = {}
            super().__init__(segs, seed)

        def _put(self, col, top, fill, row):
            self.fillname[col] = fill
            super()._put(col, top, fill, row)

    city = PlanCity(A.MP.MAPS[key](), seed=seed)
    city.bake = None
    if BAKE and key == "m10":
        city.bake = A.K.apply(city)         # (extra tops, extra fills); sets city.artrow for the columns whose art rises above the logic roof
    return city


# ------------------------------------------------------------------------------------------------ gradients and wisps
def gradients(A, M):
    """-> (sky OCS 106 words, haze OCS 126 words, sky AGA 106 x 0x00RRGGBB, haze AGA 126): SPEC 14.9, `w4sky.gradients` (one monotone cubic through the stops of
    the whole 232 lines, OCS by vector error diffusion, AGA in 24 bits with the OCS mid stop); the style pass's per-segment model (w4city.color00) is the old one"""
    return SKY.gradients(M)


# SPEC 14.9: four 16 px wisps, each its own lens (the style pass's lens profile and pens, drawn for the one 16 px sprite channel 6 can show): per row the pixel span
# [x0, x1); pens by row: 1-3 light top, 4-6 body, 7-8 dark underside; the outermost pixel of a row is dropped where the blue noise map says (a ragged tip)
WISP_SPANS = [
    [(5, 11), (2, 14), (0, 16), (0, 16), (1, 15), (2, 14), (4, 12), (6, 10)],
    [(6, 11), (3, 13), (1, 15), (1, 14), (2, 14), (3, 13), (4, 11), (6, 9)],
    [(4, 12), (0, 15), (1, 16), (0, 15), (2, 15), (3, 13), (5, 11), (6, 10)],
    [(5, 10), (2, 13), (2, 14), (1, 13), (2, 13), (3, 11), (5, 10), (6, 9)],
]
WISP_PENS = (1, 1, 1, 2, 2, 2, 3, 3)


def wisp_item(A, k):
    """wisp k as 8 rows x 16 px of pens 0-3 (1 light top, 2 body, 3 dark underside)"""
    import numpy as np
    L = A.L
    a = np.zeros((WISP_SPR_ROWS, 16), np.uint8)
    for r, (x0, x1) in enumerate(WISP_SPANS[k]):
        for x in range(x0, x1):
            if (x == x0 or x == x1 - 1) and L.bn(x + 13 * (k + 1), r + 7 * (k + 1)) < 0.5:
                continue
            a[r, x] = WISP_PENS[r]
    return a


def wisp_items(A):
    """the four wisps' pens (8 x 16 each)"""
    return [wisp_item(A, k) for k in range(4)]


def wisp_sprite(item):
    """8 x 16 pens -> one 16 px sprite: control words (the engine fills them), 8 rows of DATA (pen bit 0) and DATB (bit 1), end words"""
    out = bytearray(struct.pack(">HH", 0, 0))
    for r in range(WISP_SPR_ROWS):
        lo = hi = 0
        for x in range(16):
            p = int(item[r, x])
            lo |= (p & 1) << (15 - x)
            hi |= ((p >> 1) & 1) << (15 - x)
        out += struct.pack(">HH", lo, hi)
    out += struct.pack(">HH", 0, 0)
    assert len(out) == WISP_SPR_BYTES
    return bytes(out)


# ------------------------------------------------------------------------------------------------ the BOB sets per mission
def bob_sets(A):
    """-> {mission key: [(name, [frames], masked)]} the frames are pen arrays; the same sets as make_tables.py / STYLE 7 (round 3b)"""
    BO, B2, B3 = A.BO, A.B2, A.B3
    pent = ("penthouse", [B3.penthouse("closed"), B3.penthouse("shot"), B3.penthouse("burn")] + ([A.K.burn_b()] if BAKE else []), False)   # a plain copy, like World 3's lodge; --bake adds the flicker frame
    nest = ("nest", [BO.aa_nest(0), BO.aa_nest(1), BO.aa_nest(2)], True)
    pad = ("pad64", [BO.pad(PAD_W)], False)
    pool = ("pool", [B3.pool(False), B3.pool(True)], True)
    m10 = ([pent, pool, ("flare", [B3.flare()], True), nest, pad, ("splash", A.K.splash_frames(), True)] if BAKE else
           [pent, ("slbase", [B3.sl_base()], True), ("slhead", [B3.sl_head(i) for i in range(5)], True), ("crane", [B3.crane()], True),
            pool, ("flare", [B3.flare()], True), nest, pad])
    return {
        "m10": m10,
        "m11": [pent, ("fire", [B3.fire(i) for i in (1, 2, 3, 4)], True), ("smoke", [B3.smoke_col()], True), ("beacon", [B3.beacon(0), B3.beacon(1)], True),
                ("heli", [B2.enemy_heli(0), B2.enemy_heli(1), B2.enemy_heli(0, True), B2.enemy_heli_hit(0)], True), pad],
        "m12": [pent, nest, pool, pad],
        "m12_gunship": [("gunship", [B3.gunship(i) for i in range(4)], True), ("rotor", [B3.gunship_rotor(0), B3.gunship_rotor(1)], True)],
    }


# ------------------------------------------------------------------------------------------------ one mission block
class Block:
    def __init__(self):
        self.parts = []          # (name, bytes); alignment pads are not parts
        self.pos = 0
        self.offs = {}

    def add(self, name, data):
        pad = (-self.pos) % 8
        self.pos += pad
        self.offs[name] = (self.pos, len(data))
        self.parts.append((pad, data))
        self.pos += len(data)

    def bytes(self):
        out = bytearray()
        for pad, data in self.parts:
            out += b"\0" * pad
            out += data
        out += b"\0" * ((-len(out)) % 8)
        return bytes(out)


def build_mission(A, spec, city, full_bank):
    """-> (Block, facts). The plan is simulated against the art's raster: a mismatch refuses the whole run."""
    import numpy as np
    B, L = A.B, A.L
    key, idx, rawfar, shift, seed = spec
    M = L.MISSIONS[idx]
    tops, fills = A.C.bank()
    extra = getattr(city, "bake", None)
    if extra:
        tops = dict(tops); tops.update(extra[0])
        fills = dict(fills); fills.update(extra[1])
    blk = Block()
    facts = {"key": key}

    far = A.S.far_plane(M, rawfar, shift, A.C.FAR_SQUASH_M10 if key == "m10" else None)
    assert far.shape == (FAR_H, FAR_LOOP), far.shape
    blk.add("far", planar_rows(np.concatenate([far, far], axis=1)))

    # the bank this mission uses (the art's own order), each tile 16 x 24, each fill from its stored row to row 125
    used_t = set(city.tops_used)
    used_f = set(city.fills_used)
    top_names = [n for n in B.TOP_NAMES if full_bank or n in used_t]
    fill_names = [n for n in B.FILL_NAMES if full_bank or n in used_f]
    if extra:      # the baked set: placed tiles and fills in the mission's own order after the bank's, and the tell tiles (the engine blits them; the map never places them)
        top_names += [n for n in A.K.TOP_NAMES if n in used_t or n in A.K.TELL_NAMES]
        fill_names += [n for n in A.K.FILL_NAMES if n in used_f]
    if len(B.TOP_NAMES) > 40 or len(top_names) > 40:
        raise SystemExit("make_world4_disk: more than 40 top tiles in the bank or the mission (SPEC 14)")
    city.tile_index = {n: i for i, n in enumerate(top_names)}      # (the map header names the tell tiles by these)
    tiletab, tiledata, off = bytearray(), bytearray(), 0
    for n in top_names:
        t = tops[n]
        assert t.shape == (TOP_ROWS, 16) and t.max() <= 7, n
        tiletab += struct.pack(">HBB", off, TOP_ROWS, 0)
        d = planar_rows(t.astype(np.uint8))
        tiledata += d
        off += len(d)
    blk.add("tiletab", bytes(tiletab))
    blk.add("tiles", bytes(tiledata))
    filltab, filldata, off = bytearray(), bytearray(), 0
    for n in fill_names:
        f = fills[n]
        r0 = FILL_ROW0_OF.get(n, A.K.FILL_ROW0_OF.get(n, FILL_ROW0))
        assert f.shape == (STRIP_ROWS, 16) and f.max() <= 7, n
        filltab += struct.pack(">HBB", off, r0, STRIP_ROWS - r0)
        d = planar_rows(f[r0:].astype(np.uint8))
        filldata += d
        off += len(d)
    blk.add("filltab", bytes(filltab))
    blk.add("fills", bytes(filldata))

    # the column plan: tile index, fill index, the tile's top row in the ring; simulated as the engine's three blits (clear above, tile, fill below)
    tindex = {n: i for i, n in enumerate(top_names)}
    findex = {n: i for i, n in enumerate(fill_names)}
    plan = bytearray()
    sim = np.zeros((STRIP_ROWS, STRIP_COLS * 16), np.uint8)
    fill_min = {}
    for c in range(STRIP_COLS):
        tn, fn, row = city.topname[c], city.fillname[c], getattr(city, "artrow", {}).get(c, city.surface[c])      # the picture's row; heights still use city.surface
        r0 = row - SURF
        if not 0 <= r0 < STRIP_ROWS:
            raise SystemExit("make_world4_disk: column %d's tile starts at ring row %d" % (c, r0))
        yb = r0 + TOP_ROWS
        fr0 = FILL_ROW0_OF.get(fn, A.K.FILL_ROW0_OF.get(fn, FILL_ROW0))
        if yb < STRIP_ROWS and yb < fr0:
            raise SystemExit("make_world4_disk: column %d's fill %s would start at row %d, above its stored rows (%d)" % (c, fn, yb, fr0))
        fill_min[fn] = min(fill_min.get(fn, 999), yb)
        plan += bytes([tindex[tn], findex[fn], r0])
        x0 = c * 16
        rows = min(TOP_ROWS, STRIP_ROWS - r0)
        sim[:r0, x0:x0 + 16] = 0
        sim[r0:r0 + rows, x0:x0 + 16] = tops[tn][:rows]
        if yb < STRIP_ROWS:
            sim[yb:, x0:x0 + 16] = fills[fn][yb:]
    if not np.array_equal(sim, city.strip):
        bad = np.argwhere(sim != city.strip)
        raise SystemExit("make_world4_disk: %s: the column plan does not reproduce the art's strip (first diff at row %d, x %d)" % ((key,) + tuple(bad[0])))
    blk.add("plan", bytes(plan))
    facts.update(tiles=len(top_names), fills=len(fill_names), bank_tiles=len(B.TOP_NAMES), bank_fills=len(B.FILL_NAMES), fill_min=fill_min,
                 top_names=top_names, fill_names=fill_names)

    # gradients: sky OCS, haze OCS (words), sky AGA, haze AGA (long words 0x00RRGGBB)
    sky, haze, sky24, haze24 = gradients(A, M)
    blk.add("skyocs", b"".join(struct.pack(">H", v) for v in sky))
    blk.add("hazeocs", b"".join(struct.pack(">H", v) for v in haze))
    blk.add("skyaga", b"".join(struct.pack(">I", v) for v in sky24))
    blk.add("hazeaga", b"".join(struct.pack(">I", v) for v in haze24))

    # the haze wisps (SPEC 14.9): four 16 px sprites of sprite channel 6, stacked in its DMA list, each its own shape
    blk.add("wisps", b"".join(wisp_sprite(w) for w in wisp_items(A)))

    # the mission's BOBs
    sets = bob_sets(A)
    bobs = {}

    def bob(name, frames, masked):
        arrs = [pad_to_words(f) for f in frames]
        h, w = frames[0].shape
        assert all(f.shape == frames[0].shape for f in frames), name
        blk.add(name, b"".join(planar_rows(a) for a in arrs))
        if masked:
            blk.add(name + "mask", b"".join(mask_rows(a) for a in arrs))
        bobs[name] = (w, h, len(frames), arrs[0].shape[1], masked)

    for name, frames, masked in sets[key]:
        bob(name, frames, masked)
    if key == "m12":
        for name, frames, masked in sets["m12_gunship"]:
            bob(name, frames, masked)
    facts["bobs"] = bobs
    return blk, facts


# ------------------------------------------------------------------------------------------------ the maps (heights, flags, buildings)
def mission_map(A, city):
    heights, flags = [], []
    for c in range(STRIP_COLS):
        row = city.surface[c]
        heights.append(max(0, min(PEAK, A.B.GROUND_ROW - row)))
        flags.append(TOP_FLAG.get(city.topname[c], 0))
    return heights, flags


def spans(flags, bit):
    out, c = [], 0
    while c < len(flags):
        if flags[c] & bit:
            e = c
            while e + 1 < len(flags) and flags[e + 1] & bit:
                e += 1
            out.append((c, e))
            c = e + 1
        else:
            c += 1
    return out


def map_common():
    o = ["// Generated by art/tools/make_world4_disk.py from art/world4/ - do not edit.",
         "// World 4's map constants (SPEC 14.4), shared by the per-mission map headers world4_m10_map.h, world4_m11_map.h and world4_m12_map.h.",
         "// Column x in world px = column * 16.",
         "#ifndef _WORLD4_MAP_H_", "#define _WORLD4_MAP_H_", "", "#include <stdint.h>", "",
         "#define W4_MAP_COLS %d" % STRIP_COLS, "#define W4_MAP_W %d" % (STRIP_COLS * 16), ""]
    for nm, bit in (("PAD", F_PAD), ("WATER", F_WATER), ("PIER", F_PIER), ("RAIL", F_RAIL), ("RUIN", F_RUIN), ("SHIP", F_SHIP), ("BOAT", F_BOAT), ("STREET", F_STREET)):
        o.append("#define W4_F_%s %d" % (nm, bit))
    o += ["", "#endif // _WORLD4_MAP_H_"]
    return "\n".join(o) + "\n"


BLINK_WIN_N, BLINK_BEACON_N = 36, 24          # (SPEC 14.24) how many window and beacon blinks the table of M10 holds
BLINK_SKIP_COLS = set(range(61, 64)) | set(range(213, 221)) | {135, 208, 221, 222}   # the baked crane, the towers' lamp and head tiles, the hangar door: tiles the engine blits over (tell swap)


def blink_tables(strip):
    """-> (windows, beacons), each a list of (col, row, h, pen, x0, w) in column order: rectangles of pen 6 (a lit window) or pen 7 (a beacon: the hot light) that lie
    inside one column and are at most 4 rows high; the engine pokes them dark and back (SPEC 14.24). Spread over the map: the biggest rectangle of each bucket of columns."""
    import numpy as np
    H, W = strip.shape
    out = {6: [], 7: []}
    for pen in (6, 7):
        seen = np.zeros(strip.shape, bool)
        for y, x in np.argwhere(strip == pen):
            if seen[y, x]:
                continue
            st, pts = [(y, x)], []
            seen[y, x] = True
            while st:
                cy, cx = st.pop()
                pts.append((cy, cx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < H and 0 <= nx < W and strip[ny, nx] == pen and not seen[ny, nx]:
                        seen[ny, nx] = True
                        st.append((ny, nx))
            ys = [q[0] for q in pts]
            xs = [q[1] for q in pts]
            y0, y1, x0, x1 = min(ys), max(ys), min(xs), max(xs)
            w, h = x1 - x0 + 1, y1 - y0 + 1
            if len(pts) != w * h or x0 // 16 != x1 // 16 or h > 4 or x0 // 16 in BLINK_SKIP_COLS:
                continue
            if pen == 6 and w * h < 2:
                continue
            out[pen].append((x0 // 16, y0, h, pen, x0 % 16, w))

    def spread(cands, n):
        bucket = max(1, -(-224 // n))
        best = {}
        for t in cands:
            b = t[0] // bucket
            if b not in best or t[2] * t[5] > best[b][2] * best[b][5] or (t[2] * t[5] == best[b][2] * best[b][5] and t[1] < best[b][1]):
                best[b] = t
        return sorted(best.values())[:n]
    return spread(out[6], BLINK_WIN_N), spread(out[7], BLINK_BEACON_N)


def map_header(A, cities, spec):
    key = spec[0]
    K = key.upper()
    o = ["// Generated by art/tools/make_world4_disk.py from art/world4/ (the style pass's 224-column map, seed %d) - do not edit." % spec[4],
         "// World 4 %s's map (SPEC 14.4): per column the walkable top (px above GROUND_Y, 0-%d, FLAT across the column's 16 px: the art draws vertical" % (K, PEAK),
         "// walls, so a step between neighbours is a wall at the 16 px joint), a flag byte a column, and the buildings (first column, last column,",
         "// parapet row in the strip, stepped: a taller inner block). Water columns are 0 with W4_F_WATER (a soft stop as World 2's sea); the pier and the",
         "// ship's hull are solid. Include this header only in the mission's own code: it is data in the program, a mission's worth.",
         "#ifndef _WORLD4_%s_MAP_H_" % K, "#define _WORLD4_%s_MAP_H_" % K, "", "#include <stdint.h>", '#include "world4_map.h"', ""]
    city = cities[key]
    heights, flags = mission_map(A, city)
    pads = spans(flags, F_PAD)
    rails = spans(flags, F_RAIL)
    best = max(pads, key=lambda p: p[1] - p[0])
    o.append("// ---- %s %s" % (K, A.L.MISSIONS[spec[1]]["name"]))
    o.append("#define W4_%s_PAD_COL0 %d      // the widest pad bed: its first and last column (a bed is flat, its lit lip is the landing floor)" % (K, best[0]))
    o.append("#define W4_%s_PAD_COL1 %d" % (K, best[1]))
    o.append("#define W4_%s_START_X %d     // the chopper's start: the middle of that bed, world px" % (K, (best[0] + best[1] + 1) * 8))
    o.append("#define W4_%s_PADS %d" % (K, len(pads)))
    o.append("#define W4_%s_RAILS %d        // winch roofs (roof rail beds)" % (K, len(rails)))
    if pads:
        o.append("static const uint8_t g_pW4%sPads[%d][2] = {%s};" % (K.title(), len(pads), ", ".join("{%d, %d}" % p for p in pads)))
    if rails:
        o.append("static const uint8_t g_pW4%sRails[%d][2] = {%s};" % (K.title(), len(rails), ", ".join("{%d, %d}" % p for p in rails)))
    o.append("static const uint8_t g_pW4%sHeight[%d] = {" % (K.title(), STRIP_COLS))
    for i in range(0, STRIP_COLS, 16):
        o.append("\t" + ", ".join(str(v) for v in heights[i:i + 16]) + ",")
    o.append("};")
    o.append("static const uint8_t g_pW4%sFlags[%d] = {" % (K.title(), STRIP_COLS))
    for i in range(0, STRIP_COLS, 16):
        o.append("\t" + ", ".join(str(v) for v in flags[i:i + 16]) + ",")
    o.append("};")
    if getattr(city, "bake", None) and key == "m10":
        # the baked towers' tell: the engine swaps the plain tile for the tell tile over the lock (SPEC 14.23): column, plain tile, tell tile, the tile's ring row (a 24-row tile)
        KK, SURF = A.K, A.B.SURF
        rows = []
        for c, plain, tell in [(KK.T2_COL, "lamp", "lamp_tell"), (KK.T0_COL, "lamp", "lamp_tell"), (KK.T1_COL, "sl_head", "sl_head_tell")]:
            assert city.topname[c] == plain, (c, city.topname[c])
            r0 = city.artrow.get(c, city.surface[c]) - SURF
            rows.append((c, city.tile_index[plain], city.tile_index[tell], r0))
        o.append("#define W4_%s_TELLS %d" % (K, len(rows)))
        o.append("static const uint8_t g_pW4%sTells[%d][4] = {   // column, plain tile, tell tile, the tile's ring row" % (K.title(), len(rows)))
        for r in rows:
            o.append("	{%d, %d, %d, %d}," % r)
        o.append("};")
    if key == "m10":
        wins, beacons = blink_tables(city.strip)
        ent = []
        for (c, r, h, pen, x0, w) in wins + beacons:
            mask = sum(1 << (15 - x) for x in range(x0, x0 + w))
            ent.append((c, r, h | (pen << 4), mask >> 8, mask & 255))
        o.append("#define W4_%s_BLINK_WINDOWS %d      // the windows' blinks come first, then the beacons' (SPEC 14.24)" % (K, len(wins)))
        o.append("#define W4_%s_BLINKS %d" % (K, len(ent)))
        o.append("static const uint8_t g_pW4%sBlinks[%d][5] = {   // column, first ring row, rows | pen << 4, pixel mask (16 bits, bit 15 = the column's first pixel)" % (K.title(), len(ent)))
        for e in ent:
            o.append("\t{%d, %d, %d, %d, %d}," % e)
        o.append("};")
    b = city.buildings
    o.append("#define W4_%s_BUILDINGS %d" % (K, len(b)))
    o.append("static const uint8_t g_pW4%sBuildings[%d][4] = {   // col0, col1, parapet row, stepped" % (K.title(), len(b)))
    for (c0, c1, row, st) in b:
        o.append("\t{%d, %d, %d, %d}," % (c0, c1, row, 1 if st else 0))
    o.append("};")
    o += ["", "#endif // _WORLD4_%s_MAP_H_" % K]
    return "\n".join(o) + "\n"


# ------------------------------------------------------------------------------------------------ headers
def palettes_header(A):
    L = A.L
    out = []
    ms = L.MISSIONS

    def pal(name, key):
        out.append(f"static const uint16_t {name}[3][8] = {{")
        for m in ms:
            out.append("\t{0x000, " + hexes(m[key]) + "},")
        out.append("};")
    pal("g_pW4FarPal", "far")
    pal("g_pW4StripPal", "strip")
    out.append("static const uint16_t g_pW4BeamPal[3][2] = {" + ", ".join("{" + hexes(m["beam"]) + "}" for m in ms) + "};   // core, halo (COLOR00 spans)")
    out.append("static const uint16_t g_pW4WispPal[3][3] = {" + ", ".join("{" + hexes(m["wisp"]) + "}" for m in ms) + "};   // light top, body, dark underside (sprite colours)")
    out.append("static const uint16_t g_pW4SkyTop[3] = {" + hexes([m["sky_top"] for m in ms]) + "};")
    out.append("static const uint16_t g_pW4SkyMid[3] = {" + hexes([m["sky_mid"] for m in ms]) + "};")
    out.append("static const uint16_t g_pW4SkyH[3] = {" + hexes([m["H"] for m in ms]) + "};")
    out.append("static const uint16_t g_pW4SkyV[3] = {" + hexes([m["V"] for m in ms]) + "};")
    out.append("static const uint32_t g_pW4SkyTop24[3] = {" + ", ".join("0x" + m["aga"][0] for m in ms) + "};")
    out.append("static const uint32_t g_pW4SkyH24[3] = {" + ", ".join("0x" + m["aga"][1] for m in ms) + "};")
    out.append("static const uint32_t g_pW4SkyV24[3] = {" + ", ".join("0x" + m["aga"][2] for m in ms) + "};")
    out.append("// the haze wisps' four positions (the style pass's HAZE_WISPS: base x, line; wisp i is the file's item i; they drift at 1/8 of the camera; src/logic.c's g_pW4Wisp holds the same numbers, tools/check_w4disk.py compares them)")
    out.append("static const int16_t g_pW4WispPos[4][2] = {" + ", ".join("{%d, %d}" % (x, y) for (x, y, _, _) in A.C.HAZE_WISPS) + "};")
    return "\n".join(out)


def world_header(A, blocks, facts, full_bank):
    o = ["#define W4_FAR_W %d" % FAR_W, "#define W4_FAR_H %d" % FAR_H, "#define W4_FAR_LOOP_W %d" % FAR_LOOP,
         "#define W4_STRIP_ROWS %d" % STRIP_ROWS, "#define W4_STRIP_COLS %d" % STRIP_COLS, "#define W4_TILE_ROWS %d" % TOP_ROWS,
         "#define W4_TILE_SURF_ROW %d      // the parapet row inside a tile; a tile's ring row is the column's parapet row minus this" % SURF,
         "#define W4_BANK_TILES %d          // the art's whole bank (limit 40)" % facts["m10"]["bank_tiles"],
         "#define W4_BANK_FILLS %d" % facts["m10"]["bank_fills"],
         "#define W4_FILL_ROW0 %d           // stored from this row, except W4_FILL_WATER_ROW0 / W4_FILL_SHIP_ROW0 (the fill table says each one's row)" % FILL_ROW0,
         "#define W4_FILL_WATER_ROW0 %d" % FILL_ROW0_OF["WATER"], "#define W4_FILL_SHIP_ROW0 %d" % FILL_ROW0_OF["SHIP"],
         "#define W4_SKY_LINES %d" % SKY_LINES, "#define W4_HAZE_LINES %d" % HAZE_LINES,
         "#define W4_WISP_SPR_BYTES %d        // one 16 px sprite: control words, 8 rows of DATA/DATB, end words; the file's wisp part is W4_WISPS of them, one shape each (SPEC 14.9)" % WISP_SPR_BYTES,
         "#define W4_WISPS 4",
         "#define W4_BEAM_MAX_LINES %d       // two beams on screen, each at most this many lines of copper (32 B a line): STYLE's 140 capped at 100 (the arena lever, SPEC 14.3)" % BEAM_CAP,
         "#define W4_FULL_BANK %d" % (1 if full_bank else 0),
         "#define WORLD4_ARENA_BYTES %d      // the world arena every mission file loads into whole (src/main.c); the converter refuses a file above it" % ARENA_BYTES,
         "#define WORLD4_MAX_BYTES %d        // the largest mission file" % max(b[1] for b in blocks.values()), ""]
    for spec in MISSION_SPECS:
        key = spec[0]
        K = key.upper()
        f = facts[key]
        o.append("// ---- %s: its own file, %d bytes, loaded whole into the arena; part offsets are relative to the start of the file (= the arena)" % (K, blocks[key][1]))
        o.append('#define WORLD4_%s_FILE "data/w4_%s.bin.pk"       // agkLoadFile(WORLD4_%s_FILE, pArena, WORLD4_%s_BYTES)' % (K, key, K, K))
        o.append("#define WORLD4_%s_BYTES %d" % (K, blocks[key][1]))
        o.append("#define W4_%s_TILE_COUNT %d" % (K, f["tiles"]))
        o.append("#define W4_%s_FILL_COUNT %d" % (K, f["fills"]))
        for part, (off, size) in blocks[key][2].items():
            o.append("#define WORLD4_%s_%s_OFFS %d" % (K, part.upper(), off))
            if part in ("fills", "tiles", "far", "plan", "wisps"):
                o.append("#define WORLD4_%s_%s_BYTES %d" % (K, part.upper(), size))
        for nm, (w, h, fr, bw, masked) in f["bobs"].items():
            N = nm.upper()
            o.append("#define ART_W4_%s_%s_W %d" % (K, N, w))
            o.append("#define ART_W4_%s_%s_H %d" % (K, N, h))
            o.append("#define ART_W4_%s_%s_FRAMES %d" % (K, N, fr))
            o.append("#define ART_W4_%s_%s_BITMAP_W %d" % (K, N, bw))
        o.append("")
    return "\n".join(o)


def header(A, world):
    return ("// Generated by art/tools/make_world4_disk.py from art/world4/ - do not edit.\n"
            "// World 4 (Harbour City, missions 10-12): the per-mission palettes (STYLE-world4 section 3) and the display art's layout\n"
            "// (disk/data/w4_m10.bin, w4_m11.bin, w4_m12.bin: one self-contained mission block a file, each loaded whole into the world arena at its mission card; SPEC 14).\n"
            "#ifndef _WORLD4_ART_H_\n#define _WORLD4_ART_H_\n\n#include <stdint.h>\n\n"
            + world + "\n\n" + palettes_header(A) + "\n\n#endif // _WORLD4_ART_H_\n")


# ------------------------------------------------------------------------------------------------ the arena report
def arena_report(blocks, facts):
    """-> (text, {key: dict of numbers}). The 'formula' arena is STYLE-world4's (make_tables.py) with the converter's REAL bytes for the parts the
    converter produces; the 'engine' arena adds what World 3's engine allocates beside its file (ring 18,306 B, gradients 2 x 1,392 B)."""
    lines, nums = [], {}
    for spec in MISSION_SPECS:
        key = spec[0]
        f, blk = facts[key], blocks[key][3]
        sz = {k: v[1] for k, v in blk.offs.items()}
        bob_b = sum(v for k, v in sz.items() if k in f["bobs"] or (k.endswith("mask") and k[:-4] in f["bobs"]))
        gun = sum(v for k, v in sz.items() if key == "m12" and k in ("gunship", "gunshipmask", "rotor", "rotormask"))
        tiles = sz["tiles"] + sz["tiletab"]
        fills = sz["fills"] + sz["filltab"]
        grad = sz["skyocs"] + sz["hazeocs"] + sz["skyaga"] + sz["hazeaga"]
        const = STYLE_RING + STYLE_COPPER + STYLE_WISP_COPPER + STYLE_LAMPS + (BEAMS_M10_CAPPED if key == "m10" else 0) + (STYLE_KIT_M11 if key == "m11" else 0)
        block = sum(sz.values())
        formula = const + block - grad            # the file's parts the STYLE table counts, at their real size (far at 640 px, plan at 3 B a column)
        far_style = sz["far"] - 5040              # what the 640 px far ring costs over STYLE's 5,040
        plan_style = sz["plan"] - 448
        engine = formula + (REAL_RING_W3 - STYLE_RING) + REAL_GRAD_W3
        nums[key] = dict(block=block, formula=formula, engine=engine, far=sz["far"], tiles=tiles, fills=fills, plan=sz["plan"], bobs=bob_b, grad=grad,
                         wisps=sz["wisps"], gunship=gun, const=const, style=STYLE_ARENA[key], far_over=far_style, plan_over=plan_style,
                         formula_far320=formula - far_style)
        lines.append("%s: block %d B = far %d + tiles %d (%d) + fills %d (%d) + plan %d + gradients %d + wisps %d + BOBs %d%s"
                     % (key.upper(), block, sz["far"], tiles, f["tiles"], fills, f["fills"], sz["plan"], grad, sz["wisps"], bob_b,
                        (" (gunship parts %d)" % gun) if gun else ""))
        lines.append("    arena, STYLE formula with the converter's real parts (far 640 px stored; ring %d, copper %d, wisp copper %d, lamps %d%s%s): %d B vs STYLE %d (%+d), target %d (%+d), WinUAE cap %d (%+d)"
                     % (STYLE_RING, STYLE_COPPER, STYLE_WISP_COPPER, STYLE_LAMPS, ", beams %d (STYLE 7168 capped at %d lines)" % (BEAMS_M10_CAPPED, BEAM_CAP) if key == "m10" else "",
                        ", kit %d" % STYLE_KIT_M11 if key == "m11" else "", formula, STYLE_ARENA[key], formula - STYLE_ARENA[key],
                        TARGET_A500, formula - TARGET_A500, CAP_WINUAE, formula - CAP_WINUAE))
        lines.append("    the same with far as STYLE counted it (320 px, needs an engine that wraps the loop): %d B (%+d vs target)" % (formula - far_style, formula - far_style - TARGET_A500))
        lines.append("    World 3's engine really allocates ring %d and gradients %d beside the file: engine arena %d B (cap %+d)"
                     % (REAL_RING_W3, REAL_GRAD_W3, engine, engine - CAP_WINUAE))
    return "\n".join(lines), nums


# ------------------------------------------------------------------------------------------------ main
def build_all(argv):
    global BAKE
    BAKE = "--no-bake" not in argv
    art = find_art(argv)
    A = Art(art)
    full_bank = "--full-bank" in argv
    cities, blocks_raw, facts = {}, {}, {}
    for spec in MISSION_SPECS:
        key, idx, _, _, seed = spec
        cities[key] = plan_city(A, key, idx, seed)
        blk, f = build_mission(A, spec, cities[key], full_bank)
        blocks_raw[key], facts[key] = blk, f
    blocks, files = {}, {}
    for spec in MISSION_SPECS:
        key = spec[0]
        data = blocks_raw[key].bytes()
        if len(data) > ARENA_BYTES:
            raise SystemExit("make_world4_disk: %s's file is %d B, above the %d B world arena" % (key, len(data), ARENA_BYTES))
        blocks[key] = (0, len(data), blocks_raw[key].offs, blocks_raw[key])
        files[os.path.join("disk", "data", "w4_%s.bin" % key)] = data
    files[os.path.join("src", "world4_art.h")] = header(A, world_header(A, blocks, facts, full_bank)).encode()
    files[os.path.join("src", "world4_map.h")] = map_common().encode()
    for spec in MISSION_SPECS:
        files[os.path.join("src", "world4_%s_map.h" % spec[0])] = map_header(A, cities, spec).encode()
    return A, files, blocks, facts, cities


def packer():
    """the kit's packer (what agk build writes to the ADF), or None when this Python cannot reach it"""
    for kit in (os.path.join(os.path.expanduser("~"), "amiga-game-kit"), "//wsl.localhost/Ubuntu-24.04/home/amiga/amiga-game-kit"):
        pk = os.path.join(kit, "harness", "agk", "pack.py")
        if os.path.exists(pk):
            ns = {"__name__": "agkpack"}
            exec(compile(open(pk, encoding="utf8").read(), pk, "exec"), ns)
            return ns["pack"]
    return None


def main(argv):
    A, files, blocks, facts, cities = build_all(argv)
    text, nums = arena_report(blocks, facts)
    if "--report" in argv:
        print(text)
        pk = packer()
        for spec in MISSION_SPECS:
            data = files[os.path.join("disk", "data", "w4_%s.bin" % spec[0])]
            print("%s file: %d B raw (%+d vs the %d B arena)%s" % (spec[0], len(data), len(data) - ARENA_BYTES, ARENA_BYTES,
                                                              (", %d B packed" % len(pk(data))) if pk else " (the kit's packer is not reachable from this Python)"))
        for spec in MISSION_SPECS:
            f = facts[spec[0]]
            print("%s fills' lowest first row used: %s" % (spec[0], f["fill_min"]))
    stale = False
    for rel, data in files.items():
        p = os.path.join(root, rel)
        old = open(p, "rb").read() if os.path.exists(p) else None
        if old != data:
            stale = True
            if "--check" not in argv:
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, "wb").write(data)
                print("wrote", rel, len(data))
    for rel in OBSOLETE:
        p = os.path.join(root, rel)
        if os.path.exists(p):
            stale = True
            if "--check" not in argv:
                os.remove(p)
                print("removed", rel)
            else:
                print("make_world4_disk: obsolete", rel)
    if "--check" in argv and stale:
        print("make_world4_disk: stale outputs")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
