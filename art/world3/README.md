# World 3 "Highlands" style pass (mock-ups, no game code)

Read `docs/STYLE-world3.md`. Look at `out/`: w3-m7-foothills.png, w3-m8-high-pass.png, w3-m9-cliff-ledges.png (320x256 true size, with -x3 versions),
w3-tileset.png (terrain tile set), w3-bobs.png, w3-scroll-*.png (12 camera offsets per mission).
Rebuild (Windows Python with Pillow and numpy, no network): `python tools/make_scenes.py && python tools/make_sheets.py && python tools/check_world3.py`.
`tools/w3rd.py` is the Retro Diffusion client (price check first, `spend.log`); raws are in `raw/`.
