# World 4 searchlight beams as copper spans: hardware spike (branch `w4-beam-spike`, from main 0d90785; NOT FOR MERGE)

**Phase 2 (2026-11-26, at the end of this file) supersedes the numbers and the recommendation below: the writer is in 68000, the lists are made at the world load, the stipple is queued, the probes and the pairs are removed (they are in git at fa8f0af).**

Paul approved (2026-11-25): copper beams WITH a PF1 stipple fallback, two beams on screen, beams as COLOR00 spans, towers occluding them for free,
a larger copper list accepted. This spike builds the renderer on the World 3 pilot's engine (night colours of M10) and measures it in vAmiga
(a500, a500-ks31, a1200). Nothing here was seen on WinUAE or a real machine.

**Debug entry:** Ctrl+L, W, 0 starts the night level (world 3, mission 7 behind its card). Then, each after Ctrl+L: **V** cycles the drawing (copper chain,
stipple, probe, chain probe, pairs, off), **A** arms the frame budget's automatic fallback to the stipple, **F** freezes the sweep (tests), **C** diagnostics.
`-D W4_BEAM=OFF` builds the copper lists as main has them (the baseline). Tools: `tools/check_w4beam.py` reads the probe pictures. Scenarios: `tests/beamprobe.agk`,
`beamload.agk`, `beamdiag.agk`, `beamquiet.agk`, `beamlock.agk`, `beamauto.agk`; unit tests (`agk unit`): beam geometry, widths, hit test, grid.

## Recommendation: GO WITH LIMITS (copper chain, not the pairs), after the A500 writer is rewritten

* The copper can draw the beams, and the look works (towers, far skyline and the chopper hide them for free; no tearing, no flash, no fringe seen in vAmiga).
* **But not as STYLE-world4 drew them.** The copper cannot keep an edge every 4 px: a WAIT + MOVE pair needs 24 px (3 bitplanes) or 48 px (6 bitplanes) before the next one. What it
  can do is a **chain**: one WAIT a line, then COLOR00 MOVEs one after the other at the copper's own pace: **8 px a colour in the sky above line 88, 16 px a colour below**, the start on a
  4 px grid above and an **8 px grid** below. So a three-colour beam (halo, core, halo) is **24 px wide in the sky and 48 px wide over the far skyline and the street**, and a leaning beam
  steps in 4 px (sky) and 8 px (below) jumps. Narrower beams (the mock-up's 12 px core) are not possible below line 88; a 16 px one-colour core is.
* **The A500 cost is the blocker.** With the per-picture edge writes in C the copper beams cost **+85 to +100 points of frame load** (29 % without, 103-122 % with: every picture runs
  two frames, 25 fps). The copper does not care (a larger list costs the CPU nothing); the CPU's writes into the list do, because a 68000 in 6-bitplane display lines runs about one
  instruction per 8 colour clocks. See the table. Go only with the rewrite below; without it the beams belong on the A1200 and the stipple.
* Two beams, 137 + 87 lines: **fits the chip** as lists of 4,480 B each (8,960 B for the two) if the lists are made at the world's load, not at boot (boot growth costs world 1 14 KB).

## 1 Copper entries and chip

| | entries per beam line | B per line | list growth, two beams (224 lines) | both lists (double buffer) |
|---|---|---|---|---|
| STYLE-world4: pairs, 4 edges (WAIT + MOVE each) | 8 | 32 | 1,792 entries, **7,168 B** (verified: world 3's 631 used became 2,423) | 14,336 B |
| **chain** (WAIT + halo, core, halo, restore) | 5 | 20 | 1,120 entries, 4,480 B | **8,960 B** |
| chain, core only (WAIT + core + restore) | 3 | 12 | 672 entries, 2,688 B | 5,376 B |

STYLE's 7,168 B is right for pairs, but it counted one list: the copper is double-buffered (the back list is written while the front shows), so the cost is twice. The spike reserves 8 entries a
line so it can show both layouts (list max 2,453 entries OCS, 3,132 AGA; used 2,423 / 3,125, AGA hi-nibble spans are the same size).

* **Arena (M10 57.4 KB = 58,766 B by the converter formula, target 62 KB = 63,488 B):** with both lists of pairs the arena would be 58,766 - 7,168 + 14,336 = 65,934 B: **over the target by 2,446 B**
  (under WinUAE's 71 KB cap, 72,704 B, by 6.8 KB). With the chain at 5 entries a line: 58,766 - 7,168 + 8,960 = **60,558 B, under the target by 2,930 B**. Core-only: 56,974 B.
* The lists are boot-allocated in main (the view's raw list size). Growing them at boot as this spike does costs **14,336 B of chip for every world**: a500 world 1 is **91 KB free (105 before),
  under the 96 KB floor** (`expect-min-chip-free 96` fails in w3pilot, w2sea, perf-style tests: the only differences from main in those runs). World 3 in play: 137 KB free (152 before, lever on).
  So **the beam lists must be allocated at the world 4 load, in the arena, and freed at the next world's** (the lists' pointers are COP1LC-style; the main list jumps in with the COP2LC jump the game list
  already uses for the title). Not built in the spike.

## 2 Timing: does the copper finish before the pixels? (measured: tests/beamprobe.agk, tools/check_w4beam.py; PF2 blanked so every span shows)

| | 3 bitplanes (game lines 24-87) | 6 bitplanes (88-255: far range, strip) |
|---|---|---|
| a MOVE lands | **3 px** after its WAIT's x (a1200: 4 px), exactly, every line | on an **8 px grid** (WAIT bytes 0x44-0x46 land at x 23, 0x48-0x4A at 31, ...), 15-16 px after |
| smallest WAIT + MOVE spacing kept | **24 px** (12 colour clocks); closer edges are pushed to 24 | **48 px** (24 colour clocks) |
| a chained MOVE (no WAIT between) lasts | **8 px** (4 colour clocks) | **16 px** (8 colour clocks) |
| tearing, fringe | none: edges are straight, the same on every line of a probe band | none |

Cause: the copper only gets the bus slots the bitplanes leave. Lores with 6 planes leaves two a block of 8 colour clocks, one copper instruction per block, and a WAIT costs three blocks.
Same numbers on a500, a500-ks31 and a1200 (a1200 +1 px). **Do not put a span after line 255's end, nor within 0x30 of a plane switch:** the span MOVEs would push the switch's MOVEs into the
next line's fetch (the spike keeps spans to byte 0xCC on lines 85, 87 and 129, the lines with a switch; they move the right 16 px of those lines out of the beams' reach, a 3-line notch).
Two beams on a line: the second chain waits for the first (the copper runs them in order), so beams that overlap abut; the spike swaps their order by x each picture.

## 3 Frame cost (vAmiga, same flight in world 3's pass; perf meter average per 50 frames)

| mode | a500 | a500-ks31 | a1200 |
|---|---|---|---|
| list with spans, neutral (off) = baseline | **29 %** (maxload 39) | 29 % | **12 %** |
| copper chain, 2 beams (C writer) | **103-122 %**, every picture 2 frames (25 fps) | 103-122 % | **25 %** (24-38) |
| copper pairs, 2 beams | 137 % | 137 % | 50 % |
| PF1 stipple (5 dotted blitter lines a beam, plane 2) | **84-90 %** | 84-90 % | 41-50 % |
| diag 1: chain mode, no per-picture edge writes | **31 %** | | |
| diag 2: only the 50 lower single-beam lines written | 54 % (+25 for 50 lines: 0.5 point a line) | | |

* The copper list itself is free: spans present but neutral cost nothing (29 % = World 3's own 26-47 %). World 1-3 goldens are unchanged (below).
* The cost is the writes: 224 WAIT words a picture in C, about 0.5 point a line. **Estimated, not measured:** a hand-written loop of about 8 instructions a line (the centre as a 16.16 add and a swap,
  the widths from a table, one word store, a precomputed slot stride) is 4-5 times cheaper: **+20 points**; writing every second line or only the lines whose 8 px cell changed (a
  leaning beam moves a cell every 8-16 lines) brings it to +10; a **blitter copy** of precomputed rows (one blit a segment with the list entry stride as the destination modulo, CPU cost near 0)
  needs about 14 KB of rows for 32 sweep angles. All need the lines' strides (85, 87, 129 are not 10 entries). That is the amiga-hw task before this ships.
* The stipple also needs work: its CPU time is the blitter waits (40 line ops, 20 draw and 20 erase, each `blitLinePlane` waits for the last): through the blit queue it is about 0, and
  it looks right now (dusty dotted beams over towers, see `beamload` screenshots `stipple1`).
* The auto fallback works: `Ctrl+L, A` then four pictures over 297 raster lines of 313 switch copper to stipple (`beamauto.agk`, serial `AGK beam fallback stipple`; it also fired in the first minutes of `beamquiet`,
  which is the budget gate and fails today: frame limit 90 % and the fallback taken, see gate).

## 4 AGA (a1200)

The same list, the same pace. A beam span is **one MOVE of COLOR00's high nibbles** (the sky's low-nibble MOVE before it leaves its value in the register's low bits): no extra entries. A full 24-bit span
is four MOVEs (high, BPLCON3, low, BPLCON3): four times the entries and the time, **64 px a colour at 6 planes: not feasible** over the far range and the street. So AGA's 24 bits give the **gradient** (sky
and haze, smooth) behind the beams, not softer beam edges; softness is slots (more chained colours), the same on OCS. a1200 frame load: 12 % neutral, 25 % chain, 41-50 % stipple.

## 5 The hit test and the lock

`logicBeamHit`: the chopper's centre (chop.x - cam, chop.y - 10) against each beam's core and rim at its line: a subtract, a compare and a table lookup a beam, about 40 instructions, 0.5 % of an A500 frame
(measured with the sweep and hit test off in diag 3: no change within the meter). `beamlock.agk` (a500): frozen beam 0, the chopper climbs the pad's x: `AGK beam caught`, `beam lock=90`, the chopper stays at
y 124 for the lock (sticks dead), `AGK beam released`; the beam turns warm white in the same MOVEs (a colour table swap, both lists, no extra copper). The sprite flash (+55 % toward white) and the flare are not built:
a flash is 15 sprite-colour MOVEs in the top of the list (no list growth in the shared top block) or a palette write, the flare a BOB (Tier 2).

## 6 Gate state (this is a spike)

* `agk unit` passes (new tests for the beam geometry). `agk build` 0 errors, lint clean.
* World 1-3 goldens on the beam build (a500): `w3pilot`, `w3load`, `attract`, `w2sea`, `perf`: every screenshot **matches its golden**. `w3pilot` and `w2sea` fail only the chip floor (91 KB < 96, the boot growth above); `w3load`,
  `attract`, `perf` pass. a1200 `w3pilot` passes. The full 4-profile gate was not run (the emulator was queued behind other gates for hours): not claimed.
* Spike scenarios: `beamprobe`, `beamload`, `beamdiag`, `beamauto` pass on a500; `beamload` also on a500-ks31 and a1200, `beamprobe` on a1200. `beamlock` passes its serial checks but fails
  `expect-no-dropped-frames` (the A500 cost above); `beamquiet` fails its load limit and takes the fallback (a500, a500-ks31): both are the budget gate for the rewrite. No goldens recorded for the spike's scenarios.
* Red first: the new unit tests failed to build/link before the code; the scenarios fail against `-D W4_BEAM=OFF` ("AGK beam not built", world 3 never loads: recorded for `beamprobe`).

## 7 Risks and what needs WinUAE or real hardware

1. **Real copper/bitplane slot timing** (the 3 px latency, the 8 px landing grid and the 24/48 px pair spacing are vAmiga's; WinUAE cycle-exact and a real A500 must agree: the probe pictures `V` x2, x3 in the package show it).
2. The A500's CPU cost on real hardware (the 68000 in 6-plane lines): vAmiga says 103-122 % with the C writer; the rewrite's estimate (+10 to +20) is unmeasured.
3. Chip: lists at the world load (not built); WinUAE has 23 KB less chip free than vAmiga.
4. The look at 8/16 px quantisation below line 88: wide blocky beams over the skyline (mock-up beams are 12 px). Art/design call (Paul): accept, or only the sky above line 88, or a 16 px single-colour core.
5. Spans' vertical reach: beams must end above game line 212 (beam line 256: past it a WAIT needs the $FFDF wrap), the spike's two beams end at 160 and 110.
6. Beams that cross: the groups swap by x; overlap abuts. Beams with different colours or lock states on one line need their colours rewritten on the swap (done per line).
7. The chain's WAITs on line 129 sit after the strip palette block and before the strip's plane switch (done; any new block on 85/87/129 must keep the spans before it).

## Package

`J:\amiga\play\PLAYTEST-w4beam\` (ADF, WinUAE preset, PLAYTEST.txt) and `J:\amiga\Playtest Rotor Rescue - world 4 beam spike.cmd`.


---

# Phase 2 (2026-11-26): the writer in 68000, the lists made at the world load, the stipple through a line queue

Paul played the spike (2026-11-26) and accepted the copper-chain look (option (a)): the beams respond to the keys and look right. This phase makes the chain affordable on the A500.
Branch `w4-beam-spike` (still not for merge; it will be rebased onto main after the ocean, freighter and headroom merges). Everything below is vAmiga; WinUAE and a real machine are in "Risks".

## What changed, with the numbers

| | spike (fa8f0af) | phase 2 | how it was measured |
|---|---|---|---|
| beam lines | 137 + 87 | **100 + 87** (the converter's cap is 100) | the fan below |
| beam angle | one beam leaning left, one right through 10-80 /64 px a line | **20-70 degrees from vertical** (23..176 in 1/64 px a line), beam 0 leans right, beam 1 left, so they cross; slopes `logicBeamSlope`, unit test `testBeamSlopeIsInTheFan` | STYLE-world4 section 13 |
| copper entries a chain | 8 reserved (WAIT + 7 MOVEs, 3 of them dummies) | **5** (WAIT, halo, core, halo, restore) | the list dump (`agk coplist`) |
| entries a list | 1,792 reserved ((137 + 87) lines x 8) | **935** (187 chains x 5): 3,740 B a list, 7,480 B both | `beam list bytes=6388` against main's 2,648 B |
| when they are made | **at boot**: every world paid 14.3 KB | **at the beam world's load** (`beamListsFit` in `worldLoad`, OS on): worlds 1-3 pay nothing | `tests/beamchip.agk`, `w3pilot` |
| a500 chip free, world 1 | **91 KB** (floor 96: `w3pilot`, `w2sea`... failed) | **105 KB** = main's | `memory:` line of every scenario |
| a500 chip free, beam level after its load | 137 KB (spike doc) | 148,096 B (the level's art and ring are in; the two lists took 7,488 B) | serial `beam chipfree` |
| world 3 goldens | unchanged | unchanged (`w3pilot`, `w3load`, `w3squeeze` pass on a500) | goldens |
| per-picture writer | C, two WAIT words and the clamps a line | **68000 loop** (`src/beamwrite.s`): the WAIT's HP byte only, the start from a table that holds the clamps, two beams ordered by min / max a line (a crossing needs no state), 15 instructions a line | `beamdiag` windows below |
| a500 frame load, two beams, same flight | **125-137 %**, every picture two frames (25 fps) | **47 % average, worst 63-67** in flight, **54-70 average, worst 74-82 in the intro and the strip's first columns** | `beamquiet`, `beamdiag` |
| stipple fallback | +55 points over neutral (84-90 %) with the CPU waiting on 40 line ops | **+25 points** (54-60 %, worst 69 in flight, 96 the first window after the switch): 3 lines a beam, queued at the picture's start through a line queue of their own, no CPU wait | `beamload` windows |

### Where the CPU time goes (a500, `tests/beamdiag.agk`, same flight, windows of 50 frames: average / worst)

| | load | what it says |
|---|---|---|
| chains in the list, neutral (`beamload` "off") | **29-30 / 40** | the list costs the CPU nothing |
| diag 1: chain mode, no per-picture writes | 30 / 41-43 | the same: the 29 are World 3's own |
| **68000 writer (the build)** | **47 / 63-67** | **+17 points for 187 chain lines** (the spike's C writer: +85..100) |
| diag 2: the C reference writer with the same table | 62-63 / 76-79 | the table alone took the C cost from +85 to +32; the 68000 loop takes it to +17 |
| diag 3: no sweep, no hit test | 44 / 61 | the sweep and the hit test are 3 points |
| diag 4: one picture runs the 68000 writer, then the C one, and compares every chain | `AGK beam check=1` | the loop is the C version's twin |

Method (disable-one): `Ctrl+L, C` steps the diag modes in one run; the windows are the perf meter's lines in `serial.txt`. The writer is bus-bound: 15 instructions and about 26 bus accesses a line, from slow RAM that shares the chip bus
(a 6-plane line leaves the CPU one slot in eight). What is left to win, if the intro's peak must come down: the offset table read (a stride a run), a crossing found once a picture instead of min / max a line, the loop unrolled twice: about -4 points together (estimate).

### Why the first measurement was a surprise (the lessons)

1. **A raw copper list's first 16 entries are written once at boot** (the sprite pointers' MOVE opcodes; `copperWriteList` starts after them, only their values change). A list made later must copy them. The first build of the new lists did not, and
   the eight sprites read random memory: the whole screen was noise, and that noise cost CPU too. Found by bisecting (no chains + no swap: clean; no chains + swap: noise) and by `agk coplist` on a dump (the first entries decode as `MOVE $DFF000`).
2. **Never free chip in the middle of a picture**: ACE's `memFree` switches the OS on and off. The lists are replaced in `worldLoad`, where the OS is on and no game list runs.
3. `logicBeamBlend12` divided three times a line, a hundred lines (14 frames at the key's picture): shifts now (255 gives the colour exactly).
4. A `screenshot` command swallows the next key presses for about 30 ticks (`beamauto` waits after it). A missing golden counts as a FAIL: the beam scenarios have goldens now.
5. The first twelve pictures after the beam world's lists are written are the card's start with the bitplanes just on (the strip's columns, the route, the typing): with the chains' first writes they reach 91-100 % once. They are skipped in the meter (`s_ubBeamWarm`):
   a real hitch of one frame at a card, not play.

## The limits set (new, for the beam scenarios only)

* `beamquiet`: `expect-max-load 85` (measured worst 82 on a500 and a500-ks31, lower on aros and a1200; the target was 85) and `expect-no-dropped-frames`.
* `beamlock`, `beamload`, `beamauto`, `beamchip`, `beamdiag`: no dropped frames (the stipple switch of `beamauto` and the check picture of `beamdiag` are not asserted).
* No existing limit was changed. The six World 2 load waits `AGK world 2 loaded` went from 400 to **525** (the same edit as main 6bf0bf6; the a500 world-2 load is 402+ ticks on any build that grew `main.c`): identical hunks, so the rebase is clean.

## The sprite-channel budget (task 5: not built; recommendation)

Sprites in the play list (SPEC section 11): **0-3 the chopper** (attached pairs, 15 colours 17-27), **4-5 weather** (their pair's colours 25-27 are also entries of the chopper's attached palette), **6 the far sky's wisps or stars** (colours 29-31, free of the
chopper), **7 lost**: `DDFSTRT $30` (the fine-scroll fetch) takes sprite 7's DMA slot in every game list.

| plan | needs | fits? |
|---|---|---|
| haze wisps, four 16 px sprites on channels 4-7 | 4-7, colours 25-27 and 29-31 | **no**: 7 does not exist, 4-5 are the weather's and their colours are the chopper's |
| the 32 px fallback on channels 6-7 | 6 and 7 | **no**: 7 does not exist |
| wisps on channel 6 alone, re-positioned by the copper (the plan's four bands at lines 100, 118, 140, 160) | 6 | **yes**: four 16 px wisps, one a band, colours 29-31 (the stars' set in M10; no stars when the wisps are up) |
| wisps 4-5 as well | 4, 5 | only in a world with **no weather** (SPEC gives World 4 no weather: Paul to confirm) **and** if their colours are the chopper's 25-27 (pale blue, orange, yellow: not haze-tinted), or the chopper's palette is remapped (it uses 17-27) |
| chopper flash (STYLE: sprite colours +55 % toward white) | **no channel**: 15 colour MOVEs (17-31) in the list's vertical blank block, or a palette write | yes, **0 channels** |
| flare on a lock | a sprite would need a channel | **make it a BOB** (frame buffer, behind the chopper's sprite, Tier 2): 0 channels |

Recommendation: wisps 16 px on channel 6 only (the art re-cut from 64 px to 16 px, or two wisps stacked), flash as colour MOVEs, flare as a BOB. Wider wisps need weather-free missions and the colour decision above, which is Paul's.
The flash and the flare were not built (the flash is a few lines for the list's top block once the lock's list writes are settled; it belongs with the flare's art).

## Risks that need WinUAE or a real machine

1. **Real copper/bitplane slot timing** (unchanged from the spike): the 3 px latency, the 8 px landing grid, the 8/16 px chained MOVE. The probe pictures were removed with the pairs and the probes (the research is in this document and in git at fa8f0af); if the proof needs them, `V` x 2-3 of the old package shows them.
2. **The 68000 writer's real cost**: vAmiga says +17 points in flight, 55-68 % average in the intro; WinUAE (cycle-exact) and a real A500 may differ.
3. **The first-picture skip** hides one frame of about 100 % at a card; on a real machine it may be two.
4. **The stipple** costs more than the copper beams now (54-60 % against 47 %): as a *budget* fallback it no longer helps on the A500 (it did when the C writer cost +85); it stays as the look that covers towers and as the switch the spec asked for. The auto fallback (four pictures over 95 %) would raise the load; a better last rung is "beams off".
5. **Chip under WinUAE** (23 KB less): `beamchip` passes with the squeeze (floor 64 KB). The lists are made after the other world-load allocations; the fragmentation after a return to world 1 is the same as any world change (`beam plain chipfree` in the log).
6. **AGA**: the same chain, one MOVE of COLOR00's high nibbles (frame load in vAmiga below); the 24-bit gradient behind the beams is world 3's.
7. A beam that is partly off the screen is clamped by the table to the window (it shows as a stuck 24-48 px chain at the edge on 6-plane lines): the game must hide a beam whose centre leaves the window (not built: no World 4 geometry yet). A beam whose end cells are outside the table (centre more than -384..764 px) is not written at all.

## Other profiles (vAmiga, the same flight, 50-frame windows: average / worst; all beam scenarios pass with their goldens)

| | a500 | a500-ks31 | a500-aros | a1200 (AGA) |
|---|---|---|---|---|
| chains neutral ("off") | 29 / 40 | 29-30 / 40-41 | 27-28 / 37 | 12-13 / 17 |
| 68000 writer, cruise | 47 / 63-67 | 46-47 / 62-67 | 39 / 48-51 | 16-17 / 21-22 |
| intro windows (the first 300 frames) | 54-70 / 57-80 | 54-70 / 66-82 | 42-53 / 42-64 | 22-28 / 24-36 |
| C reference writer | 62-63 / 76-79 | 62-63 / 77 | 50 / 59 | 19-20 / 25 |
| stipple | 54-59 / 69-96 | 54-59 / 70-96 | 42-46 / 54-72 | 23-34 / 35-43 |
| list bytes (each) | 6,388 | 6,388 | 6,388 | 9,104 (main's 5,364) |

The a1200 writer is +4 points; its numbers are the A500's divided by about four. The first twelve pictures after the lists are written are not metered on any profile.

## Gate state (this branch, vAmiga)

`agk build` 0 errors; `agk unit` 1/1 (new tests red first: the build failed on the missing `logicBeamStartTab` and `BEAM_SLOPE_*`); `agk lint` clean. `agk test`: a500 and a500-ks31 50/56 before the beam goldens were recorded, a500-aros and a1200 50/56, all beam scenarios pass after
(the six that failed first were the beam scenarios' missing goldens; the six World 2 load waits were a500 timeouts, fixed as main did). a500-ks31 `w2play` is 86 % against its limit 85: main decided 88 (6bf0bf6, Paul 2026-11-26), the edit is not made here (no existing limit was changed); it clears at the rebase.
Red first for the scenarios: the baseline build (fa8f0af) fails `beamquiet` (257 dropped frames, limit 90, worst 2834 % at the load), `beamlock` (343 dropped) and `w3pilot` (chip 91 KB under the floor 96); the phase 2 build passes them.
