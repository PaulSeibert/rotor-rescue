# World 4 searchlight beams as copper spans: hardware spike (branch `w4-beam-spike`, from main 0d90785; NOT FOR MERGE)

Paul approved (2026-11-25): copper beams WITH a PF1 stipple fallback, two beams on screen, beams as COLOR00 spans, towers occluding them for free,
a larger copper list accepted. This spike builds the renderer on the World 3 pilot's engine and measures it. Debug entry: **Ctrl+L, W, 0** starts the night
level (world 3, mission 7 behind its card, M10's night colours) with the beams on; **Ctrl+L, V** cycles the modes (copper chain, stipple, probe, cprobe,
pairs, off), **Ctrl+L, A** arms the frame budget's automatic fallback to the stipple, **Ctrl+L, F** freezes the sweep (tests). The copper lists in this branch
are bigger at boot (`-D W4_BEAM=OFF` builds the lists as main has them: the baseline of every number below).

NUMBERS_PLACEHOLDER
