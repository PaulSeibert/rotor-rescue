# World 4 beam spike notes (T18, for amiga-hw; written with the style pass, round 3)

Scope: the searchlight beams of Rotor Rescue World 4 (M10) and the haze wisps. Source of truth for the look: `docs/STYLE-world4.md` sections 6 and 13; the mock-ups in `art/world4/out/`.
This is a spike BRIEF, not a measurement: nothing here has run on a copper.

## What the art needs
1. **Beam = COLOR00 spans in the copper list.** Per screen line a beam writes 4 WAIT + MOVE pairs: left halo edge, left core edge, right core edge, right halo edge (the last MOVE restores that line's gradient colour, which the list already carries per line). 8 entries = 32 bytes a line, halo + core. Core only: 4 entries = 16 bytes a line.
2. **Horizontal grid.** The copper compares HP bits 8-1: x positions are on a 4 low-res pixel grid. The art staggers odd lines by 2 px so a diagonal edge shows 2 px steps (`w4city.Beam.spans`). Confirm on WinUAE that WAIT positions near the right half of the line (HP > 0xE0) and the 4 px quantisation behave as modelled.
3. **Budget.** Mock-up A measured 137 + 87 lines = 7,168 B (halo + core). Worst case two beams of 140 lines = 8,960 B. M10 only; M11 and M12 build lists without beams. Levers: halo off (-3,584), beams capped at 100 lines (about -1,200 each).
4. **Rewrite per frame.** A beam moves, so its entries are rewritten in the vertical blank (or double-buffered: 2 x the size, which the arena table does NOT include: decide in the spike). The list must stay within the frame's CPU budget (22 lines of 32 B per beam per frame at most).
5. **Fallback.** PF1 stipple wedge (`make_sheets.fallback_beam`): no copper, one BOB-sized blit per beam per frame, covers buildings, grainier. Keep it wired behind a flag.

## DESIGN RULE for beam angle and sweep (round 3, binding on level and logic design)
- A beam edge moves tan(angle) px a line, so a 2 px stair step lasts 2 / tan(angle) lines. At 8 degrees from vertical a step is 14 lines, at 14 degrees 8, at **20 degrees 5**, at 30 degrees 3, at 45 degrees 2, at 62 degrees 1 (`w4-beam-angle-rule.png`).
- **A tower's beam stays between 20 and 70 degrees from vertical** (`C.BEAM_MIN_DEG`, `BEAM_MAX_DEG`; `check_world4.py` gates every mock-up beam). Beyond 70 it is nearly flat and long; inside 20 it shows long stair runs.
- Consequence for play: a **dead cone of 20 degrees straight above a tower** that the beam cannot enter (the chopper is safe there: a counterplay), and a tower sweeps on ONE side (e.g. 25 to 65 degrees to the left or right of vertical), never through vertical. Towers on either side of a street lean toward each other so the beams cross.
- The lock tracks the chopper only while its bearing is inside the allowed fan; outside it the beam stops at the fan edge (the tell: a beam that will not follow).
- **Dead cone knob (Paul, round 3b: the cone stays a feature):** 20 degrees on skills 1-3; skills 4-5 may narrow it (15 / 12 degrees) at the price of longer stair runs (7 / 9 lines); re-judge any narrowing in WinUAE.
- Beam length at most 140 lines (it fades to nothing along its length by blending the gradient colour, which costs nothing).

## Wisps
- Four wisps (8 rows, up to 64 px) use sprite channels **4-7** side by side (4 x 16 px), two shapes reused at four positions (data about 320 B); the copper re-positions the four sprites between wisps at lines 100, 118, 140 and 160 (16 entries each pair, about 130 B). Total about 450 B.
- They must be drawn **behind both playfields** (the backdrop, so towers and the skyline occlude them): confirm the BPLCON2 PF2P setting that puts sprite pairs 2-3 (channels 4-7) behind PF2, while the chopper (channels 0-1) stays in front of PF1.
- Confirm channels 4-7 are free in World 4 (the rotor wash / shots / HUD use of sprites must be listed; if only 6-7 are free the wisps drop to 32 px).
- Colours: three per mission, `MISSIONS[..]["wisp"]`, sprite colour registers 25-31 (channels 4-5 and 6-7 use two sets: load the same three values in both).

## Prove It
WinUAE (A500, cycle-exact, KS 1.3 and 3.1) and A1200: fly M10's start, watch the beams on a CRT-like filter and a plain one, the copper list size, the frame meter with two beams, the wisp priority. Paul or anyone with WinUAE once the pilot exists. vAmiga passing is not proof.
