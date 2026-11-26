# World 4 searchlight beams as copper spans: hardware spike (branch `w4-beam-spike`, from main 0d90785; NOT FOR MERGE)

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
