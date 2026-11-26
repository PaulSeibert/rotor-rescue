# ROTOR RESCUE: style addendum, World 4 "Harbour City" (missions 10-12)

Addendum to the game's art rules (`docs/STYLE-world2.md`, `docs/STYLE-world3.md`: light from the top left, 1-px 0x111 outline on everything that moves or must be read,
bands without outline, locked PF1 colours, no band edge visible). Status: **round 1 APPROVED by Paul (2026-11-25); round 2 (section 12) supersedes the counts, the gunship, the water and the beam rules of sections 3-11**. Mock-ups, sheets, generators and the RD spend log
are in `art/world4/` (built by `art/world4/tools/`, checked by `check_world4.py`, no network needed to rebuild). Nothing here is game code.
Scope source: `docs/CONTENT-PLAN.md` section 2 "World 4", sections 3 (M10-M12), 4.4 (searchlight tower, enemy helicopter, gunship, fire), 5 (finale), 6 (T18 beams, T19 city), 7, 8;
the World 3 process (`docs/STYLE-world3.md`, the hardware pilot's strip renderer, 126 rows at lines 130-255).

## 1 Look

A night port that climbs into a city: sodium amber, searchlight white-blue, fire orange. **M10 Night Docks** (sodium night: a near-black sky over a dim amber glow, lit windows,
two cool beams), **M11 Burning Block** (blue hour: a cold blue sky, an orange fire glow at the horizon, gutted blocks with glowing windows, smoke), **M12 Last Light** (plum to
pink to orange, the last of the sun, warm lit towers). Moods are palette swaps only: one tile bank serves all three missions.
Scale (judged in the mock-ups): chopper 32 x 20; a tower up to 88 px to its parapet and 100 px with roof furniture (five chopper heights, the same limit as World 3's peaks);
a floor of windows 8 px; rooftop barracks 48 x 30; pad 48-96 x 46; searchlight tower 18 x 30 with a 16 x 14 head; dock crane 56 x 84; enemy helicopter 36 x 22;
**gunship 64 x 34 (twice the helicopter, with an 80 px rotor)**; people 10-12 px.

## 2 Screen layout (game lines; HUD 0-23 unchanged; the same as World 3 minus the ceiling strip, so the World 3 strip renderer is reused)

| lines | layer | speed | bitmap | palette |
|---|---|---|---|---|
| 24-129 | sky: copper COLOR00 three-stop gradient `sky_top` to `sky_mid` to **H**, line-dithered | n/a | none | n/a |
| 24-129 | **searchlight beams**: COLOR00 spans in the same copper list (section 6); behind every PF2 and PF1 pixel, so towers and the far skyline occlude them | n/a | copper | n/a |
| 85-87 | blank (palette switch) | n/a | none | far loaded at 87 |
| 88-129 | **far skyline**, 42 rows: rows 0-2 and 39-41 empty, towers with spires and antennas, foot dissolved into H by blue noise | 1/4 | 320 x 42 loop | far |
| 130-255 | **terrain strip = the city**, 126 rows: rows 0-5 empty (highest furniture row 6), rows 106-125 always the plinth | 1:1 | 16 px columns, ring 352 x 126, 3 planes | strip (load at 129) |
| 130-255 behind | COLOR00 haze gradient **H to V** (the glow between towers) | n/a | copper | n/a |
| all | PF1: BOBs; sprites: chopper | 1 | | fixed |

**Differences from the plan (to be confirmed, listed in the report):** (1) CONTENT-PLAN 2 gives World 4 a perspective-floor road and quay in low gaps and a strip from line 120; World 3's decision
4 (PF2 holds one bitmap per line, so a floor and the strip cannot share lines) applies here too: **no perspective floor**, the street and quay are strip tiles on row 106, the strip starts at
130 as in World 3. (2) The plan's "mid skyline /2" is **not a band** (it would be a third PF2 bitmap): it is the `MID` fill inside the strip, a dim, low-contrast block seen down every alley
(pens 2-3, dim windows), so a canyon never shows empty fog down to the street. (3) The ceiling strip of World 3 is **not used**: its 12 KB are the diet (section 6). (4) Plan "lit windows are 2-colour dither":
**no dither**: windows are discrete lit rectangles of pens 5/6 from the RD facades (a dither would be the ordered pattern the art rules forbid).

### Seams (proven in `check_world4.py` on composed frames, 12 camera offsets x 3 mission maps, plus the scroll sheets)
- bands meet only in sky or haze: far rows 0-2 and 39-41 and strip rows 0-5 carry no pixel at any offset; no silhouette touches a band edge (highest parapet row 18, furniture row 6);
- far pens 6 and 7 equal strip pens 6 and 7 in every mission (the window lamps, so the palette switch carries them);
- the far foot is dissolved by blue noise (the world 2 void-and-cluster map) from a wandering start row, never a Bayer row;
- district changes inside a map (harbour to quay to docks to city) are a 2-4 column strip of mixed columns (a shed end, a low block, a mid block, a street column), irregular, with the
  street and the quay lip running through as connectors: `w4-m10-district-transitions.png`, `w4-m10-fullmap.png`;
- the world change from World 3 to World 4 is a mission card (a separate map and palette), like every world change.

## 3 Palettes (12-bit OCS, pens 1-7 dark to light; AGA changes only the gradients to 24-bit)

Pen roles, all missions. **Strip pens**: 1 deep wall / silhouette, 2 shaded wall, 3 wall body, 4 lit rim (left edges, parapet tops), 5 dim light / fire wash / glow, **6 lit window (shared with far)**,
**7 hot light: lamp core, antenna lamp (shared with far)**. **Far pens**: 1-4 hazy purples lifted toward H (silhouette, left edges one pen lighter), 5 dim distant windows, 6-7 as strip.
Fixed PF1 and chopper colours are unchanged (outline 111, olive 564, stone 998, cream FEC, red D42, yellow FC3, blue 36B).

| | M10 Night Docks (sodium night) | M11 Burning Block (blue hour, fire) | M12 Last Light (pink-orange) |
|---|---|---|---|
| sky top, mid, H (line 129) | 002, 225, 965 | 024, 37A, D86 | 426, B57, FA7 |
| V (haze end, line 255) | 321 | 532 | 634 |
| far pens 1-7 | 324 435 546 657 A85 FC6 FFD | 335 446 557 768 C74 FB5 FED | 635 746 857 A68 E85 FDA FFE |
| strip pens 1-7 | 011 123 234 456 C93 FC6 FFD | 012 124 236 469 D63 FB5 FED | 213 324 535 946 E74 FDA FFE |
| beam core, halo (COLOR00 spans) | BDF, 7AD (lock: warmer white) | CEF, 8BD | FEF, DBD |
| **AGA sky top, H, V (24-bit)** | 001122, BB7755, 332211 | 002244, DD8866, 553322 | 442266, FFAA77, 663344 |

AGA: the gradients are smooth 24-bit between the three stops (no line dither, a 256-step ramp), the strip, far and PF1 pens stay 12-bit values so the picture is the same; beams keep the
copper path with 24-bit colours. `w4-palettes.png` shows the pens and the OCS line-dithered gradient beside the AGA ramp for each mission.
Checked (`check_world4.py`): no strip pen equals the haze at lines 200 and 236; far 6, 7 = strip 6, 7; 12-bit values only; 7 distinct pens per band.
Copper and palette budget: 2 palette loads (far 7, strip 7 = 14 colour moves in blank rows) plus the haze (one WAIT + MOVE a line for 126 lines) as in World 3, **plus the beams (section 6)**.

## 4 The city kit (the strip): perspective, tiles, fills

**Perspective.** Orthographic side elevation, like the rest of the game: facades face the player, no vanishing point. Depth is made by three layers and by value: the far skyline (hazy, 1/4), the
`MID` blocks down the alleys (dim, 1:1 so they do not parallax, a real limit: they are strip columns), and the near facades (lit windows, a bright parapet rim). A roof is a profile with a
1-px lit top edge, a cornice (4 rows) and furniture standing on it; **never a plan view**. The street and the quay are one lit kerb line on row 106 with a plinth of masonry below
(the ground cut-away, lines 236-255). Light from the top left: lit left edges and parapet tops (pen 4), shaded right edges (pen 1), windows are the light sources.

- **Column = 16 px; map = 2 bytes per column** (top tile id, parapet row). Per column: clear above, one top tile blit (16 x 24, parapet top at tile row 12), one fill copy from the tile's bottom to
  row 125 (**altitude baked**: floors, ground floor shopfronts at rows 93-105, the kerb on 106, the plinth 106-125).
- **Top tiles, 24** (limit 40; 16 x 24 = 144 B each): flat x1, roof furniture x6 (AC unit, vents and chimney pots, stair head with a lit door, water tank, antenna with a hot lamp pixel, roof sign), corner L / R (lit rim /
  shaded edge), sawtooth x2 (dock sheds), container tops x2, street, street lamp (sodium core), quay L / R (lip, bollard, water 6 rows lower), water x2 (ripples, amber reflections),
  burnt roofs x3 (jagged parapet, charred beams, glow), pad bed (flat, lit lip, reinforced), roof rail (the winch roof).
- **Fills, 16** (the same count as World 3): **body x6** (16-px slices of Retro Diffusion tower facades: neat window grids, a scattering lit, pilasters, floor bands, picked so left and right columns
  continue each other), **edge L x2 / edge R x2** (a body with its outer two columns re-toned), **warehouse** (corrugation, roller door), **container stack**, **burnt x2** (windows blown, some glowing with
  the fire, soot streaks), **water**, **MID** (distant block). Ground floor and plinth are drawn in code, four shop styles and three plinths (courses, arches with a lamp, grating with lit slots).
- **Picker rules** (`w4city.City._body`): a body fill is never the previous or the one before; a roof never runs flat for more than two columns (furniture is forced); an alley column is a MID block.
- **Rooftop pads:** a BOB on a **pad bed** tile (the lip is the landing floor, `floorAt` reads the bed row) exactly as World 3's bench; barracks (rooftop penthouses) stand on flat roofs at
  several heights; a **winch roof** is a low roof between two taller towers with a roof rail and a beacon.
- **Towers and the flight rule.** Parapets from row 18 (line 148, 88 px) down; a tower 88 px high leaves about 104 px of air over it (line 44 to 148). World 3's rule applies: a level must never
  force the chopper through a gap tighter than the chopper plus a margin; alleys (1-2 columns) are for the walls and the glow, not for flying (a canyon route needs at least 3 columns, 48 px).

## 5 BOB set and tells (PF1 pens, 1-px outline; sizes as drawn; `art/world4/tools/w4bobs3.py`)

| object | size | frames | notes |
|---|---|---|---|
| rooftop barracks (penthouse) | 48 x 30 | **closed / open / shot / burning** (4 drawn; the engine takes 3 by the World 3 lever) | sandbag parapet, concrete walls (lit left), two blue windows, door, lamp blue closed / **red open** (the barracks rule); shot: slab holes, blown window, pocks, smoke; burning: flames from the roof and windows |
| searchlight tower | base 18 x 30, head 16 x 14 | base 1, head 5: aims up-left / up / up-right, **tell** (red lens, rim lamps lit yellow), **dead** (black lens, smoke wisp) | the head frames are the sweep (the engine picks by the beam's angle); the tell differs in silhouette (the four rim lamps) and colour (red lens) |
| dock crane | 56 x 84 | 1 | M10 only; boom over the water, a lit cab; the AA nest stands on the counterweight deck |
| fire | 24 x 30 | **stages 1-4** (the timed rescue's bar), one flicker phase (the mirror is the second) | R body, Y inner, W core; stage 4 throws sparks; used on a roof or in a window |
| smoke column | 24 x 48 | 1 | black body, stone lit rim, one outlined union of puffs; stacked 2-3 high it makes a plume that drifts right |
| flare | 16 x 16 | 1 | the star that pops over a lit chopper 12 frames after the lock |
| beam footprint | 40 x 8 | normal, lock (red rim dots) | blue-noise stipple on a roof or the street; also the **rocket marker** of the gunship |
| enemy helicopter | 36 x 22 | **World 3's art, a copy** (rotor 0/1, tell, hit; the left facing is the mirror) | reads on the night sky: olive and stone hull, red-tipped pods, the tell is the lit nose gun |
| **gunship (M12)** | body 64 x 34, rotor 80 x 8 | body 0 idle, 1 tell (nose gun, rocket tips lit), 2 core open (belly hatch glowing red-yellow: the weak point), 3 hit; rotor 2 | a static body with moving parts: rotor blur, the hatch, the nose. Blue armoured glass, twin nacelles, chin cannon, pods; twice the helicopter's size so it never reads as one |
| rescue beacon | 10 x 18 | 2 (red / yellow, sparks) | replaces World 3's cairn flag on a winch roof |
| AA nest | 30 x 24 | 3 | **World 3's nest, a copy** (a sandbag nest on a roof or a crane deck) |
| pad kit, windsock, rope, hook, climber, hostages, chopper, shots, explosions | | | **shared with worlds 1 and 2 unchanged** |

## 6 How the new things read at A500 resolution

- **Searchlight beams** (the copper showcase, T18). A beam is a wedge of **COLOR00 spans** written by the copper: per line a WAIT + MOVE at the left halo edge, one at the left core edge, one at the right
  core edge and one at the right halo edge (the last MOVE restores the gradient value): 8 copper entries = 32 bytes a line. The colour of each span is blended from the line's gradient colour toward the beam
  colour with a falloff along the beam, so **the fade costs nothing** (every line already needs its own MOVE value). Edges sit on the copper's **4-pixel horizontal grid** (the mock-ups are quantised the same
  way: a steep beam shows 4 x 4 steps, which the halo softens: this is the real look and it is the point of question 2). Because COLOR00 is the backdrop, **towers, the far skyline, BOBs and the chopper
  occlude a beam for free**. Budget: 2 beams at most on screen, each up to about 140 lines (it must reach the aircraft): mock-up A measures 137 + 87 lines = 7,168 B of copper list for M10 (core only 3,584 B; worst case 2 x 140 lines = 8,960 B). M11 and M12 have no beams: the list is made per mission.
  Cost of the lock state: the beam turns warmer white (a colour change in the same MOVEs), the head's lens goes red; nothing extra.
- **The lit gauntlet (M10).** Three tells for a lock, in order: the beam rests on the chopper (it passes behind the sprite), the chopper **flashes** (sprite colours +55 % toward white, 40 frames), the **flare**
  pops 12 frames later over the chopper's position (a yellow star) and the nearby AA fires on that spot. Lamp tells on the tower: lens yellow-white sweeping, **red + four rim lamps on lock**, black when shot.
  The beam's footprint on a roof or street is the 40 x 8 stipple pool (cream), with a red rim when locked. The dock is dark where the beams are not: no beam over the water.
- **Fallback if the copper cannot take beams (agreed up front, plan section 6):** a PF1 wedge of cream pen-4 pixels, blue-noise stippled, dense at the core and thinning with height (shown in
  `w4-searchlight-states.png`, last panel): no copper, a BOB-sized blit per beam per frame, but it covers buildings and reads as a dusty beam rather than a lit one.
- **Fires** are PF1 flame BOBs with the red / yellow / cream triple (the flame must not sit on a PF2 pen it resembles: the burnt fills use pen 5, the dim glow, never the flame colours), **four stages** growing
  from a flicker to a roaring crown with sparks, smoke columns stacked above them, and the burnt fills' glowing windows; the timed bar on the HUD matches the stage.
- **Helicopter and gunship silhouettes** (`w4-silhouettes.png`, pure ink on the three skies): the chopper is a round-nosed small frame with a tall rotor; the enemy is olive with the stub-wing pod line; the gunship
  is twice as long with the 80 px rotor and a stepped canopy: three clear classes at 1x. Against the night skyline the olive pens (564, 998) are the only mid-tone PF1 pens, so they read on dark glass;
  on the M12 pink sky they read as dark shapes.
- **The night-lit gauntlet's look at once** (`w4-m10-lit-gauntlet.png`): near-black facades with amber windows (the only warm light), the pale cool beams, the olive BOB cast on top, a red lamp where the barracks is open.

## 7 The chip diet versus worlds 1-3: art replaces, never adds

Converter formula (rows x frames x ceil(w/16) x 2 x 6; `tools/make_tables.py` prints it from the real arrays). The World 3 strip renderer (126 rows, lines 130-255) is reused unchanged, so World 4 adds
no renderer, no band, no palette switch and no per-world tile loader.

| part (chip bytes) | World 3 M8 (the largest) | World 4 M10 | M11 | M12 |
|---|---|---|---|---|
| terrain ring 352 x 126 x 3 | 17,922 | 17,922 | 17,922 | 17,922 |
| top tiles | 6,180 (35) | 3,456 (24) | 3,456 | 3,456 |
| fills | 10,080 (16) | 10,080 (16) | 10,080 | 10,080 |
| maps | 512 | 448 | 448 | 448 |
| far band | 5,040 | 5,040 | 5,040 | 5,040 |
| ceiling strip, ring and tiles | 12,112 | **0 (dropped)** | 0 | 0 |
| copper growth (+ beams in M10) | 2,600 | 2,100 + 7,168 | 2,100 | 2,100 |
| BOB set | 16,224 | 12,552 | 14,304 | 14,256 |
| **arena** | **66,878 (65.3 KB after the rows 21-125 lever)** | **58,766 (57.4 KB)** | **53,350 (52.1 KB)** | **53,302 (52.1 KB)** |
| vs the 62 KB a500 target (63,488) | over | **under by 4,722** | under by 10,138 | under by 10,186 |
| vs the 71 KB WinUAE cap (72,704) | under | under by 13,938 | under by 19,354 | under by 19,402 |

How it stays under: the ceiling strip is not used (-12,112); 24 top tiles at 144 B (-2,724); the pad kit, windsock, rope, hostages and AA nest are the existing World 1-3 copies; the enemy
helicopter is World 3's copy (one facing + mirror); the crane (4,032) is M10's own; the gunship (7,488 with its rotor) is **M12's own part, loaded at its card** (the per-mission set lever of world 2 slice E); fire and smoke
(4,032) are M11's. The beams are the one new cost (7,168 B measured) and it is copper, not art: M10's list only. Disk: planar data packs to about 50 % (the 55 % rule), so the art is about a quarter of the 150 KB world file.
Levers if a measurement comes in over: halo off (-3,584), beams capped at 100 lines (about -1,200 each), 3 searchlight heads (-336), enemy helicopter rotor-1 dropped (-792), penthouse 3 frames (already counted).
Derived figures [D]: the pilot re-measures with the real converter and WinUAE's smaller chip (`tests/chipwinuae.agk`).

## 8 Retro Diffusion (what was used)

Every request carried `input_palette` (the exact pens of the target layer) and never other games' art. Client `art/world4/tools/w4rd.py` (Windows Python; price-checked first, `spend.log`, raws in `art/world4/raw/`).

| name | style | size | n | seed | cost | prompt idea (after the base) | used for |
|---|---|---|---|---|---|---|---|
| far_a | `rd_plus__environment` + `tile_x`, far pens | 320 x 64 | 2 | 8101 | 0.12 | distant night skyline of towers with antennas and small lit windows, hazy | both are the far skylines (`far_a_0` M10 and M12, `far_a_1` M11 shows the denser one) |
| fac_a | `rd_plus__environment`, strip pens, keep background | 128 x 128 | 4 | 8201 | 0.24 | close-up of the front wall of a night office tower, rows of windows, some lit | `fac_a_0` big-window facade (body 4); `fac_a_1` reference |
| fac_b | same | 128 x 128 | 4 | 8301 | 0.24 | head-on view of a very tall tower, **twenty floors of tiny windows in a dense grid** | `fac_b_0..3`: the other body fills (the pitch of 8 px per floor came from asking for twenty floors) |

Total **0.60 USD of the 2.00 cap; balance 4.79 -> 4.19**. Findings: unlike World 3's rock (about one image in four usable), the facades are good in almost every image because the prompt names a regular pattern; "twenty floors" fixes
the scale (a plain "windows" prompt gives 40 px floors, too big next to a 20 px chopper); the far skyline needs no prompt work. RD gives window grids, pilasters and skylines; the 16-px slicing,
ground floors, plinths, roofs, edge fills, burnt fills and every BOB are code, so they are palette-locked, tileable and deterministic.

## 9 QA for this world (added to STYLE section 9)

- [x] `check_world4.py` passes (see the report for the count): bank limits (24 tops of 40, 16 fills of 16), pens 0-7, shared far/strip pens 6-7, haze collisions, three 224-column maps, strip rows 0-5 and far rows 0-2 / 39-41 bare at 12 offsets
  each, every pixel of the three hero scenes and all offsets an exact 12-bit colour of COLOR00 / its band / PF1 / sprite / beam spans, beam edges on the 4 px grid, beam copper cost.
- [x] scrolled strips at 12 camera offsets per mission (`w4-scroll-*.png`), the district transitions, the full M10 map at 1x.
- [ ] pilot: 3 x 3 repeat on the real background of each fill and flat roof (`w4-tileset.png` shows 3-wide repeats; the vertical repeat does not exist, fills are altitude-baked)
- [ ] **Prove It: WinUAE or a real A500 (Paul or anyone running the pilot):** the beam spans on the copper's 4-px grid and their look on a CRT, the copper list with the beams and the strip's palette loads, the
  per-line palettes and 12-bit gradients as modelled, the strip streaming without popping, the chopper flash and the flare readable against the sky. vAmiga passing is not proof.

## 10 Open questions for Paul

1. **Night palette warmth (M10).** The horizon glow is a dim sodium amber (965) under a near-black blue sky. Warmer and brighter (A75) feels like dusk, cooler (a grey-violet 556) feels like moonlight and loses the "sodium" theme.
2. **Searchlight look.** Copper beams (flat colour on the 4-px grid, softened by a halo, cost 3.6-7.2 KB of copper and the amiga-hw spike) against the PF1 stipple fallback (grainy, covers buildings, no copper cost). Which look, and are 2 beams on screen enough?
3. **Tower density and height.** The mock-ups use towers 3-6 columns wide with 1-2 column alleys and parapets from line 148 (88 px). Denser (more towers, taller crowns) fills the haze band but leaves fewer flyable routes; sparser matches the plan's "dense and tight" less.
4. **The empty glow between the skyline and the roofs.** About 40-100 lines of haze show where towers are low (the docks). It reads as a lit smog; if too empty the lever is a second far layer on sprite channel 6 (haze wisps) or lower far towers, not another band.
5. **The perspective floor is dropped** (as in World 3, decision 4) and the **mid skyline is a strip fill**, not a band: confirm both amendments to CONTENT-PLAN 2 and 6.2.
6. **Gunship.** 64 x 34 plus an 80 px rotor, M12's own set (7,488 B). Bigger (80 x 40, +2 KB) for a more boss-like presence, or this size?
7. **Enemy helicopter reuse.** World 3's helicopter art unchanged in M11 / M12 (and the left facing the mirror), as in World 3 decision 6: acceptable, or a night recolour is impossible (PF1 pens are fixed), so only a redraw would differ.
8. **SPEC.** On approval SPEC.md gets the World 4 band table (section 2), the beam rules (2 beams, 140 lines, 4-px grid), the tile bank limits (40 tops, 16 fills) and the arena budget (62 KB target, 71 KB WinUAE cap), done by the hardware pilot agent, not in this pass.

## 11 Remaining roughness (round 1)
- The beams are stepped (4-px grid) and flat; the halo helps but a steep beam shows 4 x 4 stairs.
- Fills repeat every 16 columns with 6 body variants; the picker avoids immediate repeats but a facade rhythm shows in long runs of towers.
- The plinth is a 20-row masonry band across the whole width (varied by arches and gratings); it is the ground cut-away, it reads quiet but it is a full-width band by construction.
- The water is only 12 rows (the harbour is a strip of the screen's bottom, not a seascape); the M10 harbour mouth needs level design to feel like water.
- The MID blocks do not parallax (strip columns), so an alley's far end moves with the near towers.
- The gunship's canopy hatching is busy at 3x; the card's backdrop for M11 / M12 reuses the dock scene with their palettes (the real cards use their own start view).
- Nothing was seen on a real A500 copper.

## 12 Round 2 (2026-11-25): Paul's answers and the fixes of the rough spots

### Decisions (Paul, 2026-11-25), recorded as decided
1. M10 night warmth is right: **dim sodium amber stays** (965 under 002/225).
2. **Copper beams with the PF1 stipple fallback kept (drawn and costed), two beams on screen is OK.**
3. Tower density and height are OK as shown.
4. The glow between the far skyline and low roofs **stays, and haze wisps are added** (f below).
5. Confirmed: **no perspective floor; the mid skyline is a strip fill (MID).**
6. **Gunship larger, 80 x 40.** 7. Enemy helicopters reuse World 3's art. 8. For the rough spots Paul asked for my recommendations: taken below.

### What changed (before / after: `w4-before-after-r2.png`, `w4-before-after-transitions-r2.png`)
- **(a) Fill repetition broken.** Body fills 6 to **10** (four new 16-px slices from two new RD facade sets, `fac_c` apartment blocks and `fac_d` old brick offices, so the rhythm of window grids differs, not just the offsets).
  The picker now refuses the last **three** bodies and any column **triple** already seen in the last 22 body columns (`City._body`). Measured on the three 224-column maps: 0 repeated triples in 88 body columns, all 10 variants used (`check_world4.py`).
  Cost: fills 16 to **20** (+2,520 B).
- **(b) Plinth varied.** Six plinth styles (courses, arches with a lamp, grating with lit slots, **pipes and a drain, steps down to a lit basement door, vent grilles with a lit slot sign**) over the ten bodies, plus two random **stains** per fill and varied shop styles and sign lamps, so the 20 rows no longer repeat as a band. No chip cost (same fills).
- **(c) Water deepened: 17 rows (was 8).** The surface moved from strip row 118 to **109** (three rows under the kerb): 9 tile rows plus the 8 fill rows. Cost 0 for depth. Shore detail added as three top tiles (**pier deck on piles with a lamp, moored barge L and R**, +432 B): the M10 map has a harbour of two boats and a pier connector (a road across the water). The harbour still reads as a strip, not a seascape: 17 rows is the most the strip's last rows allow (line 255 is the screen's end).
- **(d) Beams softened as far as the 4 px grid allows.** Edges are **staggered**: odd lines sit 2 px over, so the 4 px stairs read as 2 px; the halo is wider (+-6 px) and fainter (55 % of the core's blend). Same 8 copper entries a line, so the cost is unchanged (measured in mock-up A: 137 + 87 lines = 7,168 B, core only 3,584 B; worst 2 x 140 lines = 8,960 B). A steep beam is still stepped: a limit of the copper's horizontal resolution, not fixable in art. The PF1 stipple fallback is unchanged (drawn in `w4-searchlight-states.png`): no copper, one BOB-sized blit per beam per frame, and it replaces the copper cost, so it is not added to the arena.
- **(e) Gunship 80 x 40, canopy simplified.** One tinted glass wedge (blue), a lit glint and one frame bar (round 1's hatching removed); hull, nacelles, three pods a side, armour plates, belly hatch; **rotor 96 x 8** (from 80). Frames unchanged: idle, tell, core open, hit. Body 40 rows x 5 words x 12 = 2,400 B a frame, four frames 9,600; rotor 576 x 2 = 1,152. **M12's own part 10,752 B (was 7,488: +3,264, a little more than the +2 KB asked because the rotor grew too).**
- **(f) Haze wisps.** Four ragged lens-shaped wisps (6 rows, up to 32 px: sprite channels 6 and 7 side by side, the copper re-positions them at lines 104, 121, 142 and 163), three sprite colours per mission (light top, body, dark underside, `MISSIONS[..]["wisp"]`), drifting at 1/8 of the camera. They sit behind both playfields (the backdrop, like the beams), so towers and the skyline occlude them. Separate, irregular, differently sized and spaced: no band. Cost: sprite data about 200 B and 4 repositions (16 copper entries) [E]. **Needs amiga-hw to confirm** the BPLCON2 priority (pairs 6-7 behind PF2) and that sprites 6 and 7 are free in World 4.

### Chip table, round 2 (converter formula; `tools/make_tables.py`)
| part (chip bytes) | World 3 M8 | World 4 M10 | M11 | M12 |
|---|---|---|---|---|
| terrain ring | 17,922 | 17,922 | 17,922 | 17,922 |
| top tiles | 6,180 (35) | **3,888 (27)** | 3,888 | 3,888 |
| fills | 10,080 (16) | **12,600 (20)** | 12,600 | 12,600 |
| maps, far, copper growth | 7,652 | 7,588 | 7,588 | 7,588 |
| beam copper (M10) and wisps | | 7,168 + 200 | 200 | 200 |
| ceiling strip | 12,112 | 0 | 0 | 0 |
| BOB set | 16,224 | 12,552 | 14,304 | 14,256 + 3,264 + 200 = 17,720 (gunship part 10,752) |
| **arena** | 66,878 | **61,918 (60.5 KB)** | **56,502 (55.2 KB)** | **59,718 (58.3 KB)** |
| vs the 62 KB target (63,488) | over | under by 1,570 | under by 6,986 | under by 3,770 |
| vs the 71 KB WinUAE cap (72,704) | under | under by 10,786 | under by 16,202 | under by 12,986 |

(Column sums are the tool's totals.) M10 is now only 1.6 KB under the a500 target: the levers of section 7 apply first
(halo off -3,584; beams capped at 100 lines about -1,200 each; two fewer body variants -2,520 if the first measured arena comes in over). Derived figures [D]: the pilot re-measures with the real converter and `tests/chipwinuae.agk`.

### RD log, round 2 (job cap 1.50 USD; balance 4.19 at the start)
| name | style | size | n | seed | cost | prompt idea | used for |
|---|---|---|---|---|---|---|---|
| fac_c | `rd_plus__environment`, strip pens, keep background | 128 x 128 | 4 | 8401 | 0.24 | apartment block, sixteen floors of narrow tall windows in pairs, balconies | `fac_c_1` (grid) and `fac_c_3` (balconies): bodies 6, 7 |
| fac_d | same | 128 x 128 | 4 | 8501 | 0.24 | old brick office building, eighteen floors of small windows in groups, stone ledges | `fac_d_1` and `fac_d_3`: bodies 8, 9 |

Round 2 spend **0.48 USD of 1.50; balance 4.19 -> 3.71.** (Total of the world: 1.08 USD.)

### QA, round 2
`check_world4.py`: **0 fails** (adds: 20 fills of 20, 10 body variants, the 17-row harbour, no body column triple inside 22 columns, wisp colours in every pixel check). The scroll sheets, the full map and the hero scenes are rebuilt.

### Remaining rough spots after round 2
- Beams are still stair-stepped at steep angles (the grid); staggering halves the step, it cannot remove it.
- The harbour is 17 rows: boats and a pier give it life; a wide open water crossing needs level design (piers, boats, buoys) rather than more art.
- The haze wisps are small and low-contrast by design; whether sprites 6 and 7 are free and behind PF2 is unproven (amiga-hw).
- Ten bodies still repeat across a 3584 px map; the picker hides the period, but a long run of towers of one facade family may show a rhythm.
- The M11 and M12 cards still reuse the M10 base view.
- Nothing seen on a real A500 copper: the beams' stagger, the wisps' sprite priority and the per-line palettes are the WinUAE / real hardware proofs (Paul or anyone with WinUAE once the pilot exists).

## 13 Round 3 (2026-11-25): Paul's answers and the fixes (supersedes sections 7, 10 and 12 where they differ)

### Decisions (Paul, 2026-11-25), recorded as decided
1. **M10 stays at its arena** (accepted tight; no body variants dropped). 2. **Haze wisps bigger and paler.** 3. **A dedicated water crossing at the start of M10.** 4. **Gunship 80 x 40 with the 96 px rotor is right.**
5. Rough spots: my recommendations, taken below.

### What changed (before / after: `w4-before-after-r3-*.png`)
- **(a) Wisps bigger and paler.** 8 rows and up to **64 px** (was 6 rows, 32 px): four 16 px sprites on **channels 4-7** side by side, the copper re-positioning them at lines 100, 118, 140 and 160;
  colours moved toward the haze (M10 A87 / 976 / 865 against a haze of 965) so they read as thin mist. Cost: two shapes reused at four positions, about 320 B of sprite data plus 16 re-position entries (about 130 B): **450 B** (was 200 B). Needs amiga-hw to confirm channels 4-7 are free and
  the BPLCON2 priority (`docs/spikes/w4-beam-spike-notes.md`); if only 6-7 are free the wisps drop to 32 px.
- **(b) The M10 water crossing: columns 0-32 of the 224 (33 columns, 528 px, 14.7 % of the 3584 px map).** An open-water stretch with its own pace, drawn only in the strip's rows (the street is row 106, so the harbour is 17 rows; the seascape comes from what stands on it). Content, left to right:
  surface variety (four RD-cut water tiles with lamp reflections of lit towers: plain, plain, **reflection**, **wake** of pale foam), a **moored freighter** (bow, two deck columns with cargo, bridge house with lit windows and a mast, stern with a funnel and an amber band: 5 columns,
  up to 46 px above the water, hull with lit portholes), a **channel buoy** with a lamp, a **marker pile** with a lamp, a **pier on piles** (5 columns, a road across the water, a lamp), **two moored barges**, more buoys and a pile, then the quay. No beam crosses the water (the lights are off). String: `w4maps.CROSSING`.
  Bank cost: **8 new top tiles** (water wake, water reflection, buoy, pile, four ship tiles: +1,152 B; tops 27 to 35 of 40), **a ship fill** (stored rows 40-125: 516 B) and the water fill now stores **rows 118-125 only** (it is never seen higher: 48 B instead of 630: **-582 B**, a converter note: per-fill stored row ranges, a table of two entries).
  Retro Diffusion supplied the water: a night-harbour close-up set (lamp reflections, ripples) cut into 16 x 9 slices; the ship, buoy, pile, wake and pier are code.
- **(c) Beam design rule** (also in `docs/spikes/w4-beam-spike-notes.md`): a beam edge moves tan(angle) px a line, so a stagger step (2 px) lasts 2 / tan(angle) lines: **14 lines at 8 degrees, 8 at 14, 5 at 20, 3 at 30, 2 at 45, 1 at 62** (`w4-beam-angle-rule.png`, red = rejected).
  **Rule: a tower's beam stays between 20 and 70 degrees from vertical**; the consequences for design are a **dead cone of 20 degrees straight above a tower** (a counterplay: fly over it), sweeps on one side of vertical only (never through it), towers on opposite sides leaning toward each other,
  and a lock that follows the chopper only inside the allowed fan (outside it the beam stops at the fan edge: the tell that it cannot follow). `check_world4.py` gates every mock-up beam against the rule; the stipple fallback is unaffected and stays drawn and costed (`w4-searchlight-states.png`).
- **(d) Long-run rhythm, at about 0 B** (picker and tile rules, `w4city.City`, `w4maps._town`, gated by `rhythm.py` in `check_world4.py`; the gates were added **red first**: all nine failed on the round-2 code):
  - the picker forbids the last three bodies, any column **triple** seen in the last 22 and any **bigram** seen in the last 12 (a repeated pair is a periodic run): **longest periodic streak 2 to 1** on all three maps;
  - **neighbouring towers differ in roof height by at least 4 rows** (was 1): min 5 / 5 / 6 rows;
  - **setbacks:** a wide tower (5+ columns, roof row 30 or lower) carries a taller inner block 6-12 rows higher in 75 % of cases, edged with L / R corner tiles and edge fills: **7 of 10 / 3 of 7 / 7 of 11** wide towers now have one (gate: at least a quarter; was 0);
  - the rooftop clutter rule of round 2 (furniture forced every third column) stays. Lit-window patterns differ per column run because each run draws from a different body family at every column.
- **(e) The M11 and M12 cards have their own base views:** `start_m11` (the base roof on the right, the gutted tower burning to its left with a smoke plume, a helicopter far off, blue hour) and `start_m12` (the HQ roof as the base, pad, hangar, a flank AA nest, last light); the card's strip map has its own barracks and ticks.
- **(f)** `check_world4.py`: **0 fails** (adds the three rhythm gates per map, the beam angle gate, 35 tops of 40, 21 fills, the ship and water tiles in the pixel checks).

### Chip table, round 3 (converter formula; `tools/make_tables.py`)
| part (chip bytes) | World 3 M8 | World 4 M10 | M11 | M12 |
|---|---|---|---|---|
| terrain ring | 17,922 | 17,922 | 17,922 | 17,922 |
| top tiles | 6,180 (35) | **5,040 (35)** | 5,040 | 5,040 |
| fills | 10,080 (16) | **12,534 (21: WATER 8 rows, SHIP 86 rows)** | 12,534 | 12,534 |
| maps, far, copper growth | 7,652 | 7,588 | 7,588 | 7,588 |
| beam copper (M10) | | 7,168 | | |
| haze wisps | | 450 | 450 | 450 |
| BOB set (without wisps) | 16,224 | 12,552 | 14,304 | 17,520 |
| **arena** | 66,878 | **63,254 (61.8 KB)** | **57,838 (56.5 KB)** | **61,054 (59.6 KB)** |
| vs the 62 KB target (63,488) | over | **under by 234** | under by 5,650 | under by 2,434 |
| vs the 71 KB WinUAE cap (72,704) | under | under by 9,450 | under by 14,866 | under by 11,650 |

**M10 is 234 B under the target (the coordinator's limit is met, with almost nothing to spare).** The levers now: halo off (-3,584), beams capped at 100 lines (about -1,200 each), two ship tops and the pile dropped (-432), the wake tile dropped (-144), a body variant dropped (-630). The pilot re-measures with the real converter and WinUAE's smaller chip.

### RD log, round 3 (job cap 1.00 USD; balance 3.71 at the start)
| name | style | size | n | seed | cost | prompt idea | used for |
|---|---|---|---|---|---|---|---|
| water_a | `rd_plus__environment`, strip pens, keep background | 128 x 64 | 4 | 8601 | 0.24 | close-up of dark night harbour water, ripples, broken reflections of lit windows and lamps, foam streaks | `water_a_0`, `_1`, `_3` lower rows: the four water slices |
**Round 3 spend 0.24 USD of 1.00; balance 3.71 -> 3.47.** World total 1.32 USD. **The ledger** is `art/world4/spend.log` (CSV: date,game,world,round,model,purpose,usd,balance_after), rounds 1 and 2 backfilled; the long form with prompts and seeds is `spend-detail.tsv`.

### Remaining rough spots after round 3
- The seascape is made of what stands on a 17-row harbour (ship, pier, buoys): the water surface itself is still a strip at the screen's foot; a higher sea would need a different floor row (not possible with the street at row 106).
- M10 has 234 B of arena margin: any new art in M10 pays for itself.
- The ship is one hull; a second type (a tug, a tanker) would need more tops.
- Wisps need amiga-hw to confirm channels 4-7 and the priority; if refused they are 32 px (channels 6-7).
- Beams still need the WinUAE proof (grid, list size, frame cost); the angle rule is a design constraint, not proof.
- The M11 and M12 cards' strip maps are placeholders (random block silhouettes).

## 13b Round 3b (2026-11-25): Paul's four decisions (DECIDED) and the wake tile dropped

### Decisions (Paul, 2026-11-25), DECIDED
1. **The wake tile is dropped** from the M10 water crossing for margin; the ship top and the pile stay. The wake is folded in at about 0 B: **broken pale foam dashes on two rows of the plain water tile `water_b`** and **foam along the freighter's waterline** (two rows of the SHIP fill). `CROSSING` now reads `abdbSssHTbaubdbPPPPPbdbaBBbpudbab` (the old `c` columns became `b`, which carries the foam).
2. **The 20 degree dead cone above each searchlight tower stays as a game feature** (beam angle 20-70 degrees from vertical, sweeps on one side). **Tuning knob for the game agents: skills 4-5 may narrow the dead cone** (for example 20 degrees on skills 1-3, 15 on skill 4, 12 on skill 5): a narrower cone brings back longer stair runs (5.5 lines at 20 degrees, 7 at 15, 9 at 12, `beam_stair_run`), so the narrowing is bounded by what the grid renders; any narrowing below 20 must be re-judged on the beam angle sheet and in WinUAE.
3. **No second vessel type for now.**
4. **32 px wisps are an accepted fallback** if sprite channels 4-7 are not all free (channels 6-7 only: 4 rows of 32 px; the art is the same two shapes cut to 32 px, cost 250 B instead of 450 B).

### Numbers after 3b (converter formula; `tools/make_tables.py`)
- Top tiles **34 of 40** (4,896 B; the wake tile's 144 B are gone). Fills unchanged (21; WATER stored rows 118-125 = 48 B, SHIP stored rows 40-125 = 516 B).
- **M10 arena 63,110 B (61.6 KB): under the 63,488 target by 378 B** (was 234); M11 57,694 B (under by 5,794); M12 60,910 B (under by 2,578); WinUAE cap 72,704 B holds by 9,594 B or more.
- With the 32 px wisp fallback: -200 B in each mission (M10 62,910 B).
- **Converter notes:** (1) per-fill stored row ranges: WATER rows 118-125, SHIP rows 40-125, every other fill rows 21-125 (a two-entry table); (2) the top-tile bank is 34 tiles of 16 x 24; (3) the wisp data is two shapes of four 16 px sprites, reused at four positions.
- `check_world4.py`: 0 fails.

### Prove It items for World 4 (final list: WinUAE or a real A500, Paul or anyone with WinUAE once the pilot exists; vAmiga passing is not proof)
1. The beams: spans on the copper's 4 px grid, the odd-line stagger reading as 2 px steps, the look on a CRT-like and a plain display, WAIT positions in the right half of the line.
2. The copper list: the size with the strip's palette loads, the haze gradient, two beams (7,168 B measured in the mock-up, worst 8,960 B) and the wisp repositions; the per-frame rewrite and the frame meter with two beams on screen (22 lines per beam per frame).
3. The haze wisps: sprite channels 4-7 free in World 4, BPLCON2 priority behind both playfields with the chopper still in front, the 64 px shape (or the 32 px fallback).
4. The per-line palettes and 12-bit gradients as modelled (far and strip loads in the blank rows 87 and 129), and the AGA 24-bit variant of the gradients on an A1200.
5. The strip streaming without popping at the screen edges and the mission-start fill, with the 126-row ring and the 35-tile bank; the ship and pier columns (tall single columns) in particular.
6. The chopper's flash (sprite colours) and the flare read against the sky; the rooftop pads' lit H and the winch hover at 1x.
7. The chip: the real converter's arena for M10 (63,110 B target), M11 and M12 with the per-fill row ranges, on the a500 and under WinUAE's smaller chip (`tests/chipwinuae.agk`).
8. The gunship at 80 x 40 with the 96 px rotor and its parts on the copper/blitter budget in M12's frame.
