# ROTOR RESCUE: style addendum, World 3 "Highlands" (missions 7-9)

Addendum to the game's art rules (the art-pilot STYLE.md and `docs/STYLE-world2.md`: light from the top left, 1-px 0x111 outline on everything that moves
or must be read, bands without outline, locked PF1 colours, no band edge visible). Status: **DRAFT, round 3 fixes (2026-11-24; section 13 supersedes the fill counts, the M8 rock and roof pens, the hit frame, the lodge frames and the chip table of sections 4-6)**: Paul's answers to the open questions are in section 11 and override section 10. Nothing here is game code.
Mock-ups, tile sheet, generators and the RD spend log are in `art/world3/` (built by `art/world3/tools/`, checked by `check_world3.py`, no network needed).
Scope source: `docs/CONTENT-PLAN.md` section 2 "World 3" and sections 6, 7, 8; spike `spike-terrain-height` b5cc176 (`docs/spikes/terrain-height.md`).

**Round 2 (2026-11-24) in one paragraph:** the rock fills and the rock faces of all 35 top tiles now take their structure (slabs, strata ledges, fall-line cracks, lit left
edges) from Retro Diffusion close-ups, tone-shifted per flank and cleaned (`art/world3/tools/w3rock.py`); the cloud deck is rebuilt from round domes, inner puffs and a ragged
belly (reference: `raw/cloud_a_*.png`); the HUD uses the game's real font; the winch uses world 2's real rope art; the shot-up and burning lodge, the second enemy-helicopter
facing and its hit frame, the portal with depth and the two cairn flag frames are drawn. Nothing here is game code.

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
- **Round 2 rock.** Fills and tile bodies are cut from 16-px slices of RD rock close-ups (strip pens 1-4 as `input_palette`, `rd_plus__environment`, seeds 7211 and 7221; sources `raw/rk_env_*.png`): 1-px noise removed, tones shifted per flank (L lit: body 3, pen 4 only in slab cores; R shaded: 1-3; F front between), altitude baked, snow as whole connected patches that thin with depth (not pepper), and every solid window broken by a strata ledge. Gates: no solid 7 x 7 inside a fill and no solid 4 x 8 at a fill's left or right edge (so two arbitrary neighbours never join into a solid 8 x 8). Byte counts are unchanged (same sizes).
- **Bank (35 top tiles, limit 40, 6,180 B; round 3: 16 fills, 12,096 B, see section 13)**, in `art/world3/tools/w3tiles.py`, sheet `art/world3/out/w3-tileset.png`:

| group | tiles | count |
|---|---|---|
| rock slopes | flat x3 (one with a boulder), up4 / dn4 x2, up9 / dn9 x2, up16 / dn16, up28 / dn28, **cliff face** up44 / dn44 | 17 |
| snow caps | flat x2, up4 / dn4, up9 / dn9, up16 / dn16, up28 / dn28 (steeper faces stay bare rock: snow does not hold) | 10 |
| crags | rock spire, snow spire, V notch | 3 |
| pad bed / ledge | cut-stone bench (rock, snow): flat, lit lip, block joints; the pad BOB sits on it, a winch ledge is the same bench with a cairn | 2 |
| pines | flat with 3 pines, up4 and dn4 with 2 (M7 foothills only; they stand inside the tile, base on the surface) | 3 |
| fills | round 3: L x4, R x4, F x4, LR x2, RL x2 | 16 |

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
| mountain lodge (barracks) | 52 x 32 | the engine's four, **all drawn in round 2**: intact (closed / open), **shot up** (roof torn in three places, chimney broken, strafing pocks, one window blown, smoke), **burning x2** (roof gone to charred rafters, flames above the walls and in the windows; two flicker phases with different silhouettes) | steep gable roof with a snow cap, stone walls, blue lamp closed / red open (the barracks rule) |
| pad kit | **shared with world 2 unchanged**: caps 8 x 46, slab units 8 x 16, centre 16 x 16, lamps 5 x 5 | composed per skill: 96 / 80 / 64 / 56 / 48 px wide | summit pad and ledge pad are the same BOB on a bench tile; chevrons point to a lit H |
| mountain AA nest | 30 x 24 | idle (barrels at 30 deg, blue lamp), tell (barrels at 80 deg, red lamp), fire = tell held with a muzzle flash | symmetric, no facing; the tell differs in silhouette (barrel angle), not only in colour; tell frames by skill 26 / 22 / 18 / 16 / 14 (to be set in the spec) |
| tunnel portal | 46 x 40 | 1 | round 2: coursed masonry, voussoir ring, stepped reveal, **three receding rib rings, a lit floor converging to a lamp deep inside**; the lit interior of the roof stretch is the same haze-lit strip |
| enemy helicopter (the M9 ace) | 36 x 22 | **one facing drawn (right, lit top-left)**: rotor 0 / 1, tell (nose gun lit), **hit** (cracked canopy, drooping rotor, flame at the tail, smoke plume) = 4 frames; **the left facing is the mirror (decision 6: the lit rim flips)** | built from the chopper's own frame with olive and stone pens, stub wings with red-tipped rocket pods and a chin gun |
| radar site on a peak | **shared with world 2**: 33 x 39 | 4 (2 with the lever) | on a bench or a spire foot |
| windsock | **shared with world 2**: 10 x 20 | limp, full | the gust tell, 50 frames before |
| cairn flag | 10 x 18 | 2 (**drawn**: flat, rippled) | marks a winch ledge |
| winch ledge people | **world 1's hostage art**, 16 x 12, wave frames | resident | the rope, ladder and climber are **world 2's real art** (`winch_rope.txt` 8 x 40 x3, `winch_hook.txt`, `man_climb.txt`; copied unchanged into `art/world3/ref/` from branch `w2-art-cd`, identical when it merges) |
| truck and AA gun on slopes | **world 1's missile truck 40 x 18 (4) and AA gun 24 x 20 (3)**, copies in the set | | flat segments only (benches) |
| snow streaks, snow puff | 8 x 8 x3 (M9 blizzard), 16 x 12 x4 (rotor wash, wall bump) | | the wall bump costs speed, never damage |

Not yet drawn (listed so the pilot pass knows): the truck and AA gun slope variants (flat benches only for now).

## 6 Chip and disk

Convention (round 2, the **converter formula**, verified against world 2's measured sizes: radar 5,616 B, windsock 480 B, rope 1,440 B, hook 144 B, man_climb 288 B):
a masked BOB is `rows x frames x ceil(w/16) x 2 x 6` bytes (3 planes, the mask stored in all three, no shift word); a pad is mask-less `rows x (w/8) x 3`; a tile is
`rows x 6` per 16-px column; a fill is 126 x 6 = 756. Round 1 used the brief's `ceil(w/16)+1 ... x 4` formula, which is why its BOB numbers differ. `tools/make_tables.py` prints all of this.

**What the arena may be.** World 2 measured 97 KB free on the a500 in play with its mission 4 arena of about 60.6 KB (derived from STYLE-world2 sections 6, 10: 35,712 B of
bands, ring and tiles plus a 25.7 KB BOB set), so about **158 KB are free before any world art**. The a500 gate asserts 96 KB, so **a world's arena must be <= about 62 KB**.
WinUAE has about 23 KB less: for a 64 KB floor there the hard cap is **about 71 KB**. These are derived figures [D]; the first pilot must re-measure them.

| part (chip bytes) | M7 Foothills | M8 High Pass | M9 Cliff Ledges |
|---|---|---|---|
| terrain ring 352 x 126 x 3 planes (spike, measured, with creep) | 17,922 | 17,922 | 17,922 |
| top-edge tile bank (35 tiles, unchanged by the new rock) | 6,180 | 6,180 | 6,180 |
| rock fills (8 x 756, unchanged) | 6,048 | 6,048 | 6,048 |
| maps (terrain 256 + ceiling 256) | 512 | 512 | 512 |
| far range 320 x 42 x 3 | 5,040 | 5,040 | 5,040 |
| copper list growth (spike measured 2.1 KB; ceiling +0.5 KB, estimate) | 2,100 | 2,600 | 2,600 |
| ceiling ring (spike estimate with creep) | 0 | 6,700 | 6,700 |
| ceiling tiles (22 = 5,412; cloud only 14 = 3,444) | 0 | 5,412 | 3,444 |
| **bands and terrain subtotal** | **37,802** | **50,414** | **48,446** |
| BOB set (below) | 14,184 | 17,760 | 16,320 |
| **arena, unlevered** | **51,986 (50.8 KB)** | **68,174 (66.6 KB)** | **64,766 (63.2 KB)** |
| levers applied (below) | none needed | -2,808 -984 -1,536 | -1,536 |
| **arena, levered** | **50.8 KB** | **62,846 B = 61.4 KB** | **63,230 B = 61.7 KB** |

BOB sets (converter formula, per BOB): lodge 52x32 x4 6,144 (x3 = 4,608); pad skill 3 (64 px) 1,104, 96 px 1,656; lamps 5x5 x2 120; nest 30x24 x3 1,728; windsock 480; truck 40x18 x4 2,592;
AA gun 24x20 x3 1,440; puff 16x12 x4 576; radar 33x39 x4 5,616 (x2 2,808); portal 46x40 1,440; enemy helicopter 36x22, one facing, 4 frames 3,168 (the flipped facing costs nothing);
cairn flag x2 432; snow streaks 8x8 x3 288; winch rope x3 1,440 + man_climb x2 288 (+ hook 144, not counted).
M7 = lodge + pad 64 + lamps + nest + windsock + truck + AA gun + puff = 14,184. M8 = lodge + pad 96 + lamps + nest + windsock + radar (4) + portal + puff = 17,760 (no truck, no AA gun).
M9 = lodge + pad 96 + lamps + nest + windsock + helicopter + cairn + streaks + puff + rope + man_climb = 16,320 (**no portal: the tunnel is in M8**, decision 2).

Levers, in order (each a measured byte count): M8: radar with 2 dish frames (-2,808), four cloud tile variants dropped (-984), **lodge with 3 frames: one burning flicker phase (-1,536)**; M9: lodge with 3 frames (-1,536).
The 62 KB target is 63,488 B: M8 and M9 meet it only with the lodge lever (the fourth lodge frame costs 1,536 B; the burning loop then holds one phase, or repeats it with a mirrored flame).
The WinUAE hard cap is about 71 KB = 72,704 B: all three missions are under it before any lever. Derived figures [D]; the first pilot re-measures them.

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
| far_a | `rd_plus__environment` + `tile_x` | 320 x 64 x2 | a distant alpine mountain range of sharp jagged snow capped peaks and rocky ridges, hazy blue ... | 7101 | **far_a_1 is the far range** (round 1) |
| rock_a | `rd_tile__single_tile` | 64 x 64 x2 | layered grey brown mountain rock strata with cracks ... | 7102 | rejected: brick wall |
| peak_a | `rd_plus__environment` | 192 x 96 x2 | one big craggy alpine mountain peak ... | 7103 | reference |
| rk_env_a | `rd_plus__environment`, palette = M8 strip pens 1-4 | 128 x 128 x2 | steep granite cliff face, chunky angular facets, strata ledges, diagonal cracks, lit left planes | 7201 | `rk_env_a_0` left strata: a fill source |
| rk_low_a | `rd_plus__low_res` | 64 x 64 x2 | angular faceted rock slabs ... | 7202 | rejected: round boulders |
| rk_tile_a | `rd_tile__single_tile` | 64 x 64 x2 | angular faceted mountain rock face ... | 7203 | rejected: horizontal dither mush (second time) |
| rk_env_b | `rd_plus__environment` | 128 x 128 x2 | extreme close-up of a vertical rocky mountain face, stacked angular slabs ... no sky | 7211 | `rk_env_b_0` stacked slabs with cracks: the best single texture |
| rk_env_c | `rd_plus__environment` | 128 x 128 x2 | sheer craggy rock wall head on, fall-line ridges ... | 7212 | rejected: canyon scenes |
| rk_env_d | `rd_plus__environment` | 128 x 128 x4 | as rk_env_b | 7221 | `rk_env_d_0..3`: the fill sources (strata, fall lines, lit slab faces) |
| cloud_a | `rd_plus__environment` + `tile_x`, palette = M8 ceiling pens + sky | 320 x 64 x2 | a long bank of puffy cumulus with big rounded domed lobes and a ragged underside ... | 7301 | reference only: round domes of varying height, shaded lower-right arcs, flat grey belly |

Round 2 spend (all priced free first, each 0.06 per image): **0.96 USD of the 2.50 cap** (balance 5.99 -> 5.03); round 1 0.36. Every call and its seed are in `art/world3/spend.log`.
Findings: `rd_plus__environment` with the exact 4-pen `input_palette` and a "close-up ... filling the entire image, no sky" prompt returns real rock structure about one image in four
(`rk_env_b_0`, `rk_env_d_1/2/3`); the others are canyon scenes. `rd_tile__single_tile` and `rd_plus__low_res` do not give rock (brick, dither, boulders). The usable crops are
found by a score (few solid 5x5 windows, many edges: 16-px slices at x steps of 8; `w3rock.CANDS`). RD keeps colour and shapes; the tone shift per flank, the despeckle, the snow patches
and the solid-window ledges are code.

Rule of thumb confirmed from world 2: RD gives good **silhouettes and ideas** (a whole range, a craggy peak); the 16-px tiles, fills and every BOB are drawn in code against
those references so they are palette-locked, tileable and deterministic. Spend: see the report (3 calls, 0.36 USD of the 1.50 cap).

## 8 QA for this world (added to STYLE section 9)

- [x] `check_world3.py` passes (seams bare at 16 offsets x 3 missions; highest rock line >= 136; no strip row more than 85 % one pen; no solid 8 x 8 area; longest flat run
  outside pad beds <= 48 px; ceiling deck equal-row runs <= 10 px, base wanders >= 10 rows, inside rows 3-37; far-range flat top <= 24 px; no strip pen equals the haze gradient;
  far pens 6, 7 = strip pens 6, 7; 12-bit colours; no tile touches its own top row; <= 40 top tiles)
- [x] scrolled strips at 12 camera offsets (73 px apart) per mission: `w3-scroll-*.png`, no band seam visible
- [ ] pilot: 3 x 3 repeat of the flat bench and each fill on the real background (the tile sheet shows the 3-wide repeat; a vertical repeat does not exist, fills are altitude-baked)
- [ ] pad 48 / 56 / 64 / 80 / 96 px from 8-px units; the lit H reads at 1x from the chopper's height; the tell frame of the AA nest differs in silhouette
- [x] chip total re-computed with the converter formula (section 6); still to be measured with the real converter by the first pilot, against the 62 KB target and the 71 KB WinUAE cap
- [ ] **Prove It**: whether the strip streams without popping at the screen edges, the mission-start fill (2-4 columns a frame, spike) and the line-dithered haze on WinUAE A500 or
  a real A500: Paul or anyone with WinUAE can fly the spike branch plus the pilot; vAmiga passing is not proof

- [x] round 2 gates in `check_world3.py` (ALL PASS): no solid 8 x 8 area (fills built with the 7x7 + 4x8 edge rule); isolated single pixels in the rock <= 4 % (measured 1.6-1.7 %); every new BOB's silhouette edge is the 1-px 0x111 outline; only the 7 PF1 pens; the HUD font equals the kit's `g_pAgkFont8`
- [x] before / after: `out/w3-before-after.png` (round 1 left, round 2 right, 2x)

## 9 Mock-ups (art/world3/out, copies in Downloads/world3-mockups/round2)

`w3-m7-foothills.png` (dawn: a low pass, a pad on the saddle, an AA nest on the left shoulder, a lodge on a shelf), `w3-m8-high-pass.png` (noon: the high plateau, the cloud deck
with a rock roof, a summit pad with its windsock, a tunnel portal, a nest on the wall's top), `w3-m9-cliff-ledges.png` (snow-storm dusk: a spire with a ledge, three stranded people
and the winch, the enemy helicopter on its tell, a nest, blizzard streaks), each 320 x 256 true size with the HUD strip and the x3 enlargement; `w3-tileset.png` (all tiles, fills,
ceiling tiles, a pass, a cliff face, a summit, a ledge, 3-wide repeats), `w3-bobs.png`, `w3-scroll-*.png`. Built by `make_scenes.py` and `make_sheets.py`.
Honest limits: the rock structure comes from RD (round 2), the clouds, BOBs and all assembly are code; the HUD uses the game's real font (8 px cell pitch, text at x 0 / y 3 and y 14, skill at x 264); the winch is world 2's real art; terrain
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

## 11 Decisions (Paul, 2026-11-24)

1. **Altitude.** Keep the 192 px flyable height with no vertical scrolling and the 100 px peaks. **Level-design rule: the level must never force the chopper through the ~50 px air gap under the cloud deck and over a 100 px wall.** Routes use passes and valleys; only spires and summit pads reach the top.
2. **Tunnel.** Accept the rock roof under the cloud deck, lit, with the portal BOB, no dark fade. It stays in **mission 8 'High Pass'** as drawn (CONTENT-PLAN amended: the tunnel is in M8; M9 has no portal).
3. **Cloud ceiling in M8 and M9 only** (no M7 wisps).
4. **Perspective floor DROPPED in World 3** (CONTENT-PLAN sections 2 and 6.2 amended).
5. **Valley haze kept as drawn.** Mist wisps on sprite channel 6 only if it feels empty in play.
6. **Second enemy-helicopter facing is the flipped first** (the lit rim flips); **no trucks or AA guns in M8**, to hit the ~62 KB arena target (section 6).
7. **SPEC edits** (band table, 62 KB / 71 KB budget, bench tiles in `floorAt`, nest tells by skill, tile bank limit) are done by the hardware pilot agent, not in this pass.

## 12 Remaining roughness (round 2)
- The lit M8 rock is bright and high-contrast (tan dominates); fills repeat every 16 px column with only two variants per flank, so fall-line stripes (and, in some F fills, a row of arch shapes at depth) show in long flat stretches; each junction of a top tile and its fill is statistical, not exact. Levers: a third fill variant (+756 B each) or a darker M8 body pen.
- Neighbouring fills are only guaranteed not to join into a solid 8 x 8, not to be invisible at the seam.
- The new BOB frames are code-drawn on the round-1 bases and not yet seen on a real a500 copper palette; the helicopter hit-frame smoke plume is the weakest drawing.
- The M8 roof's rock underside is dark purple (ceiling pens 1-2); the tunnel is still a roof stretch plus a portal.

## 13 Round 3 (2026-11-24): arches, M8 tone, smoke, roof underside, lodge lever, copper test (Paul's fix list after round 2)

What changed (details and format notes for the pilot in `art/world3/CHANGES.md`):

1. **Arcade of arches gone.** 16 fills instead of 8: **L x4, R x4, F x4, LR x2, RL x2**. Round 3 found that the arches came from the lower rows of the RD sources (canyon floors, root flares, slab tops), so each fill is now **two stacked 63-row windows taken from the safe rows (0-95) of two different sources** joined at a strata ledge (`w3rock.CANDS`, scored by `w3pool.py`: arches, flat paint, edge density, tone), with one extra RD source set (`rk_r3a_*`). The fill is picked **per column by a neighbour-aware, position-hashed picker** (`w3compose.pick_fill_sequence`, stored per column as `col["fam"]`, `col["fi"]`): never the previous variant, never the variant two back, never a square (AA, ABAB, ABCABC, ABCDABCD), no repeated triple inside 20 columns (one-step look-ahead; a soft fallback if no candidate is left: about 1 in 4,500 columns), the choice among the rest by `hash01(column, seed, 7)`. Gates (`check_world3.py`): picker rules on the three scenes and on 256 flat columns of each family, `w3arch.arches` (a hump detector on 3x3-smoothed tone regions) finds <= 2 arches in all 16 fills and <= 1 under the benches, plus a rhythm figure printed as INFO (rock wall, lags 16/32/48 minus odd lags: round 2 0.17 / 0.22 / 0.18, round 3 0.09 / 0.15 / 0.07). The round-2 tree fails the same checks (hash picker: 47 / 38 / 52 sequence violations, 3 / 1 / 3 arches under the benches, 0.17-0.22 rhythm).
2. **M8 rock calmer.** Strip pens 2-4 `445 876 CB8` -> **`544 765 A86`** (pen 1 `123` and the snow pens unchanged): a warmer mid-brown, the lit-to-shade gap about 40 % smaller; lit-left / shaded-right and the snow caps kept; pad and nest still read (PF1 pens are fixed).
3. **Helicopter hit frame redrawn.** The tail fin and rotor are gone and burn (flame on the boom end and on the roof), the canopy stays cracked, the rotor droops, and the smoke is **one outlined union of five ellipses** falling away from the broken tail, kept left of the fuselage so it cannot merge with the olive and stone hull: dark smoke near the fire (S body, W rim top-left, K shade low right), pale smoke further out (**W body**, S shade low right, O flecks; round 3 deviates from "S body" because a stone-grey plume next to the stone pods read as a rock hanging from the tail, and cream reads as smoke on all three backdrops). No RD was used for it (the sprite is 36 x 22; RD references would not fit its canvas).
4. **M8 roof underside** ceiling pen 2 `546` (purple) -> **`456`** (cool grey-blue rock; pen 1 `234`, lit tips pen 4 `9BD` ice blue unchanged); all deck gates still pass.
5. **Lodge lever taken everywhere:** the engine has three lodge frames (intact, shot, burn); the best burning frame (the taller flame silhouette, `lodge_burn(0)`) stays. -1,536 B per mission.
6. **Copper test.** `w3copper.py` renders every mock-up THROUGH the band table: three index planes (PF2 pens, PF1 pens, sprite) plus the HUD, COLOR00 per line (HUD_BG, sky_top-H, H-V), each PF2 pen resolved through the palette of the band its line belongs to (ceiling 44-84, far 88-129, strip 130-255), PF1 and sprite colours fixed. `check_world3.py` now exits non-zero if any pixel is not an exact 12-bit value (R, G, B multiples of 17), any line shows a colour that is not COLOR00(line) / its band's 7 pens / PF1 / sprite, any PF2 pixel sits outside the band table, or any band exceeds 7 pens plus the gradient; every tile, fill and ceiling tile uses pens 0-7. All pass in all three missions at three camera offsets.
7. **Second scan** (all three mock-ups and the tile sheet at 1x and x3, plus the 12-offset scroll sheets): gentle slopes (dn4 chains) were straight rulers over 14-28 px and steep faces too regular: the new **straight-diagonal gate** (no 14-px window of the surface within 0.6 px of one sloped line) caught 1 / 9 / 5 windows in round 2 and passes after the profile amplitudes of the dn4/up4/dn9/up9 and steep tiles were raised. The M8 lit tunnel interior reads (lamp, converging floor); the snow cap on the 70-degree flanks is only on the up/down 28 and below (as designed) and the cliff faces stay bare.

### Chip table, round 3 (converter formula rows x frames x ceil(w/16) x 2 x 6)

| part | M7 | M8 | M9 |
|---|---|---|---|
| bands and terrain subtotal with 8 fills (round 2) | 37,802 | 50,414 | 48,446 |
| **+ 8 more fills (16 x 756 = 12,096 instead of 6,048)** | +6,048 | +6,048 | +6,048 |
| bands and terrain subtotal | **43,850** | **56,462** | **54,494** |
| BOB set (lodge at 3 frames: 4,608) | 12,648 | 16,224 | 14,784 |
| arena unlevered | 56,498 (55.2 KB) | 72,686 (71.0 KB) | 69,278 (67.7 KB) |
| levers: radar 2 frames, no cloud tile variants | none | -2,808 -984 | none |
| **arena, levered** | **56,498 (55.2 KB)** | **68,894 (67.3 KB)** | **69,278 (67.7 KB)** |
| vs 62 KB target (63,488) | under by 6,990 | **over by 5,406** | **over by 5,790** |
| vs WinUAE cap 71 KB (72,704) | under | under by 3,810 | under by 3,426 |

**The extra fills do not fit the a500 62 KB target in M8 and M9** (with the agreed levers they had 642 B and 258 B of room: not even one more fill). All three missions stay under the WinUAE cap. Numbers for the compromises (M8 / M9 levered):

| option | fills | M8 | M9 | note |
|---|---|---|---|---|
| round 2 | 8 (L2 R2 F2 LR1 RL1) | 62,846 (61.4 KB) | 63,230 (61.7 KB) | arcades |
| **built (default)** | 16 | 68,894 (67.3 KB) | 69,278 (67.7 KB) | all rules and gates |
| 16, converter stores fill rows 21-125 only | 16 x 630 | 66,878 (65.3 KB) | 67,262 (65.7 KB) | rows 0-20 of a fill are never visible (highest rock row 6 + the 15-row flat tile); -2,016 B, a converter change, no art change |
| 11 (L3 R3 F3 LR1 RL1), rows 21-125 | 11 x 630 | 63,728 (62.2 KB) | 64,112 (62.6 KB) | misses the target by 240 / 624 B; 3 variants cannot satisfy the no-repeated-triple rule (they still avoid squares) |
| 11, full rows | 11 x 756 | 65,114 (63.6 KB) | 65,498 (64.0 KB) | |

(The round-2 row already includes the lodge lever.) Recommendation: ship the 16 fills with rows 21-125 only and treat 65.3-65.7 KB as the new a500 ceiling for World 3, **or** take 11 fills with rows 21-125 plus one more 0.6 KB lever (the 96 px pad at skill 3-4 is 1,656 B, the 64 px pad 1,104: -552 B for M8/M9 where skill allows). Paul decides; the pilot re-measures the real arena either way.

### RD log, round 3 (job cap 1.50 USD; balance 5.03 at the start)

| name | style | size | n | seed | cost | balance after | use |
|---|---|---|---|---|---|---|---|
| rk_r3a | `rd_plus__environment`, `input_palette` = the 4 rock pens, keep background | 128 x 128 | 4 | 7401 | 0.24 (free price check first) | 4.79 | `rk_r3a_0..3`: canyon scenes again, but their wall strips (vertical fall lines) joined the source pool; floors and flares avoided by the safe-row rule |

Total round 3: **0.24 USD of the 1.50 cap**, balance 5.03 -> 4.79. Finding: RD never returns a rock wall without a floor or a sky patch for this prompt; the useful part is always the upper 60-95 rows, which is why the fill is built from two safe windows.

### Remaining roughness after round 3
- Fills are statistical at junctions (not invisible), and the two windows of a fill meet at a strata ledge that is visible as a horizontal break in the lower third (it reads as a ledge); vertical flow dominates now (columnar rock), a little uniform.
- The LR ridge crease is a thin dotted lit line (reads like a zip on the M7 and M9 summits).
- The smoke plume is a cream puff (the canvas gives it 11 x 11 px); it reads as smoke at 1x, as a cloud rather than a trail.
- Sheet labels still overlap on the BOB sheet; the tunnel is still a roof stretch plus a portal.
- Everything is rendered through the band model, but nothing was seen on a real A500: **Prove It**: WinUAE or real A500 (Paul or anyone with WinUAE running the w3-pilot branch) must confirm the per-line palettes, the 7-pen bands and that the 12-bit gradients look as modelled.


## 14 Round 4 (2026-11-24): no join ledge, varied rock structure, ridge creases (Paul's three remaining rough spots after round 3)

### What changed
- **Join ledge gone.** A fill is no longer two 63-row windows from two sources. It is ONE source window (`hs` safe rows, 105 for the full-height slab walls `rk_env_b_0` / `rk_env_d_1` = no join at all, 80-96 for the canyon sources) at stored rows 21..; rows below it are a MIRRORED continuation of the same source (8-25 rows, starting at row >= 101, so the join sits in the last 25 lines of the screen). Rows 0-20 (never stored) mirror the top. 12 of 16 fills have a join; 4 are a single window.
- **Seam metric** (`w3struct.seam_metrics`, gated in `check_world3.py`): over the join row j of a fill, `score = max((tone step - the fill's own mean 6-row step)/0.35, ledge z/2, (adjacent-row jump ratio - 1)/0.5, edge-direction change/2)`; tone step = |mean pen of the 6 rows above - below|; ledge z = z-score of the horizontal-edge energy of rows j-1..j against all stored rows; jump = mean |pen[j]-pen[j-1]| over the fill's mean adjacent-row difference; direction = change of the vertical-edge share (6 rows above vs below) in units of its std. Gate: score <= 1.0. Round-3 fills (join row 63): scores 0.56-5.65, mean 3.37. Round 4: worst 0.59 (RL0), others 0.08-0.55. Also `row_ledge_profile` on the composed strips (z of the worst row 60-125): round 3 4.86 / 2.80 / 4.54 at row 61-63 (the join), round 4 1.83 / 3.22 / 2.13 (the worst now the tile-bottom row under long flats, M8 row 72); gate <= 3.4.
- **Rock structure** (`w3struct.structure`, after the tone map, per fill, deterministic): horizontal strata ledges (7-15 px, tilt up to +-0.36 px per px, a jog, connected line with a continuous lit lip; none on the darkest pen), tilted facets (4-8 px wide, 10-25 rows, ragged edges, one dominant tilt per flank family: L /, R \, F /, so a run of F fills under a bench does not make a herringbone), dark crevices (connected jagged cracks, 1-2 px, tapering, started in the upper 55 % of the wall), broken slabs (stepped top, chipped stair corner, lit one tone, no outline: an outlined slab read as a face), altitude calming (below row 58 thin 1-px and 2-px streaks melt, up to 85 %), shaded faces smoothed (3x3 majority), every solid 7x7 window broken by a ragged tilted facet before the last-resort cracks. Numbers: fall-line density rows 21-55 / rows 90-125 x1.04 -> x1.24; horizontal / vertical edge density 0.51 -> 0.90; diagonal edge share L 0.266 vs R 0.233. The tile faces of the 35 top tiles use the same builder (rows 21.. of a fill, snow clusters cut by the slice removed) so tile and fill share a character.
- **Picks:** `w3rock.FILLS4` (12 specs: source, x0, y0, hs) and `LRPAIRS` (which two of them form each ridge/valley fill) chosen by `w3pool.py` / `w3pick.py` / `w3pick2.py`: no arch in the stored rows (0, gate <= 2), seam <= 0.7, <= 2 specs per source, no sky. The picker rules (no repeat of the previous / second-previous, no squares) are untouched and pass.
- **Ridge / valley crease** (`w3struct.crease`): a broken jagged arete, no longer a dotted 1-px line: path jogs every 2-6 rows (rare 2-px jump, wander of 4-5 px, never a vertical run over 6 rows), core width 1-3 px in runs of 3-9 rows, a lit lip on the lit side and a shaded rim on the other, short gaps (11-25 % of the rows) where the two tones just meet; the valley (RL) has its own path. Gates: run <= 7, span >= 3, widths {1,2,3}, gaps 5-35 %.

### Chip table, round 4 (converter formula rows x frames x ceil(w/16) x 2 x 6) - unchanged
Fills 16 x 126 rows x 6 B = 12,096 B in the art, 16 x 105 x 6 = 10,080 B stored (rows 21-125). Top tiles 35 = 6,180 B (same row counts). Arena with the agreed levers (radar 2 frames, no cloud variants, lodge 3 frames, fills rows 21-125): M7 54,482 B, M8 66,878 B (66.9 KB decimal), M9 67,262 B (67.3 KB); under the WinUAE cap 72,704 B by 18,222 / 5,826 / 5,442 B. No change from round 3.

### RD log, round 4
No call: api.retrodiffusion.ai did not answer from this PC (TCP connect to port 443 timed out, balance could not be re-read; last known 4.79 USD, nothing spent). The slab walls already in `raw/` (`rk_env_b_0`, `rk_env_d_1`) carry the new fills; a fresh call for more full-height slab walls (about 0.24 USD, `rd_plus__environment`, "stacked horizontal strata, tilted slabs, broken ledges, dark crevices") is the next lever for more variety.

### Remaining roughness after round 4
- The top-tile bottom row under long flats (M8 row 72) is still a faint horizontal ledge (row-ledge z 3.2): tile bodies and fills are the same builder but not the same pixels; closing it needs the composer to blit the fill under the whole crest (a converter change), not done.
- With 16 fills a distinctive feature (a slab, a crevice) recurs every 3-4 columns under a long flat; the picker rules limit it, they cannot remove it.
- Fill-to-fill junctions are still statistical; nothing seen on a real A500 copper (WinUAE or real hardware must confirm per-line palettes, 7-pen bands, 12-bit gradients). 99 checks PASS.
