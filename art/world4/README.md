# World 4 "Harbour City" style pass (round 1, mock-ups only, no game code)

Read `docs/STYLE-world4.md`. Look at `out/` (w4-m10-lit-gauntlet, w4-m11-rooftop-pad-winch, w4-m12-finale-arena, w4-card-m10 .. m12, sheets, scroll strips).
Rebuild (Windows Python with Pillow and numpy, no network): `python tools/make_scenes.py out && python tools/make_sheets.py out && python tools/check_world4.py && python tools/make_tables.py`.
Set `W4_ROOT` to the repo root (it supplies art/chopper.txt and art/world2). Tools: `w4bank.py` (tiles, fills), `w4city.py` (strip, far band, beams, copper render), `w4bobs*.py` (BOBs), `w4maps.py`, `w4scene.py`, `w4scenes.py`, `w4rd.py` (Retro Diffusion client, spend.log).
