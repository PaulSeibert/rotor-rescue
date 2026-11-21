# ROTOR RESCUE: style addendum, World 3 "Highlands" (missions 7-9)

Addendum to the game's art rules (the art-pilot STYLE.md and `docs/STYLE-world2.md`: light from the top left, 1-px 0x111 outline on everything that moves
or must be read, bands without outline, locked PF1 colours, no band edge visible). Status: **DRAFT for Paul's approval** (2026-11-21). Nothing here is game code.
Mock-ups, tile sheet, generators and the RD spend log are in `art/world3/` (built by `art/world3/tools/`, checked by `check_world3.py`, no network needed).
Scope source: `docs/CONTENT-PLAN.md` section 2 "World 3" and sections 6, 7, 8; spike `spike-terrain-height` b5cc176 (`docs/spikes/terrain-height.md`).

## 1 Look

Cold, bright alpine diorama seen from the side: a hazy far range, a **terrain strip you fly through** (rock browns with a lit left flank and a shaded right
flank, snow on the high crests, dark pines low in the foothills), a valley of haze behind it, and a cloud deck overhead where the mission needs a ceiling.
Mission moods are palette swaps only: **M7 Foothills** alpine dawn (peach haze, violet shadows, warm lit rock), **M8 High Pass** bright noon (blue sky, white haze,
brown rock, a cumulus deck and a rock roof), **M9 Cliff Ledges** snow-storm dusk (slate and lilac, a dark storm deck with a warm rim, snow streaks as BOBs).
The enemy and props stay the olive and stone PF1 cast with the 1-px outline, so they read against rock, snow and haze alike.

Scale (judged in the mock-ups): chopper 32 x 20; a mountain up to 100 px high is five chopper heights; lodge 52 x 32; pad 48-96 x 46; AA nest 30 x 24; enemy
helicopter 36 x 22; a person 10-12 px.

## 2 Screen layout (game lines; HUD 0-23 unchanged)

| lines | layer | speed | bitmap | palette |
|---|---|---|---|---|
| 24-129 | sky: copper COLOR00 gradient `sky_top` to **H**, line-dithered; sprite wisps (ch 6) | n/a | none | n/a |
| 44-84 | **cloud-ceiling strip** (optional per mission: M8, M9), 41 rows, rows 0-2 and 38-40 empty; cumulus top lobes, ragged base; in a tunnel stretch a rock roof hangs from it | 1:1 | 16 px columns, ring 352 x 41 | ceil (load at 43) |
| 85-87 | blank (palette switch) | n/a | none | far loaded at 87 |
| 88-129 | **far range**, 42 rows: rows 0-2 and 39-41 empty, apexes pointed, foot dissolved into H by blue noise | 1/4 | 320 x 42 loop | far |
| 130-255 | **terrain strip**, 126 rows; rows 0-5 empty of rock (highest rock line 136 = 100 px above GROUND_Y 236), rows 106-125 always rock | 1:1 | 16 px tile columns, ring 352 x 126, 3 planes | strip (load at 129, in the empty far row) |
| 130-255 behind | COLOR00 **haze gradient H to V** (valley depth), line-dithered | n/a | copper | n/a |
| all | PF1: BOBs; sprites: chopper | 1 | | fixed |

Differences from the plan: the strip is 126 rows (the spike's number, lines 130-255), not 125; the **perspective floor is not drawn in World 3** (the strip is
the floor on all its lines; CONTENT-PLAN 2 says it may show in M7's low foothills, but PF2 holds one bitmap per line, so a floor and the strip cannot share lines 180-255:
see open question 4). Where the terrain is low the haze gradient shows between the far range's foot and the ground: that is the valley.

### Seams (proven in `check_world3.py` on composed frames, 16 camera offsets x 3 missions, plus the scroll sheets)
- bands meet only in sky or haze: the ceiling's rows 0-2 and 38-40, the far range's rows 0-2 and 39-41 and the strip's rows 0-3 carry no pixel at any offset;
- no silhouette touches a band edge: cloud tops start at row 3 or lower and wander, the far range's apexes are carved, the highest rock is row 6;
- the far range's pens 6 and 7 equal the strip's pens 6 and 7 in every mission (shared seam colours, so row 0 of the strip may carry them across the palette switch);
- the far foot is dissolved by blue noise from a wandering start row (the world 2 void-and-cluster map), never a Bayer row;
- **biome change to World 4** is not in this world (World 3 ends at the mission 9 card; World 4's strip shares nothing but H/V colours).

## 3 Palettes (12-bit OCS, pens 1-7 dark to light; AGA only changes the gradients to 24-bit)

Fixed PF1 and chopper colours are unchanged. Per mission (hex 0xRGB):

| | M7 Foothills (alpine dawn) | M8 High Pass (bright noon) | M9 Cliff Ledges (snow-storm dusk) |
|---|---|---|---|
| sky top to H (line 129) | 236 to FDC | 27D to BEF | 112 to 99A |
| V (haze gradient end, line 255) | 98A | 7AC | 234 |
| far range pens 1-7 | 345 456 568 78A 9AC DDE FFF | 568 79A 8AC ABD CDE DEF FFF | 233 344 456 568 79A BCD EEF |
| terrain strip pens 1-7 | 112 435 765 C96 9AC DDE FFF | 123 445 876 CB8 8CF DEF FFF | 011 223 445 A87 689 BCD EEF |
| ceiling strip pens 1-7 | 223 435 987 CAA EDD FEE FFF | 234 546 78A 9BD CDE EEF FFF | 011 223 445 556 778 99A CA9 |
| sky dots (29-31) | 9AC EDE FFF | BDF FFF FFE | 445 889 BBB |
| AGA sky top, H, V | 3366AA, FFDDC0, 9988AA | 2277DD, BBEEFF, 77AACC | 112233, 8899AA, 223344 |

Pen roles. **Strip pens**: 1 deep shadow / pine, 2 shaded rock, 3 rock body, 4 lit rock (left flank, crest rim), 5 snow shade, 6 snow body (**shared with far**),
7 snow lit (**shared with far**). **Ceiling pens**: 1-2 rock deep and shade, 3 rock body / cloud belly, 4 lit rock / cloud belly, 5 cloud shade, 6 cloud body, 7 cloud lit
(M9: 7 is the warm dusk rim). **Far pens**: drawn from the RD silhouette, lifted one pen, lit +1 on left edges and -1 on right edges, the foot lifted up to 2 more.
Checked collisions (`check_world3.py`): no strip pen equals the haze gradient at lines 200 and 236 (the check caught M8 pen 5; it is 8CF now).
Copper and palette budget: 3 palette loads (ceiling 7, far 7, strip 7 = 21 colour moves, all in blank rows) plus the haze gradient (one WAIT + MOVE a line for
126 lines). The spike measured the OCS list at 626 of 874 entries with the strip; the ceiling strip adds about 40 (needs amiga-hw to confirm).

## 4 Terrain tile kit (the strip)

- **Column = 16 px; map = one byte per column** (4096 px = 256 bytes; the ceiling strip has its own 256-byte map). A top-edge tile is placed so its surface row
  continues the previous tile's right joint; below it a rock **fill** (16 x 126, **altitude baked**: lighter and snow-streaked high, darker low) is copied from the
  strip row where the tile ends down to row 125. Per column that is: clear above, 1 tile blit, 1 fill copy (the spike's 6 blits a column, 3 planes x 2).
- **Slopes** by rise per 16 px: 0, 4 (15 deg), 9 (30 deg), 16 (45 deg), 28 (60 deg), 44 (70 deg: a cliff face). Left flanks (d > 0) are lit, right flanks shaded:
  **no mirrored tiles**, every direction is its own tile. Heights quantise to those steps; a mountain is a chain of them, so slopes of 15 to 45 degrees look different
  tile to tile (every tile has its own ragged profile; `check_world3.py`: longest flat run outside pad beds 15 px; straight diagonals are not machine-checked, look at the sheet).
- **Fills** by flank: L (lit), R (shade), F (front), plus **LR** (ridge crease: lit to shade across a jagged diagonal) and **RL** (valley), so a summit has a light and a dark
  side joined by a crease inside one column, not a ruler line. Snow lives in the top 44 rows of a fill (thinning down) and as a cap on top tiles above the mission's snowline
  (M7 line 176, M8 190, M9 200).
- **Bank (35 top tiles, limit 40, 6,180 B; 8 fills, 6,048 B)**, in `art/world3/tools/w3tiles.py`, sheet `art/world3/out/w3-tileset.png`:

| group | tiles | count |
|---|---|---|
| rock slopes | flat x3 (one with a boulder), up4 / dn4 x2, up9 / dn9 x2, up16 / dn16, up28 / dn28, **cliff face** up44 / dn44 | 17 |
| snow caps | flat x2, up4 / dn4, up9 / dn9, up16 / dn16, up28 / dn28 (steeper faces stay bare rock: snow does not hold) | 10 |
| crags | rock spire, snow spire, V notch | 3 |
| pad bed / ledge | cut-stone bench (rock, snow): flat, lit lip, block joints; the pad BOB sits on it, a winch ledge is the same bench with a cairn | 2 |
| pines | flat with 3 pines, up4 and dn4 with 2 (M7 foothills only; they stand inside the tile, base on the surface) | 3 |
| fills | L x2, R x2, F x2, LR, RL | 8 |

- A **pass** is a down-slope run, a floor, an up-slope run (sheet sample 1); a **valley** is the same with the fill pair RL; a **summit** is up tiles, a spire or a flat
  top, down tiles with an LR fill; a **ledge** is up tiles, 3 benches, a steeper rise.
- Join rules: tiles join by joint row (guaranteed by construction in the map tool), never by pixel match; the rock top never enters rows 0-5; no run of equal surface
  line longer than 48 px except on pad beds, shelves and ledges (those are flat on purpose and always carry a BOB or a rim); no 8 x 8 area of one pen anywhere in the
  terrain (a pebble pass in the fill generator; the check found 100 before it).
- Pad: a BOB on a **bench** (as world 2); the lip is the landing floor, so `floorAt` reads the bench row. Barracks stand on benches too, at four heights: valley floor, mid
  shelf, plateau, summit.
- **Cloud-ceiling strip tiles** (16 x 41, 22 tiles, 5,412 B): 14 cloud tiles (4 deck classes thick / medium / thin / wisp, joints between neighbouring classes only, three
  variants of the thick one) and 8 **rock roof** tiles: the cloud lies on top and a rock overhang with crags hangs under it, so a tunnel roof is a ridge poking out of the deck
  (levels 0 / 4 / 7 rows below the cloud base). Cloud-only tiles are 14 (3,444 B), what M9 needs.

## 5 BOB set and tells (PF1 pens, 1-px outline; sizes as drawn)

| object | size | frames | notes |
|---|---|---|---|
| mountain lodge (barracks) | 52 x 32 | the engine's four: intact, shot up, burning x2 (the mock-up draws intact and open) | steep gable roof with a snow cap, stone walls, blue lamp closed / red open (the barracks rule) |
| pad kit | **shared with world 2 unchanged**: caps 8 x 46, slab units 8 x 16, centre 16 x 16, lamps 5 x 5 | composed per skill: 96 / 80 / 64 / 56 / 48 px wide | summit pad and ledge pad are the same BOB on a bench tile; chevrons point to a lit H |
| mountain AA nest | 30 x 24 | idle (barrels at 30 deg, blue lamp), tell (barrels at 80 deg, red lamp), fire = tell held with a muzzle flash | symmetric, no facing; the tell differs in silhouette (barrel angle), not only in colour; tell frames by skill 26 / 22 / 18 / 16 / 14 (to be set in the spec) |
| tunnel portal | 46 x 40 | 1 | coursed masonry arch with a timber lintel, a dark mouth with rock strata and a lamp deep inside |
| enemy helicopter (the M9 ace) | 36 x 22 | level rotor 0 / 1, tell (nose gun lamp lit), **left and right facings drawn, not mirrored** = 6 | built from the chopper's own frame with olive and stone pens, stub wings with red-tipped rocket pods and a chin gun |
| radar site on a peak | **shared with world 2**: 33 x 39 | 4 (2 with the lever) | on a bench or a spire foot |
| windsock | **shared with world 2**: 10 x 20 | limp, full | the gust tell, 50 frames before |
| cairn flag | 10 x 18 | 2 | marks a winch ledge |
| winch ledge people | **world 1's hostage art**, 16 x 12, wave frames | resident | the rope and ladder are T11's art, drawn here as a stand-in only |
| truck and AA gun on slopes | **world 1's missile truck 40 x 18 (4) and AA gun 24 x 20 (3)**, copies in the set | | flat segments only (benches) |
| snow streaks, snow puff | 8 x 8 x3 (M9 blizzard), 16 x 12 x4 (rotor wash, wall bump) | | the wall bump costs speed, never damage |

Not yet drawn (listed so the pilot pass knows): shot-up and burning lodge frames, the truck and AA gun slope variants, the enemy helicopter's two facings and shot, the
winch rope and ladder (T11), the tunnel's interior (open question 2).

## 6 Chip and disk

Convention (checked against world 2's patrol boat: +1,088 B for two 43 x 17 frames): a masked BOB is `rows x (ceil(w/16) + 1) x 2 x 4` bytes (3 planes + mask, shift word);
a pad is mask-less: `rows x (w/8) x 3`. Rings and bands are 3 planes.

**What the arena may be.** World 2 measured 97 KB free on the a500 in play with its mission 4 arena of about 60.6 KB (derived from STYLE-world2 sections 6, 10: 35,712 B of
bands, ring and tiles plus a 25.7 KB BOB set), so about **158 KB are free before any world art**. The a500 gate asserts 96 KB, so **a world's arena must be <= about 62 KB**.
WinUAE has about 23 KB less: for a 64 KB floor there the hard cap is **about 71 KB**. These are derived figures [D]; the first pilot must re-measure them.

| part (chip bytes) | M7 Foothills | M8 High Pass | M9 Cliff Ledges |
|---|---|---|---|
| terrain ring 352 x 126 x 3 planes (spike, measured, with creep) | 17,922 | 17,922 | 17,922 |
| top-edge tile bank (35 tiles) | 6,180 | 6,180 | 6,180 |
| rock fills (8 x 756) | 6,048 | 6,048 | 6,048 |
| maps (terrain 256 + ceiling 256) | 512 | 512 | 512 |
| far range 320 x 42 x 3 | 5,040 | 5,040 | 5,040 |
| copper list growth (spike, measured 2.1 KB; ceiling +0.5 KB, estimate) | 2,100 | 2,600 | 2,600 |
| ceiling ring (spike estimate with creep) | 0 | 6,700 | 6,700 |
| ceiling tiles | 0 | 5,412 | 3,444 (cloud only) |
| **bands and terrain subtotal** | **37,802** | **50,414** | **48,446** |
| BOB set (see below) | 13,264 | 20,088 | 16,536 |
| **arena, unlevered** | **51,066 (49.9 KB)** | **70,502 (68.9 KB)** | **64,982 (63.5 KB)** |
| levers applied (below) | none needed | -6,240 -984 | -2,112 |
| **arena, levered** | **49.9 KB** | **61.8 KB** | **61.4 KB** |

BOB sets: M7 lodge 5,120 + pad (skill 3, 64 px) 1,104 + lamps 160 + nest 1,728 + windsock 640 + truck 2,304 + AA gun 1,440 + puff 768. M8 the same with the 96 px pad
(1,656, skill 1 worst case) + radar 4,992 + portal 1,280. M9 lodge + pad 1,656 + lamps + nest + windsock + enemy helicopter 4,224 + cairn 576 + snow streaks 384 + puff +
portal 1,280, no truck or gun.

Levers, in order (each is a measured byte count): M8: radar with 2 dish frames (-2,496), no truck and no AA gun in M8's set (-3,744; the nests carry the ground fire), four cloud
tile variants dropped (-984); M9: one enemy-helicopter facing drawn and the other **flipped** (-2,112; the lit rim then flips, so only acceptable if Paul agrees: the
alternative is the nest at 2 frames, -576, and the cairn dropped, -576); every mission: compose only the skill's pad width (already assumed), drop the pines (-678). The plan's
74 KB estimate for World 3 came down to 61-62 KB because the spike's tile-plus-fill method (12 KB, not 25 KB) and a 126-row ring (not a bank of whole mountains) replace the plan's
guesses, and the perspective floor (4.6 KB) is gone.

**LOUD LIST: shared with world 2 or world 1 (art reused unchanged; they are copies inside World 3's file, so they still cost their chip bytes) or cut:**
1. pad kit (caps, slab units, centre, lamps), radar site, windsock: **SHARED with world 2** (no new art, no recolour: PF1 pens are fixed);
2. hostages (ledge people), truck, AA gun, the chopper, shots, explosions, shadow, barracks engine frames: **SHARED with world 1** (already resident or a copy);
3. **CUT** from M8: truck and AA gun; **CUT** everywhere: pines are M7 only, the perspective floor, a second far layer;
4. **CUT or HALVED if the arena goes over 62 KB**: radar dish frames 4 to 2, the enemy helicopter's second facing, cloud tile variants;
5. never added without paying for it: any new band, a second ceiling strip, per-mission tile banks (all three missions use ONE tile bank and only the palette differs).

Disk: chip total 50-69 KB packs to about 25-35 KB (planar data at 50 % with zlib -9 plus LHA overhead, as world 2's 55 % rule), so the art is about a quarter of the 150 KB world
file; the rest is the song, samples and cards. Loading is not the limit, chip RAM is.

## 7 Retro Diffusion (what was used, what it was good for)

Every request carries `input_palette` (the exact pens of the target layer) and never other games' art; base wording as in the pilot: `16-bit era pixel art, side view parallax
background layer, crisp hand-pixelled clusters, limited palette, light from the upper left, ...`. Calls are priced free first (`check_cost`); `art/world3/spend.log` has every
call with its seed and cost; raws in `art/world3/raw/`; client `art/world3/tools/w3rd.py` (Windows Python; WSL cannot reach the API).

| name | style | size | prompt (after the base) | seed | used for |
|---|---|---|---|---|---|
| far_a | `rd_plus__environment` + `tile_x` | 320 x 64 x2 | a distant alpine mountain range of sharp jagged snow capped peaks and rocky ridges, hazy blue, irregular silhouettes, the range sits at the bottom, pale empty sky above | 7101 | **far_a_1 is the far range**: sky cut by flood fill, squashed to 36 rows, re-lit and re-hazed, apexes carved (`w3compose.far_band`) |
| rock_a | `rd_tile__single_tile` | 64 x 64 x2 | layered grey brown mountain rock strata with cracks, cliff face texture | 7102 | rejected as pixels (brick wall, speckle); the speckle sample confirmed that chunky clusters, not noise, make rock |
| peak_a | `rd_plus__environment` | 192 x 96 x2 | one big craggy alpine mountain peak with a snow cap, sunlit left side and shaded right side | 7103 | reference: the fall-line strata with a lit left edge are the model for the fill streaks |

Rule of thumb confirmed from world 2: RD gives good **silhouettes and ideas** (a whole range, a craggy peak); the 16-px tiles, fills and every BOB are drawn in code against
those references so they are palette-locked, tileable and deterministic. Spend: see the report (3 calls, 0.36 USD of the 1.50 cap).

## 8 QA for this world (added to STYLE section 9)

- [x] `check_world3.py` passes (seams bare at 16 offsets x 3 missions; highest rock line >= 136; no strip row more than 85 % one pen; no solid 8 x 8 area; longest flat run
  outside pad beds <= 48 px; ceiling deck equal-row runs <= 10 px, base wanders >= 10 rows, inside rows 3-37; far-range flat top <= 24 px; no strip pen equals the haze gradient;
  far pens 6, 7 = strip pens 6, 7; 12-bit colours; no tile touches its own top row; <= 40 top tiles)
- [x] scrolled strips at 12 camera offsets (73 px apart) per mission: `w3-scroll-*.png`, no band seam visible
- [ ] pilot: 3 x 3 repeat of the flat bench and each fill on the real background (the tile sheet shows the 3-wide repeat; a vertical repeat does not exist, fills are altitude-baked)
- [ ] pad 48 / 56 / 64 / 80 / 96 px from 8-px units; the lit H reads at 1x from the chopper's height; the tell frame of the AA nest differs in silhouette
- [ ] chip total re-measured with the real converter after every asset change, against the 62 KB target and the 71 KB WinUAE cap
- [ ] **Prove It**: whether the strip streams without popping at the screen edges, the mission-start fill (2-4 columns a frame, spike) and the line-dithered haze on WinUAE A500 or
  a real A500: Paul or anyone with WinUAE can fly the spike branch plus the pilot; vAmiga passing is not proof

## 9 Mock-ups (art/world3/out/, copies in Downloads/world3-mockups)

`w3-m7-foothills.png` (dawn: a low pass, a pad on the saddle, an AA nest on the left shoulder, a lodge on a shelf), `w3-m8-high-pass.png` (noon: the high plateau, the cloud deck
with a rock roof, a summit pad with its windsock, a tunnel portal, a nest on the wall's top), `w3-m9-cliff-ledges.png` (snow-storm dusk: a spire with a ledge, three stranded people
and the winch, the enemy helicopter on its tell, a nest, blizzard streaks), each 320 x 256 true size with the HUD strip and the x3 enlargement; `w3-tileset.png` (all tiles, fills,
ceiling tiles, a pass, a cliff face, a summit, a ledge, 3-wide repeats), `w3-bobs.png`, `w3-scroll-*.png`. Built by `make_scenes.py` and `make_sheets.py`.
Honest limits: the tiles, fills and BOBs are drawn in code (RD supplied only the far range); the HUD text uses a 5 x 7 stand-in font; the winch rope is a stand-in; terrain
beyond the first screen in the scroll strips is a plain generated range, not level design.

## 10 Open questions for Paul (and divergences from the plan)

1. **Altitude.** The flyable height stays 192 px (44-236) with no vertical scrolling. Mountains reach 100 px, the cloud deck takes lines 44-84 where present, so in the M8 deck
   stretch the chopper has about 85-220: roomy over the plateau, tight over the 100 px wall (50 px of air). Is that the feel you want, or lower peaks (80 px)?
2. **The tunnel.** With two strips the "tunnel" is a rock roof in the ceiling strip over a normal floor, plus a masonry portal BOB: the interior stays haze-lit, not dark. Options:
   (a) accept, (b) copper fades COLOR00 and the far palette to dark over about 40 frames while a tunnel stretch is on screen (amiga-hw to confirm, a global pop is not hideable),
   (c) drop the roof and make it a canyon. The plan puts the tunnel in M9; the mock-up shows it in M8 as you asked: confirm which mission.
3. **Cloud ceiling.** Wanted at M8 and M9 only (M7 has none); in the stretch it is a deck that also gates `ceilAt`. Fine, or M7 gets thin wisps too (a free palette entry, +5.4 KB)?
4. **The perspective floor.** Not drawn in World 3 (see section 2); the plan's M7 meadow floor would need the strip to start lower (e.g. 208 as in world 2), capping mountains at 48 px
   in M7. Recommend: drop the floor, keep the strip tall in all three missions (the plan's own "Honest limit"), amend CONTENT-PLAN 2 and 6.2.
5. **Valley haze.** Between the far range's foot (line 129) and low ground there are up to 100 lines of haze gradient (a clean mist in M9, a bright peach in M7). It reads as a misty valley;
   if it feels empty, the lever is mist wisps on sprite channel 6 or a hazier far foot, not another band.
6. **Enemy helicopter facing** (flip the second facing, -2.1 KB) and M8 without trucks and AA guns: acceptable trade for the 62 KB target?
7. **SPEC**: if you approve, SPEC.md gets: World 3 band table (section 2), the 62 KB arena target and 71 KB WinUAE cap, `floorAt` reading bench tiles, the nest tell frames by skill, and the
   tile bank limit (40 top tiles, one bank for all three missions). Not edited in this pass (a style draft, no game change).
