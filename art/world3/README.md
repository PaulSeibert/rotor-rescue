# World 3 "Highlands" style pass (mock-ups, no game code)

Read `docs/STYLE-world3.md` (section 11 holds Paul's decisions of 2026-11-24, section 13 is round 3) and `CHANGES.md` (format notes for the converter). Look at `out/`: w3-m7-foothills.png, w3-m8-high-pass.png, w3-m9-cliff-ledges.png
(320x256 true size, with -x3 versions), w3-tileset.png, w3-bobs.png, w3-scroll-*.png (12 camera offsets per mission), w3-before-after.png (round 1 left, round 2 right), w3-before-after-r3.png (round 2 left, round 3 right), w3-smoke-before-after-r3.png.
Rebuild (Windows Python with Pillow and numpy, no network): `python tools/make_scenes.py && python tools/make_sheets.py && python tools/check_world3.py && python tools/make_tables.py`.
Tools: `w3rock.py` (RD rock close-ups -> fills), `w3tiles.py` (tile bank, cloud deck), `w3bobs.py` + `w3bobs2.py` (BOBs), `w3font.py` (the game's real HUD font),
`w3copper.py` (the copper/band-table renderer), `w3arch.py` + `w3pool.py` (arch detector, slice scoring), `w3rd.py` (Retro Diffusion client: price check first, `spend.log`; raws in `raw/`). `ref/` holds world 2's winch art copied from branch `w2-art-cd`.

Round 4 (see docs/STYLE-world3.md section 14): w3-before-after-r4.png (round 3 left, round 4 right), w3-fills-r3-r4-x4.png (round 3 above, round 4 below; white tick = old join row 63), w3-seam-r3-r4-x3.png. Needs `tools/fills_r3.npy` / `strip_m8_r3.npy` (dump from the round-3 commit bbec2d0 with the same code) to rebuild the before/after.
