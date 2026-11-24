# art/world3 format changes for the converter (round 3, branch w3-style)

The converter (`art/tools/make_world3_disk.py` on w3-pilot) reads `w3lib.MISSIONS`, `w3tiles.build_bank()` / `build_fills()`, `w3compose.Terrain` and `w3compose.far_band`. File names, module names and function signatures are unchanged. What changed:

1. **Fill table: 16 fills instead of 8.** `T.build_fills()` still returns `[(fam, variant, 126 x 16 pens)]`, now in the order L0-L3, R0-R3, F0-F3, LR0-LR1, RL0-RL1 (4/4/4/2/2). Each is still 126 rows x 6 B = 756 B; the fill blob grows by 6,048 B. The converter must not assume 8. The tile bank is unchanged in size (35 tiles, limit 40).
2. **Fill choice per column is no longer `hash01(c, seed, 7) % len(opts)`.** It is a neighbour-aware sequence (`w3compose.pick_fill_sequence`). The converter must read the result from the terrain instead of recomputing it: `ter.cols[c]["fam"]` is the family of column c and `ter.cols[c]["fi"]` is the **index into `ter.fills`** (the same index the converter used before for `fi`). `ter.picks[c]` is the variant within the family. The family rule itself (bench/spike/notch = F, slope sign, LR across a ridge, RL across a valley) is unchanged. The converter's own re-derivation of the strip (`sim == ter.strip`) will fail with the old picker line; replace `fam`/`fi` computation by `col["fam"]`, `col["fi"]`.
3. **Lodge: three frames** (intact, shot, burn). `B2.lodge_burn(1)` is gone from the sheets and checks; `lodge_burn(0)` is the burning frame (the draw code keeps a `burn1` alias for the mock-up scene dicts). BOB bytes: 52 x 32 x 3 = 4,608 (was 6,144).
4. **Palettes:** M8 strip pens 2-4 `445 876 CB8` -> `544 765 A86`; M8 ceiling pen 2 `546` -> `456`. `MISSIONS` keeps the same keys and 7-entry lists.
5. **Enemy helicopter hit frame** redrawn (same 36 x 22 canvas, same pens).
6. **New tools:** `w3copper.py` (band table and render), `w3arch.py` (arch and rhythm detectors), `w3pool.py` (slice scoring). `compose()` still returns `(img, tag)` but renders through `w3copper`; `compose_planes()` returns the index planes. `draw_object()` now writes pens into a PF1 index plane (its first argument), not RGBA.
7. **Optional saving, converter-side:** rows 0-20 of every fill are never visible (highest rock row 6 + the 15-row flat tile), so the converter may store rows 21-125 only (630 B a fill, -2,016 B for 16 fills): the blit source offset then moves by 21 rows. Not done in the art.
8. `check_world3.py` is the gate: it now also runs the copper test, the fill-picker rules, the arch checks and the straight-diagonal check; rebuild with `python tools/make_scenes.py && python tools/make_sheets.py && python tools/check_world3.py && python tools/make_tables.py` from a local (non-UNC) copy.


# Round 4 (branch w3-style): what the converter / pilot sees

- **Unchanged:** module and file names, `T.build_fills()` (16 entries, order L0-3, R0-3, F0-3, LR0-1, RL0-1, each 126 x 16 pens 1-6), `ter.cols[c]["fam"]` / `["fi"]`, `ter.picks`, tile bank (35 tiles, same row counts), `Terrain._raster` composition (tile over fill starting at the tile's bottom row, so a converter `sim == ter.strip` check still holds). Chip bytes identical (fills 16 x 105 x 6 stored, arena M8 66,878 B, M9 67,262 B).
- **Changed pixels:** every fill is rebuilt (one source window + mirrored continuation + structure pass), the tile faces use the same builder, the LR/RL creases are redrawn. Re-run the converter to regenerate the data.
- **New modules:** `w3struct.py` (structure, crease, seam metric), `w3metrics.py`, `w3pick.py`, `w3pick2.py`, `w3fillsheet.py`, `make_before_after_r4.py`, `arches_report.py`; `w3rock.py` gained `assemble()`, `FILLS4`, `LRPAIRS`, `JOINS`, `FIRST` (=21); `w3pool.py` now scores round-4 specs.
- `check_world3.py`: 99 checks (arch gate on stored rows 21-125; seam, row-ledge, altitude density, strata share, faceting, crease and byte gates added).
