# Rotor Rescue: game spec (retroactive)

Written after the fact, on 2026-11-11, from the code at `main` (2c0c4f9, "Goldens: the dithered
sky, the tank tell, quarter-pixel bands, the new screens") and from the repo's own tests and
commit messages. It describes the game as it is: where a Desert Palms playbook target isn't met,
the section says **Gap vs playbook** in plain words. It does not change the game. From now on it
is the contract everyone works from: change the design, change this file in the same commit.

**v1.5 (2026-11-12): approved by Paul, the commercial content plan** (`docs/CONTENT-PLAN.md`): twelve missions in
four worlds. Sections 4, 6 and 10 now carry the approved full-game design; sections 1, 2, 5, 7, 9, 11 and 12 are touched
only where it requires. **Not built yet.** Text marked *shipped* describes the game at `main` (world 1) and stays true
for it; text marked *approved, not built* is the contract for work to come. Where a number is "studio default" Paul has
not chosen it: revisit at a playtest gate.

Sources, used throughout: `src/logic.c` / `src/logic.h` (rules, tuning, tables), `src/main.c`
(display, sound, input, text), `src/hiscore*.c` (the kit's `hiscore` technique, v1.10), `sound/sound.toml`, `art/art.toml`,
`art/palette.txt`, `agk.toml`, `tests/*.agk`, `tests/unit/test_logic.c`, and the art pilot's
`~/art-pilot/first/STYLE.md` and `NOTES.md` (approved 2026-11-11). References like `logic.c:454`
are line numbers at 2c0c4f9. "Derived" means worked out from the code's tables, not measured in
a run. "Landing" means in flight on another branch when this was written (see section 8).

## 1. Pitch

You fly a rescue chopper along one long, flat battlefield, 3072 px wide (about ten screens).
Four barracks, spread out between the enemy border fence and your base on the far right, hold 16
hostages each. Blow a barracks open with the cannon (two shots) or a bomb (one), land beside it so
the people can run aboard, then fly the cabin full (16) home through tank shells, jets and air
mines, and land on the pad so they run into the hangar. The first hit only damages the chopper (smoke,
slower, everyone aboard kept); a second hit while damaged destroys it with everyone aboard. 64 people, three missions (*shipped:* Desert Dusk, Mountain Night, Coastal Dawn; v1.5 grows this to twelve missions in four worlds, section 4), three
choppers for the whole game. A side-view rescue shooter in the 8-bit helicopter-rescue tradition,
built from scratch: our own code, art, music and sound.

**Pillars**
1. **Land to save:** the rescue needs you low and still, which is where the tanks are. The risk
   is the game; flying is just how you get there.
2. **Every shell has a tell:** a tank stops, swings its barrel up and flashes before it fires
   (12-22 frames by skill, 16 on normal). Jets are heard and seen on the radar before they appear.
3. **A500 at 50 fps:** player, camera and parallax update every frame on a stock A500.

**Not:** a scrolling-shooter with waves or bosses; a game with lives by score; a game with fuel or long stretches where
you cannot land. *Shipped:* one battlefield repeated three times with harder numbers. *Approved, not built (v1.5):* four
worlds with their own battlefields, see section 4.

**Pillars for the full game (approved, not built)** - 4. **Read the ground:** the terrain is the level; you plan a route,
a landing and a retreat from what you see. 5. **Prepare, then land:** every threat to a landed chopper is visible,
telegraphed and clearable beforehand. 6. **One new idea per world:** the first mission of a world teaches it with less
pressure, then it ramps. Terrain never kills: it is a wall to route around.

## 2. Target machine

| machine | what it gets |
|---|---|
| **A500 OCS, PAL 50 Hz, Kickstart 1.3** | the whole game. README and `agk.toml` state **1 MB (512K chip + 512K slow)**: the 248.5 KB program (v1.13: 325 KB before the unused ACE code was linked out) lives in slow RAM. 50 fps, worst frame 80% (section 11). |
| 512K chip, no expansion | **does not boot: AmigaDOS says "Unable to load first: Error code 103"** (no free store). Measured 2026-11-11 on vAmiga with an A500 OCS, Kickstart 1.3 and no slow RAM (decision E, decided by Paul, 2026-11-11: measure only, nothing shrunk); the numbers are under the table. |
| **A1200 AGA** (found at boot: Lisa's DENISEID low byte `$F8`, `agaDetect` in `main.c`) | a 24-bit copper sky on all 172 sky lines (4 MOVEs a line via BPLCON3 LOCT), a 224-colour title logo (8 planes, `titlelogo8.bin`), quarter-pixel parallax (BPLCON1 35 ns bits) for the clouds, mountains and hills. The game itself is the OCS game. |
| Kickstart 3.1, AROS ROM | tested profiles `a500-ks31`, `a500-aros`. AROS loads the program at about 5 frames a KB; the first picture arrives at frame 2590 against the harness's 3000-frame boot window (2983 before phase 0's memory pay-back moved the chopper, the BOBs and the bands to a floppy file, section 11). `tests/memory.agk` keeps it at about 2692 or less (the game prints `bootvbl`, CIA-A's TOD count at the first picture, which trails the harness's frames by the ROM's start-up: AROS 102, Kickstart 3.1 138, Kickstart 1.3 333). |

**The 512K measurement** (vAmiga, scheme `A500_OCS_1MB` with `mem set SLOW_RAM 0`, a local profile
(the kit's profiles all have more than 512K), the build at `design-decisions`, 2026-11-11). It never
gets as far as `AGK ready`: the DOS reports error 103 when it loads `first` (the screen is on the
CLI with that message at frame 800, and still at 3000).
- **Free store with nothing loaded:** read from Exec's memory list after the failed load: one
  region, 512K chip (`$8E8-$7E800`), **400,944 bytes free** in nine chunks, the largest 400,536
  bytes. Kickstart 1.3 and its CLI use about 123 KB of the 512K.
- **What the executable asks for:** five hunks, all "any memory": 396,560 (code and data), 440,
  33,780 (BSS), 40 and 28 = **430,848 bytes**. LoadSeg takes the first hunk (it fits) and fails on
  the 33,780-byte one: **29,904 bytes short** for the executable alone.
- **What it would need to play:** on the 1 MB machine (512K chip + 512K slow) the lowest free store
  during play is 85 KB chip + 4 KB slow (`AGK mem`), so the game uses about 834 KB there
  (1,048,576 less 89 KB free less the ~123 KB the OS takes): the 430,848-byte executable plus about
  403 KB of allocations (`main.c`: frame buffers, HUD, copper lists, logos, the rotor wave and so
  on). Derived, to the nearest KB: 2.1 times what a 512K machine has free.
- **So it needs 1 MB.** A 512K master would have to load in under 400 KB and run in that, which
  means streaming most of the data from the floppy, not a trim. Nothing was shrunk for this test.

**Gap vs playbook:** the playbook's master is a 512K A500 that boots and plays complete. This
game needs the 1 MB expansion (measured above); moving data to the floppy (as Rotor Raider does) is
the route; not planned.

**Memory rules for the full game (approved, not built; Paul, 2026-11-12):** the game stays at **1 MB** (512K chip + 512K
slow). The executable does not grow (target 430 KB or less, new code is paid for by moving resident art and sound to disk).
Each world is a packed file of 150 KB or less loaded from the floppy into one reused chip arena. Lowest chip free in play
stays at 64 KB or more on the a500 and a500-ks31 profiles, re-measured per world. The AROS profile's boot window may be
raised slightly in the test harness if the program needs it; that is a test setting, not a game limit.
**Phase 0 memory pay-back (2026-11-12, branch `phase0-memory`):** the chopper's frames, the 14 BOBs and the 5 parallax
bands left the program for one floppy file (`diskart.bin`, 74.5 KB, 23 KB packed), and the chopper's sprite DMA reads two
small blocks per copper buffer instead of two resident sets of all 32 frames. The program went from 424,432 to 348,940
bytes. On the A500 profiles the program had filled the 512K slow RAM (0 KB free), so allocations spilled into chip RAM:
every KB taken out of the program came back as chip. (v1.8: the songs left the program too, 348,940 -> 318,184 bytes, now as floppy files; section 9. Chip free stays as below, slow RAM free 49 -> 70 KB on a500, 8 -> 29 KB on a500-ks31.) Lowest chip free in play (`perf`, `memory`), before -> after:
a500 73 -> 119 KB, a500-ks31 66 -> 153 KB, a500-aros 149 -> 159 KB, a1200 1058 -> 1153 KB; slow RAM free 0 -> 49 KB
(a500), 0 -> 8 KB (a500-ks31). First picture (harness frames from power-on): a500 2640 -> 2196, a500-ks31 2202 -> 1820,
a500-aros 2983 -> 2590, a1200 1788 -> 1468. `tests/memory.agk` asserts at least 96 KB of chip free in play on every profile
and the AROS margin.

## 3. Core loop and feel

**Controls** (one-button joystick in port 2 plays everything; a second button makes turning quicker)

| input | verb |
|---|---|
| stick left / right | fly: accelerate to 3 px/frame with inertia |
| stick up / down | climb / descend; descend onto the ground to land; up to take off |
| stick held against the facing | turn, through facing the screen (side, front, other side) |
| fire, facing left or right | cannon (6 px/frame, repeat 10 frames, 3 shots live, 36 frames of life) |
| fire, facing left or right | the cannon, always: taps, a held fire, any volley, whatever the stick is doing (Paul's playtest, 2026-11-12; studio proposal) |
| stick held down 20 frames with no fire in them, then fire | turn to face the screen: the bomb stance (the press turns, it doesn't shoot). Firing at any time restarts the 20 frames, so a volley never gets there |
| fire, facing the screen | drop a bomb (airborne only) |
| up + fire, facing the screen | turn back to the side you came from: the cannon (so: bomb the tank, up + fire, shoot the jet) |
| left / right, facing the screen | a sidestep: 2.5 px/frame, full speed in ~5 frames |
| fire 2, or X | turn: left, front, right, front... (always allowed, never times out). From the side it is the quick way to the bomb stance: fire 2, then fire, bombs at once, with no 20-frame hold (the stance stays until turned: fire 2 again, or up + fire) |
| keys | arrows, Space fire, X turn, P pause (in play), M music, Esc quit. While the hall-of-fame initials are up the keyboard types instead: only the stick's button is fire, and Space, P, M and Ctrl+L are not read; Esc ends the entry and keeps the score (section 10) |
| Ctrl+L, then 0-5 | difficulty (section 7); Ctrl+L, T / H: debug dumps (parallax fine scroll, hall-of-fame file read-back) |
| fire on the mission card | skip it |

**Feel in numbers** (`logic.h:241-266`, `logic.c:714-827`)
- Side flight: `VX_MAX` 48 = 3 px/frame; `VX_ACCEL` 2 and `VX_DRAG` 1 (1/16 px per frame each), so
  24 frames to full speed and 48 to a stop: a heavy machine.
- Head-on sidestep: max 2.5 px/frame, accel 8 (5 frames), reversal 12 (~9 frames), drag 5 (~8 frames
  to a stop).
- Vertical: up max 1.75 px/frame, down max 2 px/frame, accel 3, released decel 2. Take-off starts at
  0.4 px/frame.
- Turn (Paul's playtest, 2026-11-12; studio proposal, pending his playtest): eased, no snaps. Side to front is
  the three-quarter view for 5 frames (`TURN_STEP_FRAMES`), then a **lean** frame for 6 (`LEAN_FRAMES`)
  toward the way the nose is swinging, then (going on to the other side) the three-quarter view
  for 5 and the side: left to right = 16 frames, side, 3/4, lean right, 3/4, side. Leaning left is
  the mirror. Every pose of the sequence is shown, in order. The stick must push against the facing 5
  frames to start a turn, 20 frames from the front (so you can strafe while bombing).
- Head-on strafe (Paul's playtest, 2026-11-12; studio proposal): the sidestep keeps its speed (2.5 px/frame,
  5 frames to full: unchanged, e46d2a1) and gains an eased lean into the travel: front, slight lean (from 0.75
  px/frame), full lean (from 1.75), one pose every 3 frames (`LEAN_STEP_FRAMES`) and back the same way, so a
  5-frame ramp shows every pose and never snaps; a reversal passes the upright pose, never lean to lean.
- Front-facing hover sways gently (front 24 frames, slight lean one way 24, front 24, slight lean the other 24: 96
  frames); a sidestep leans into the move (slight at 0.75 px/frame, full at 1.75).
- Bomb stance times out: a stance entered by the stick (down, then fire) turns back to the side 75 frames
  after the last bomb; a stance entered with X stays until you turn it.
- Facing is separate from moving: the chopper keeps its velocity through a turn.
- Camera: locked to the chopper's pixel, with a 56 px look-ahead that glides (accel 1/8 px per frame
  squared, max 2 px/frame) and a scroll speed that changes by at most 1 px a frame; a long pan after
  a crash brakes to arrive (max 12 px/frame). Everything updates at 50 Hz.
- Cannon: 6 px/frame plus the chopper's velocity; tilted forward at speed it points down a little.
  Bomb: leaves at the chopper's half speed, 1 px/frame down, gravity 3/16 px per frame squared,
  life 120 frames; barracks roofs stop it. Bombs are unlimited; cannon shots and bombs share the 3 player-shot
  slots.
- People: run to a landed chopper at 1.25 px/frame (they hear it from 112 px), walk to the hangar at
  1 px/frame, wander at 0.5 px/frame around their barracks. Cabin 16. Boarding is a contact within 3 px.

**Hitbox (hero syndrome)**
- The chopper's sprite is 32 x 20; its hitbox is 26 x 13 (x-13..x+13, y-13..y, `logic.c:987`):
  about 3 px less each side, 53% of the sprite area. **Gap vs playbook** (25-50%): slightly large.
- Enemy shots are 4 x 4, mines 12 x 12 (a 14 x 12 target for the cannon), the jet 28 x 10 for a ram
  and 32 x 12 for the cannon. The cannon's box is 6 x 3.
- **Damage instead of instant loss** (decided by Paul, 2026-11-11; the hero device). The first hit **damages** the
  chopper: it trails smoke (a puff every 3 frames in flight; every 6 landed or hovering, under half a pixel a
  frame, where they would pile up on one spot; the puffs go with the chopper in the explosion that ends it:
  v1.9, frame budget), flies about 20 % slower (`VX_MAX` 48 to 38, the sidestep 40 to 32, climb
  28 to 22, descent 32 to 26), everyone aboard is kept, and the HUD's right slot reads DAMAGED in
  place of the skill. The hit is followed by `INVULN_FRAMES` = 100 frames (2 s) in which nothing
  hurts the chopper (shots and mines pass through, a ram does nothing) and it blinks (4 frames
  visible, 4 hidden). A **second hit while damaged destroys it** with the old loss rules: everyone
  aboard is lost, 70 frames of crash, 150 frames of the LOST state (3 s), respawn on the pad.
  **Landing on the home pad (x 2800-2940) repairs it**; so does a respawn. GODMODE ignores hits as
  before and is never damaged.

**Fun at three scales**
- 10 s: land under a tank's tell and lift off as the barrel flashes; shoot a jet you heard coming.
- 1 min: a trip: shoot a barracks open, land, 16 run aboard, fly home, they run into the hangar.
- 10 min: three missions of four trips, one rank for everyone saved.

**Scoring** (`logic.c`)
| event | points |
|---|---|
| a person reaches the hangar | 100 (max 6400 a mission) |
| barracks opened | 25 |
| tank | 50 for the first `TANK_QUOTA` (10) kills of a mission, then 0 (decided by Paul, 2026-11-11); the HUD's left slot shows QUOTA 10 for 4 s when the quota is reached |
| jet | 100 |
| air mine | 75 |
| mission cleared | +10 per person saved |

Rank from people saved over the game (`logicRank`): under 40 ROOKIE, 40 PILOT, 90 CAPTAIN, 140 HERO,
180 LEGEND (of 192). Kept on death: score, saved count, the opened barracks and who is still free.
Lost on death (the second hit): everyone aboard. No extra lives by score (**Gap vs playbook**, see 7).

## 4. Structure and content budget

*Approved, not built (v1.5).* **Four worlds, twelve missions.** Each mission has 64 people (the finale's last site is two
trips of 16). A mission ends when everyone is saved or lost. Worlds are separate battlefields with their own parallax,
terrain, enemies and music. World 1 is the game as shipped (4.2). Order: desert, islands, mountains, city (decided by Paul).

| mission | world | name (studio default) | length px | sites (people) | new element | pressure (M1 = 1.0, estimated) | minutes (estimated) |
|---|---|---|---|---|---|---|---|
| 1 | Border Desert | Desert Dusk | 3072 | 4 barracks (64) | as shipped | 1.0 | 6 |
| 2 | Border Desert | Desert Night | 3072 | 4 barracks (64) | missile truck, garrisons, the clear-then-land loop | 1.25 | 6 |
| 3 | Border Desert | Desert Dawn | 3072 | 4 barracks (64) | AA gun site; the border convoy set piece; jet pairs as shipped | 1.5 | 7 |
| 4 | Coral Islands | Reef Run | 4608 | 4 island barracks (64) | water, islands, small pads with the landing guide, gunboats | 1.1 | 5.5 |
| 5 | Coral Islands | Trade Winds | 4608 | 3 barracks + ship deck (48 + 16) | wind gusts, the ship-deck winch, radar sites | 1.4 | 6.5 |
| 6 | Coral Islands | Typhoon Strait | 4608 | 3 barracks + sinking freighter (48 + 16, timed) | time pressure; the destroyer set piece | 1.7 | 7 |
| 7 | Highlands | Foothills | 4096 | 4 barracks at 4 heights (64) | height-map terrain, slopes, passes, barracks at varied heights | 1.2 | 6 |
| 8 | Highlands | High Pass | 4096 | 3 barracks + summit pad (48 + 16) | cloud ceiling, summit pad, wind in passes, radar peaks | 1.6 | 7 |
| 9 | Highlands | Cliff Ledges | 4096 | 2 barracks (32) + 4 ledge winches (8 each) | ledge winches, the tunnel, the summit helicopter duel | 1.9 | 7.5 |
| 10 | Harbour City | Night Docks | 3584 | 4 rooftop and dock barracks (64) | rooftop pads, searchlights, the lit gauntlet | 1.5 | 6 |
| 11 | Harbour City | Burning Block | 3584 | 2 barracks (32) + 4 rooftop winches (8 each), fires timed | fire time pressure, enemy helicopters in packs | 1.9 | 6.5 |
| 12 | Harbour City | Last Light | 3584 | 2 rooftop barracks (32) + HQ roof (32, two trips) | the gunship finale, the evacuation | 2.2 | 8 |

About 80 minutes for a good first-time player (estimated; a clean run is about 40% of that). Missions 2 and 3 are renamed
from "Mountain Night" and "Coastal Dawn" (studio default). Pressure is a planning index, defined by the pacing checker once it exists.

**4.1 Worlds and what each introduces** (approved, not built)
- **World 1, Border Desert (missions 1-3):** flat desert, dusk / night / dawn, the shipped parallax and perspective plain.
  New: missile trucks and AA guns, garrisons at each barracks, the border convoy (a column crosses the road at about 50%;
  destroying the lead truck stops it; reward: a repair crate and a bonus).
- **World 2, Coral Islands (4-6):** (*v1.11: the display, section 11 "World 2's display". v1.13: the gameplay slice, section 11 "World 2's gameplay": islands, pads and their guide, barracks and people, water, patrol boats and gunboats, the way in from mission 3 and out after mission 6. Not built yet: wind, the winch, the timed freighter, the destroyer (radar sites: v1.20, slice A). v1.16: jets, section 6. Until the winch is, missions 5 and 6 are mission 4's islands with more gunboats and four barracks of 16.*) bright sea in morning, midday and storm dusk. Sky; clouds /8; distant volcanic islands /4;
  **the sea is the perspective floor** (re-cut to lines 180-207, wave rows in perspective, a 1 px shimmer by time); hills
  dropped; terrain strip from line 208 (48 rows, island height at most about 40 px). Water is not landable (touching it is a soft
  stop with a splash, no damage; decided by Paul). Pads (4.4), wind gusts, ship-deck winch, gunboats, radar sites, a timed
  sinking freighter. Set piece, M6 about 50%: **the strait destroyer** (two turrets of 6 HP, AA guards; anti-stall at 40 s
  a barrage, at 90 s the turrets overheat open). A field pad mid-map repairs damage (studio default, maps over 4000 px).
- **World 3, Highlands (7-9):** alpine dawn, noon, snow-storm dusk. Far range /4 above line 130; **terrain strip lines 130-255**
  (125 rows, about 17 KB ring); an optional 1:1 **cloud-ceiling strip** (lines 44-84) in the cloud-ceiling stretches; a COLOR00
  haze gradient behind the strip reads as valley depth; the perspective floor shows only in M7's low foothills. **The terrain
  shapes the route:** passes, valleys, a low cloud ceiling, a tunnel (studio default: kept). Barracks at four heights:
  valley, mid shelf, plateau, summit pad. Ledge winches where you cannot land. Set piece, M9 about 50%: **the summit duel**
  with an enemy helicopter (anti-stall: reckless at 40 s, forced to hover in range by 90 s).
- **World 4, Harbour City (10-12):** night port, a burning block at the blue hour, last light. Far skyline /4; the near cityscape
  is the terrain strip (lines 120-255); the perspective floor is a road or quay in the low gaps. Rooftop pads and winches between
  towers, searchlights (copper beams, with a PF1 stipple fallback; section 11, "World 4 searchlight beams"), fires, enemy helicopters. Set pieces: M10 **the lit gauntlet**
  (three searchlight towers and a crane AA nest) and M12 **the gunship finale** (section 6).
- **Rest beats and set pieces:** a rest of 4-8 s with no spawns after each cleared site and each sea or valley crossing, at
  least one every 80 s; a set piece between the second and third site, with 5-7 s of clear flight before it.
- **Design rule:** every stretch of flight has a place to land within about 45 s (a pad, flat ground or a ledge). No fuel.

**4.2 The terrain** (approved, not built)
- Each world carries a **height map** in columns of 16 px: surface height, flags (landable, wall, water, tunnel) and a ceiling for
  the ceiling and tunnel stretches. `floorAt` and `ceilAt` read it (`floorAt` already decides roofs; the hook exists). A
  slope or ledge is a floor you stop on but cannot board from, like a roof today. **Terrain never damages:** a wall bump
  costs speed and a spark (decided by Paul).
- Rules that use absolute heights today (a tank fires when skids y > 150; mines never go below y 200; the shadow at `SHADOW_Y`;
  people at `FEET_Y`) become altitude above the local floor.
- **No vertical scrolling** (decided by Paul): flyable height stays 192 px (`CEIL_Y` 44 to `GROUND_Y` 236); peaks and towers
  stay on screen, at most about 110 px.
- **Terrain strip:** a 1:1 ring buffer in PF2, streamed one 16 px column at a time, replacing the hills and plain on its lines;
  the copper band layout comes from a per-world table. Spiked before any world art is made.
- Per world about 100-150 terrain columns; top-10 columns cover 55% or more of a map, at most 40 one-offs; a map is about 1.2 KB
  (estimated).

**4.3 Streaming and disks** (approved, not built)
- Each world is one packed file of at most 150 KB, loaded behind its world card into one chip arena freed on leaving the world.
- **Two disks** (decided by Paul): Disk 1 boot, executable, title, worlds 1 and 2, hall of fame, save. Disk 2 worlds 3 and 4, the
  ending and credits. No world spans disks. One swap in a normal run, after mission 6 ("INSERT DISK 2"; the volume name is
  checked, no requester); "INSERT DISK 1" before the hall of fame is written after game over or the ending. A third disk is the
  fallback only if worlds run over 150 KB. A hard-drive install is a later extra (files are loaded by name).
- **2026-12-26 ruling (Paul, the coordinator's recommendation; 14.39):** the goal is the whole game on disk 1 with no swap; this bullet's two-disk plan is the fallback. Margin: at least 100 free OFS blocks (about 48 KB) at every milestone gate (`agk build` fails below it); below 40 blocks content moves to disk 2.
- **Continue:** a checksummed save file (world, mission, lives, merit, upgrades; about 24 bytes) is written at each world card.
- The long maps need a per-world radar scale (the HUD radar is 256 px wide; today `ROUTE_SCALE` is 12).

**4.4 Pads and landing aids** (approved; *pads, the guide and water built, v1.13*; wind, winch and timed rescues not built)
- Pad width by skill 96 / 80 / 64 / 56 / 48 px (studio default), on the art's 16 px grid (32 + 16 n: 48, 64, 80 or 96) and cut down to the island's bed (64, 64, 56, 96 px, the base 80): so 96 / 96 / 80 / 64 / 48 on the widest bed and 48 px everywhere on skill 4-5. GODMODE plays as skill 3. Touch-down tolerance 6 px outside the edge. On skill 1-3 an
  assist nudges you 0.5 px/frame toward the pad's centre during the last 12 px of descent (within 20 px beyond the tolerance). Two lamps blink over the pad's ends (**yellow** once your skids are over the pad, red when not: PF1 has no green) once you are within 150 px, the shadow falls on the pad (and is not drawn over water). *Not built:* the HUD's PAD tick. **Landing is on pads only** in world 2: the beach, a barracks roof and the sea are floors you stop on, not land on. **Water** is a soft stop with a splash: the skids stop at the surface (y 236), one splash a touch (a new one after lifting 6 px), no damage, no life lost.
- **Wind gusts** (world 2 M5 on): 0.25 px/frame sideways for 3 s every 12-20 s; tell 50 frames before (windsock, spray or snow
  streaks, a rising howl). None while landed; none on skill 1; none within 100 px of a barracks on skill 2-3.
- **Winch** (world 2 M5 on; the box is 24 x 20 px on skill 5 and larger on skill 1-4, with a grace, a capture ring and a lamp that says "slow down": v1.44, section 11 "Winch and loading polish"): hover in a 24 x 20 px box above a ledge, deck or roof; 8 people take 8 s on normal; the climb is
  paused, not reset, if you drift out. A winch hover counts as a landed state for the ground-grace rules (section 6).
- **Timed rescues:** at most two a mission, never in world 1; 90 s on normal (120 / 105 / 90 / 75 / 60 by skill), shown on the
  preview card and the HUD; losing a site loses only the people still there.

**4.5 The upgrades** (approved; currency and list are studio defaults)
A hangar screen after each mission: spend **merit** (10 per person saved, plus medals for zone clears and set pieces) on four
upgrades of two levels each. Armour (the first hit of a trip is absorbed; refills on the pad; the second hit still destroys),
winch speed (30% / 60% faster), seats (cabin 18 / 20), cannon (4 shots live; repeat 8 frames). Tuned for no upgrades; none touches a
tell, a shot speed or a fairness rule; upgrades reset on game over; GODMODE ignores them. Skill 1 starts with armour level 1.

**4.6 World 1 as shipped** (still the contract for missions 1-3)

One battlefield, three times. World 3072 px wide: your base on the right (pad x 2800-2940, hangar
x 2960, start x 2880), the enemy border fence at x 2560 (enemy ground units stay left of it), the
four barracks at x 420, 1080, 1700, 2240 (far to near; 2460, 1800, 1180 and 640 px from the start).

| mission | sky (top, horizon) | weather | first tank after | tanks at the start (normal) | jets on from | mines on from |
|---|---|---|---|---|---|---|
| 1 Desert Dusk | 0x214, 0xE75 | dust motes | 700 frames (14 s) | 1 | after trip 1 | after trip 2 |
| 2 Mountain Night | 0x001, 0x235 | rain (4 px/frame, slanted) | 550 frames (11 s) | 2 | the start | after trip 1 |
| 3 Coastal Dawn | 0x237, 0xFB8 | sea spray rising | 400 frames (8 s) | 3 | the start | the start |

(Normal skill: jets and mines switch on when trips + mission index reach 1 and 2; the tank cap is
`1 + trip + mission`, at most 5. Section 7 gives all skills.) Game lines in play (`main.c`): HUD 0-23, clouds band y72
(40 rows, camera / 8), mountains y120 (50 rows, / 4) and below them the plain's far strip y170 (10 rows,
the same band and speed), the plain's perspective floor y180-198 (19 lines, each at its own speed from / 4
to / 2; the land palette loads at the end of line 179), hills y199 (their rows 2-26, / 2), ground y224
(32 rows, / 1). The title keeps the old layout: no clouds, its own mountain strip, a gap row at 196, hills
y197.

- **No tile map and no per-mission load:** the world is rules plus four looping parallax bands, all
  resident once loaded. Only boot loads from the floppy (logos, the art, hall of fame).
- **Disk:** one 880 KB floppy (`first.adf`, 901,120 bytes). Files: the executable (318.2 KB), `dpslogo.bin`
  (22.2 KB packed), `titlelogo.bin` (10.4 KB packed), `titlelogo8.bin` (18.8 KB packed), `plainfloor.bin`
  (the plain's floor, 1.2 KB packed), `diskart.bin` (the chopper's frames, the BOBs and the bands, 74.5 KB,
  about 23 KB packed: `art/disk_art.toml`, `art/tools/make_disk_art.py`), the three songs `m_theme.mod.pk` (17.9 KB), `m_fanfare.mod.pk` (5.3 KB)
  and `m_gameover.mod.pk` (0.7 KB), 33 KB unpacked (`sound/sound.toml` `disk = true`), and the
  hall of fame file `rrscores` (56 bytes) written by the game. About 420 KB of 880 KB used, derived. (v1.11: plus
  `world2.bin` (14.6 KB packed) and `world1.bin` (14.9 KB packed, world 1's bands again for the way back from world 2;
  `art/tools/make_world_disk.py`), section 11.)
- **Boot to play:** the DPS logo loads before the first picture; the art (in a frame of its own),
  then the title logo, then the songs (a frame each: fanfare, game over, theme) load during the black splash and the theme starts as the last one is in. Time from fire to play on
  a real floppy is **not measured** (open question 1); the AROS profile's first picture is at frame
  2590 (52 s of emulated time), its worst case. The art's load makes the splash about 190 frames
  longer on Kickstart 1.3 (130 on AROS) while the program loads about 450 (390) faster, so the title
  comes sooner overall; the scenarios wait up to 1000 frames for `AGK t0` (was the harness's 500).
- **Tile statistics:** n/a (parallax bands, no map). The art pilot's one-off budget is 40 feature
  stamps per mission band (section 8).

**Gap vs playbook:** no per-world load budget applies (nothing streams), but a 20 s fire-to-play
target is unproven; the preview card (2.4 s, section 10) is the only "level intro".


## 5. Pacing

**Jet pacing is measured (v1.3, "Jet pacing" below); the rest is not.** The playbook's threat metrics (mean, p90, quiet share, shots a minute) have not
been taken for this game: no `wavescript` or pacing run exists, and the spawns are timers and tables,
not a wave script. Everything below is derived from the code. Measuring it (a scripted trip in
GODMODE, as Rotor Raider's `tools/pacing.agk`) is open work (open question 3).

| playbook target | Rotor Rescue (derived) | met? |
|---|---|---|
| threat mean 2.5-3 | unknown. Tanks on screen at once: 1 + trip + mission (normal, cap 5); enemy shots on screen at most 6 (`ESHOT_MAX`); jets 2 (`JET_MAX`), mines 3 (`MINE_MAX`) | unknown |
| waves every 5-8 s | no waves. Spawn attempts every `220 - 40*mission + rand(0..127)` frames on normal: 4.4-6.9 s (mission 1), 3.6-6.2 s (2), 2.8-5.4 s (3); each tries one tank (if under the cap) and, once mines are on, a mine (a 1 in 2 roll in `enemiesSpawn`) | in range, by timer not row |
| spawn by map row, by time only when stopped | by time, off screen, only while the chopper is left of x 2760 (tanks, mines left of 2560, jets left of 2680): the base is a safe zone by construction | **gap** (time while the screen scrolls) |
| time to first threat 3-6 s | the first tank 14 s / 11 s / 8 s after the card; mission 1's jets need one trip home first | **gap**: slow start by design, "a quiet start" (`logic.c:414`) |
| rest beats, 4-8 s per zone | the base, the flight home, and the whole mission-start are quiet; nothing scripted | unknown |
| set piece at ~50%, quiet before it | none | **gap** (see 6) |
| fire ramp ~30/min first zone to ~100/min late | per tank in range: a shell every 85-116 frames on normal (31 a minute) at mission 1 trip 0 (base gap 85, was 110: slower shells are paid for in fire rate); `-20` frames a mission and `-8` a trip, floor 40-71 frames (54 a minute per tank). Up to 5 tanks, 6 shells live | plausible, **not measured** |
| next level +50% enemies | tank cap +1 a mission, spawn gap -40 frames, shell gap -20, jet rest -30 | yes by tables |

**Jet pacing** (Paul's playtest, 2026-11-12; studio tuning, pending Paul's playtest). Paul's playtest of 2026-11-12: "the jets, when the player is picking up
captives and is on the ground, even on the level 1 difficulty, they are too quick to bomb the player on the ground and it seems
unfair. also, two jets come together and the player has trouble transitioning from bombing to missiles. game seems just a bit too
hard still." Rules (section 6 has the mechanics, section 7 the tables):

- **Ground grace.** A landed chopper (boarding) is not bombed: never on skill 1-2 (the jets overfly it); on skill 3 only after
  6 s landed without a break, skill 4 after 4 s, skill 5 after 3 s. After take-off a 2 s grace: no jet starts an attack run.
  GODMODE uses skill 3's numbers.
- **One jet at a time.** Skill 1-2, and skill 3 in missions 1-2: one jet out at a time, the next waits until the first has gone
  (this lowers the jets' frequency). Skill 3 in mission 3, and skill 4-5: pairs, but the second jet's attack run starts at least
  3 s after the first's. (Read as: "on skill 1-3 one jet; on 4-5 or in mission 3 pairs" with skill 1-2 never paired in mission 3,
  so that skill 1 stays the easiest: studio decision, pending Paul's playtest.)
- **A warning, then time to switch weapons.** Every jet is announced the moment it appears: its radar blip flashes white and a
  short two-beep alert plays (effect `jetwarn`, priority 3, on the effect channels 1/3 like the others). No attack run starts
  until 2 s after that (it appears 384 px off screen, 100 frames of flight from being whole on screen; **a jet from behind** 576 px off screen and 3 s, see "Jets from behind"), and the jet's flash (tell)
  is longer on the low skills (24 / 20 / 16 / 14 / 12). The flash may begin up to three quarters of its length before the whole jet is on
  screen (else a long tell leaves a jet from the front only about 12 frames to begin one); the missile or bomb still needs the whole jet on screen at its end.
- **Jet pacing, measured** (`tools/pace.py`, ghost mode, 2.4 min of play, 39-40 % of it landed; before = `main` 71e762b plus the
  instrumentation, after = this branch; skill 1 at trip 3, skill 3 at trip 1):

  | | attack runs a minute | jets on screen (mean, share of time) | landed, a jet flash or shot up | first attack after touching down | runs under 3 s after another |
  |---|---|---|---|---|---|
  | skill 3 before | 26.8 | 0.61, 46 % | 13.7 % | 9.3 s, 1.0 s | 48 of 64 |
  | skill 3 after | 9.2 | 0.26, 26 % | 8.0 % | 10.2 s, 6.1 s (6 s dwell) | 8 of 22 (one jet's follow-up shots; two jets never closer than 2.9 s) |
  | skill 1 before | 14.1 | 0.65, 55 % | 18.3 % | 13.4 s, 0.3 s | 22 of 34 |
  | skill 1 after | 3.3 | 0.24, 24 % | 0.0 % (never, by design) | none | 0 of 8 |

  The coordinator's target was about half of before (12-15 and 6-8 a minute). Two tuning passes reached 9.2 and 3.3: one jet at a time
  gives at most about 11 passes a minute (3.8 s of flight, 40-70 frames of rest), and skill 1's jets cannot attack the 40 % of the run
  spent landed. Per minute airborne skill 1 is about 5.5 and skill 3 about 15. Left for Paul's playtest to say if it is toothless.
- Original wording of the measurement setup: `tools/pacing1.agk`, `tools/pacing3.agk` and `tools/pace.py` (ghost mode: the difficulty's tables, an
  immortal chopper; three cycles of 24 s landed and about 18 s airborne at the first jets-on trip): see the table in "Jet pacing,
  measured" below. Not measured with a person: that is the playtest.

**Jets from behind and the last barracks** (Paul's playtest, 2026-11-12; studio tuning, pending Paul's playtest). Paul: "the jets still come in from
behind too quickly" and "on the last barracks, the far one, about to clear a level, the jets are brutal, even on difficulty level 1."

- **From behind, measured** (`tools/jetbehind.c`, ghost mode, a jet forced to appear behind a right-facing chopper; frames from its appearing). A jet comes
  from behind in 1 of 4 (`r & 3` in `jetsUpdate`), flying 4 px/frame. Before: 384 px lead, 100-frame warning. A **hovering** chopper was
  rammed after 130 frames (2.6 s) and, on skill 3-5, had a missile at 119; one that **stopped** after 1.2 s had a missile at 181-183; one that
  **turned round** to face it at 1.2 s had its first attack run at 103-120 and its missile at 132-140 (2.6-2.8 s), with 0.4 s to see it,
  decide and turn (a turn is 17 frames). A chopper cruising on at 3 px/frame is overtaken at 1 px/frame: first run after 383 frames,
  ram after 525 (skill 1-3), no problem. After: `JET_LEAD_BEHIND` 576 px and `JET_WARN_BEHIND` 150 frames (3 s) for a
  from-behind jet (from ahead stays 384 px and 100 frames). Hover: ram at 178 frames, no missile; stop at 1.2 s: first run at 207-213, missile 229-231;
  turn round at 1.2 s: first run at 150, missile at 166 or none, contact at 173; cruise: first run after 559-565. The blip and chirp are as
  before (the moment it appears, 576 px off screen: the radar holds it at the edge). Unit test `testJetFromBehindHasTime`: over skills 1, 3 and 5 and
  hover / cruise / stop / turn round, no attack run and no ram within 150 frames of a from-behind jet's appearing.
- **The last barracks, reproduced** (`tools/jetsim.c`: a bot flies whole trips on the real rules in ghost mode, base - barracks - land, open, board - base,
  nearest barracks first, 300 seeds; fast on the host, so the numbers are the bot's, not a person's: compare trips, not absolutes). **Cause, three parts:**
  (1) **Jets come by time in the air, and the far trip is the longest**: the nearest barracks is a 21 s trip, the far one 45 s; jets appear about one every 5 s of flight
  whatever the position (a jet rests only 40-103 frames between passes), so jets a trip rose with the trip: 4.6 / 7.5 / 10.5 (skill 3, mission 1), 4.0 / 9.0 / 13.5 / 17.9
  (skill 3, mission 3). No table or timer is indexed by barracks; position matters only through distance. (2) **A long straight cruise lines the jet up**: attack runs a
  minute in the air are 0.3-1 near the base and 2-4.6 over the far half of the map (a jet follows your height at 0.5 px/frame and shoots when level; short, busy
  hops never line it up). (3) **On skill 1 in mission 1 the first jet of the game arrives on the last trip**: `jetsFrom` is 3, so with the nearest
  barracks first the far one is the debut and the climax at once, 8.9 jets and 1.45 attack runs in that one trip (skill 1, mission 1: 0 / 0 / 0 / 8.9). Not the cause: the tanks
  (they grow by trip too, and are near the chopper 20-58 % of a trip, but the bot took at most 4.4 shell hits a minute and none at the far barracks on skill 1; not changed here), the mission timers (none), anti-stall (none), the time airborne (the same share per minute).
- **The fix: a jet budget per trip** (`s_pJetsTrip`, `logicJetsTripMax`, `g->jetsTrip`): at most 2 / 3 / 5 / 6 / 6 jets appear between one landing on the home pad and the next
  (skill 1-5; GODMODE 5 = normal), then none until the next trip. A budget, not a rest, so the first jets of a trip are as the fairness pass left them and a long
  flight stops adding. Each is about 1.4 x the early trip's own count (skill 3, mission 3: 4.0 early, 6 cap), so far / early is at most 1.5.
- **Before and after** (bot, 300 seeds each; trip 0 is the nearest barracks, trip 3 the far one; jets a trip / attack runs a trip):

  | | before: jets a trip | after | before: attack runs | after |
  |---|---|---|---|---|
  | skill 1, mission 1 | 0 / 0 / 0 / **8.9** | 0 / 0 / 0 / **2.0** | 0 / 0 / 0 / 1.45 | 0 / 0 / 0 / 0.41 |
  | skill 1, mission 3 | 0 / 4.8 / 7.2 / **9.8** | 0 / 2.0 / 2.0 / **2.0** | 0 / 0.09 / 0.81 / 1.49 | 0 / 0.09 / 0 / 0.37 |
  | skill 3, mission 1 | 0 / 4.6 / 7.5 / **10.5** | 0 / 4.1 / 4.9 / **4.9** | 0 / 0.11 / 0.81 / 1.35 | 0 / 0.39 / 0.09 / 0.62 |
  | skill 3, mission 3 | 4.0 / 9.0 / 13.5 / **17.9** | 4.1 / 4.8 / 4.6 / **4.4** | 0.28 / 0.63 / 1.28 / 2.44 | 0.26 / 0.28 / 0.12 / 0.66 |
  | skill 5, mission 3 | 4.7 / 9.5 / 14.5 / **19.7** | 4.7 / 5.7 / 5.7 / **5.5** | 1.18 / 0.52 / 1.79 / 2.75 | 1.14 / 0.24 / 0.02 / 0.85 |

  Far trip against the earliest trip that has jets: skill 3, mission 3 from 4.4 x to 1.07 x; skill 3, mission 1 from 2.3 x to 1.2 x; skill 1, mission 3 from 2.0 x to 1.0 x (skill 1, mission 1 has
  no early jets: the far trip is the debut, at 2 jets instead of 8.9). Skill 1 is the calmest at every trip (2 jets a trip, jets from trip + mission 3 as before). The
  budget is the part Paul's playtest should judge: it makes the far barracks a trip of the same size as the others, and the flight home after the budget is used up is clear of jets.
  `testJetTripBudget` (the budget is used up and no more, the pad refills it, skill 1 the smallest, GODMODE = normal).

**Length:** a bot-assisted trip to the nearest barracks and home takes 1452 frames (29 s,
`tests/rescue.agk`). Pure flight for four round trips is at least 12,160 px / 3 px a frame = 4053
frames (81 s); with unloading (10 frames a person) a clean mission is about 2 minutes (derived).

**Pacing for the full game (approved, not built).** The playbook's numbers come from vertical shooters; adapted here: threat
on screen mean 2-3 in a world's first mission, p90 6; **encounters** (a garrison, an event, a roaming spawn) reached 5-8 s apart in
flight on average, spawned by map position, not timer; a rest of 4-8 s after each cleared site and each sea or valley crossing,
at least one every 80 s; a set piece at about 50% with 5-7 s clear before it; +25% pressure a mission inside a world, with
a dip at the first mission of each world; enemy fire about 30 a minute in the first zone to about 70 a minute late (lower than
a shooter, the player is often landed); tell at least 12 frames, shots 1-1.5 px/frame; set-piece and boss anti-stall at 30-45 s
and the weak point open by 90 s. Not adopted: time to first threat 3-6 s (the quiet start stays, 8-14 s in world 1, 6-10 s later).
Tooling: `wavescript` and its pacing checker for set pieces and garrisons; a trip bot (as `tools/jetsim.c`) for the rest.

**Gap vs playbook:** the game has no pacing contract at all. There is no wave table to check, no
set piece, no checker run. Until it is measured, treat the enemy numbers in 6 and 7 as the spec and
do not call the pacing "tuned".

## 6. Enemies and bosses

| enemy | HP | movement | fire / threat | tell | score |
|---|---|---|---|---|---|
| tank | 2 (cannon 1 each; a bomb within 22 px kills) | spawns off screen (cam -40 or +screen +40), drives at the chopper 0.5 px/frame, stays between x 16 and 2536 | a shell when the chopper is low (skids y > 150) and within 200 px: aimed with the chopper's half velocity, error +- (mask+1)/2 px, 1.5 px/frame (24/16, was 2-4), life 140 frames; first shell 150 frames after spawning | stops, barrel up, flash blinks every 4 frames, 12-22 frames by skill (16 normal) | 50 |
| jet | 1 (cannon only) | from 384 px off screen (100 frames of flight from being whole on screen; 576 px and 150 frames when from behind), mostly ahead of where you fly (3 of 4), at most `s_pJetsTrip` (section 7) a trip, 4 px/frame, follows your height at 0.5 px/frame | **An attack run starts** when its flash (tell) begins; a missile follows only if the jet is **fully on screen**, you are airborne, 56-200 px ahead and within 14 px of its height; a bomb if you are landed within 24 px (also fully on screen). **Never before** its warning is 2 s old (`JET_WARN_FRAMES` 100), never within 2 s after a take-off (`JET_TAKEOFF_GRACE`), never at a landed chopper on skill 1-2 and not before the dwell time on 3-5 (section 7), on skill 1-3 not while another jet is out, and a second jet's run never within 3 s (`JET_PAIR_GAP` 150) of the first's. The gap between one jet's missiles is 40 frames with the tell inside it; a ram hurts you | **warned** (a flashing white radar blip, a two-beep alert, the jet's scream) the moment it appears, then a **flash** (nose and engine glow, blinking) for the tell, 12-24 frames by skill (section 7); aborted (no missile or bomb) if at the end of the tell the jet is not fully on screen, you have landed, climbed out of its height, are closer than 56 px, or (a bomb) have not been landed long enough | 100 |
| air mine | 1 (cannon only) | spawns off screen at y 54-117, homes at 0.5 px/frame in x and 0.25 in y when within 300 px, never below y 200 | contact | none (it is visible and slow) | 75 |
| barracks | 2 (cannon 1 each; a bomb within 30 px does 2) | static; releases 1 person per 8 frames after a 20-frame delay | none; roofs stop bombs and the chopper | burning frames | 25 |
| *missile truck* (approved, not built; world 1 M2 on) | 3 (cannon); a bomb kills | drives 0.4 px/frame on flat ground, stops to fire | a lobbed missile at your position when you are landed or below 30 px; 1.25 px/frame, flight 80-100 frames, blast radius 20 px; 150 frames reload | stops, rails rise, launcher flashes; **a ground marker blinks from launch**; 36 / 32 / 28 / 24 / 20 frames by skill | 75 |
| *AA gun site* (world 1 M3 on) | 3; a bomb kills | static | flak burst at your position when you are more than 24 px above the ground, within 260 px; gap 120 / 100 / 85 / 70 / 60 frames; 1 burst live (skill 1-3), 2 (4-5); radius 18 px; **cannot fire at a chopper below 24 px** | barrel swings, muzzle flash, a **ranging puff** at the aim point; 26 / 22 / 18 / 15 / 12 frames | 100 |
| *gunboat* (world 2 M4 on; *built, v1.13*) | 3 (cannon 1 each); a bomb within 30 px kills | 0.6 px/frame along its sea stretch, braced while it tells | a shell like a tank's (1.5 px/frame, aimed with the chopper's drift and the tank's aim error by skill), the tank's gap (85 on normal, less by mission and skill), only at a chopper that is **low (skids y > 150)**, 56-220 px away, with the **whole boat on screen**, landed only after the ground dwell (R1), not for 2 s after take-off (R2), one tell at a time 150 frames apart (R3); the chopper may have gone when the tell ends: then no shell | barrel rises and the lamp flashes, blinking tell 1 / tell 2; 22 / 18 / 16 / 14 / 12 frames (16 for GODMODE) | 100 |
| *patrol boat* (world 2 M4 on; *built, v1.13; armed from M5, v1.15*) | 2 (cannon 1 each); a bomb kills | 0.8 px/frame along its stretch, braced while it tells | **mission 4: none** (unarmed scenery and a target). **Missions 5 and 6: the gunboat's attack, weaker**: a shell like a gunboat's (same speed, aim error, range, dwell and one-tell-at-a-time rules; the bow gun is the muzzle, 19 px from its centre), a tell `PATROL_TELL_EXTRA` (4) frames longer and the gap to its next shell `PATROL_COOL_EXTRA` (30) frames longer than a gunboat's on the same skill; only at a chopper that is **low**, 56-220 px away, the **whole boat on screen**, landed only after the ground dwell (R1), not for 2 s after take-off (R2), one tell at a time with the gunboats (R3) | the bow gun swings up and the muzzle lamp lights (one frame a facing, held until the shot); 26 / 22 / 20 / 18 / 16 frames by skill (20 for GODMODE) | 50 |
| *radar site* (world 2 M5 on; *built, v1.20 slice A*) | 4 (cannon 1 each); a bomb within 30 px kills | static (island), box 34 x 38 on the ground | no shot, no tell: it never attacks. While alive, its 1200 px coverage zone (cut at the map's left edge and at x 3800; red on the HUD radar's ground line and on the card's strip map) is where jets may START; destroying it ends jets there for the mission; a jet already in the air flies on. In a mission with sites, outside every live zone no jet starts (mission 4 and world 1 have none and keep today's rule). The per-trip jet budget stays the cap. Sites: mission 5 x 1608 and 3416, mission 6 those and 440 (SPEC 11, "World 2, slice 2") | the dish turns (4 frames, 8 pictures each) | 150 |
| *searchlight tower* (world 4 M10 on) | 4 | beam sweeps in 90 frames | the beam must rest on you; then a flare, then nearby AA and guns fire a volley of 2-3 shots at your lit position, each with its own tell and marker | the beam, the chopper flashing, the flare 12 frames later; beam dwell 60 / 50 / 40 / 34 / 28 frames | 100 |
| *enemy helicopter* (world 3 M9 on) | 4 (cannon 1 each; a bomb 3) | follows your height at 0.6 px/frame, 3 px/frame horizontal, keeps 80-160 px away, never within 56 | a burst of 3 shots at 1.5 px/frame, 40-frame gap between bursts; 1 helicopter at a time on skill 1-3 | nose swings to you, nose and rotor glow blinks; 24 / 20 / 16 / 14 / 12 frames | 200 |
| *destroyer* (world 2 M6 set piece; *built, v1.24 slice E*) | two turrets of 6 HP, 4 AA (no HP, air only) | station-keeping in the strait (one facing, bow left) | turret shells (shared ground-threat rules); flak above y 212; a barrage at 40 s, then every 30 s; the turrets open at 90 s | turret turns and flashes; 28 / 24 / 20 / 18 / 16 frames; AA 26 / 22 / 18 / 15 / 12; barrage 30 | 400 (150 + 150 + 100) |
| *gunship* (world 4 M12 finale) | 24 (cannon); a bomb 4; core exposed below 50% | strafes the roof line, always reachable | a 5-shot arc, a marked rocket volley, calls the AA | big nose flash, rocket marker; 30 / 26 / 22 / 18 / 16 frames | 1000 |

- **Jets in world 2** (v1.16; Paul's playtest, 2026-11-14: mission 4 at skill 3, "nobody firing at me, not enough things to dodge,
  no airplanes"; studio tuning, pending Paul's playtest; the numbers are the studio's proposal, flagged in "Open questions" 15). World 1's jets, with
  the same fairness rules and the same code (`jetsUpdate`), come to world 2, scaled by mission and skill so that the low skills stay gentle:
  - **When** (`s_pW2JetsFrom`, `s_pW2JetsTrip` in `logic.c`; a *trip* is one delivery home, `g->trip`): the trip a mission's jets begin on, and the
    most jets that may appear between one landing on the base pad and the next (the budget, as world 1's `s_pJetsTrip`; 255 = none at that skill):

    | | skill 1 | skill 2 | skill 3 (and GODMODE) | skill 4 | skill 5 |
    |---|---|---|---|---|---|
    | mission 4, Reef Run: from trip / jets a trip | none | none | 0 / **3** | 0 / 4 | 0 / 5 |
    | mission 5, Trade Winds | none | 2 / 2 | 0 / 4 | 0 / 5 | 0 / 6 |
    | mission 6, Typhoon Strait | 3 / 1 | 1 / 3 | 0 / 5 | 0 / 6 | 0 / 6 |

    So mission 4 at skill 3, Paul's playtest, has jets from its first trip, 3 a trip (decided by the coordinator on Paul's behalf, 2026-11-17: the first trip must already have
    something to dodge; it was "from the second trip" in v1.16); skill 1-2 never see one in mission 4 and skill 1 none in mission 5. Budgets never fall with the skill or the mission,
    and a jet never begins later on a higher skill (`testW2JetsOnlyFromTheAllowedSkillAndMission`; skill 4 in mission 4 moved from trip 1 to trip 0 to stay in step with skill 3).
  - **A late first jet:** in world 2 a mission's first jet comes after `W2_JET_FIRST` (500 frames, 10 s) of flying left of `W2_JET_SAFE_X` (world 1: 100 frames), then its 2 s warning, so the
    first trip has its quiet take-off and the pads and water first and then something to dodge; the take-off grace, the ground grace and the warning stay as they are
    (`testW2FirstTripJetComesLate`: the first jet is announced between frame 500 and 900 of a hover in the open, on every mission and skill that has jets from trip 0, and the budget is used up in that trip).
  - **How many at once:** the world 1 tables (`s_pJetsMax`, `s_pJetsMaxM3`): one jet out at a time on skill 1-3 and pairs on skill 4-5 in missions 4 and 5, pairs from
    skill 3 (and GODMODE) up in mission 6 (it takes world 1's mission 3 row); the second jet's attack run at least `JET_PAIR_GAP` (3 s) after the first's.
  - **Warning, tell, attack:** exactly world 1's (section 5, "Jet pacing"): a jet appears `JET_LEAD` (384 px) off screen ahead (576 px, `JET_WARN_BEHIND` 150 frames,
    when 1 in 4 comes from behind), its radar blip flashes and the two-beep alert plays at once, no attack run until `JET_WARN_FRAMES` (100) frames after,
    then the nose-and-engine flash for `s_pJetTell` (24 / 20 / 16 / 14 / 12 frames by skill; 16 for GODMODE), and a missile only if the whole jet is on screen and
    the chopper is airborne, 56-200 px ahead and within 14 px of its height; a bomb only on a landed chopper under it after the ground dwell.
  - **Fairness (R1, R2, R3):** never at a landed chopper on skill 1-2 and not before the dwell on 3-5 (6 s / 4 s / 3 s; `s_pLandDwell`, the table the boats share), none
    starts an attack run in the 2 s after a take-off (`JET_TAKEOFF_GRACE`), and **one attack at a time across jets and boats**: a jet's tell holds a boat's off and a
    boat's tell a jet's, for `BOAT_ATTACK_GAP` (3 s) (the boats' `g->atkWait`, the jet marks it `ATK_JET`; world 1 has no boats and does not use it).
  - **Where:** while the chopper is left of `W2_JET_SAFE_X` (3800: the base island's approach, 336 px before its pad), so none appears in the intro, while the chopper sits at the base or
    on its way in; jets already in the air when it passes that x stay. They fly the whole map over sea and islands at the chopper's height (0.5 px/frame
    follow, clamped to the play area), so a hovering chopper over a pad is as visible a target as over the water; a bomb falls on a landed chopper (a pad is the only place it lands).
    There are no radar sites yet: when the radar site (mission 5 on) is built, its coverage zone limits where jets may appear (row above) and this budget stays the cap.
  - **Scoring and HUD:** a jet is shot down by the cannon (1 HP; a bomb on its way down hits one too) for 100, as in world 1. Its blip is on the HUD radar's row 1, white and double-width
    while it flashes its warning (the radar there already carries the boats on row 4). **The mission card's brief** says "AND JETS" where jets can appear in that mission at the skill in force (`logicJetsPossible`, `logicBrief`; decided 2026-11-17 so the card is honest, shown with the skill in force at the mission start):
    mission 4 `PATROL BOATS, GUNBOATS AND JETS` (otherwise `PATROL BOATS AND GUNBOATS`), mission 5 `GUNBOATS AND JETS GUARD THE LANES` (`GUNBOATS GUARD THE SEA LANES`), mission 6
    `GUNBOATS AND JETS HOLD THE STRAIT` (`GUNBOATS HOLD THE STRAIT`): one line, at most 33 of the card's 40 columns, no chip (a string in the program). So on skill 1-2 in mission 4 and
    skill 1 in mission 5 the line is unchanged; elsewhere it names jets even when the mission's first trip has none (mission 5 at skill 2, mission 6 at skill 1-2 begin on a later trip)
    (`testW2BriefSaysJetsExactlyWhenTheyCanAppear`).
  - **Art:** world 1's jet (`art/jet.txt`, 32 x 12, 4 frames, PF1 pens 1-7: the pens are the same in both worlds) is a copy in world 2's set (`BOB_W2_JET`, `[w2_jet]` in
    `world2_art.toml`); no recolour was needed: it reads against every mission's sky and sea. Chip: +1,152 bytes (section 11).
- **Tell units:** tanks and jets, section 7 table. A unit test (`testNoShellWithoutTell`) and a
  scenario (`tests/tell.agk`: no `AGK sfx tankfire` without a `tank tell` before it) enforce it for
  every shell; `testNoMissileWithoutTell` does the same for every jet missile (decided by Paul, 2026-11-11).
- **Shell and missile speed** (decided by Paul, 2026-11-11): shells 1.5 px/frame on the larger axis (a slanted shot up to
  2.1 on the diagonal; was 2-4), the jet missile 2.5 px/frame (was 5). The playbook asks 1-1.5.
  Because slower shots are easier to dodge, the difficulty is paid back in fire timing, not speed:
  the tank's base shell gap is 85 frames (was 110) and the jet's gap between missiles 40 including its tell (was 50). **Not
  measured** with a person; a tuning ticket if it plays too hard or too soft.
- **No fire from off screen, no point-blank:** a tank fires only inside 200 px and low; a jet fires
  only while fully on screen (`jetFullyOnScreen`, its 32 px box inside the screen, at the start
  and at the end of its tell, with 4 px a frame allowed for in the missile's room; unit-tested, `testJetNeverFiresOffScreen`), 18-40 on-screen frames
  in, with 56 px of room. (Before, "ahead < 200 px" could place a jet up to ~40 px beyond the screen
  edge once it had been seen, `logic.c:1107` at 17ece43.)
- **Sight no longer than weapon range:** tanks drive at the chopper from any distance but shoot
  only inside 200 px; mines see 300 px and have no weapon.
**Rules for every weapon that can hit a landed or low chopper (approved, not built; they join section 5's jet rules and remove none):**
- **R1 shared ground grace:** the jet table is shared by jets, trucks, gunboats and garrison guns: landed this long before it may be targeted: never (skill 1), never (2), 6 s (3), 4 s (4), 3 s (5); GODMODE uses skill 3. (Tanks keep their shipped behaviour.)
- **R2 take-off grace:** 2 s after lift-off no new landed-or-low attack starts.
- **R3 one attack at a time:** a global token across jets, trucks and gunboats: one attack on a landed or hovering chopper at a time on skill 1-3, two on skill 4-5, at least 3 s apart.
- **R4 the tell:** 12 frames or more on every skill, longer for lethal weapons (the tables in this section); a unit test per weapon: no shot, lob, flak or rocket without its tell.
- **R5 the impact is marked:** a truck's missile has a blinking ground marker from launch; flak shows a ranging puff before it bursts.
- **R6 slow weapons:** ground-launched lobs 1.25 px/frame (flight 80-100 frames); shells 1.5; the jet missile 2.5 after its long tell.
- **R7** not from off screen, not point-blank (56 px). **R8** sight no longer than weapon range. **R9** terrain is not a weapon.
- **Garrisons:** each barracks and winch site has 1-3 placed units within about 300 px, visible from afar, fixed. Clearing them all is a **zone clear** (+100 points and a medal); roaming spawns then stay 400 px away while you are landed there. If you land without clearing, R1 applies: on skill 1-2 the garrison cannot attack you while landed, but still attacks you in the air; on skill 3-5 it starts after the dwell time.
- **A landed chopper:** the AA gun cannot hit it (it cannot depress below 24 px: the counterplay); the truck lobs after the dwell, you lift off in time because the marker shows from frame 1.

- **Path scripts:** none. Movement is per-unit code in `logic.c` (no `wavescript`).
- **Bosses and set pieces** (approved, not built): world 1 M3 the border convoy; world 2 M6 the strait destroyer; world 3 M9
  the summit duel; world 4 M10 the lit gauntlet and M12 the gunship. Each has anti-stall escalation at 30-45 s and its weak point
  open by 90 s, a 5-7 s quiet before it, and drops a reward (a repair crate, a medal). *Shipped:* none; the ramp is the trips.
  Terrain, pads, winch and wind are in section 4.

## 7. Difficulty

Ctrl+L then a key, within two seconds; it stays until changed. Shown at the right of the score
bar. Tables in `logic.c` (`s_p*[DIFFICULTY_MAX + 1]`). Index 0 is GODMODE and **equals index 3 in
every table** (decided by Paul, 2026-11-11; before, its jets used the easiest lead 255 px and delay 40). A unit test
(`testGodmodeTablesEqualNormal`) walks every per-difficulty table (the registry `logicDiffTables`)
and fails on any difference.

| | 1 easiest | 2 easy | **3 normal** | 4 hard | 5 hardest |
|---|---|---|---|---|---|
| tanks at once (`1 + trip + mission +`) | -2 (was -1) | -1 | 0 | +1 | +2 |
| shell gap (frames, `85 - 20*mission - 8*trip +`, plus 0-31) | +90, floor 75 (was +60, 60) | +30, floor 50 | 0, floor 40 | -15, floor 32 | -30, floor 26 |
| aim error (px, +-) | 32 | 32 | 16 | 8 | 4 |
| tank tell (frames) | 22 | 18 | 16 | 14 | 12 |
| jets from (trip + mission >=) | 3 | 2 | 1 | 1 | 0 |
| mines from | 4 | 3 | 2 | 1 | 1 |
| spawn gap (`220 - 40*mission +`; every skill floored at 60) | +120 | +60 | 0 | -40 | -70 |
| jet rest between passes (`20 - 30*mission +` with one jet at a time, `160 - 30*mission +` with pairs; floored at 40; plus 0-63 frames) | +100 (was +80) | +60 (was +40) | 0 | -30 | -50 |
| jet starts this far off screen (px) | 384 on every skill (it was 255 / 220 / 180 / 150 / 130) |||||
| jet on screen before its first shot | replaced by the 2 s warning (100 frames from appearing) on every skill (was 40 / 30 / 24 / 20 / 18 frames) |||||
| jet tell, the flash before a missile or bomb (frames; was 22 / 18 / 16 / 14 / 12; its own table now, the tank's is unchanged) | 24 | 20 | 16 | 14 | 12 |
| landed this long before a jet may bomb the chopper | never | never | 6 s (300 frames) | 4 s (200) | 3 s (150) |
| jets out at once (missions 1-2 / mission 3) | 1 / 1 | 1 / 1 | 1 / 2 | 2 / 2 | 2 / 2 |
| jets that may appear in one trip (base pad to base pad; Paul's playtest, 2026-11-12, section 5) | 2 | 3 | 5 | 6 | 6 |
| a jet from behind: lead (px) and warning (frames) | 576, 150 on every skill (from ahead 384, 100) |||||
| **world 2** jets: from trip / jets a trip, mission 4 (v1.16, section 6, "Jets in world 2"; v1.17: skill 3-4 from trip 0) | none | none | 0 / 3 | 0 / 4 | 0 / 5 |
| mission 5 | none | 2 / 2 | 0 / 4 | 0 / 5 | 0 / 6 |
| mission 6 | 3 / 1 | 1 / 3 | 0 / 5 | 0 / 6 | 0 / 6 |

- **Jet fairness** (Paul's playtest, 2026-11-12; studio tuning, pending Paul's playtest): the jet rows above, and section 5's rules. Also by the way, a jet's cool-down was
  8 bits and wrapped for skill 1's rest of 240-303 frames (it was often 0-47 instead); it is 16 bits now. `testNoBombOnLandedChopper`,
  `testTakeoffGrace`, `testOneJetAtATime`, `testPairOffset`, `testWarningBeforeAttack`, `testJetTellTable` and `testSkillOneEasier`
  hold the rules.
- **Never changes:** the battlefield, barracks positions and hit points, people, cabin 16, 3 lives (refilled per world from v1.5),
  the chopper's handling and hitbox, every tell existing, the second hit's death (the first only damages).
- **The ramp:** within a mission by trip (tanks +1, shell gap -8, jets after the first trip, mines
  after the second); across missions by mission (tanks +1, spawn gap -40, shell gap -20, jet rest -30,
  quiet start 700 / 550 / 400 frames).
- **Hero device: damage** (decided by Paul, 2026-11-11, section 3): the first hit costs smoke, 20 % speed and the rest
  of the trip until the pad, not the cabin; 2 s of blinking invulnerability follow. No shield,
  no smart bomb, no extra lives by score, no power-ups.
- **Respawn:** in place at the pad, landed, after a crash (70 frames) and a 150-frame LOST screen. Lives: *shipped* 3 for the whole game; *approved, not built (decided by Paul, v1.5):* **lives refill to 3 at the start of each world, and there is a continue** (a save at each world card: world, mission, lives, merit, upgrades). In a world, lives are not refilled between missions.
  Enemy shots, jets and mines are cleared; jets cool 150 frames; tanks stay. The camera pans back.
  (Shipped: lives are for the whole game; see the bullet head for v1.5.) People still free stay
  free; open barracks stay open. *Shipped:* no checkpoints and no continue: game over goes to the hall of
  fame, then the title (v1.5 adds the world-card save, section 4.3).
- **Exploit rules (read from the code, none unit-tested):**
  - The base is safe: no tank spawns while the chopper is at x 2760 or more, tanks cannot pass
    x 2536, and a tank shoots only within 200 px, so the pad (x 2800+) cannot be shot.
  - Flying high is safe from tanks (they need skids y > 150), but not from jets and mines.
  - **Closed** (decided by Paul, 2026-11-11): tanks respawn on a timer while you are left of x 2760, and used to pay 50
    points each without end. Now only the first `TANK_QUOTA` (10) tank kills of a mission score
    (`tankKills`, reset at each mission start, not at a respawn; cannon and bomb alike); later tanks
    still die and still threaten, for 0. At the quota the HUD's left slot reads QUOTA 10 for 200
    frames. 10 is about what a fair mission kills (about 2-3 a trip over four trips; derived, not
    measured). **Open:** mines still pay 75 each, endlessly (3 at once, a 1 in 2 roll per spawn): a
    smaller loop, not closed here.
- **Testing aids:** ghost (Ctrl+L, G: nothing destroys the chopper at any difficulty, for the pacing runs), Ctrl+L N (the next trip's
  schedule), GODMODE (key 0: plays like normal, nothing damages or destroys the chopper, no
  hi-score), Ctrl+L 1-5, the serial heartbeat
  (`state`, `x`, `landed`, `aboard`, `saved`, `trip`, `lives`), and the scenario checkpoints
  `boarding` and `rescued`.

**Difficulty for the full game (approved, not built).** Skills 1-5 keep their meaning and their tables; new weapons use the same
indices.

| | 1 | 2 | **3** | 4 | 5 |
|---|---|---|---|---|---|
| missile truck tell (frames) | 36 | 32 | 28 | 24 | 20 |
| AA flak ranging puff (frames) | 26 | 22 | 18 | 15 | 12 |
| gunboat tell | 22 | 18 | 16 | 14 | 12 |
| enemy helicopter tell | 24 | 20 | 16 | 14 | 12 |
| destroyer turret tell | 28 | 24 | 20 | 18 | 16 |
| gunship tell | 30 | 26 | 22 | 18 | 16 |
| searchlight beam dwell | 60 | 50 | 40 | 34 | 28 |
| AA gap between bursts (frames) | 120 | 100 | 85 | 70 | 60 |
| pad width (px) | 96 | 80 | 64 | 56 | 48 |
| timed rescue (s) | 120 | 105 | 90 | 75 | 60 |
| wind gusts | none | not near barracks | not near barracks | yes | yes |
| landed-chopper attacks at once | 1 | 1 | 1 | 2 | 2 |

All values are studio defaults, revisit at a playtest gate. Within a world the pressure rises about +25% a mission; the first
mission of a world dips (section 4's index). Zone-clear bonus 100; the tank quota of 10 stays, and trucks, AA guns and boats pay
for their first 6 kills a mission only (studio default).

## 8. Art direction / style guide

The approved direction is `~/art-pilot/first/STYLE.md` (sections 1-10, pilot approved on mock-ups
2026-11-11) and its `NOTES.md`. **Landed** on `main` in 567e6c5/065a44d (2026-11-11): the pilot
sprites, seamless hazed parallax bands (the sky gradient now runs to line 195), pointed summits
(`art/tools/make_mountain_caps.py`: the first opaque row of the mountain band is 5 px, was 57),
and the title's hazed mountain strip (`art/tools/make_title_mtn.py`, 320x34, 8 KB chip). Paul
approved the result on 2026-11-11. `art/tools/draw.py` now only writes the palettes. Still open:
whether a copy of STYLE.md joins the repo as `docs/STYLE.md` (open question 6).

**Look:** a painted dusk diorama: hazy, layered landscape bands behind a crisp, hard-outlined
foreground cast. One sun, top left: slopes, roofs, fuselages and tanks lit from the upper left,
shadows to the bottom right. Chunky 2+ pixel clusters, no single-pixel noise inside shapes, ordered
(Bayer) dither only for gradients and smoke, a black outline on everything that moves; bands have
no outline.

**Palette (OCS 12-bit, dual playfield: PF1 colours 0-7, PF2 9-15, sprites 17-31)**

| slots | use |
|---|---|
| 0 | the sky: COLOR00, a copper gradient per line (172 lines, 24-195), line-dithered on OCS; the HUD panel per line |
| 1 | 0x111 outline, darkest shadow, HUD drop shadow |
| 2-7 | 0x564 olive drab (enemy paint, roofs), 0x998 stone, 0xFEC cream white (lit edges, skin), 0xD42 red (fire, open-barracks marker), 0xFC3 yellow, 0x36B blue (hostages, closed-barracks marker). Locked for every BOB and the HUD |
| 17-27 | the chopper, attached sprites on channels 0-3: 111 445 778 AAB EEE D22 811 38D BEF F70 FE4 |
| 25-27 (shared pair) | the weather on sprite channels 4-5 (pale blue, orange, yellow) |
| 29-31 | sky wisps or stars on sprite channel 6, per mission (A45 E86 FCA / 335 99B FFF / DA9 FDB FFE) |
| 9-15 | the parallax bands, reloaded by the copper per band and per mission. Each band is drawn in indices 1-7 dark to light so one bitmap serves all three palettes. The plain uses no new slots: its far strip is in the mountains' palette, its floor in the land palette |
| 0 on lines 180-198 | the plain's ground under the floor: a line-dithered gradient per mission from H (the sky's own colour at line 180, the haze) to C (land pen 6); C from line 199 down, so the hills stand on the plain's colour, not the sky's |

Band palettes (7 colours, dark to light): clouds dusk 312 423 534 745 A55 D86 FB8, night 011 112 123
234 346 68A 9BD, dawn 245 356 568 89A CAA FCB FEE; mountains dusk 413 524 635 746 857 A68 C9A, night
012 123 234 345 457 79A BDE, dawn 546 657 768 879 98A BAB EDD; hills and ground dusk 310 521 742 963
B84 DA6 EC8, night 010 121 232 343 354 576 798, dawn 131 242 363 585 9A6 CC8 EEB (`logic.c:45-62`).
Sky: dusk 214 to E75, night 001 to 235, dawn 237 to FB8.
**AGA:** the sky is 24-bit; bands and BOBs stay 12-bit; the title logo is 224 colours.

**Seamless bands (the user's rule: a band boundary is never visible).** The copper switches PF2's
bitplane pointers at lines 72, 112, 120, 196/197 and 224. Both sides of every switch show only the
sky (transparent PF2 over the unbroken COLOR00 gradient) or **C**, the land palette's pen 6 (0xDA6
dusk, 0x576 night, 0xCC8 dawn), used by the hills and the ground. Mountain bases haze into the sky
over 12 rows, cloud undersides over 10, hill bases dither into C over 7 rows; each silhouette stays
inside its band with at least 2 transparent rows of margin; crest heights vary (no flat run over
about 24 px). `parallax_check.py` (the pilot) asserts every pixel on each boundary line pair is the
line's sky colour or C at 12 camera offsets for each mission: last run PASS. On AGA the quarter-pixel
shift only moves pixels already sky or C, so it cannot open a seam. **There are no horizontal biome
transitions:** the border is the fence and the ground band is the same everywhere.

**The plain: a perspective floor between the mountains and the hills** (decided by Paul, 2026-11-12).
The band of flat sky colour between the mountains' foot and the hills (lines 192-198 solid, and the sky
between the hill crests down to 218) read as too solid and showed the banding. In its place, a plain:
scrub and flats, distant mesas, a dry lake or riverbed, a road or rail line.
- **Far strip** (lines 170-179, 10 rows): the mountains' foot fading into haze, with small mesas. It is
  the bottom of the mountains band (the same bitmap rows, speed / 4, palette, AGA quarter pixels), so
  anything taller than a line may stand here without shearing.
- **Floor** (lines 180-198, 19 lines): every line scrolls at its own speed, rising linearly down the
  screen (speed is proportional to 1/z, and 1/z is linear in screen y on a flat plain): line 180 at
  the mountains' camera / 4, line 198 at the hills' camera / 2, `(18 + j) / 72` of the camera for
  floor line j. Row j loops every `8 (18 + j)` px (144-288), so every row repeats after the same 576 px
  of camera travel and a flat feature drawn in perspective stays one feature. Only flat, one-line-high
  or perspective-drawn features go here; anything taller shears.
- **Seams:** floor row 0 and row 18 are transparent (the haze at the far edge, C at the near one); the
  far strip's last two rows dither into haze. The full art contract (sizes, pens, rules, files) is
  `docs/plain-spec.md`.
- **Hills:** they start at their row 2 (rows 0-1 were empty) at line 199; their transparent pixels now
  show C (the plain's near colour) instead of the sky. Optional for the art pass: near-plain texture
  baked into the hills' empty pixels, which scroll at / 2, the floor's near speed.

**Animation** (`logic.h`, art pilot section 6): chopper 8 poses (+ slight and full lean, front view) x 2 rotor phases, mirrored for
left; person 8 frames (stand, 2 run right, 2 run left, 2 wave, down); tank 10 (2 each way, 2 fire,
2 aim, 2 flash); jet 2; barracks 4; explosion 5; mine 2; shadow 4 sizes x 2 dither phases; flag 2.
Rule: one drawn frame per 4-6 px of travel, held at least 2 game frames.

**Sizes** (`logic.c:14-31`): hangar 64x40, fence 16x32, barracks 48x28, tank 32x14, person 16x12,
jet 32x12, mine 16x12, shot 16x3, bomb 16x6, shell 16x4, explosion 32x32, flag 16x24, shadow 32x4.

**Sources (honest list)**
- 1.0 art: scripts only, `art/tools/draw.py` (our own drawing code), logos from the user's source
  pictures (`art/src/*.png`). No other games' art.
- Approved pilot (**landed** 2026-11-11): Retro Diffusion (`rd_plus__environment` + `tile_x` for the bands,
  `rd_pro__default` with our own chopper as the reference, `rd_animation__vfx` for the explosion,
  `rd_plus__low_res` as a rough for the tank), then locked to the exact palette slots, orphans
  removed, mirrored where it lit from the right, hand-finished and outlined. 19 calls, $1.72 of a
  $2.27 cap, OpenAI/Gemini none (`NOTES.md` generation log). The barracks, jet, hostage and turn
  views failed in Retro Diffusion and are hand-authored.
- **Sign-off:** the user approved the pilot on 2026-11-11.

## 9. Audio

**Channel policy** (`sound/sound.toml`, `main.c:24`, `main.c:1664-1769`). Paula plays 0 and 3 left,
1 and 2 right.

| channel | in play | title, card, hall of fame, jingles |
|---|---|---|
| 2 | the rotor loop, always (a 4800-byte looped blade thump, v4: stored at twice the rate, so Paula's period is half the logic's, 296 = 12 kHz at hover) | silent |
| 0, 1, 3 | effects: `sfx_channels = [1, 3]`; **no music in play** | music |

- Music plays on 0, 1, 3 only (the player's mask excludes 2). Effects borrow 1 and 3.
- **Rotor channel claim (v1.42, Paul's playtest of the integration build, 2026-11-24: "after dropping off the first set of passengers the
  rescuees-entering-the-HQ sound persists, a high-pitched sound, and replaces the low Huey chop-chop; it never returns for the rest of the game").**
  *Cause, found in ACE's `ptplayerSfxPlay` (automatic channel choice, which `soundPlay` uses for every effect):* `sfx_channels = [1, 3]` and
  `ptplayerSetMusicChannelMask(0x5)` only steer it while a song's silence counts are fresh. In play there is no song (`musicFor` stops it at lift-off), the counts
  are stale from the title theme (channels 1 and 3 positive, 0 and 2 zero), and when **both effect channels are busy and the new effect is not of higher priority than
  either** the choice falls to the last idle channel with the best count: channel **2**. Two `saved` effects (11 frames each, 6 apart) plus a `land`,
  `board`, `boom` or cannon shot in the same stretch is enough, which is why it came "sometimes", at a drop-off. That effect starts on the rotor's channel (new
  pointer, length and period) and when it ends ptplayer leaves the channel on its idle loop (the effect's first words); the game only ever wrote the
  period and volume of channel 2 after boot, so the rotor's wave was never put back, and `rotorUpdate`'s volume made whatever was there audible: the 530/795 Hz
  "saved" arpeggio looping for the rest of the game. (The v4 note below, "nothing steals the rotor's channel", was measured with trips in which
  two effects never overlapped a third; it was true of those runs only.)
  *Fix:* the rotor is now also **claimed in ptplayer**: `rotorCreate` plays the loop as a looped effect of the highest priority on channel 2
  (`ptplayerSfxPlayLooped`, volume 0; the wave has its idle word first, 4,802 bytes of chip, +2), so the automatic choice never picks it (a busy channel is
  skipped, and no priority beats a looped one), and `musicFor` claims it again after `soundMusicStop` (`ptplayerStop` frees every channel's claim). `rotorUpdate`
  still writes only period and volume. Sound, pitch and every rotor number are unchanged. Channel 0 stays an idle effect channel in play, as before.
  *Proof:* `tests/hqsound.agk` (debug key Ctrl+L, J: three `saved` in one picture, an idle rotor) with `sound/tools/check_rotor_back.py` on its recording
  (the harness's `expect-sound` is not enough: the stuck effect is audible too). Red on the build before: 36-39 % of the power above 1 kHz and 0-2 % in
  the rotor's 30-150 Hz body after the burst, 6 of 6 windows; fixed: 1-7 % and 88-99 %, 0 of 6.
- **Rotor, v2 (Paul's playtest, 2026-11-12; studio tuning, pending Paul's playtest):** "especially when cruising, still too annoying
  and irritating; a low, satisfying chopper thump, like an arcade Huey." Cruise and top speed were the problem (8.4 thumps a second at
  top speed, volume up to 56), so: the thump rate is capped at **6.5 a second flat out** (period 455;
  was 351: 8.4) and rises 45/16 (2.8) of a period unit per 1/16 px of speed (shifts: a divide would pull in the 68000 maths library) (5.6 a second at 1.5 px/frame, 5.9 at 2, 6.5 at 3; was 5 per
  unit), climbing still 4 per unit but never below 455; the pitch follows the rate on Paula, so it now rises 30 % hover to top speed
  (was 68 %). The **volume stays near the hover level**: 40 plus speed * 11 / 128 (44 flat out, was speed/3: 56), climbing +3. The loop has more low body and
  a softer crack: the 55 Hz resonator is kicked harder (1500, was 1100) and rings 85 ms (was 70), the 230 Hz one is softer (2000, was
  2800), the slap is a quarter less (strength 96/84/92/78, was 128/112/122/104); energy 82 % at 40-100 Hz (was 65 %), 12 % at 100-250 Hz (was
  26 %). The take-off spin-up (3 less per frame for 100 frames, up to 300, and +10 volume) is unchanged. Unit tests
  `testRotorRateFollowsSpeedAndClimb` (6-6.5 flat out, 5.5-6 at cruise, no more than 6.5 climbing flat out, volume at most hover + 5). Previews:
  `sound-preview/rotor-v2/` (hover, cruise, full, take-off; `v1-previous-*` is the 2026-11-12 morning version).
- **Rotor v4 (Paul's playtest, 2026-11-14, WinUAE: "the rotor sound in flight is still really bad: too tinny or harsh in flight; it sounds
  like an alarm bell - it should be a low thump that is huey-like and satisfying, chop-chop-chop, and slight pitch / tempo adjustments for
  different states. I liked the v3 sounds, it seemed like I was not hearing them"; branch `rotor-sound`, pending Paul's ears).**
  *What he heard, measured.* The game was played in WinUAE with Paul's own `first.uae` settings (no sound keys: defaults) from his
  `first.adf` of 2026-11-14 15:47, with real key events and the default playback device recorded (WASAPI loopback; the windows were named
  `RRDBG-rotor-*`), through a scripted flight (idle, lift-off, hover, cruise, climb, descend, cannon) and a scripted whole rescue; and in
  vAmiga (`agk run -f sound/capture/rotorcap.agk`, `rotorcapw2.agk` for world 2, `tests/rescue.agk`; WinUAE: `sound/tools/winuae_capture.py`). Results:
  - **v3 is what plays.** Period and volume in the serial lines are the unit-tested numbers (hover 591/40 = 5.0 thumps a second, cruise 6.2,
    climb 6.1, idle 3.4, loaded and damaged lower), the thump rate measured in the recordings agrees (5.0 / 6.2 / 6.2, idle 3.5), and the waveform
    of one blade pass in WinUAE is the synthesised loop through a sample-and-hold. The A500 profile, world 2 (a floppy load first) and
    the title music on or off make no difference: **music is off during flight** (`musicFor` stops it at lift-off), so there is nothing to
    mix with.
  - **Nothing steals the rotor's channel.** `ptplayerSetMusicChannelMask(0x5)` keeps effects on 1 and 3 and `ptplayerSetChannelsForPlayer(0xB)`
    keeps the player off 2; across a whole rescue in WinUAE (16 boards, 16 saves, cannon, barracks) the 5-a-second comb never drops out, restarts
    or changes channel; `ptplayerStop` leaves 2 alone. (Checked because the loop is started once, at boot, outside ACE's DMA bookkeeping.)
  - **What is wrong with v3 in the player's ears** (A-weighted, IEC 61672, as shares of the total, rotor channel, real WinUAE play):
    the loop's slap and mid band count for 27-36 % at 250 Hz-1 kHz and about 8 % at 1-3 kHz in cruise, climb and hover: "the crack", not
    the thump, is most of what the ear gets (the 40-120 Hz body is 84 % of the *power* but weighs almost nothing in A, and a laptop speaker
    plays none of it). On top, Paula's sample-and-hold has **no filter in WinUAE** and v3 stores the loop at 6.0 kHz at hover (period 591;
    4.2 kHz idling, 7.8 flat out), so its sampling-rate lines (5.9-6.1 kHz hovering) are bright lines in the spectrogram that **glide** with
    every speed change (10 kHz to 4 kHz through the spin-up, 5.7-8 kHz in cruise and climb), stand steady at idle (4.2 and 8.4 kHz) and wobble
    with the damaged pitch: 19 dB over their surroundings in the vAmiga hover. A gliding whistle in the keenest part of hearing over a
    5-a-second thump is what an alarm sounds like. (vAmiga and the v3 preview WAVs have the same lines; the preview WAVs are mono and have
    no effects, which may be why they sounded right: not established.)
  - **Effects, not the rotor, are the other alarm-like thing in the recordings** and were left alone (a design call, below): `board` (square
    880/1320 Hz, one a person, up to 16 in a row), `saved` (a pulse25 arpeggio 1047-1568 Hz, 16 in a row at the hangar) and `jetwarn` (square,
    1.8-2.3 kHz) weigh 45-70 % in A at 1-3 kHz and run 3-7 dB louder than the rotor (rms -17..-20 dBFS against -23): bell-like. Paula channel 2
    is the right channel only (the rotor is 14 dB lower in the left: WinUAE's 70 % stereo separation).
  *The fix, in the loop and the rules, not in the approved numbers* (empty hover 591/40 and cruise 501/42 are pinned bit for bit by
  `testRotorApprovedEmptyStaysExactly`, which still passes unchanged):
  - **The loop is made at twice the rate** (`ROTOR_OS` 2, two passes of 2400 samples, the same 4800 bytes of chip RAM): Paula's period is the logic's
    divided by two (`logicRotorHwPeriod`, (p+1)/2: hover 296, idle 423, flat out 228), so every thump rate in this section is unchanged (to 0.2 %) and
    the sampling lines sit at 12 kHz hovering (8.4 idling, 15.6 flat out), 6 dB weaker and out of the ears' keenest range. The serial state line
    prints `rotorHw=`. The loop is made by `logicRotorSynth` (logic.c, unit-tested; `make_rotor.py --check` compares it with its Python mirror byte for byte).
  - **A softer, lower slap** (two low-pass poles, about 120-450 Hz, strength 70/60 of 128 against 96/84/92/78 at 250 Hz-1.2 kHz) and the 230 Hz resonator
    kicked less than a third as hard: the same three resonators (55, 130, 230 Hz), the body unchanged (40-120 Hz = 84 % of the power, 120-250 Hz = 12 %),
    power above 300 Hz 0.15 % (was 0.51 %); A-weighted 250 Hz-1 kHz 12 % and above 1 kHz 2 % at hover in the loop (was 27 % and 11 %). Measured in the real
    WinUAE play (250 Hz-1 kHz and 1-3 kHz, v3 then v4): hover 26 % and 7.9 % became 12 % and 1.0 % (world 1, clean 2.5 s windows; world 2: 26/7.9 became 11/1.1),
    the flight out to the barracks 35 % and 9.7 % became 19 % and 1.6 %, the flight home with 16 aboard 29 % and 7.4 % became 7.5 % and 1.1 %; in the vAmiga flight
    every state fell from 25-35 % and 7-8 % to 9-20 % and 1 %, and the 5-9 kHz share from 0.8-1.6 % to 0.1 %. What is left of the sampling lines: at idle (period 845)
    the image sits at 8.4 kHz, 3 % in A (v3: 4.2 and 8.4 kHz, 13 %), at a volume of 16-26.
  - **States** (small; never faster than the approved ones except the lively spin-up): *descending* settles the pitch a little lower (period + vy/2, up to +16 =
    2.7 %: 4.9 a second flat down), the *take-off spin-up* of the empty chopper peaks at **7.8 a second** (`ROTOR_PER_MIN_BOOST` 380; was 300 = 9.8 with a
    climb: a buzz; the v3 text's "9.8-11.8" was the unslewed target, play showed 7.8-9.8), a loaded or damaged lift-off stays calm (6.5 at most), loaded and damaged are lower
    and heavier (v3), climbing quickens to 6.1 (v2), hover 5.0, idle 3.4.
  - Unit tests (red on v3 first): `testRotorHardwarePeriodIsOversampled`, `testRotorLoopIsDeepAndSoft` (a DFT of the loop: body, power over 300 Hz, A-weighted mid
    and high shares at hover, idle and flat out), `testRotorDescendSettlesLower`, `testRotorEmptyTakeoffIsNoBuzz`; `tests/rotor.agk` expects `rotorHw=` (red on v3);
    `sound/tools/check_rotor_audio.py` measures a recording (v3's vAmiga hover: 26.9 % mid, 10.9 % high, a 19 dB line at 6.06 kHz = FAIL; v4: 10.2 %, 1.6 %, 11 dB = PASS).
  - Not decided by ear (nobody has listened to v4 or to its previews, `C:\Users\admin\Downloads\rotor-v4`); if it is still not Huey enough the levers are the slap
    strength (70/60), the 230 Hz kick (600), a rotor on two channels (0 and 2) so it is not in one ear, and `board`/`saved`/`jetwarn` softer (Paul's call).
- **Rotor v3 (Paul's playtest, 2026-11-12, later: "when damaged, the sound is very annoying when flying, and the sound when
  cruising with passengers is not good and irritating as well"; studio tuning, pending Paul's playtest).** What the code and
  the emulator showed (a500, scripted trip, serial `rotorPer`/`rotorVol` and every `AGK sfx`): the rotor did **not** know about
  damage or passengers at all. Empty and 16 aboard cruise at the same period 456 and volume 44 flat out, and damage only
  caps the speed at 2.4 px/frame (period ~485), so the cruise itself was the approved v2. What was left that is
  irritating: (1) **the take-off spin-up** (`rotorBoost`, unchanged in v2): 100 frames of 3 less period a frame down to 300
  = **11.8 thumps a second** at volume +10 (measured 9.8-11.3 a second, volume 48-50, for the first 2 s of every flight),
  and every loaded trip, every repair on the pad and every barracks leaves with it, so the cruise "with passengers" opens
  with a buzz; (2) the damaged state had no sound of its own beyond the single hit boom, and the sfx channels let one
  effect repeat as fast as its events (boarding 16 people is 16 `board` blips 8-10 frames apart, jets and explosions in
  clusters). Now (`logicRotorTick`, logic.c; previews `sound-preview/rotor-v3/`):
  - **The approved empty hover and cruise are bit for bit unchanged** (periods and volumes identical for hover, cruise, full and
    take-off with nothing aboard and no damage; the empty chopper's lively take-off is untouched).
  - **Loaded: lower and heavier, never higher.** Period + 2 per person aboard (16: +32, 6 %), volume + aboard/4 (16: +4); the spin-up for
    a loaded or hurt chopper is 1 per frame, not 3 (and +boost/20, not /10) and never below period 455, so it lifts off at 6.5 thumps a second
    at the most (was 11.8), no buzz.
  - **Damaged: a laboured, lower rotor, not an alarm.** Period + 32 plus a slow wobble of 0-15 (two triangles of 64 and 21 frames, so it is irregular
    and slow, at most 3 units a frame), volume as for the load. Cruise 5.0-5.6 thumps a second instead of 5.6-6.5; it is easy to tell
    from the healthy one, with no repeating cue. The "hurt" cue at the moment of the hit stays the single boom, plus the smoke and
    the DAMAGED HUD slot.
  - **No effect repeats like a machine gun:** `logicSfxAllow` (main.c `playSounds`) holds back an effect that played less than `logicSfxGap`
    frames ago: boom 8, jetwarn 50, jet 50, tankfire 12, saved 6, board 6, land 12 (crash, open, cannon, bomb, start are not gated: priority and
    the fire rate decide those).
  - Unit tests `testRotorApprovedEmptyStaysExactly` (591/40 hover, 501/42 cruise), `testRotorLoadedAndDamagedNeverFasterThanEmpty` (at 0,
    16, 32, 38, 48 sixteenths of a pixel: loaded 8/16, damaged, both: period above the empty one, at most 90 above, volume 0-5 above),
    `testRotorHeavyLiftoffIsCalm` (at most 6.5 a second, volume steps at most 2 a frame, at most 62), `testRotorDamagedWobbleIsGentle`
    (6-24 units of wobble, steps at most 3, never below the empty cruise + 32), `testSfxGapsWhileDamaged`.
  - Not decided by ear yet: Paul listens in WinUAE. If the empty take-off's 9.8-11.8 a second is also too much, the same
    fix applies to it (`ROTOR_PER_MIN_BOOST` 455 and the 3 per frame); left alone because Paul approved hover and cruise only.
- **Rotor (decided by Paul, 2026-11-12: a deep blade thump; numbers below are v1, see v2 above):** a low, heavy whop-whop-whop like a Huey, made
  from scratch (`sound/tools/make_rotor.py`, mirrored bit for bit by `logicRotorSynth` in `logic.c` (v4; `rotorSynth` in `main.c` before); no samples). Why the
  loop of 6ab2ff8 was still tinny: its blade pass was 752 samples at 8287 Hz, so **11 thumps a second**, a
  buzz, not a whop; its 75 Hz thump was 40 ms long and its noise slap was louder (raw peak 229 against 190) and
  sits at 300 Hz-1 kHz where the ear and small speakers are most sensitive, so the slap, not the thump, was what
  you heard; and it played at volume 38 of 64. Now: the loop is 4 blade passes of `ROTOR_PASS` = 1200 samples
  (4800 bytes of chip RAM, was 3008), each a thump of three resonators (55 Hz 70 ms, 130 Hz 35 ms, 230 Hz 20 ms:
  the body that small speakers reproduce) plus a slap a quarter of its level, peak 124 of 127. Energy: 65 % at
  40-100 Hz, 26 % at 100-250 Hz, under 3 % above 250 Hz. The Paula period sets the thump rate
  (`logicRotorPeriod`, logic.c, unit tested): 5 a second at hover (period 591), 3.5 idling on the skids (845),
  8.4 at top speed (5 less per 1/16 px: 351), climbing quickens it (4 per climb unit, floor 330 = 8.95 a
  second), descending does not. Volume (`logicRotorVolume`): 40 at hover plus speed/3 (56 at top speed) and 4
  climbing; landed 26 (16 on the preview card); 0 when paused or dead. **Take-off:** for 100 frames after lift-off
  the period is 3 less per frame left (up to 300) and the volume up to 10 more, so it spins up from the idle to
  about 7.8 thumps a second and +8 louder in half a second, then settles to the hover over 2 s; the period
  slews (16 a frame down, 3 up) and the volume (2 up, 1 down), so neither jumps. The loop is synthesised at
  startup after the splash (it pushed AROS past its boot window when done earlier); same work as before
  (12000 steps).
- **Priorities** (higher wins): crash 5; open 4; boom 3, start 3; tankfire 2, board 2, saved 2, jet
  2; cannon 1, bomb 1, land 1. Explosions and the crash beat weapons; important effects are short
  (0.08-0.8 s). `soundPlay` order in `playSounds` takes crash/open/boom as one choice per frame.
- **Gap vs playbook:** no panning by screen X (effects go to whichever of 1 and 3 is free); no
  cap on effects per frame beyond priority. Rotor Raider has both.
- **Music from the floppy (v1.8):** the three songs are files, not program data (`disk = true`). `songsLoad` (main.c) reads one a frame at boot after the title
  logo, last the theme, which starts then; all three stay in memory (samples in chip, patterns in fast RAM, as the program had them: chip free is
  unchanged, 119 / 153 / 159 KB on a500 / ks31 / aros), and nothing loads later: a load stops Paula's music and freezes the picture for seconds, so
  there is no moment in play, on a card or on the title where one would be quiet. Our own loader, not the kit's `soundMusicLoad` (that put the whole
  file, patterns too, in chip: 10 KB less chip free). The cost is time at boot: the title and its music come 50-200 harness frames (1-4 s of
  emulated time) later, the first picture 50-150 sooner. `tests/songs.agk`, `tests/memory.agk`.
- **Music:** one tune per state, all our own, synthesised sampled instruments (`sound/samples/`
  bass, hat, kick, lead, snare from `sound/tools/make_samples.py`): `theme` for the title, card,
  hall of fame and initials; `fanfare` for mission cleared and the ending; `gameover`. **Gap:** no
  music in play (the rotor owns the sound); no boss or ending theme (none needed: no boss).
  No third-party music.
  *Approved, not built (v1.5):* a theme per world, played on its world card (our own, about 20 KB each), an ending theme and a credits theme; still no music in play. Third-party music only with artist and licence recorded and credited (`modcredits`). Music budget about 100 KB, on disk.

## 10. Presentation

| item | state |
|---|---|
| boot | Desert Palms Software logo: 288x242, 16 colours with 4 reloaded per line (about 320 colours), fades in and out, fire skips; its 47 KB is kept until quitting (freeing it froze the title for ~6 frames, `670227d`) |
| title | the ROTOR RESCUE logo (192x129, 4 planes, 16 colours with 8 reloaded per line, ~800 changes) over the sky; A1200: a 224-colour version; the theme; author and copyright lines; hi-score in the score bar |
| attract loop | **yes:** title 600 frames (12 s), then the hall of fame 400 frames (8 s), then a recorded demo of the first trip (1453 input frames, 29 s, DEMO in the score bar, no score kept), then the title; fire ends it |
| options | difficulty by Ctrl+L, no menu |
| mission flow | a preview card before each mission (120 frames, fire skips): MISSION n OF 3, its name, a strip map of the battlefield (enemy ground red, fence, four barracks, pad, hangar, a "you are here" arrow), "64 HELD IN 4 BARRACKS" and a one-line brief (TANKS ON PATROL / ...AND JETS / ...AND AIR MINES). No start banner |
| world card and route map (approved, not built) | a world card before each world (loading behind it, the disk request, its theme), a preview card with a strip map of the whole world, and a route map across the twelve missions (`missionmap`) |
| between missions (approved, not built) | a hangar screen for the upgrades (section 4.5), the merit total, the continue save |
| in play | HUD: SAVED / ABOARD / LOST / score; choppers left; a radar of the whole battlefield |
| first-use prompts (v1.19; Paul's playtest, 2026-11-17: "can't figure out how to bomb on rotor rescue with keyboard controls"; approved by Paul) | F-35's rules (`HINT_*`, `hintUpdate`): a timed line in the message layer's first play line (y 96, centred, the message pen: under the HUD, above the chopper's usual height, over the sky; the HUD's two slots are 8 and 7 letters and the line is full). **HINT_BOMB**: a tank or a closed barracks on screen, ahead of the chopper's cannon within 160 px (or under it, up to 24 px behind), the chopper flying (not landed, not dead, not the demo, not on a card): `HOLD DOWN, THEN FIRE: BOMB` for 50 frames, then `BTN 2, THEN FIRE: BOMB` for 50, then the first again (150 frames in all). **HINT_STANCE**: while the chopper is facing the screen in flight: `FIRE: BOMB   UP AND FIRE: GUNS` (up to 150 frames, gone when it turns back). At most 4 shows of each kind a game, a kind's next show 500 frames after its last began, **off for good once 3 bombs have been dropped** (the demo's don't count). The counts survive a lost chopper and the next mission and reset on a new game (`logicStartGame`, the debug start from the title). Boats don't trigger it (the cannon sinks them). It changes no gameplay and costs no chip: it types into the message line that cards and game over already use (`msgUpdate`, 2 letters a picture); serial `AGK hint=bomb`, `AGK hint=stance`, `AGK hint=none`. `tests/hint.agk`, `testHint*` |
| end of mission | MISSION COMPLETE, SAVED n OF 64, 250 frames, then the next card |
| game over | GAME OVER, total saved, rank, score; 300 frames, fire skips after 100; then the hall of fame if the score ranks |
| high scores | a hall of fame of 5 (initials, score, mission reached, rank), saved to the floppy as `rrscores` (56 bytes, checksummed, read at boot); name entry **with the stick or typed on the keyboard** (v1.10, the kit's `hiscore` technique, a DPS requirement): stick as before (up/down letter, repeating every 8 frames; fire the next; left back one), keyboard A-Z, 0-9 (the digit row and the keypad), Space, Backspace (blanks the place before the cursor), Return or keypad Enter (confirms at once: places not reached stay as they were) and **Esc (ends the entry at once and keeps the score with the initials so far, exactly what the 30 s timeout does; it never discards the score and never quits the game from the entry; Paul, 2026-11-13)**; raw keycodes, so Shift makes no difference; the two can be mixed in one entry; 30 s limit, restarted by any key. Entry is a state of its own: the game's keys (M, P, Ctrl+L, Space as fire) are not read in it, so typing an M does not mute the music; Esc is read by the entry only (it ends it), and the game's quit is a fresh press (`keyUse`), so the Esc that ended the entry, still held, does not quit from the table. The file is unchanged (magic `RRH1`, same 56 bytes, so old disks' tables read as they are; a name may now hold digits, which the kit's first copy refused to read back). The table lines are the kit's `hiRow`: `- 1  ABC  012345  MSN 2  CAPTAIN  -` (35 columns; was 31 with `M2`), rebuilt only when the table or the new entry changes; defaults DPS 5000, PRS 4000, ACE 3000, AGK 2000, RTR 1000. A write-protected disk is found with `Info()` before any write; the table still shows with "DISK WRITE-PROTECTED: NOT SAVED". Never brings up a requester |
| ending | *shipped:* ALL MISSIONS COMPLETE: the tally and a rank. *Approved, not built (v1.5):* an **animated ending of 25-35 s in three outcomes**, by people saved of 768: **90% or more** a sunrise flight home, the crowd waving, the flag raised, the fanfare, credits over the dawn; **60-89%** dusk, empty seats, the names of those saved scroll; **under 60%** night, a lone chopper, a memorial and a silent beat. Built from the engine's bands, sprites and copper sky plus two large stills (studio default thresholds and tone). A game over with no lives left is not an ending: it goes to the hall of fame, as before |
| credits | *shipped:* the author and publisher lines on the title. *Approved, not built (v1.5):* a **credits screen** (code, art, music, sound, the art tools used, third-party licences; the `modcredits` pattern), a page in the attract loop and after the ending |

## 11. Tech plan

- **Display:** PAL lores 320x256, a dual playfield of 6 planes. PF1 (planes 1/3/5, colours 1-7):
  lines 0-23 the HUD bitmap, below it a double-buffered frame buffer for every BOB, drawn by the
  blitter from a queue while the CPU runs the game. PF2 (2/4/6, colours 9-15): four looping
  parallax bands, each with its own fine scroll and palette. The sky above the cloud band (line 72) runs
  with 3 planes to leave bus to the CPU; 6-plane DMA starts at `CLOUDS_Y` (README still says "the top
  120 lines", from before the cloud band). DDFSTRT `$30` (a fetch word early for
  fine scroll; costs sprite 7). One raw copper list per buffer, rebuilt each frame; 496 entries
  allocated, 465 used (`b9d5987`). The title has its own list (the logo as a 4-plane section).
- **The perspective floor** (decided by Paul, 2026-11-12; section 8): lines 180-198 of PF2, one copper
  block per line at the line's start (WAIT, COLOR00 the plain's ground, BPLCON1 the line's fine scroll,
  BPL2MOD the step to the next line's start: the modulo moves all three PF2 planes with one MOVE, so
  a line costs 4 entries, 7 on AGA with its 24-bit COLOR00). At the end of line 179 the copper points
  PF2 at floor row 0 and loads the land palette (row 0 is transparent, so the load can't show). The
  far strip is the mountains band's last 10 rows: no copper of its own. Per frame, only when the
  camera moves, `logicFloorScroll` (`logic.c`) writes each line's BPLCON1 and modulo straight into
  the back list: one 16 x 16 multiply a frame, then an add, a mask and a table lookup a line (no
  divide, no per-line wrap: each row's loop is its speed times 576 px). The same code serves the
  A1200 in quarter pixels (a mask keeps or drops BPLCON1's 35 ns bits). The per-mission ground
  gradients are made at startup. The sky's COLOR00 changes stop at line 179 (they stay on lines the
  mountains cover: COLOR00 is also the overscan border beside the picture). The floor's art (640 x 19, 3 planes, 4.6 KB
  chip) is a floppy file, `plainfloor.bin` (1.2 KB packed), loaded with the title logo during the
  splash: in the program it pushed AROS's first picture to frame 2992 of its 3000.
- **World 2's display** (v1.11, the first slice of world 2; `docs/STYLE-world2.md` section 2; *built*, behind the
  debug keys Ctrl+L, W, then 1-6 = missions 1-6, until the gameplay slice adds world 2's barracks, pads and enemies).
  `g->world` (0 desert, 1 islands) with `g->mission` the mission within the world (0-2), so missions 4-6 are world 1
  with missions 0-2, and every per-mission table keeps three rows. In world 2 the logic has the 4608 px map
  (`logicWorldW`), the start on the base island's pad (x 4136), no barracks, enemies or weather yet, and the radar at
  x / 24; `logicTerrainFloorY` (the tile map: island tiles ground at `GROUND_Y`, water and reef not landable) is the
  hook for the gameplay slice. The title, the hall of fame and a new entry are world 1's (`setState`).
  - **Lines** (game lines): 24-179 sky, a COLOR00 MOVE on every line (top to H), the clouds at 72 (/8) and the far
    islands with their strip at 120-179 (/4, one band) exactly as world 1's clouds and mountains; the far palette at
    113; line 179 the sea palette at its start, PF2 to sea row 0 at `$D8`; **the sea** 180-207, a block a line
    (WAIT, COLOR00 the H-to-C gradient, BPLCON1, BPL2MOD: 4 entries, 7 on AGA), line j at (28 + 3 j) / 112 of the
    camera (`logicSeaScroll`: one 16 x 16 multiply a frame, no divide; unit-tested against the exact value at every
    camera); line 207 the island palette after its block, PF2 to the strip at `$D8`; **the terrain strip** 208-255,
    1:1, with C under it (the gradient's last colour). No WAIT passes line 255 (no `$FFDF` wrap).
  - **Copper timing, measured** (a red/green/blue COLOR00 probe, `W2_COP_PROBE`, first pixel in the full frame):
    line 180's block is done before the line's first pixel on a500 (x 0) and in the left border on a1200 (x 13,
    as world 1 since review A2); the island palette at 207 is done by x 0 (a500) or runs to x 93 (a1200) on the
    sea's empty last row, where no PF2 pen shows; the strip's switch at 207 `$D8` is done before line 208's first
    pixel on both.
  - **Copper lists**, sized per world from the layout, both buffers at the larger (measured, `copper_used`): OCS
    world 1 596 (v1.12; 560 before), world 2 629 (every mission) of **661** allocated (was 633: +224 bytes of chip
    for both lists; the art pilot's estimate was "about 500 of 496" from the old 465 count); AGA world 1 1127, world 2
    1187 of **1339** (was 1278). Both worlds' lists have a sky MOVE on every line (v1.12: world 1's had one only where
    the colour changed), so a world's three missions share one layout: a new mission in the same world patches its
    colours into both lists (`copperMission`: the sky, the floor's or sea's ground, the PF2 palettes) instead of
    writing them again; only a world's load writes them, with the bitplanes off. That includes world 1's load at
    the title after a game in world 2: the title writes the game lists in those two dark pictures, so the next game's
    start and the attract loop's hall of fame find them ready (`tests/w2over.agk`: 4 dropped pictures on the A500,
    worst 247 %, before; none after).
  - **The sea's art** is 768 px wide on the floppy (`make_world_disk.py` widens the 640 px art by its own loops):
    row j loops every 4 (28 + 3 j) px, up to 436, and a row's 336 px fetch starts anywhere in its first loop.
  - **Sea animation** (v1.31; Paul's native playtest, 2026-11-24: "the sea layer could use some animation to show
    movement in the water, to make it more interesting and 3D appearing"; world 2 only, world 1's floor is
    unchanged; `tests/unit/test_logic.c` `testSeaPhase`, `testSeaDrift`, `testSeaPens`, `testSeaCopper`,
    `testSeaSwell`, `testSeaCameraAlone`, `tests/w2sea.agk`). Two effects, both deterministic from the game frame
    counter alone (`g->frame`; no LFSR, no timer, so the goldens and the native parity gate stay exact), both
    written into the copper values the sea already has: **no new copper entry, no chip byte, no bitplane or
    blitter work.** The art (`sea_floor.txt`, `world2.bin`) is untouched.
    - **The swell** (a per-line drift of the near water): the phase is `(frame >> 2) & 31` (`logicSeaPhase`: a step
      every 4 frames, a cycle of 128 frames, so the 16-bit counter wraps 65535 -> 0 without a jump). Sea line j
      moves sideways by `A_j sin(2 pi (phase - j) / 32)` quarter pixels (`logicSeaDrift`, the table `s_pSeaDrift`
      generated by `art/tools/make_sea_drift.py`), `A_j = (28 + 3 j) / 7` quarters times a ramp: 3.8 px at line 206
      (j 26), the camera's own 1/z ratio, so the near water swings the most and the sea reads as depth. Lines 181-191
      (j 1-11), the far water, stay still (calm at a distance: the texture thins with distance; and each line moved
      costs a copper write), line 192 moves a sixth of its amplitude, line 197 (j 17) and nearer all of it. The
      `- j` makes the wave run toward the player, one cycle across the lines, so neighbouring lines never differ by
      more than 3 quarters (under 1 px: the water shears, it does not tear); the bare rows 180 and 207 stay still.
      It is added to each line's left edge (`logicSeaScrollSwell`: the camera's `(28 + 3 j) / 112` scroll, unchanged,
      plus the drift, wrapped into the row's own loop, so a row never leaves its 768 px art at any camera): the OCS
      list writes whole pixels (BPLCON1 and the modulo), the AGA list quarter pixels.
    - **The shimmer** (a colour ramp): pens 4-7 of the sea palette lighten by 0, 1 or 2 steps a channel (clamped at
      15) on a triangle of 32 steps, a step every 8 frames (a cycle of 256 frames, a divisor of 65536), pen k a
      quarter of a cycle after pen k - 1 (`logicSeaPen`, `logicSeaPenLevel`, `logicSeaLighten`): a swell of light runs
      from the far crests (pen 4) through the mid crests (5) to the near glints (6, 7) toward the player, and no
      row is ever lit as a whole (every line is 22-29 % drawn). The four palette MOVEs after line 179's WAIT are
      patched in place (`seaPens`, per list, from a table of the three colours each pen has, built with the
      gradients at world 2's first load); pens 1-3 and the island palette are never touched, so strip row 0 and the
      island seam are as before; a pen is never darker than the mission's own colour (M4 pen 7 and M5 pen 7 are
      0xFFF and stay).
    - **Rules that keep the frame budget** (the swell costs CPU: the copper list is in chip RAM and the lines are
      written under 6-plane DMA, about 0.5 % of a frame a line). (1) Moving camera: the sea's lines are written
      anyway; `logicSeaScrollSwell` adds the near lines' drift (about 3 % of a frame more than the camera alone).
      (2) Still camera (a hovering or landed chopper): only the swell moves, `logicSeaSwell` rewrites the near
      lines (12-26) from the base edges the last scroll stored (`s_pSeaBase`, valid only for the camera it was
      stored at), every 4th picture per list (about +8 % of a frame in that picture, +4 % on average), and the pens
      every 8th, **but only in a picture that queued at most `SEA_BLIT_MAX` (14) blits**: a hovering chopper in
      the quiet has 11-13 (measured on the a500, the same blits on every profile), a fight 19-23, so the busy pictures, which are the frame
      budget's worst, skip the swell and take it up in the next quiet one. The blit count is a function of the
      game state, like the frame counter (not of timing), so the screen stays deterministic. (3) A list just
      written or patched (a world's load, a mission's start: copperMission, copperWriteList) holds the swell and
      the shimmer for 12 pictures (`s_ubSeaHold`, `SEA_NO_SWELL`: `logicSeaScroll`, the camera alone, exactly the
      old routine): the mission-start pictures are 94-97 % already. The lists are double buffered, so each
      remembers the phase and the pen step it shows (`s_pSeaPhase`, `s_pSeaPenStep`). The clouds and the far
      islands still move only with the camera. Ctrl+L, S holds the swell still (tests: `tests/world2.agk`
      measures the camera's scroll of every layer with it).
    - **What it costs** (measured, a500, the game's own meter, main 5f60f11 against this branch; copper lists 629 of
      661 OCS entries and 1187 of 1339 AGA as before, chip free in play 97 KB lowest on the a500 (floor 96) and
      74 KB in the squeeze run (floor 64) as before, the program +2.7 KB of fast RAM (the 896-byte table and the
      code)): hover in the quiet (`tests/w2sea.agk`) average 37 -> 41 %, worst 38 -> 46 %; `tests/w2play.agk` worst
      82 -> 82 %, average 43 -> 46 %; `tests/world2.agk` worst 64 -> 63 %, average 35 -> 38 %; `tests/world2pal.agk`
      (the mission-start picture) worst 94 -> 97 %; `tests/w2over.agk` worst 69 -> 73 %; no dropped frame in any
      world 2 scenario; world 1 (`perf`, `jets` 97 % then, 92 % since v1.40) unchanged to the point. The extra average is not paid for by
      a saving elsewhere (the budget is protected by the blit gate and the hold, not by a cheaper routine; see
      the handoff).
    - **Options measured and not taken** (Paul's list): (c) whitecap or crest BOBs: the slice E table counts
      1,080 bytes of chip for three whitecaps, a blit each a picture, no art for the sea band yet, and PF1 sits in
      front of the boats' wakes; not needed for the effect. (d) glints on a sprite: channel 6 is the far sky's,
      4-5 are the weather's (colours 25-27 are the weather's, not white); a free pair would need its colours
      moved and `SEA_LINES` SPRxPOS MOVEs: 28 + 2 pointer entries of the 32 the OCS list has free (629 of 661),
      nothing left for later slices; the next best if Paul wants more sparkle. (e) a vertical bob of the horizon
      or the near lines: every line's WAIT would move, and the lines above are the far strip's own, so a copper
      timing change in the most loaded part of the list; not done. A whole-sea swell (lines 1-11 too) was built
      first and measured: +6 % average and +14 % in the swell's pictures, 12 points more worst load in
      `tests/w2play.agk` (82 -> 94, over its 85) and a dropped frame at the mission start; the far water is calm
      for that reason.
  - **Base ocean animation** (v1.43; Paul's queued item: "animate the base ocean layer", the water of the terrain
    strip, lines 208-255, where the islands and ships stand; world 2 only; `tests/unit/test_logic.c` `testBaseWave`,
    `tests/w2base.agk`). The sea above the strip moves already (v1.31); the strip's water was still. **No new copper
    entry, no chip byte, no bitplane or blitter work, no swell of the strip's lines** (a swell would shear the islands,
    which are in the same bitmap; there is no clear water below them to swell). It is **colour cycling of the strip's
    three water pens**: the art draws every water stroke (a horizontal run of pixels) in one of the pens 1, 6 and 7
    (the three "classes"), chosen by the stroke's row on a perspective phase (`u = 2.2 ln(1 + y / 12)`: a wave about 5
    rows long at the strip's top, about 25 at its foot, so the water is farther away at the top) plus a random
    +-0.3 of a wave a stroke, so no row is a band and no two neighbours match; the island's own pixels use only pens
    2-5 (the bush's and boulder's dark underside and the pebbles: pen 1 -> pen 2; the generator,
    `art/tools/world2/w2tiles.py`, tells a water pixel from an island pixel by who drew it, not by colour). The copper
    then lets the three pens' colours run through a wave that is the sum of three slow movements, every cycle a divisor
    of 65536 so the 16-bit counter wraps with no jump (`logicBaseWave`, `logicBaseColor`, `logicBaseWaveTab`): **the
    swell**, a crest of light rolling **toward the player** (32 steps of 2 frames, a cycle of 64; pen 1 is class 0, pen 6
    class 1 and pen 7 class 2, 11 and 21 steps on); **a counter-wave** a third as strong running the other way, slower (32
    steps of 8 frames, 256; so the crests do not all move one way at one speed: in the water they cross); and **the
    breathing** (32 steps of 16 frames, 512): how deep the dark goes, 3 to 6 sixteenths of the way from pen 1 to pen 6,
    so the whole strip slowly deepens and clears. A colour is the dark, through the mission's light (pen 6), to near-white
    (pen 7: 13/16 of the way, never above it). The average colour of the three pens is nearly constant (the strip never
    flashes as a whole: the mean luminance of open strip water moves +-6 % over the cycle, measured). Crest density
    by depth is in the art: a stroke's class jitter grows from +-0.2 of a wave at the top to +-0.4 at the foot, and the wave is
    5 rows long at the top and 25 at the foot. Drifting foam is the wave's white peak: only pen 7 reaches near-white, a
    fifth of the strokes at any time. The three palette MOVEs of the island palette after line 207's WAIT are patched in
    place (`basePens`, per list, when the step moved: 3 words from a 4 x 17 table per mission built at world 2's first
    load, `s_pBaseTab`, 408 bytes of fast RAM; the first build computed the colours in full each picture and cost 2 to 5
    points of the worst picture, w2play 85 -> 90 against its 85 and w2frtr over its 98, so it was changed to the table and to the sea swell's
    rule: **only in a picture that queued at most `SEA_BLIT_MAX` blits**, and not in a list's first pictures). **The
    two lists keep in step (Paul's playtest, 2026-11-25: "some flicker when flying around").** The first rule let a
    busy picture's list keep an older step and then jump to the frame's step in its next quiet picture: the two copper
    lists, shown in turn, then differed by up to 14 steps and the pens jumped up to 9 levels of a channel in one picture
    (the wave itself moves 3 at most a step), measured on the a500 in `tests/w2play.agk` (people boarding, boats: 31 % of
    the pictures queue more than 14 blits, runs of 22 busy pictures; a list was up to 29 steps behind the frame). The
    rule now (`logicBasePenKey`): **a list written goes to the other list's step, or one step past it when the two are
    level, never past the frame's step**, so the two lists never differ by more than one step, the size of the wave's own
    step. The wave therefore runs at its own pace in quiet pictures and slower in busy ones (about a quarter of its pace
    through the boarding in `w2play`; it never stops while any picture is quiet) and stays behind the frame counter once
    it has fallen behind (invisible: a slow cycle with no beat to keep). Writing the pens in every picture instead was
    measured and rejected: 3 MOVEs and the lookups cost 2 points of the worst a500 picture (`w2play` 85 -> 87 against its
    85). `bspread` in the status line is the largest difference between the lists' steps after a write; `tests/w2play.agk`
    expects 1 at most (and `testBaseFlicker` the same on the measured blit counts). Deterministic from the frame counter
    and the blit count, as the sea's (`g->frame`; Ctrl+L, S holds it, with the sea's). Chip RAM: none (the tile bank is
    the same size, art only).
    *Not done:* a swell of the strip's lines (above); shore foam or wave rings as BOBs (a blit a picture, chip, Retro
    Diffusion art): not needed, the cycling reads as swell (RD spend: none).
    *Frame limit and load time* (decided by Paul 2026-11-26): the `w2play` limit goes 85 -> 88. a500 worst picture: main 84, the
    ocean +1, the rotor channel claim (v1.42) +1 = 86, deterministic (priced one component at a time, each disabled in turn).
    The a500 world-2 load takes 402 ticks on this branch against 369 on main (+33, a500 only: a500-ks31 287 -> 288 = +1; the
    +33 has been there since the first `main.c` commit of the branch; the mechanism is unproven, and a500 load ticks shift by
    tens with any `main.c` change). The scenarios' 'AGK world 2 loaded' waits are 525 = 402 + 30 % slack (they were 400, then 700
    on this branch); goldens depend on that boot-relative clock, which is why the a500 and ks31 pictures differ outside the strip.
  - **The strip**: a pointer-creep ring (the spike's), 3 separate planes of 44-byte rows (2,734 bytes each, 8.2 KB),
    22 tile columns kept drawn (both pictures' fetches); a column coming into view is 3 queued blits (A -> D, 48 words
    a plane) from the 36-tile bank, one every ~5 pictures at 3 px a frame. After a camera jump (a mission's start)
    the 22 columns are drawn 4 a picture while both lists point the strip's lines at the blank row, so the islands
    appear whole under the mission card (a whole span in one picture was 135 % in the spike); after a world's
    load, all at once in the load's picture.
  - **Memory**: `disk/world2.bin` (42,720 bytes, 14.6 KB packed: the clouds, the far islands, the sea, the tile
    bank, the map) loads at the mission card into the **world arena**, the band region of the floppy art's chip block
    (46,320 bytes: world 1's clouds, mountains, title mountains, hills and ground); `disk/world1.bin` (the same
    region from `diskart.bin`, 14.9 KB packed) loads it back when the game returns to world 1. The strip's 8.2 KB is
    allocated while in world 2. The bitplanes and sprites are off from the load's picture until both lists are the
    new world's (2 pictures), so no half-loaded picture shows. Chip free in play in world 2, lowest (`tests/world2.agk`, asserted 96): a500 110 KB, a500-ks31 145 KB,
    a500-aros 151 KB, a1200 1157 KB (world 1 unchanged: 118 / 153 / 159 / 1165). The program is the same size as
    before (323.8 KB: the copper writer, `genericCreate` and `copperWriteList` compiled for size pay for world 2's
    code); AROS's first picture 2346 (2349 before; `tests/memory.agk` asserts 2350); world 2's gradients are made at
    its first load, not at boot.
  - **Frame** (the game's own meter, a500 and a500-ks31 alike): the flight across the whole map at full speed
    (`tests/world2.agk`, asserted: no dropped frames, worst 85) worst 46 % in flight, 63 % in the card's window
    after the load, average 28-37 %; mission changes and the way back to world 1 (`tests/world2pal.agk`, no
    dropped frames) worst 76 %. A strip column is about 1 % of a picture (3 blits). World 2 has no BOBs yet: the
    gameplay slice's objects come on top of these numbers. World 1 unchanged (`tests/perf.agk` 67 %).
  - **The copper writer** writes whole longs (`cwFastWait`, `cwFastMove`: the same bits as ACE's bitfield setters,
    which read-modify-write chip RAM a field at a time). A whole game list still costs most of an A500 frame (the sky
    loop, the CPU in slow RAM under 6-plane DMA; measured in world 2 before its mission patch: 200-277 % pictures,
    2-4 dropped at each mission card). **World 1's mission cards** (v1.12, `tests/w1card.agk`, asserted: no dropped
    frames, worst 90): the cards of missions 2 and 3 dropped 4 pictures each, worst 250 %, on a500 and a500-ks31
    (both lists written again); patched, worst 81-82 % (the patch is ~17 % of that picture, the rest the mission's
    start and the route card), a500-aros 63 %, a1200 27 %. The game's start from the title writes nothing (the lists
    are mission 1's), worst 57 %; world 2's load 60 % and the way back to world 1 62 % (both lists written with the
    bitplanes off, pictures not counted). Same pictures as the full rewrite (pixel-compared).
- **World 2's gameplay** (v1.13; `docs/CONTENT-PLAN.md` sections 2-4; *built*; unit tests `testW2*`, scenarios `tests/w2play.agk`, `tests/w2boats.agk`).
  - **The land**: `g_pIslands` (`logic.c`) is the tile map's five "island" lines (span, barracks centre, pad centre, widest bed); a unit test
    checks every column against `logicTerrainFloorY` on `art/world2/tilemap.bin`, so `logicOnWater` (the logic has no map: it lives in the arena)
    and the tile classes cannot drift apart. Barracks x 160, 1232, 2080, 3120 (mission 4's four islands); pads 256, 1392, 2220, 3312 and the
    base 4136; the hangar 4212 (past the widest pad's zone). `floorAt` is the old hook: barracks and hangar roofs, then a pad (`logicPadAt`: the
    pad's width, cached per skill in `g->padPx` and cut to the bed, plus the 6 px) is ground, anything else on the island or the sea a floor
    to stop on. The base pad is the unloading, the repair and the jet budget's reset (`onBasePad`).
  - **People**: they wander about half way from the barracks to its pad (`tBarracks.wx`), hear a landed chopper within 160 px (`W2_CALL_RANGE`:
    a pad is up to 192 px from its barracks), at most `W2_OUT_MAX` (6) are out on the beach at once (the rest come out as those board or die),
    and unloading runs at 2 px a frame into the hangar (a person on screen is about 1.5 % of an A500 frame: 16 on a beach beside a pad
    dropped frames, measured in `tests/w2play.agk`).
  - **Boats** (`tBoat`, `BOAT_MAX` 6, placed by `s_pBoatPlace` per mission, slot kept when a lower skill leaves a gunboat out): mission 4 has
    two patrol boats and gunboats in the gaps west of islands 2 and 3 (the second from skill 2); missions 5 and 6 have more gunboats (skill 1 /
    3 / 2 / 4 extras); the patrol boat is unarmed in mission 4 and armed in 5 and 6 (`logicPatrolArmed`, `logicPatrolTell`). Rules above (section 6); tests: `testW2BoatsArePlaced`, `testW2BoatTellTable`, `testW2GunboatTellsBeforeItShoots` (every
    shell after the table's tell, braced), `testW2GunboatFairness` (high chopper, off screen, point-blank, out of sight, take-off grace),
    `testW2LandedChopperHasGrace` (dwell by skill, never on 1-2), `testW2OneBoatAttackAtATime`, `testW2BoatsCanBeShot`, and for the patrol boats `testW2PatrolArmedFromMission5`, `testW2PatrolUnarmedInMission4`,
    `testW2PatrolTellsThenShoots`, `testW2PatrolFairness`; scenarios `tests/w2patrol.agk` (mission 5: the tell, then the shell) and `tests/w2patrol4.agk` (mission 4: none). Boats are on the radar
    (row 4: gunboat red, patrol boat stone).
  - **The way through the game**: mission 3's clear goes on to world 2's first mission (lives refill to 3, the score is kept); world 2's third
    clear is the end (`GS_VICTORY`, "ALL MISSIONS COMPLETE") until world 3 exists. The hall of fame's `reached` is the mission 1-6 (7 = all done:
    `g_sHiConfig` max 7, the file format unchanged, an old table reads as it was). The card: "MISSION 4 / REEF RUN / 64 HELD ON 4 ISLANDS / PATROL
    BOATS AND GUNBOATS" and a strip map of the 4608 px at an 18th (the islands, barracks, pads, hangar, the base ours, "you are here"), made at
    the world's load (making it costs about two frames: not in a card's picture; the boats are in the brief, not on the map).
  - **Memory** (measured): world 2's BOBs are `disk/world2.bin`'s tail, 20,704 bytes after the 42,720 of display art: the island barracks (4 frames),
    patrol boat (4: a wake a facing, and from v1.15 the shot tell a facing; +1,088 bytes), gunboat (6: idle, tell 1, tell 2 a facing, the fire frame is tell 2 held), the pad's parts (lit
    phase only, no masks: they are put together at the load), lamps, splash. They load over the arena's spare 3,600 bytes and **world 1's own
    BOBs' chip** (fence, barracks, tank, jet, mine, flag, 9,792 bytes, loaded back from `world1.bin`, now 56,112 bytes, on the way home), and the
    art block grew by 11,352 bytes for the rest (6,376 for the set, 4,976 for the pads' four composed widths, one BOB each: **a pad is 1 BOB**, not
    15, which cost 30 points of frame). `diskart.bin`'s layout is now chopper, the BOBs both worlds use, the bands, world 1's BOBs. Chip free
    in play, lowest (`tests/memory.agk`, `tests/w2play.agk`, asserted 96): world 1 a500 107 KB, a500-ks31 142, a500-aros 148, a1200 1223; world 2 a500 99 KB (was 110: 11 KB
    for the set; 14 KB was spare), **98 KB with the patrol boat's tell frames (v1.15; a500 98, a500-ks31 132, the same in missions 4, 5 and 6 as they all load one set today)**. **Per-mission sets, measured** (`tools` sizes of the art as drawn, 48,240 bytes in all): mission 5 adds the radar
    (5,616) and windsock (480), mission 6 the destroyer (one facing 5,280, both 10,560), its turret (4 frames 1,824, 8: 3,648) and the
    whitecaps (1,080): a set of 31.8 KB (M5) or 33.9 KB (M6) with the pads' composites, against 25.7 KB today: chip free would be about **92 KB (M5) and 90 KB
    (M6) on the a500, below the asserted 96**. (v1.15: the patrol boat stays in M5/M6 and is armed there, with its tell frames, +1.1 KB: the projection is about 91 KB (M5) and 89 KB (M6).) Levers left: compose only the pad widths the skill uses (1.9 KB at skill 3 for 5.0), one destroyer facing, load a mission's own set at its card (the loader is `bobsBind`), or lower the floor (SPEC 2: 64).
  - **Jets** (v1.16; section 6, "Jets in world 2"; `testW2Jet*`, `tests/w2jets.agk`, `tests/chipwinuae.agk`): the jet is the set's last BOB (`BOB_W2_JET`, world 1's art as it is: 576 + 576 bytes
    for the 4 frames and their masks, 1,152 bytes of the floppy file and of the art block's chip, `WORLD2_EXTRA` 7,592 -> 8,744), 4 more blit templates (`TPL_MAX` 54 -> 58: 28 shared + 29 world 2's = 57), the radar's
    jet blips on world 2's 4608 px, the jets' table, the safe x and the shared attack token in `logic.c`. **Chip free in play, lowest on the a500: 98 -> 97 KB** (the gate asserts 96: a margin of about 1 KB), and
    **74 KB with the squeeze below**. Levers (docs/STYLE-world2.md section 6) in use: none new for the jet, it costs only its own frames; the ones already taken stay (the gunboat's fire frame, one wake frame, the pad's
    lit phase, the pad as one BOB a width). Left, with their bytes (measured sizes, 48,240 as drawn): compose only the pad widths the skill uses (skill 3: widths 48 and 64 only, 1,936 of 4,976 bytes, **-3,040**;
    skill 2 -1,656; skill 4-5 -4,144; skill 1 none, and a mid-mission skill change, Ctrl+L, would need the pads composed again), one destroyer facing (-5,280 image and mask, mission 6), a mission's own set loaded at its
    card (`bobsBind`, -the radar and destroyer parts when a mission lacks them), the floor of 96 KB lowered (SPEC 2 keeps 64 as the game's own). Missions 5 and 6's radar, windsock, destroyer and whitecaps still need them
    (section 11, "Per-mission sets": about 91 / 89 KB before, 1.1 KB less with the jet).
  - **Chip allocations are all checked, and a squeeze test reproduces WinUAE's smaller chip** (v1.16; lessons from Rotor Raider's blank screen, whose unmade BOBs wiped the frame on WinUAE, which has about 23 KB less chip
    free than vAmiga at the same point): `main.c` makes every chip allocation through a check (`CHIP_CHECK`: the art block, the plain's floor, the frame buffers, the HUD, the blank row, the title's memory, the chopper's
    sprite blocks, the sky and weather lists, world 2's terrain ring; `AGK ERR out of chip RAM: <what>` on serial and a halt for the essentials, the rotor's wave degrades to no rotor sound); the BOBs of this game are
    bitmaps inside the art block, so none can be "unmade" on its own (the block is the one allocation), and none is drawn before it is made. **Ctrl+L, Q** (test hook) takes `CHIP_SQUEEZE_KB` (23) of chip away, **Ctrl+L, E**
    four times that; `tests/chipwinuae.agk` plays world 2 from the title with the squeeze (jets, the HUD, the drawn jet BOB, no `AGK ERR`, the lowest chip free 74 KB against the game's floor of 64).
  - **World 2, slice 2: missions 5 and 6 finished** (v1.20; `docs/CONTENT-PLAN.md` sections 2-4, 7, 9 phase 2; branch `w2-slice2`; the numbers are the studio's proposal until Paul's playtest, except where the plan already fixes them).
    Built in five slices, each merged-quality (unit tests red first, a scenario, the four-profile gate); mission 4 and world 1 never change (every existing golden stays unless a diff is explained by the slice):

    | slice | what | art it needs | chip it adds (a500 bytes, image and mask) |
    |---|---|---|---|
    | A | **radar sites** (missions 5 and 6) and the **jet zone rule**; the zones red on the HUD radar and the card's strip map | the radar, 4 frames, as drawn (`art/world2/radar.txt`) | 5,616 |
    | B | **wind gusts** and the **windsock** | the windsock, 2 frames, as drawn | 480 |
    | C | the **ship-deck winch rescue** (mission 5) | deck ship, rope, hook, climbing person (drawn, `w2-art-cd`) | 7,632 (measured, v1.22) |
    | D | the **timed freighter** (mission 6): at most two timed sites a mission, 90 s on normal, 120 / 105 / 90 / 75 / 60 by skill | freighter (4 sinking stages) and sink spray (drawn, `w2-art-cd`) | 14,688 (measured, v1.23) |
    | E | the **strait destroyer** set piece (mission 6) with its anti-stall, and the **zone bonus** | the destroyer's hull (with the listing frame), turret (one facing), turret damage, AA gun and barrage marker (drawn, `w2-art-e`) and the whitecaps; one facing only | 10,928 (measured, v1.24; mission 6's part) |

    *Radar sites* (slice A): `tRadar` (`RADAR_MAX` 3), placed per mission by `s_pRadarPlace` (mission 4: none; mission 5: x 1608 on the second island's east end and x 3416 on the fourth's, beside its pad; mission 6: those and x 440 on the first; all on flat or bush tiles, off the pads), each on its island's ground,
    4 HP (a cannon hit 1, a bomb kills), a box 34 x 40 standing on `FEET_Y`, 150 points, no shot and no tell (it never attacks: the plan's roster, section 4.4); a destroyed site is gone (no wreck frame is drawn: an art follow-up). Its **zone** is the stretch `x - 600 .. x + 600` (1200 px, `RADAR_ZONE_HALF`), cut at the map's left edge and at `W2_JET_SAFE_X` (3800): mission 5's zones are 1008-2208 and 2816-3800, mission 6 adds 0-1040, so the sea between the second and fourth island, 2208-2816, is the strait, free of jets (mission 6's destroyer will sit there, slice E).
    **The jet zone rule** (`logicJetZone`): in a mission with radar sites, a jet may START (appear) only while the chopper is inside the zone of a LIVE site, so outside every live zone no jet appears; destroying a site removes its zone for the mission (a jet already in the air flies on, as the base-approach rule already lets it).
    Where two zones overlap, either site alive is enough. Missions without sites (world 1, mission 4) keep today's rule exactly. The per-trip jet budget, the first-jet delay, the warning, the tell, the ground grace and the take-off grace are untouched: the zone only decides where the next jet may start,
    so a player who keeps out of the zones meets fewer jets than the budget and, once every site is down, none. The first-jet delay (`W2_JET_FIRST`, 500 frames) counts only while the chopper is inside a live zone (as it already counted only left of `W2_JET_SAFE_X`): the first jet of mission 5 comes 10 s after the chopper first spends time in a zone, so on a normal trip it is met over the second island, not at the base. The base island's approach is never a zone, so what the HUD and the card show red is exactly where a jet can start.
    *The HUD radar* draws each live zone as a red bar (pen 5, `0xD42`) on its bottom (ground) line and a white dot (pen 3, two px, row 6) at each standing site; both go when the site dies (redrawn only on a change, as the barracks are, and not in the first six pictures of a card, because the picture that starts a mission is already the heaviest of the game: 94 % on the a500 at baseline, 96 % with slice A, `tests/world2pal.agk`). *The card's strip map* draws the mission's zones as a red line over the islands (row 1) and a tick at each site (row 2): rows 1-2 of the map are made for each of the world's three missions at the world's load (192 bytes each, `routeOverlays`), and the card's first picture copies the mission's own two rows to the screen in place of the image's (`routeShow`: the same longs, nothing extra; drawing them row by row at the card cost 43 % of a frame in the 6-plane display).
    *Memory* (the levers; a500, measured with `AGK w2 chipbytes` at the end of the world's load): 99,544 bytes free in play (97 KB) against the test floor of 96 KB (98,304: a margin of 1,240 bytes), and the sets of missions 5 and 6 need more (slice A alone 5,616; all five slices about 22-26 KB). **The new sets live in a block of their own** (`disk/world2x.bin`, `WORLD2X_*` in `world2_art.h`, loaded into `s_pW2X`, which `worldLoad(1)` allocates and `worldLoad` frees again for any other world): growing the art block at boot instead took the title and world 1 from 105 KB to 99 KB, and the splash is still there while the boot-time floor is measured. The plan's levers are each smaller than that, pad widths by skill cannot help skill 1 (all four widths are in use) and would need
    a new composition when Ctrl+L changes the skill, and a mission's own set needs the art block allocated again at every card. The lever used is one the code already held: **the boot splash's 47 KB** (the DPS logo's 37,456 bytes and its two copper lists, loaded for the boot fade) stayed allocated for the whole game (`main.c`: "until the game quits"). They are now freed **at the title, right after the splash** (v1.40, `genericProcess`: `AGK splash freed`, one OS trip behind a black screen). This branch first freed them when world 2 first loaded (`worldLoad(1)`: the display is off, a floppy load runs there with the OS on anyway); that free was removed when the branches were merged (v1.41: the free at the title is the same memory earlier, so world 1 gets it too), never needed again (the splash plays once, at boot). **Measured: world 2's chip free in play 99,544 -> 147,384 bytes (97 -> 143 KB, +47,840) with the splash freed, and 141,768 (138 KB) with slice A's radar in its block (-5,616)**; world 1 and the title are unchanged (105 KB); no frame cost (the load frame is skipped by the perf meter as before).
    No floor is lowered: the gates keep 96 (`tests/memory.agk` and the world 2 scenarios) and 64 with the squeeze (`tests/chipwinuae.agk`); `tests/w2chip.agk` holds the new figure (at least 130 KB at the world's load) so a later slice cannot spend it unnoticed. If a later slice does not fit even then, the build stops there and Paul chooses (the options with numbers:
    pad widths by skill -3,040 at skill 3 and -4,144 at skills 4-5; the title logo and its copper lists freed in play, 26 KB, reloaded from the floppy on return to the title; a mission's own set).
    *Native layer* (listed, not built): a new BOB and its templates (`TPL_MAX`), a pen 5 bar on the HUD and a line on the card's map need nothing from the chipset model beyond what the world 2 BOBs already use; the new data is a second floppy file, `world2x.bin` (the radar frames, 5,616 bytes), and the HUD's pen 5 bar and the card's two map rows are plain 3-plane drawing; no new input. Nothing for the kit until slice B's gust (a sideways force: logic only) and slice C's winch (hover box: logic only).
    **Slice B: wind gusts and the windsock** (v1.21; world 2 missions 5 and 6 only; the numbers are the plan's, CONTENT-PLAN 4.4, the fairness rules are the studio's, pending Paul's playtest):
    - **A gust** pushes the chopper sideways, toward +x (the base side: the sock art points right), 0.25 px a frame (`GUST_PUSH` 4 sixteenths, its own sub-pixel accumulator, not through `vx`: stick, landing tolerance and the pad guide are untouched) for `GUST_FRAMES` 150 (3 s): at most 37.5 px a gust, bounded. A gust is the only wind: one at a time.
    - **Tell** (`GUST_TELL_FRAMES` 50, 12 frames is the floor): the windsocks whip (frame limp / full every 4 frames) for the 50 frames before the push, then stay full while it blows. Serial `AGK gust tell`, `AGK gust start`. **No new sound** (the plan's rising howl needs a sample that is not drawn: deliberately none, and no existing effect reused: an alarm-like effect would read as a weapon, see the rotor v4 notes); the sock is the tell, as in the plan's "windsock turns".
    - **Timing:** the next gust's tell begins `GUST_GAP_MIN` .. `GUST_GAP_MAX` (600 .. 1000 frames, 12-20 s, from the game's LFSR) after the last gust ended, the first one after the mission's start: never before `GUST_FIRST` (900 frames, 18 s of play, plus a gap's spread of 0-400) into a mission, so the card and take-off are quiet; the wait counts in play, landed or not. A gust (tell or push) **never starts while the chopper is landed or inside the 2 s take-off grace** (`airGrace`), and a landing during the tell or the push cancels what is left of it (a landed chopper is never pushed); it then waits its next gap.
    - **By skill** (`logicGustsOn`): none on skill 1; skill 2-3 (and GODMODE) not while the chopper is within 100 px of a barracks (`GUST_BARRACKS_CLEAR`: neither the tell nor the push starts there, and a push in progress is held (no sideways movement, its time still runs) while it is there); skill 4-5 anywhere (barracks included). Mission 4 never has wind.
    - **Windsocks** (`BOB_SOCK`, `art/world2/windsock.txt`, 10 x 20, 2 frames: limp, full): one on each island's pad side, `SOCK_DX` (60) px right of the pad's centre (clear of a 96 px pad's edge), standing on the ground, in missions 5 and 6 only, not on the mission card (its first picture is already the heaviest of the game: 96 % on the a500, 101 % with a sock, measured). 480 bytes of chip in the slice 2 block (`world2x.bin`), `TPL_MAX` 62 -> 64. Measured: world 2 chip free on the a500 141,768 -> 141,288 bytes (-480).
    - Tests: `testW2Gust*` (timing range and first-gust floor, the tell lead, push size and direction, skill table, barracks rule, landed / take-off grace, one at a time, mission 4 and world 1 untouched, the sock drawn and whipping), scenario `tests/w2wind.agk`.
    **Slice C: the ship-deck winch rescue** (v1.22; mission 5 only; art from `w2-art-cd` a68fa57, `art/world2/CD-ENTRIES.md`; the numbers are the plan's, CONTENT-PLAN 4.4 "Winch rescue", the exposure rules are the studio's, pending Paul's playtest):
    - **The site.** Mission 5 is "3 barracks + 1 ship deck" (CONTENT-PLAN section 3): the third island's barracks (slot 2, x 2080) is replaced by a moored cargo ship in the sea gap between the second and third island, hull 124 x 30 (`BOB_DECK`, 2 frames: the bow wake, alternating every 14 frames; one facing; it never moves), its left edge at x 1730 (`DECK_X`), the waterline on `BOAT_BOTTOM_Y`, the deck's flat edge at y 227 (`DECK_Y`), the sea gap's gunboat slot 2 (x 1690-1890) left empty in mission 5 so the ship is not sailed through. It is inside the first radar site's zone (1008-2208): shooting that site quiets the stretch (the jets), the deck is the plan's "island-less site". 16 people wait on it (hostage slots 32-47, state INSIDE, three of them drawn waving at x 28 / 76 / 82 of the hull while they last). Mission 4 and 6 have no deck (mission 6 keeps its interim until slice D).
    - **The hover box** is 24 x 20 px: x 1777 .. 1800 (hull x 47-70), the skids' y 207 .. 227 (`DECK_BOX_*`). The deck is a floor you cannot land on: over the hull the skids stop at y 227 (the barracks-roof rule: not ground, no boarding), so the box's bottom is the deck. Two lamps (the pad lamp, `BOB_PAD_LAMP`) stand at hull x 42 and 71, y 222: yellow while the chopper is in the box, red while not, drawn once it is within 150 px.
    - **The winch** (`g->winch`): the chopper alive in the box, 12 frames of hover sets the rope (it drops 24 px over 12 frames, hook shown the first 4 frames, ladder swaying after); while it stays in the box one person climbs the rope every `DECK_PERSON_FRAMES` (50: 8 people in 8 s on normal, 16 in 16 s; the same on every skill, the plan only speeds it with the winch upgrade, not built) and boards (`EV_BOARD`, the existing sound, `aboard` + 1, `AGK winch board=N`). Out of the box the climb is **paused, not reset** (the person's progress and the count are kept; the rope is drawn up at once); it resumes in the box. A full cabin (`CABIN_MAX` 16) or an empty deck ends it. The people count for the mission and the unloading like any others (score 100 each at the hangar, 10 a person at the clear); no extra score for the deck (it has no garrison: no zone clear).
    - **Exposure rules** (the plan: "a winch hover is a landed-class state for R1 and R3"): `g->winch` counts as landed (the jets and boats are run with `chop.landed` set for that picture, so world 1's code is untouched and costs nothing) for the ground grace R1 (boats and jets: never on skill 1-2, 6 / 4 / 3 s of hovering on skill 3 / 4 / 5 before a shell or a bomb may be aimed at it; `landFrames` counts the hover), R2 (leaving the winch starts the 2 s take-off grace) and R3 (one attack at a time, the shared token); a jet's tell cannot end in a missile at a winching chopper (it is a bomb target, as a landed one). **No gust** starts or blows while it winches (landed-class). Jets can still start in a live radar zone (radar rules unchanged). Skill 1-2: a hovering chopper is never aimed at (as when landed).
    - **HUD and card:** the deck's slot is the HUD radar's third barracks dot at the deck's hover x (the slot's barracks is "open": the dot is red); the card's strip map draws a small ship (blue hull, cream house) in place of the third hut at the deck's x (the map is made for every mission of the world at the world's load: the whole image now, three of 960 bytes, `routeCreate`, `logicRouteMapFor`; the card shows its mission's, `routeShow`). The HUD radar's barracks dots and sites are redrawn six pictures into a card, not in its first (the barracks of a new mission are closed again: with the deck's slot open in mission 5 that redraw made the mission switch picture 100 % on the a500 against 97 %).
    - **Chip** (the real converter sizes, `world2x.bin`, rows x frames x ceil(w/16) x 2 x 6): deck 5,760, rope 1,440, hook 144, climbing man 288 = **7,632 bytes**; world 2 on the a500 141,288 -> 133,656 B (130.5 KB free). `tests/w2chip.agk` lowered from 130 KB to **128 KB** (measured minus 2 KB, so slice D's freighter (13,824 + 864 by the same sums) is expected to take it below that: it will be lowered or the sets loaded per mission then). Floors 96 / 64 not touched.
    - Tests: `testW2Deck*` (placement, the box, the rope, the climb rate and pause, full cabin, R1-R3 and the gust, floor, draw, map), scenario `tests/w2deck.agk`.
    **Slice D: the sinking freighter** (v1.23; mission 6 only; art `art/world2/freighter.txt`, `sink_spray.txt`, geometry in `art/world2/CD-ENTRIES.md`; the plan fixes the timer numbers, CONTENT-PLAN 4.4 "Timers on rescue sites", the rest is the studio's, pending Paul's playtest):
    - **The site.** Mission 6 is "3 barracks + 1 sinking freighter (16, timed)" (CONTENT-PLAN section 3): the third island's barracks (slot 2) is replaced by a bulk freighter, 128 x 36 (`BOB_FRTR`, 4 frames = the sinking stages), its left edge at x 1728 (`FRTR_X`: the same sea gap as mission 5's ship, 1664-1920, the gap's gunboat left out in mission 6 too; the radar site at 1608 covers it), its waterline row at y 246, 16 people aboard (slots 32-47; three drawn waving, x 86 / 92 / 98 of the hull, aft of the hold). **One timed site in mission 6** (the plan allows two a mission, never in world 1; the destroyer, slice E, is a set piece, not a timed site).
    - **The timer** starts when play starts and runs while the game is in play (not on the card or while the chopper is down), `SINK_SECONDS`: **120 / 105 / 90 / 75 / 60 s on skill 1-5 (90 for GODMODE)**, the plan's table; it is fixed when the mission starts. Each sinking stage is a quarter of it (`frtrStage`: 0 level, 1 bow down 2 px, 2 five px with a puff of steam, 3 nearly awash with three: the stage is the BOB frame; stage 1-3 also draw the spray, `BOB_SPRAY` frame stage - 1 at the bow). A stage change prints `AGK sink stage=N`. **At the end it sinks:** the people still aboard are **lost** (`killed` goes up by their number, so the mission's `saved + killed` still reaches 64 and the clear and the rank count them as dead: the plan says "Losing a site only loses the people still there"; no score is taken), the winch ends, a boom marks it, the hull is gone, `AGK sunk lost=N`. People already in the cabin are safe. Once everyone is off (or lost) the timer and its bar stop.
    - **The hover box** is as slice C's (24 x 20 px, hold coaming x 52-75 of the hull, climb 1 person per 50 frames, paused not reset out of the box, 12 frames of hook then rope, the same lamps (x 47 / 76) and rules) but **follows the tilt**: the skids' floor (the coaming's top over the box) is y 230 / 230 / 230 / 229 for stages 0-3 (the art's coaming rows 17 / 17 / 16-18 / 15-18, `FRTR_FLOOR`), the box is the 20 px above it, and over the hull the skids stop on that floor (not a landing). A box that drifts down with the stage never closes on a chopper that is in it (it is at most 1 px).
    - **Exposure rules:** exactly slice C's (landed-class for R1-R3 through the winch, no gusts during a winch, jets in a live radar zone as before); the timer is the new pressure, nothing shoots harder. Skill 1-2 are never aimed at while winching, and have the longest timers.
    - **HUD and card:** the freighter's slot is the HUD radar's third barracks dot (red) at the box's x; **a red bar (pen 5) on the two rows under the radar (HUD rows 22-23, x 64 .. 255) shrinks with the time left** (192 px = the whole timer) while people remain aboard. The card's second line says what is out there: mission 5 "48 ON 3 ISLANDS, 16 ON A SHIP", mission 6 "FREIGHTER SINKS IN 90 SECONDS" (the seconds of the skill in force at the card); the strip map shows the ship at the freighter's x as in mission 5.
    - **Chip** (the converter's real sizes): freighter 13,824 + spray 864 = **14,688 bytes** added to `world2x.bin` (now 28,416 B); world 2 on the a500 133,656 -> 118,968 B (116 KB free, floors 96 / 64 untouched, margin 20 KB over 96). **The per-mission lever was measured and NOT taken:** mission 6 does not need the deck set (5,760 of it) and mission 5 does not need the freighter set (14,688), but loading a mission's set at its card costs a floppy read and a template re-crop in the mission-switch picture, already 97 % on the a500; the chip it would give (14.7 KB in mission 5, 5.8 KB in mission 6) is not needed against 96 KB. If slice E's destroyer art (8,184) and anything later leave less than 12 KB of margin over 96, load per mission then. `tests/w2chip.agk` floor lowered 128 -> **114 KB** (measured 116 minus 2), said here.
    - **A real mission 5 -> 6 transition** is now played (`tests/w2clear.agk`, the test hook Ctrl+L, K "all rescued": mission clear, the card): the picture that starts a mission after a clear has no dropped frame.
    - Tests: `testW2Freighter*` (timer by skill, quarter stages, box by stage, winch at every stage, the sinking loses exactly the people left and nobody else, the mission still completes, nothing after), `tests/w2frtr.agk`, `tests/w2clear.agk`.
    **Slice E: the strait destroyer and the zone bonus** (v1.24; mission 6 only for the destroyer; art `art/world2/hull_list.txt`, `destroyer_turret.txt` (left frames), `turret_hit.txt`, `aa_gun.txt`, `barrage_tell.txt`, `whitecap.txt`, geometry in `art/world2/E-ENTRIES.md`; the plan fixes the HP, the tell table, the 40 s barrage and the 90 s opening (CONTENT-PLAN 4.4 "Destroyer", 3), the rest is the studio's, pending Paul's playtest). Decided by Paul, 2026-11-24: the hull edit is accepted (frame 0 of `hull_list.txt`, the old painted forward AA mount cleared); ONE FACING (bow left; the strait is crossed one way); the list frame is kept; the AA guns have no destroyed state and no HP.
    - **The site.** One destroyer lies in the sea between the third island (ends x 2400) and the fourth (starts 2944): hull left edge `DEST_X` 2560, 154 x 44, waterline row on `BOAT_BOTTOM_Y` (top y `DEST_TOP` 205), so it spans x 2560-2713 inside the jet-free strait of slice A (2208-2816) and across the route to the freighter, the first and the second island (every trip there crosses it). It does not move (one facing is drawn, and a patrol would need the other): "slow, patrols the strait" is a station-keeping ship, the set piece. Mission 6's two gunboat slots in the strait (x 2440-2680 and 2680-2910) are left empty so a gunboat is not sailed through the hull; the rest of mission 6's boats are as before. Mission 4, mission 5 and world 1 have no destroyer, no new event, no new cost.
    - **Two turrets and four AA guns.** Turrets (`BOB_TURRET` 32 x 19, mounts forward hull x -7 and aft x 122, y 216): 6 HP each (`DEST_HP`); a cannon hit is 1, a bomb exploding within 30 px of the housing is 3; they pay 150 each. A turret at 2 HP or less is **smoking** (`BOB_THIT` frame 0), at 0 it is **dead** (frame 1, charred, it never fires again). Four AA guns (`BOB_AAGUN` 12 x 12, mounts hull (27, 12), (42, 17), (75, 6), (99, 4)) have no HP and cannot be shot: they are fired at the air only and go quiet with the ship (below).
    - **Turret shells** go under the shared ground-threat rules, exactly as a gunboat's: a turret may take the chopper as its target when the chopper is low (skids below y 150), within `BOAT_RANGE` 220 px of the housing and not closer than `BOAT_MIN_RANGE` 56 (R7, R8), the turret whole on screen, landed only after the ground dwell (R1: never on skill 1-2, 6 / 4 / 3 s on skill 3 / 4 / 5; GODMODE as skill 3) and not inside the take-off grace (R2); a turret starts its tell only when the shared attack token is free or is its own (R3, `atkWait` / `atkLast`, 3 s between two attackers, jets and boats included). **Tell** `logicDestTell`: **28 / 24 / 20 / 18 / 16 frames by skill 1-5** (GODMODE as normal, 20; the floor is 12): the turret turns to the chopper, braced, its barrel rising (`TURRET_TELL1` / `TURRET_TELL2` blinking every 4 frames); the shell leaves the muzzle (forward turret hull (-7, 23), aft (122, 23)) at 1.5 px a frame, aimed at the chopper's position as the gunboat's, with a muzzle flash (`TURRET_FIRE`, 8 frames) and the gunboat's shot sound; unless the chopper got away meanwhile (no shell: nothing to read it from). Each turret fires at most every `logicDestGap` frames, tell included: 170 / 140 / 120 / 100 / 85 (120 on GODMODE), plus 0-31 random, slower than a gunboat's because a turret's shell is the set piece's own weapon; a dead turret never fires.
    - **AA guns (flak).** Air only (CONTENT-PLAN 4.3: "cannot depress; does not fire at a chopper below 24 px above ground"): a gun may take the chopper when it is **above y 212** (more than 24 px above the sea), not landed and not in the take-off grace, within `AA_RANGE` 180 px (less than the cannon's 216, so a turret can be shot from outside the guns) and not closer than 56 px (a chopper right above a gun is safe from it), the gun on screen. **Tell** `logicAaTell` **26 / 22 / 18 / 15 / 12 frames** from the table (GODMODE 18): the barrel up and its tip red (`AA_TELL`); the last `min(tell, 14)` frames show the **ranging puff** (a smoke puff, `BOB_SMOKE`, on the aim point, fixed where the chopper is when it appears, and the gun's muzzle flash `AA_PUFF` for 5 frames), then the **burst** (`BOB_BOOM`, radius 18 px: the chopper's box 26 x 13 against a 36 x 36 box; a hit is the shells': first hit damages, the second destroys, `chopperDestroy`). A gun rests `logicAaGap` frames after its burst (**120 / 100 / 85 / 70 / 60**, plus 0-15, the plan's table; skill 1 120), no two guns start a tell within 40 frames of each other, and at most `logicAaLive` flak shots (a gun in its barrel phase or a puff) at once: 1 on skill 1-3, 2 on skill 4-5. AA is not under R1-R3, which protect a landed or low chopper (it cannot hit one); it has these limits instead.
    - **The disabled ship.** When both turrets are dead the destroyer is disabled: +100 points (a turret 150 each, the set piece pays 400 in all, the plan's score), the hull draws as `HULL_LIST` (frame 1 of the list art: the bow sinks 4 px, the stern rises 2, black smoke from both funnels; the turret and AA BOBs sit at y offsets +3 forward turret, -1 aft turret, AA +3 / +2 / +1 / 0), both turrets in the dead frame, and the AA guns, the barrage and every attack stop (the way is open: the plan's "disable both turrets to open the way"); flak in the air is dropped. `AGK destroyer down`. The HUD's left slot says **DEST DWN** for 3 s (8 frames after the kill).
    - **Anti-stall (the plan's 40 s and 90 s).** `destClock` counts the frames the chopper is alive and within `DEST_ENGAGE` 360 px of the hull's centre (x 2637) in play; time spent elsewhere does not count and the clock is kept over a lost chopper and the trips of the mission. At **2000 frames (40 s)** and then every **1500 frames (30 s)** while the ship is not disabled the destroyer fires a **barrage**: `BARRAGE_TELL_FRAMES` **30 frames** of tell (ranging markers, `BOB_BARRAGE` 24 x 12, frames 0 / 1 / 2 for tell frames 0-9 / 10-19 / 20-29: a faint ring, the ring opening with red ticks, the full double ring with a flash), three markers at the chopper's x at the start, -36, 0 and +36 px, only where the x is over water (a marker is never put on an island), top y 232; after the tell the markers burst one after the other, `BARRAGE_STAGGER` 4 frames apart (a salvo of 8 frames: each a boom and a splash, `BARRAGE_HALF` 14 px each side, from y 150 down to the sea; a marker is gone once it has burst): a chopper whose box touches one with its skids below y 150 is hit as by a shell (it can fly out of the spread in half a second, or fly above y 150, or land). A barrage does not start while the chopper is landed or in the take-off grace (R1, R2), and it takes the shared attack token for 3 s so a turret does not start a tell in the same moment (a tell already running finishes). At **4500 frames (90 s)** the turrets are **open**: each living turret is cut to 2 HP (smoking, a cannon hit twice or one bomb), they go on firing, and a serial line says so (`AGK destroyer open`). A stalling player is therefore paid back at 40 s, and at 90 s the fight can only be won.
    - **Zone bonus.** In a mission with radar sites (5 and 6) the moment the **last standing site** goes down is a zone clear: **+100 points** once a mission (CONTENT-PLAN 10 q15: "zone-clear bonus 100"), `AGK zone clear`, the HUD's left slot says **ZONE CLR** for 3 s (150 frames, starting 8 frames after the event: the quota line's slot, `quotaKind` picks the text); no medal (there is no medal system yet) and the jets' zones are already gone with the sites (slice A).
    - **Whitecaps (Typhoon only).** `BOB_CAP` 34 x 10, 3 frames: storm foam on the sea of mission 6 at fixed world x over open water (`s_pCapX`), at most two on screen, the frame cycling every 16 frames (0, 1, 2, 1), behind the boats, none in the destroyer's own stretch of the strait: the mood of the storm and a landmark for the strait, not a hazard. The bow spray (`bow_spray.txt`) is not used: nothing here moves.
    - **Pop-in, the whole hull and its pieces.** The BOB blitter does not clip: a BOB is drawn only whole inside the buffer's margins (48 px left of the screen, 48 px right of it), so a 154 px hull would appear and vanish with 106 px still showing. The hull (`BOB_DHULL`, 154 x 44, 2 frames, **no mask**: it is drawn before anything that could be under it, as a plain copy onto the empty buffer, half the blitter words of a cookie cut) is one BOB while its left edge is on the screen between x -48 and 214 (`DEST_WHOLE_MIN`, `DEST_WHOLE_MAX`, asserted against the buffer in `main.c`); beyond that four 48 px pieces (`BOB_DHULL0-3`, 48 / 48 / 48 / 10 px, **views of the same bitmap's columns**, no chip of their own; the bitmap has a zero word after each plane's row for the blitter's extra shift word) are drawn right to left, so that each piece's extra word is the next piece's first, complete: they appear and vanish off screen. `testW2HullIsNeverCutByTheBuffersMargins` walks the hull across the screen and checks every visible column is in a BOB the blitter will draw. (The ship deck and the freighter of slices C and D, 124 and 128 px, still pop in with about 80 px showing: a finding, not changed here: the same views would fix them.)
    - **Memory: the per-mission set (the SPEC v1.23 lever, taken).** Slice E's art as drawn is 15,672 bytes; the hull needs no mask (5,280 less) and the turret is one facing (1,824 of 3,648 kept), so it is **10,928 bytes** in the file (hull 5,808 with its zero word, turret 1,824, turret hit 912, AA 432, barrage 864, whitecaps 1,080), which would still have left 4.6 KB over the 96 KB floor with everything in one block, under the 12 KB the lever was to be taken at. `world2x.bin` is split: the **common set** (radar 5,616, windsock 480, rope 1,440, hook 144, climbing man 288 = 7,968 bytes) is in the block `s_pW2X` allocated at the world's load as before, and a mission's **own part** is a file of its own in a second block `s_pW2M` made when the mission's card starts and freed at the next: `world2x5.bin` (mission 5: the ship deck 5,760) and `world2x6.bin` (mission 6: the freighter and its spray 14,688 and the destroyer's set 10,928 = 25,616). `genericProcess` loads it right after the logic has switched mission and before the picture draws (`missionSetLoad`: the bitplanes off, the same two pictures blank as a world's load, the templates made again over the same slots and cropped, the lists rewritten; world 2's first load does it inside `worldLoad`), so the picture that starts a mission is not slower; mission 4 holds none (its block is freed). `tests/w2chip.agk` plays mission 4 -> 5 -> 6 -> 5 and asserts the chip free after each. **Measured on the a500 (`AGK w2 chipbytes`):** mission 4 139,416 (136 KB), mission 5 133,656 (130 KB, as slice C measured), **mission 6 113,800 (111 KB): 15,496 bytes over the 96 KB floor (4,6 KB without the lever)**; floors 96 / 64 untouched; `tests/w2chip.agk` floors are measured minus 2 KB (134 / 128 / 109 KB), said here: they guard this work, they are not the game's floor. `TPL_MAX` 80 -> 104 (mission 6's 32 template frames over mission 5's 2; +1 KB of program data). The world's load is a little longer (one more file): the scenarios that jump straight to mission 6 wait up to 1500 frames for it.
    - **Frame (vAmiga, a500, the game's meter).** The set piece is the heaviest scene of the game for the blitter: the hull alone (whole, plain copy, erase and draw) is about a third of the picture's blitter words. Measured, `tests/w2dest.agk` (a fight at the strait on skill 1: tells, shells, flak, bursts, two kills): average 62-76 %, worst 96 %, no dropped frame; `tests/w2barrage.agk` (the barrage, the opening, the zone bonus): average 64-78 %, worst 97 % (the picture after the position jump of the test hook), none dropped; mission 6's flight past it (`w2frtr`) worst 97 %. What keeps it there: the hull as one mask-less copy (the first version, four masked pieces, dropped 76 frames of 450), no whitecaps in the strait, the barrage's three bursts staggered 4 frames apart (three explosions on one picture dropped a frame), the bonus line starting 8 frames after the kill, no extra explosion for the disabled ship. The limits asserted are 98 (the scenarios' own; the freighter's flight crosses the strait too). `tests/jets.agk` (world 1, skill 5 crash, limit 97) is layout sensitive: this slice's first main.c put it at 98 with one dropped frame, with no extra instruction on its path; it passes again with the mission-set check moved after `logicUpdate` and the bonus text carried by the quota line's slot.
    - **Native layer:** the new data is two more floppy files (`world2x5.bin.pk`, `world2x6.bin.pk`) and a mission switch that frees and loads a block; the rules are plain C; no new input, no new sound (the shell, the flak burst and the barrage use the gunboat's shot and the explosion).
    - Tests: `testW2Destroyer*` (placement, the tell table and the shell's tell, the ground-threat rules, hit points and states, the disabled ship, the AA's air-only rule, tell and burst, the barrage's clock, tell, markers and blast, the 90 s opening, the draw list, the zone bonus), scenarios `tests/w2dest.agk` (a fight at the strait on skill 1), `tests/w2barrage.agk` (the barrage, the opening, the zone bonus) and `tests/w2chip.agk`; test hooks (Ctrl+L, then; wait a second between two): D to the destroyer, B the barrage in 2 s, Y the opening in 2 s, R every radar site down.
    **Winch and loading polish** (v1.44; branch `w2-freighter-ux`; Paul's playtest of the merged build, 2026-11-25: positioning the chopper over the sinking freighter and the mission 5 ship deck is "a little klugey", and while people load from the freighter "the group neither decrements nor moves". Studio proposal, pending Paul's playtest; slices C and D above are changed only where this block says so; the rope, the 50 frame climb (one person a second), the exposure rules, the timer and the chip are exactly as they were):
    - **Why positioning was awkward (found in the code, not guessed).** (1) The box was 24 x 20 px and the hover limit 0.5 px/frame on every skill, while the chopper's drag is 1/16 px/frame per frame: from cruise (3 px/frame) a stop takes 48 frames and about 70 px of coasting, so a stop inside a 24 px window needs a reverse at the right moment, on skill 1 as on skill 5. (2) A frame out of the box (a 1 px drift, the last of a gust's 0.25 px/frame) pulled the rope up at once and the next hover started the 12 frame drop again: the hover had to be unbroken. (3) The two lamps lied: they turned yellow when the chopper was in the box by position alone, whatever its speed, so the usual state on the way in (in the box, too fast) read "ready" and nothing happened; they also blinked out a quarter of the time. (4) The box was only 20 px tall, so a chopper coming down from cruise altitude had to arrive in the band slowly as well. (The wind was already handled: the gust never starts within 100 px of the site's slot on skill 2-3, none blows while it winches, none on skill 1.)
    - **The winch window by skill** (skill 5 is slice C's numbers, unchanged: "keep skill 5 demanding"; GODMODE plays as 3; `g_pWinchGrow`, `g_pWinchUp`, `g_pWinchTol`, `g_pWinchGrace`, `g_pWinchCatch`, in the difficulty tables test):

      | skill | box width (px) | box height above the floor (px) | hover speed limit (px/frame) | rope kept this many frames out of the box | capture ring (px) | settle |
      |---|---|---|---|---|---|---|
      | 1 | 56 | 36 | 1.5 | 24 | 12 | yes |
      | 2 | 48 | 32 | 1.25 | 18 | 12 | yes |
      | 3 | 40 | 28 | 1.0 | 12 | 8 | yes |
      | 4 | 32 | 24 | 0.75 | 6 | 0 | no |
      | 5 | 24 | 20 | 0.5 | 0 | 0 | no |

      The box stays centred on slice C's box (the radar dot does not move), so it only grows. **Grace:** out of the box (or too fast) the climb is paused as before, but the rope stays down for the grace frames and the hover counts as winching; a person already climbing is not lost; at the end of the grace the rope is drawn up and the hover starts again (12 frames), as before. A full cabin, an empty deck, a dead chopper or a sunk ship end it at once (no grace). **Capture ring (skill 1-3):** within the ring beside the box, at no more than twice the speed limit and inside the box's height, the chopper is nudged into the box by 0.5 px/frame (the pad guide's nudge; inside the box nothing pulls). **Settle (skill 1-3):** once the rope is out the sideways speed loses 1/16 px/frame more than the drag, so a released stick stops in half the time; it is less than the stick's push (2), so it never holds the chopper in place. Skill 4-5: no pull, no settle.
    - **The lamps say what the winch does.** Two lamps at the ends of the (now wider) box, shown within 150 px as before: **red, blinking** (a quarter off) outside the box; **yellow, blinking fast** (4 frames on, 4 off) in the box but too fast or not yet low enough: "slow down"; **yellow, steady** while the winch holds (the hook is falling or the rope is down). No new art: the two existing lamp frames and three blink patterns.
    - **Loading is visible, a person at a time.** The group on deck is drawn as up to `DECK_GROUP_MAX` (3) people waving, in fixed slots aft on the deck (the BOB's left x on the hull: ship 96, 88, 80; freighter 98, 92, 86; the first the far end, the last the end nearest the rope, in front of the deckhouse), standing for all the people waiting: `ceil(waiting * 3 / 16)` of them, so the group visibly thins out as the count falls (16 to 11 waiting: 3, 10-6: 2, 5-1: 1, none: 0), and each person in turn steps out and runs. (Five were built first and dropped frames on the a500, worst 100 % against 88 %: each BOB on this screen costs about 4 % of a frame; three is what the slice C scene already drew.) A person's 50 frames: **the first 22 (`DECK_WALK_FRAMES`) he runs out of the group to the rope's foot** (the run frames, from the slot the group lost, or the near end while the group is full, towards the chopper's x as it is), **the other 28 he climbs the rope** (the climbing frames, from the deck up to the belly), and he comes aboard at the 50th (`EV_BOARD`: **`aboard` + 1, the HUD's ABOARD number goes up by one, `SOUND_SFX_BOARD`**: the existing effect, once per person, played like every effect by `soundPlay`; no new sample, no new channel use, nothing on channel 2 beyond what section 9's rotor claim already allows). The person running or climbing is not in the group (`waiting = deckLeft - 1` while the rope is out). Paused (out of the box past the grace) he stands in the group again and starts his run when the rope is out. The rate is unchanged (one person every `DECK_PERSON_FRAMES`, 16 in 16 s); the loading now shows it.
    - **Cost.** Chip: none (the hostage and climbing frames; no new BOB). Per frame: the same BOB count as slice C (3 people, one of them the runner or the climber; the steady lamp is shown in the quarter of the frames the red blink hides, no more at once than before); the frame budget is checked in `tests/w2deck.agk` and `tests/w2frtr.agk`. Floors 96 / 64 not touched. **Measured (a500, game meter, none dropped):** `w2frtr` worst 98, `w2radar` 96, `w2play` 84, `w2deckslop` 85, `jets` 92; **`w2deck` (skill 1) worst 97 against its own limit of 90 (88 before; it fails on a500 and a500-ks31, passes on aros and a1200): the limit was not loosened, the cause is open** (the BOB count is the same; with the old tables and the new drawing it is 89, with the old speed limit alone 92: the worst frame moves with when the rope starts, but which frame it is has not been found; needs a per-frame trace).
    - **Cost note, 2026-11-26: the open `w2deck` cause, found (branch `w3-m7`).** The world 2 scenes (`w2barrage`, `w2deck`, `w2dest`, `w2frtr`, `w2radar`) rose 2-3 points on the a500 at the commit that added world 3's shadow call (`d92ddc0`: `w2deck` worst 97 -> 100, 1 dropped, executable 294,580 -> 300,212 bytes). Cause: `drawAdd` was a plain `static` function that GCC inlined at its ~35 hot calls only while the unit stayed under its inline-growth limit; one more call (the shadow's) tipped it, `drawAdd` became a real function and every world 1-2 picture paid the call overhead (profile, per-function samples against the commit before: `drawAdd` +9,682, `drawAddS` -2,828 of +11,076 in all, 1,418 frames, a constant ~5 raster lines a picture, 1.5 points on every frame; the same "layout noise" that flipped `jets` four times on unrelated code in v1.40 is very likely this). Fix: `static inline __attribute__((always_inline))` on `drawAdd` (`fdd5305`; the executable is 156 bytes smaller). Measured after (a500, game meter, none dropped): `w2barrage` 95, `w2deck` 97, `w2dest` 96, `w2frtr` 98, `w2radar` 96, `w2play` 85, `w2deckslop` 86, `w2patrol` 87, `w2over` 90, `w2sea` 70: **headroom against the 98 limit is 0-3 points; mission 6's flight (`w2frtr`) has none**. The a500's world 2 load is 405-410 ticks (the scenarios wait 525). Limits untouched.
    - **Tests (red first):** unit `testW2WinchTablesBySkill`, `testW2WinchBoxWidthBySkill`, `testW2WinchSpeedLimitBySkill`, `testW2WinchGraceKeepsTheRope`, `testW2WinchCaptureRing`, `testW2WinchSettles`, `testW2DeckLampsSayWhatTheWinchDoes`, `testW2DeckGroupThinsOut`, `testW2DeckPersonRunsToTheRopeThenClimbs`, `testW2DeckLoadingCountsOnePerPerson` (ship and freighter); scenarios `tests/w2deck.agk` (a slow-but-not-0.5 approach that used to fail) and `tests/w2frtr.agk`.
  - **The program**: the unused ACE code was in the executable (the tile and scroll buffers, pak files, chunky and fix-point maths: 77 KB);
    `-ffunction-sections -fdata-sections` and `-Wl,--gc-sections` (CMakeLists.txt, `-D AGK_GC_SECTIONS=OFF` for `agk profile`, which maps code by
    object file) drop it: 325,364 -> 248,464 bytes with all of this gameplay in it (332,536 without the link change). AROS's first picture
    1976 (2347): `tests/memory.agk` asserted 2100 at this slice; raised 2100 -> 2300 on 2026-11-24 (coordinator, pending Paul's veto): the merged build grew ~14 KB (world 3 ~9 KB, sea ~3 KB) and AROS loads ~11 frames per KB; main 7fc7e09 measured 2014, the merged build 2179; the harness hard limit is ~2900-3000. Prove It: AROS boot time is a test-bench number, not a player-facing limit on real Kickstart. The new setup code is compiled for size (`COLD`, `-Os`: `bobsBind`, `padCompose`, the
    routes, `boatsPlace`), and the pad and boat functions called every frame are small, not inlined.
  - **Frame** (`tests/w2play.agk`, asserted: no dropped frames, worst 85; the game's meter, a500): the walk to a pad and back worst **81 %**
    (boarding 73 %, unloading 81 %), flight over islands and boats `tests/world2.agk` worst 63 % (card window 63 %: the same as before this slice,
    the strip map made at the load), average 37-53 %; the game's world-2 numbers grew by the objects (a barracks 3 %, a pad 5 %, a boat 2 %).
    World 1 (`tests/perf.agk`): worst 68 % (67 before; the world and boat tests in the hot paths).
- **Sprites:** 0-3 the chopper (32 px, 15 colours, attached pairs, a pose per frame: its 32 frames sit in
  chip once, in the floppy art's block; sprite DMA reads 4 blocks of 352 bytes, one per copper buffer and
  rotor phase, which one queued blit refills only when that buffer's pose changes); 4-5 weather
  (13 items stacked down each channel's DMA list, slid by the CPU); 6 the far sky's wisps or stars
  (behind both playfields, priority code `0x1B`); 7 lost to the fine-scroll fetch.
- **World 4 searchlight beams (hardware, branch `w4-beam-spike`, phase 2; `docs/W4-BEAM-SPIKE.md`, 2026-11-26; vAmiga numbers, WinUAE not run).**
  Paul accepted the copper-chain look. Two beams (A 100 lines, B 87: the converter's cap is 100) lean toward each other between **20 and 70 degrees from vertical** (slope 23..176 in 1/64 px a line;
  `logicBeamSlope`, `BEAM_SLOPE_MIN/MAX`) and cross. Each is a **chain** in the copper list: a WAIT, then the MOVEs of COLOR00 for halo, core, halo and the line's own colour (5 entries; 8 px a colour above line 88, 16 px below, 24 / 48 px a beam);
  towers and the far skyline hide it for free. The per-picture work is the WAIT's HP byte only, written by a 68000 loop (`src/beamwrite.s`, checked against its C twin by `Ctrl+L, C` x4: `AGK beam check=1`) from a table that holds the clamps.
  **Lists:** the beam level's two copper lists have room for the chains (935 entries each, 6,388 B against main's 2,648 B); they are made in `worldLoad` (OS on, no game list shown) and given back when another world loads: worlds 1-3 are main's chip to the byte
  (a500 world 1: 105 KB free, floor 96). **Budget (a500, the beam flight, 50-frame windows):** chains neutral 29-30 % average / 40 worst; with the 68000 writer **47 % / 63-67 in flight, 54-70 % / 74-82 in the intro and the strip's first columns** (the spike's C writer: 125-137 %, 25 fps);
  the writer is +17 points. **Limits (new, beam scenarios only):** `beamquiet` `expect-max-load 85` and no dropped frames; the other beam scenarios assert no dropped frames. The first 12 pictures after the lists are written are not metered (the card's start with the bitplanes just on).
  **Rebased onto w3-m7 (2026-11-27):** the beam level (`Ctrl+L, W, 0`) started out as the real mission 7 map (hangar, lodges, the 4096 px radar, the card's staging, AA nests): measured with that, a500 `beamquiet` worst 93 (a500-ks31 95) against the limit 85 and `beamload` 8 dropped frames (a500 112 %, ks31 111 %): the beams (+12 points) on top of mission 7's own 77-80 did not fit. **Stripped (decided by Paul, option a):** `logicBeamLevel` (called by `beamStart` after `logicStartAt`; `tGame.beamTest`, cleared by every mission start) keeps mission 7's terrain, sky and chopper and drops what a beam test does not measure: the pads, lodges and hangar are not drawn (`w3Draw`), the roofs are not floors (`w3Roofs`), the nests are down (no flak), the HUD radar strip is cleared and not redrawn (`radarUpdate3` skipped). The limits stay: `beamquiet` `expect-max-load 85` and no dropped frames, `beamload` no dropped frames. Measured stripped (vAmiga, worst 50-frame window): `beamquiet` a500 76, a500-ks31 75, no dropped frames; `beamload` clean (95 / 94); `beamlock` 77; `beamchip` 73; w2frtr (a500-ks31) 97 and w3m7 80 unchanged. The six beam goldens changed with the picture (no lodge, pad, hangar or radar dots).
  **Stipple fallback** (`Ctrl+L, V`; auto after four pictures over 95 % with `Ctrl+L, A`): three dotted blitter lines a beam in PF1's plane 2, queued at the picture's start through a line queue of their own (no CPU wait): +25 points over neutral, so on the A500 it costs more than the
  copper beams now (it is the look that covers towers and the spec's switch; a last rung "beams off" would be the budget fallback). **Not built:** the chopper's flash (15 colour MOVEs in the list's vertical blank, 0 sprite channels), the flare on a lock (a BOB, 0 channels), the wisps (see the sprite budget below).
  **Sprite budget for World 4:** 0-3 the chopper, 4-5 the weather (their colours 25-27 are also the chopper's), 6 the far sky (colours 29-31), **7 lost to the fine-scroll fetch**: the wisps of STYLE-world4 (four 16 px sprites on 4-7, or 32 px on 6-7) do not fit; four 16 px wisps on channel 6 alone,
  re-positioned by the copper, do; channels 4-5 only in a weather-free world and with the chopper's colours. Debug keys (each after `Ctrl+L`): `W 0` the beam level (world 3 mission 7's terrain at night, stripped: no buildings, nests or radar), `V` copper / stipple / off, `A` auto fallback, `F` freeze the sweep, `C` diagnostics (1 no writes, 2 the C writer, 3 no sweep, 4 the check).
- **BOBs:** 13 types, `DRAW_MAX` 96 a frame. Limits: 3 player shots, 6 enemy shots, 5 tanks, 2 jets,
  3 mines, 6 explosions.
- **Frame budget (A500):** `tests/perf.agk` (a whole trip: 16 boarding, 16 running into the hangar)
  asserts `expect-max-load 83`; the heaviest picture measures 80% on a500 and a500-ks31 (the game's
  own perf counter; `agk profile` 81%, average 35%), about 20% short of a dropped frame. It was 82%
  at v1.2 and 85% (profile 86%) after the deep rotor and jet fairness merged; the perf trim won it
  back without changing what is played or heard: last picture's BOBs are erased in the top border
  while the HUD types, the HUD's numbers take one DIVU a digit, and the pacing sample never shares
  a picture with the status line. No dropped frames. Target (average <= 70%, worst < 100%): met.
  v1.9 (the frame-budget pass, measured on a500 and a500-ks31): `tests/perf.agk` 81% -> 70%; the skill-5
  loss among explosions (`tests/jets.agk`, now asserted: no dropped frames, `expect-max-load 97`) 180% with
  11 dropped -> 96% at the crash's first two pictures, 82% before it, the jet's warning 98% -> 57%;
  `tests/hiscore.agk` (asserted, 90) 135% -> 83%. In the 6-plane lines the bus is full and the program
  runs from slow RAM, so CPU instructions and blitter words share one budget: the per-picture BOB loop is
  68000 assembly, the message and HUD text draw only the letters that change, sounds and the serial report
  run after the swap, the wreck's sprite refill is half. A picture waits for the vertical blank after its
  swap (review A3), so an overrun costs a frame, never a torn one. The ~90% target at the crash is not met.
  **v1.40 (the headroom pass, no design change, every golden identical):** `jets` (skill-5 crash, limit 97) had flipped to 98 with a dropped frame four times on unrelated code; it was layout noise on a 97% frame. Real savings (CPU in the 6-plane lines is ~27 bus cycles a line, so instructions are the budget): the people's erase areas merge into one clear (`erasesMerge`/`erasesMergeAsm`, 4 or more people, only below the message rows), the lost chopper's text types from a per-line plan (`msgTypeFast`; LOST/CLEAR/OVER/VICTORY, not the hall of fame, whose 7 planned lines cost it 10 points), `msgCoverAll` stops at the last person, the cover/fix bookkeeping visits only flagged lines, `textType` stops scanning once the budget is spent, `chopperDestroy` stops at the last person aboard. Worst frame, a500 (a500-ks31): jets 97 -> 92 (92); hiscore 85 -> 83 (84); after-numbers also hiscoreesc 83 (84), hiscorekeys 83 (88), perf 65 (66), w2play 82 (83); aros jets 74, a1200 40. Before-numbers other than jets and a500 hiscore were not captured. `tests/jetsload.agk` guards the crash at 94 and checks the typed text against shots recorded from the old build. `jets` keeps 97. Music/sfx interrupts (ptplayer) still add 10-15 lines at random pictures.
- **Memory:** executable 318.2 KB in slow RAM (phase 0 and songs pay-back; 425.6 KB at `b9d5987`); `expect-min-chip-free 64` (KB) on every
  profile, and 96 in `tests/memory.agk`. Kickstart 3.1's chip RAM was the binding limit when it dipped below 64 KB; earlier
  builds measured lowest chip free 95 / 88 / 155 KB (a500 / ks31 / aros); at v1.2 85 / 83 / 158 KB (a1200 1075 KB); at
  v1.6 73 / 66 / 149 KB (a1200 1058 KB); after the pay-back 119 / 153 / 159 KB (a1200 1153 KB). While the program fills
  the 512K slow RAM, every KB it grows is a KB of chip RAM: watch `fast=` in the `AGK mem` lines (49 KB a500, 8 KB ks31).
  **The logo's memory (v1.40):** the boot logo's picture and two copper lists (~46 KB) are freed at the second picture after the splash, in one OS trip before the title's colours (`AGK splash freed`; nothing shows them again). Chip free in world 1 play: a500 105 -> 151 KB, a500-ks31 139 -> 186, a500-aros 145 -> 192, a1200 1214 -> 1261; the largest single piece stays 105 KB (the freed blocks are separate holes). `tests/splashfree.agk` guards 149 KB (a500 151 minus 2: a guard, not the game's floor); the floors stay 96 (`memory.agk`) and 64.
  **The merged build (v1.41, branch `integration`: main 7fc7e09 + w2-slice2 + bomb-hint + w2-sea-anim + w3-pilot; not a design change, no new feel numbers):**
  the five branches were each gated alone on main 5f60f11; together their pictures added up, so the merge paid with real savings and deferrals, never with a
  raised limit or a lowered floor (the limits stay: jets 94 in `jetsload`, 97 in `jets`, 98 in the world 2 scenarios, 90 in the hall of fame, floors 96 / 64).
  Measured per function with the profiler (the map's `.text.NAME` sections): after bomb-hint joined slice 2 the a500 had hiscore 91, w2barrage / w2dest 100 with a dropped frame,
  w2frtr 98-100. Fixes: (1) `msgFixOnly`: letters an erase crossed under a settled key (an explosion over a typed line) are redrawn without the text body's set-up (18-31
  raster lines); (2) the typing plan also serves GS_PLAY (the bomb prompt, one line) and its fast path erases a line that is to be blank by typing spaces over it; letters crossed
  while a text is still typing take the fix path and then the plan (hiscore 91 -> 87: the prompt types in its play part); (3) on a mission card the typing waits ONE picture behind
  a picture that redrew part of the HUD radar strip (the card's 7th and 8th pictures, a barracks opening: 60-90 raster lines), fixes never wait; (4) the freighter's timer bar
  only clears the pixels it lost (a byte at a time) instead of redrawing both rows (pixel-identical); (5) a bomb prompt is a key with something to say, so jets-headroom's
  "a new key with nothing to say settles at once" no longer applies in GS_PLAY while a hint is up (otherwise it never typed: `tests/hint.agk` red, then green).
  World 3 is `g->world` 2 (`logicIsW2` / `logicIsW3`): every world-2-only rule that slice 2 and the sea wrote with `g->world` now asks `logicIsW2` (deck, gusts, radar sites, destroyer, the
  jet and boat attack token, the card map, the mission BOB part); world 3's wall bump moved to its own event byte (`events5`, `EV5_BUMP`) because slice 2 owns `events3` / `events4`; world
  3's BOBs sit after the missions' parts in the BOB enum; world 3 clears the people run so `erasesMerge` and `msgCoverAll` never lean on world 2's draw order there. Known and left alone:
  after a Ctrl+L, W jump from one card to another the card keeps the previous card's map (the buffer's lit flag is only cleared when play starts); the goldens of `w3load` record that.
- **Kit techniques used:** `blitq` (blit queue), `copw` (raw copper writer), `text`, `pack` (the
  packed logos), `perf`, `asmmodule` (the per-picture BOB loop, `src/objblits.s`, its C version kept
  beside it as `OBJ_BLITS_C`), ACE's ptplayer for the music mask; our own splash and title copper
  pictures. Not used: `wavescript`, `longmap`, `modcredits`, `agahud`.
- **A1200 extras** (chosen at runtime, A500 unchanged): the 24-bit sky (4 MOVEs a line, all 172
  lines, also on the title); the 224-colour title logo (8 planes at 1x fetch, palette loaded in the
  vertical blank in banks of 32); quarter-pixel parallax (mountains 0.75 px/frame, hills 1.5, at
  full speed, instead of 0,1,1,1 and 1,2,1,2); colours 29-31 written by the copper (a CPU write
  between a line's two LOCT MOVEs would set only the low nibbles); FMODE 0, BPLCON3 `$0C00`,
  BPLCON4 `$0011` set in every list (Kickstart 3.1 leaves BPLCON3 at 0, which gave 1.0 wrong band
  colours on an A1200). Not tried on real hardware (section 12).

**Planned for the full game (approved, not built; 26 work items in `docs/CONTENT-PLAN.md` section 6 with tier and size).**
- **Per-world arena and loader:** a world file (packed bands, BOB sheets, terrain tiles, map) loaded from the floppy into one reused chip arena (kit `loading`). **Band layout table:** the copper builder reads each world's lines, heights, speeds and palettes from a table (amiga-hw).
- **Terrain strip** (amiga-hw, large; spiked first): a 1:1 PF2 ring buffer streamed a column at a time, a cloud-ceiling strip, the COLOR00 haze behind it; the copper list (465 of 496 entries used) must be enlarged for the strip, the ceiling strip and searchlight beams (about 3 KB chip more, estimated). *v1.11: world 2's low strip is built ("World 2's display" above); the tall strip and the ceiling strip are world 3's.* **Water:** the perspective floor as a sea with a BPLCON1 shimmer.
- **Height-map logic** (amiga-game): `floorAt` / `ceilAt`, wall bump, altitude above the floor, enemies and people follow terrain.
- **Set pieces and garrisons** with `wavescript` and its pacing checker. **Program diet:** resident title and world-1 art and samples move to disk; the executable stays at 430 KB or less. (Phase 0 did the chopper, the BOBs and the bands: 348.9 KB; the songs, 33 KB, followed in v1.8: 318.2 KB. Not moved: the sound effects, 62 KB of samples in the program, which play in the air where nothing can load.)
- Frame budget: terrain streaming, more units and long maps get a measured budget; the target stays average <= 70%, worst < 100%.

## 12. Production

- **Order of work (as it happened):** the engine and a first trip (1.0, 2026-11-04) -> smooth
  camera, shadow, weather, far sky (11-08, 11-09) -> HUD polish, the rotor sound, jets you see
  coming -> A1200 extras (11-09) -> the tank tell, dithered sky, quarter-pixel bands, mission card,
  hall of fame and demo (11-11) -> this spec.
- **Order of work for the full game (approved, not built):** phase 0 spikes and mock-ups (terrain strip, arena and copper list sizes, art mock-ups for worlds 2 and 3) -> phase 1 foundations with world 1 unchanged (every existing golden identical) -> phase 1b the ground-threat loop in world 1 (gate A) -> phase 2 world 2 as the vertical slice (gate B) -> phase 3 world 3 (gate C) -> phase 4 world 4, the finale and the ending (gate D) -> phase 5 disks, save, credits, AROS, perf, release. About 15 weeks, plus or minus 40% (estimated). Each gate is a build Paul plays. Features ship behind disabled flags and merge within a day or two.
- **Art gates for each world:** a `docs/STYLE.md` addendum, a reference mock-up approved by Paul, a pilot set approved by Paul, then the full pass; no visible bands, the perspective-floor standard, no flat-topped cut-offs.
- **Milestones:** playable core done; one complete mission done; three missions done; polish
  (art pilot landed 2026-11-11, approved by Paul); release v1.0 shipped (zip with ADF, README, GIF; no `CREDITS.txt`
  yet, none needed). Attract loop and hall of fame done.
- **Playtests:** outside playtests: none recorded. Complaints go in as tuning tickets.

**Acceptance criteria** (state as recorded in the commit messages at 2c0c4f9; **not re-run for this spec**)
- [x] `agk unit` passes (54 tests in `tests/unit/test_logic.c`)
- [x] `agk test` passes on a500, a500-ks31, a500-aros, a1200 (14 scenario files, per-profile goldens where intended)
- [x] no dropped frames in `tests/perf.agk` (max load 83% asserted, 80% measured)
- [ ] the pacing checker passes section 5's targets: **no checker exists** for this game
- [x] tells on every tank shell, unit-tested and scenario-tested (`testNoShellWithoutTell`, `tests/tell.agk`)
- [ ] boss anti-stall: **n/a** (no boss); no set piece
- [ ] the 512K master boots: **no**, error 103 at load, needs 1 MB (measured, section 2)
- [x] a release zip with README and the demo video (`build/release/first-1.0.zip`); no `CREDITS.txt`

**Prove It** (what each recent feature needs on WinUAE or real hardware, and who runs it. vAmiga is
the test bench, not the player: it ignores AGA BPLCON1's 35 ns bits, records mono audio and has a
writable disk.)

| feature | what proves it | who | state |
|---|---|---|---|
| quarter-pixel parallax on a real AGA machine | an A1200 (or WinUAE A1200 preset) in play: mountains and hills scroll without judder, no seam opens between bands | Paul on real A1200 | **unproven**; the copper values are checked in `tests/parallax.agk`, the pixels cannot be (vAmiga drops the bits) |
| write-protected disk path for the hall of fame | the real floppy or a Gotek with the write-protect tab set, or WinUAE with the ADF read-only: after a high score, "DISK WRITE-PROTECTED: NOT SAVED", no requester, no hang; then writable: "SAVED TO DISK" and the file reads back at the next boot | Paul, real floppy or WinUAE | **unproven** (vAmiga's regression disk is writable) |
| 24-bit sky and 224-colour title on a real A1200 | by eye on real hardware or WinUAE AGA: smooth sky, no steps; `tools/checkaga.py` already checks vAmiga screenshots pixel by pixel | Paul | README: "hasn't been tried on real hardware yet" |
| line-dithered OCS sky | by eye on a CRT and an LCD: half steps read as a smooth gradient, no visible flicker or lines | Paul | unproven (`tools/checksky.py` checks the table, not the look) |
| tank tell (16 frames) readable in play | played: the barrel-up flash is noticed before the shell on a real display | Paul playtest | unproven by a person |
| deep rotor thump by ear | listened to on speakers and on headphones in WinUAE: a heavy whop-whop at 5 a second, faster with speed and climb, a louder spin-up at lift-off, full not thin, no clicks at the loop; with the A500's LED filter on and off | Paul | unproven (agk records it; previews in `sound-preview/rotor`; nobody has judged it by ear; v4, 2026-11-16: the loop made at twice the rate and a softer slap after Paul's 2026-11-14 playtest, WinUAE recordings and previews in `C:\Users\admin\Downloads\rotor-v4`, still **unproven by ear**: listen to before-* and after-* there, then in play at hover, cruise, climb, descend, loaded, damaged and at lift-off) |
| initials typed on a real keyboard (v1.10) | WinUAE (and a real A500 if possible), a PC keyboard through the host-to-Amiga key map: a score that ranks, then letters with and without Shift, digits on the row and on the keypad, Space, Backspace, Return; Esc ends the entry with the score on the table and the game carries on to the title (never quits); P and M in the middle of an entry type or do nothing, never pause or mute; German-layout Y/Z swap noted (US positions); the stick still works and mixes with the keys | Paul, WinUAE with a real keyboard | **unproven** (vAmiga injects raw codes: `tests/hiscorekeys.agk`) |
| attract loop and demo | left alone 12 s + 8 s: the hall of fame, then the demo plays the same trip and ends with 16 aboard; fire returns to the title | Paul in WinUAE | scenario-tested in vAmiga only |
| boot time from a real floppy | fire-to-play measured with a stopwatch on a real A500 or WinUAE at floppy speed | Paul | **not measured** |
| damage and its blink (decided by Paul, 2026-11-11) | WinUAE, play: take one hit and see the smoke, the slower flight, DAMAGED in the HUD and 2 s of blinking; take a second hit during the blink (nothing happens) and after it (the chopper is lost); land on the pad and see it repaired | Paul | unproven by a person (scenarios check state, the first picture and the HUD pixels) |
| the jet's tell | WinUAE, play at normal: the nose-and-engine flash is noticed before the missile; the missile never comes from beyond the screen edge | Paul | unproven by a person |
| shell and missile speeds | WinUAE, play: shells (1.5 px/frame) and missiles (2.5) read as dodgeable but still threatening; the tank gap 85 and the jet gap 40 keep the game hard enough | Paul | unproven; the compensation is a guess |
| the bomb prompt (v1.19) | WinUAE, a new game on the keyboard (arrows, Space, X): fly left towards the first barracks: HOLD DOWN, THEN FIRE: BOMB appears under the score bar, a second later BTN 2, THEN FIRE: BOMB, and it is readable over the sky and clouds; do it (hold Down a second, Fire, Fire): the line changes to FIRE: BOMB   UP AND FIRE: GUNS and, after 3 bombs, nothing more is ever shown in that game; a new game shows it again; no flicker or tearing in the message line, no slowdown when a jet or smoke crosses it; chip free unchanged | Paul | **unproven by a person** (the scenario `tests/hint.agk` and `testHint*` check the rules and the pixels in vAmiga; chip free and the frame budget were measured: no change in chip, `jets` maxload 97 as before) |
| the tank quota | WinUAE, GODMODE 5 or normal: after 10 kills in a mission QUOTA 10 shows on the HUD and further tanks score nothing | Paul | scenario-tested in vAmiga only |
| world 2's display (v1.11) | WinUAE A500 (Kickstart 1.3 and 3.1, cycle-exact) and A1200: Ctrl+L, W, 4 / 5 / 6, fly the whole map both ways at full speed: no strip column popping in at either edge, no tear or wrong colour on lines 179-180 and 207-208 (the copper's palette and pointer switches), the sea's rows lean and shear smoothly, no seam between the sea and the strip, the islands appear whole under the card; on a real floppy, how long the card's load takes | Paul | **unproven**: vAmiga only (`tests/world2.agk`, `tests/world2pal.agk`; copper timing by a COLOR00 probe, `W2_COP_PROBE`) |
| world 2's gameplay (v1.13) | WinUAE A500 (Kickstart 1.3 and 3.1, cycle-exact) and A1200, Ctrl+L, W, 4 at skills 1, 3 and 5: the card's strip map reads; the pad's H, chevrons and lamps read at 1x from landing height and the landing feels forgiving (6 px tolerance, the nudge on skill 1-3, a 48 px pad on skill 4-5); the splash and the soft stop at the water; a gunboat's barrel rising and its lamp flashing are noticed 12-22 frames before the shell on a real display; the people come out six at a time without the rescue feeling slow; the unloading run into the hangar; no stutter with a pad, a barracks, six people and a boat on screen (real A500 timing: the game's meter is vAmiga's); the whole of missions 4-6 on the floppy with the card's load (how long it takes) | Paul | **unproven**: vAmiga only (`tests/w2play.agk`, `tests/w2boats.agk`) |
| the boot logo's memory freed (v1.40) | WinUAE A500 (KS 1.3 and 3.1) and A1200, cold boot: look for any flash or grey screen between the logo's fade-out and the title (the free is one OS trip, about two frames, with the colours still black), then play world 1 with no `AGK ERR` | Paul or anyone with WinUAE | **unproven**: vAmiga only (`tests/splashfree.agk`); the OS trip's look is not visible to the harness |
| world 2's jets (v1.16) | WinUAE A500 (Kickstart 1.3 and 3.1, cycle-exact) and A1200, Ctrl+L, W, 4 / 5 / 6 at skills 1 to 5: in mission 4 at skill 3 the first trip has its quiet take-off and then, about 12 s into the flight, a jet is announced (the radar blip flashes white, the two-beep alert) well before it is on screen, the card says AND JETS at skill 3-5 and not at skill 1-2, its nose flashes before its missile, a landed chopper on a pad is not bombed before its grace, jets and boats take turns, the jet reads against the sky and the sea in all three missions, the skill 1-2 flights stay free of jets in mission 4, and (WinUAE's smaller chip) the game boots and plays world 2 with no `AGK ERR`; Paul says whether "3 jets a trip from the first, the first one late" is enough for "not enough things to dodge" (a playtest check, v1.17) | Paul | **unproven**: vAmiga only (`tests/w2jets.agk`, `tests/chipwinuae.agk`, `testW2Jet*`); the squeeze is vAmiga's model of WinUAE's chip, not WinUAE's |
| the program without the unused ACE code (v1.13) | the game on a real A500 and on WinUAE: nothing the linker dropped was in use (the title, a mission, the hall of fame, the demo, both worlds, the music, all effects; `-Wl,--gc-sections` can only drop what nothing references, but a code path the scenarios never take is the risk) | Paul, WinUAE | **unproven**: all 4 profiles pass their scenarios; no real hardware |
| world 2's animated sea (v1.31) | WinUAE A500 (Kickstart 1.3 and 3.1, cycle-exact) and A1200, Ctrl+L, W, 4 / 5 / 6, hover over the sea and fly the map: the near water sways about 4 px and the swell runs toward the chopper, the glints brighten and fall back, no tear or jump on any line, no seam between the sea and the island strip (lines 207-208), the chopper, its shadow and the boats read over it, nothing flickers on a CRT or LCD; the frame meter stays clear of 100 % in the card's window | Paul in WinUAE (A500 and A1200); a real A500/A1200 shows the BPLCON1 steps on a CRT | **unproven**: vAmiga frames only (`tests/w2sea.agk`: the swell and the pen ramp move the sea's pixels, the same phase gives the same picture on all four profiles) |
| the approved new art (landed 567e6c5) | the scrolled bands show no seam at 1x on a real display; the palette reads on all three missions | Paul after the art merge | pending: Paul on WinUAE/real display |

## 13. World 3 Highlands: the terrain strip and the hardware pilot (v1.30)

Added by the `w3-pilot` branch (the first slice of CONTENT-PLAN phase 3). It is a new section on purpose: it does not
touch sections 1-12 and the version row is v1.30, so it merges beside the other branches' v1.19-v1.24. Status: the **hardware
pilot** is built behind `W3_PILOT` (a debug entry, Ctrl+L, W, 7; mission 7's first screens); everything else in World 3 is
*approved, not built*.

### 13.1 Decisions (Paul, 2026-11-24)
- Peaks stay **100 px** and the flyable height stays **192 px (44-236)**, with **no vertical scrolling**.
- The **tunnel is in mission 8**: a lit rock-roof tunnel (a rock roof hanging from the cloud-ceiling strip, plus a portal BOB).
  There is no dark fade.
- The **cloud ceiling is in M8 and M9 only**; M7 has none.
- The **perspective floor is dropped in World 3** (CONTENT-PLAN sections 2 and 6.2 are amended): the strip is the ground on all its lines.
- The **valley haze** is as drawn (a COLOR00 gradient H to V behind the strip, lines 130-255).
- The M9 enemy helicopter is drawn in one facing and the other is **flipped**; M8 has **no trucks and no AA guns** (the nests carry the ground fire).

### 13.2 Level-design rule: the air gap under the cloud deck
The deck (ceiling strip, lines 44-84) makes `ceilAt` 85 where it is present. A peak 100 px high leaves 51 px of air between the deck
and the crest: less than the chopper (20 px high) can fly through in comfort. **Rule: no stretch with a deck may need the chopper to
pass over terrain higher than 80 px (a gap of at least 70 px).** The route (a pass, a valley, a tunnel) must never force the 50 px
gap. Taller peaks (up to 100 px) are allowed beside a deck stretch only as walls the route goes round or through (a pass lower than
80 px, a tunnel). `logicW3GapOk` checks a height map against it; the pilot map and every future map carry this test.

### 13.3 Display (band table; STYLE-world3 sections 2 and 3)
One table per world drives the copper builder (`g_pBands`, logic.c: the band's first line, its rows, its camera speed as a shift
or 1:1, its palette index; 7 pens per band, dark to light). World 3 in game lines:

| lines | layer | speed | bitmap | palette |
|---|---|---|---|---|
| 24-129 | sky: COLOR00 gradient `sky_top` to H | n/a | none | n/a |
| 44-84 | cloud-ceiling strip (M8, M9 only), 41 rows | 1:1 | ring of 16 px columns | ceiling pens 1-7, loaded at 43 |
| 88-129 | far range, 42 rows | 1/4 | 320 x 42 loop | far pens 1-7, loaded at 87 |
| 130-255 | terrain strip, 126 rows, rows 0-5 empty of rock | 1:1 | ring of 16 px columns, 3 planes | strip pens 1-7, loaded at 129 |
| 130-255 behind | haze gradient H to V | n/a | COLOR00 per line | n/a |

Per-mission pens 1-7 (12-bit): see STYLE-world3 section 3 (the table is the contract: M7 far `345 456 568 78A 9AC DDE FFF`, strip
`112 435 765 C96 9AC DDE FFF`; M8 and M9 as there). Far pens 6, 7 equal strip pens 6, 7 in every mission.

### 13.4 Memory
- The floors stay **96 KB (a500, lowest chip free in play) and 64 KB (with WinUAE's 23 KB taken away)** in worlds 1, 2 and 3: never lowered.
- **One tile bank** for all three missions, **at most 40 top tiles** (the pilot uses 27 of the art's 35); only the palette differs per mission.
  16 rock fills, stored from row 21 (rows 0-20 are never visible: 630 B a fill).
- **The arena** is one chip block made at boot at the size of the biggest world (today 69,832 B: world 2's file and its composed pads).
  Loading a world **replaces** the previous one's art in it, never adds. World 3's content: the pilot is 51,394 B (the file 30,304 B, the
  gradients 2,784 B, the strip's ring 18,306 B); the art pass's levered figures are M8 66,878 B and M9 67,262 B (STYLE-world3 section 13):
  they fit the arena as it is, so **world 3 costs the game no chip**. (The older 62 KB / 71 KB targets were derived from world 2's figures
  before the splash lever below; they are replaced by this derivation.)
- **The ceiling for the arena** (a500, vAmiga; first measured with a `W3_KEEP_SPLASH` switch, removed at the integration, v1.41): the arena is made at boot,
  so every extra byte comes off every world's chip free. The boot splash's 47,840 B are freed at the title (v1.40, merged), so world 1 plays with 151 KB
  (105 KB before), world 3 with 155,592 B and world 2 with 147,384 B before slice 2's sets. **Slice 2 changed the binding world: mission 6's set
  (the freighter and the destroyer) leaves 113,800 B in play (111 KB, `tests/w2chip.agk`), 15.5 KB above the 96 KB floor, so the arena may grow by
  about 15 KB (to about 85 KB) before world 2 mission 6 falls below the floor** (world 1 and world 3 could take about 55 KB more; the per-mission
  lever can move more of mission 6's art to its card). Chip free in play in world 3 (bytes, the merged build): a500 155,592, a500-ks31 190,912,
  a500-aros 197,280, a1200 1,256,520 (the a1200 figure on the merge result; the pilot branch measured 1,287,632 with a smaller program); world 2
  (a500): 139,416 / 133,656 / 113,800 in missions 4 / 5 / 6. With the 23 KB squeeze the pilot measured 132,040 / 167,360 / 173,728 / 1,264,080
  (world 3: a500, ks31, aros, a1200), `tests/w3squeeze.agk` still passes.

### 13.5 Height-map semantics (`floorAt` / `ceilAt`)
A map is one byte per 16 px column: the surface height `h` (px above `GROUND_Y`, 0-100) at the column's left joint, plus a flag per
column (pad). The surface between two joints is the straight line (the tile's profile is its art). Quantised rises per 16 px:
0, 4, 9, 16, 28, 44 (0, 15, 30, 45, 60 and 70 degrees).
- `floorAt(x)` is the highest surface under the skids (x - 10 .. x + 10), as a y; the skids stop there and the chopper never goes
  below it. It lands only where the column is a **pad** (flat by construction, a bench tile); anywhere else the floor is a soft stop
  (no damage, no landing), as water is in world 2.
- **Slopes:** up to 45 degrees (a rise of 16 per 16 px) the chopper slides up the flank as the floor lifts it. **Walls:** a flank
  of 60 degrees or more (a rise of 28 or more) is solid from the side: the chopper's body (half-width 16) stops at it, its vx goes
  to 0, no damage (the wall bump costs speed only), and the bump sets an event for the puff.
- `ceilAt(x)` is the highest y the skids can reach: `CEIL_Y` (44) with no ceiling; under a cloud deck or a tunnel roof, the deck's base
  line plus the chopper's height (20), so its top stops at the base (eased down 3 px a frame, never a pop). The ceiling map is a height
  map too (M8, M9; one base line per 16 px joint, 0 = none).
- A barracks, pad or ledge stands on a bench tile: its y is `floorAt` of its column.

### 13.6 Nest tells by skill
The mountain AA nest raises its barrels (the tell frame: silhouette, a red lamp) before it fires: **26 / 22 / 18 / 16 / 14 frames
at skill 1-5**. The fire frame is the tell held with a muzzle flash.

### 13.7 The pilot (what is built)
`W3_PILOT`: world index 2, mission 7's first screens (foothills with a low pass, a pad on a bench, a nest, the lodge, the pines): a
1:1 terrain strip streamed a 16 px column at a time into a ring in PF2, the far range at 1/4, the haze, the strip fill under the world
card, and the world's art loaded into the shared arena in place of the previous world's (`disk/world3.bin`, `art/tools/make_world3_disk.py`).
Missions 8 and 9 show a "not built" card. No enemy behaviour yet (the nest and lodge are scenery): that is for amiga-game.
Measured in vAmiga (docs/WORLD3-HANDOFF.md has all of it): chip in play as in 13.4 (the world adds none); copper entries 631 (OCS) and
1,333 (AGA) against the lists' 661 and 1,340 (world 2's list is the bigger on the a500, so no growth); frame load 26-47 % average, worst
74 % (the picture after the card's world load); `disk/world3.bin` 30.3 KB, 13 KB packed; the strip streams pixel-exact against the art's
raster at 5 camera offsets (`tools/check_w3strip.py`, a500 and a1200).

### 13.8 Mission 7, Foothills, as a mission (v1.45; branch `w3-m7`)
Status: **playable behind the debug entry** (Ctrl+L, W, 7; `WORLD_COUNT` stays 2, so the game does not walk into it). Missions 8 and 9
keep their "not built" card on the same map (their palettes only). The map is `art/tools/make_world3_disk.py`'s `M7_PTS` through the
art pass's planner (round 4, `w3-style` 24fbd28); the converter writes `src/world3_map.h` (heights, pad flags, lodge / pad / nest x).
- **Map (4096 px, 256 columns).** The base pad's bed is columns 9-12 (x 144-207, the only home: unloading and the repair), the hangar
  stands right of it on a flat bench (x 208, the people run in at its left edge + 12, as in world 2). Four sites follow, each an 8-column
  flat bench (the lodge in its first four columns, the pad bed in the last four: they stand level), at four heights (px above
  `GROUND_Y`): **valley floor 3, mid shelf 43, plateau 70, summit 97**, at x 640 / 1344 / 2176 / 3168. A nest stands on a flat two-column
  rise or shelf beside each site (x 833 / 1537 / 2369 / 3361) and one, the home nest, left of the base pad (x 81, the art's first screens).
  There is no cloud deck in mission 7, so the air-gap rule (13.2) holds trivially; `logicW3GapOk` still passes.
- **People.** 64 people, 16 a lodge (`pBarracks[b]`, the lodge BOB: intact, shot, burning = hp 2, 1, 0; a cannon hit is 1, a bomb within
  30 px 2). A landed chopper calls people within `W2_CALL_RANGE` (160); at most `W3_OUT_MAX` (4; world 2 has 6) are out at once; they wander about half
  way between the lodge and its pad; they run to the hangar at 2 px a frame. Landing is on a **pad bed** only (13.5); a pad that is not
  the base pad boards people but does not unload and does not repair. A lodge's roof (28 px above its bench) and the hangar's (40) are
  floors to stop on, not landings. The mission ends when 64 are saved or dead and nobody is aboard.
- **Altitude above the floor.** `logicAltitude(g)`: the chopper's height over the floor under it (`GROUND_Y - y` in worlds 1 and 2,
  the terrain's surface under the skids in world 3), never negative. The shadow's size and every world 3 rule below use it.
- **Shadow on the terrain.** The chopper's shadow (`BOB_SHADOW`, size by altitude in 16 px steps as world 1's) is drawn on the surface
  under the chopper (`logicW3SurfaceY(x) + 1`), not on `SHADOW_Y`; never on the card. **It is built and OFF by default** (`g->w3Shadow`;
  Ctrl+L, V toggles it): in vAmiga (a500) one more BOB on a picture costs about 7 points of frame load (the shadow: 64 -> 57 % average at
  rest, flight peaks 81 -> 90 %), and `tests/w3pilot.agk`'s flight is held to 85 %. Whether the shadow is worth that (or the world 3 limits
  move) is Paul's call (open question 17); until then the gated build draws none.
- **The card's first pictures** are the heaviest of the game (the strip fills under the card, every BOB is drawn for the first time, the HUD
  types): only the base pad is drawn at first (the radar's redraw is 6 pictures in, as before), then one thing at a time: the hangar at
  picture 9, the nests at 12, the radar's nest dots at 15, the strip map at 18 (`W3_CARD_*`; a BOB costs about 5 points of an A500
  frame; w3pilot measured 100 % and a dropped frame with them all in the first picture). The first picture after the world's load also
  varies by up to 15 points from run to run (the disk's last DMA): 75-91 % with the same build.
- **The nest** (CONTENT-PLAN 4.4, "AA gun site", on a peak; SPEC 13.6): 3 HP (a cannon hit 1, a bomb within 30 px kills), 100 points,
  30 x 24 px, standing on its flat tile (`logicW3SurfaceY(x + 15) - 24`); not drawn while less than 8 px of it is on screen. It attacks with **flak**: a tell of 18 (GODMODE) / 26 / 22 / 18
  / 16 / 14 frames (13.6; the barrels up: frame 1), a **ranging puff** (a `BOB_SMOKE` big puff) at the chopper's position for the last
  `AA_PUFF_MAX` (14) frames of the tell (or the whole tell when it is shorter; the muzzle flash, frame 2, shows for `AA_FLASH` frames
  as the puff appears), then the burst at the end of the tell (a boom, radius `FLAK_RADIUS` 18: the chopper is hurt if its box is in it). The puff stays where it was: a chopper that moves
  more than the radius in those frames is not hit. Rest after a burst: `logicAaGap` (120 / 100 / 85 / 70 / 60 by skill 1-5, +0-15).
  Targets: the chopper alive, the nest on screen, its distance between `AA_MIN_DIST` (56) and `NEST_RANGE` (220) on x. **Fairness:**
  R1: a landed chopper is a target only after `logicGroundDwell` frames landed (never on skill 1-2; 300 / 200 / 150 on 3-5); R2: none
  for `JET_TAKEOFF_GRACE` (100) frames after take-off (`airGrace`); **home is safe**: a chopper landed on the base pad is never a target;
  R3: one tell at a time on skill 1-3, two on 4-5 (`logicAaLive`), and after a tell against a landed chopper no other starts for
  `BOAT_ATTACK_GAP` (150), against a flying one for `AA_PAIR_GAP` (40); R4: every tell is at least 14 frames (unit-tested over
  every skill); R5: the ranging puff marks the impact. A chopper over a nest closer than 56 px is safe from it.
- **Zone clear.** A site's nest down pays 100 (the nest) and +100 (`ZONE_CLEAR_SCORE`, the HUD's left slot says ZONE CLR for 150 frames):
  the site is cleared. The home nest is not a site (no bonus).
- **Not built in this cut** (no art in the world 3 set; CONTENT-PLAN 4.3): missile trucks, AA guns on the benches, jets, wind, the
  radar peak, winch ledges. Mission 7 therefore has **one threat, the nest** (5 of them).
- **Radar.** The HUD radar maps 4096 px at 3 / 64 (`logicRadarX3`: 192 px for the whole map): people, lodges (red when open), the
  chopper, the camera, the hangar; the nests are red dots on the tank row.
- **Card.** "FOOTHILLS", "64 HELD AT 4 HEIGHTS", the brief "A NEST WATCHES EACH LODGE"; the strip map shows the land (x / 16, exactly the
  256 px), the base, the four lodges and pads and the chopper's marker.
- **Hall of fame.** `reached` is the mission 1-9 (world * 3 + mission + 1); **all done is `HI_VICTORY` = 10** (it was `MISSIONS_TOTAL + 1`
  = 7, which now collides with mission 7). `ubReachedMax` 10; a table saved with 7 meaning "all done" reads as mission 7 (a game
  that could end in victory was never released). The table shows "MSN 7"-"MSN 9" and "ALL" for 10.
- **Budgets.** No new chip beyond the lodge, nest, pad and shadow BOBs already loaded; frame load is the pilot's (26-47 % average on the
  a500), the worst picture is the first after the card's world load. Chip floors unchanged (13.4).

## 14. World 4 Harbour City: the converter and its data (v1.48, per-mission files v1.49)

Added by the `w4-converter` branch. A new section on purpose (it does not touch sections 1-13). Status: the **art is approved** (Paul, round 3b,
2026-11-25: `docs/STYLE-world4.md`, branch `w4-style`) and the **converter is built**; **no game code or logic for World 4 exists**: nothing in `src/*.c`
includes the new headers, the program is unchanged, and `WORLD_COUNT` stays 2 (the engine job comes later). World 4 is missions 10-12 (Night Docks,
Burning Block, Last Light), the same display as World 3 minus the ceiling strip (section 13.3's table, `STYLE-world4` section 2).

### 14.1 Decisions carried (Paul, 2026-11-25; STYLE-world4 sections 12-13b)
Copper beams with the PF1 stipple fallback kept and costed, two beams on screen; the 20 degree dead cone above a searchlight tower (a game feature: skills 4-5
may narrow it); the M10 water crossing (33 columns) with no wake tile; haze wisps bigger and paler (64 px, sprite channels 4-7), **32 px wisps an accepted
fallback**; the gunship 80 x 40 with a 96 px rotor; no second vessel; no perspective floor and the mid skyline a strip fill (`MID`).

### 14.2 Files and the converter
`art/tools/make_world4_disk.py` (Windows Python with Pillow and numpy; same shape and options as `make_world3_disk.py`) reads the style pass's own code in
`art/world4/tools` (palettes `w4lib.MISSIONS`, bank and fills `w4bank`, the column planner `w4city.City` with the style pass's three 224-column maps
`w4maps.MAPS`, the far skyline, the BOBs, the wisp shapes) and writes **one file per mission** (v1.49): `disk/data/w4_m10.bin`, `w4_m11.bin`, `w4_m12.bin` (a directory, see below),
`src/world4_art.h` (shared layout, and per mission its file name, size, offsets), `src/world4_map.h` (shared map constants) and `src/world4_m10_map.h`, `world4_m11_map.h`,
`world4_m12_map.h` (a mission's heights, flags, pads, buildings; the engine includes only the missions it has, so the pilot's program carries M10's map alone). It rebuilds each strip from its own
column plan (tile, fill, ring row) as the engine's three blits (clear above, tile, fill below) and **refuses to write** if that is not the art's raster, or if a
column's fill would start above that fill's stored rows. `--check` (stale outputs: exit 1; a leftover `disk/world4.bin` is stale, and is removed when writing), `--art DIR`, `--report` (the arena bytes and each file's raw and packed size), `--full-bank` (every
mission stores the whole 34-tile / 21-fill bank, the STYLE formula). `tools/check_w4disk.py` is the unit-style proof (14.6).

**Why one file a mission (v1.49):** the v1.48 `disk/world4.bin` held the three blocks one after another (114,880 B), but `agkLoadFile("world3.bin.pk", pArena, BYTES)` unpacks a **whole** file
into the arena, and the arena is 69,832 B (section 13.4): the file could not be loaded. Each mission's block is now its own file, `data/w4_m10.bin` (38,656 B), `w4_m11.bin` (36,968 B) and
`w4_m12.bin` (39,256 B; 8-byte alignment pads included), packed by `agk build` as every file in `disk/` to `data/w4_m10.bin.pk` (16,771 B), `data/w4_m11.bin.pk` (16,588 B) and
`data/w4_m12.bin.pk` (16,156 B), 49,515 B together (the single file packed to 49,488 B: the same data, 27 B of extra pack headers and padding). The engine loads one at the mission card, as World 3 loads
`world3.bin.pk`: `agkLoadFile(WORLD4_M10_FILE, pArena, WORLD4_M10_BYTES)`, then `agkPerfSkip()`. Every part offset is relative to the start of its file, which is the start of the arena; the
header has `WORLD4_Mxx_FILE`, `WORLD4_Mxx_BYTES`, `WORLD4_MAX_BYTES` and `WORLD4_ARENA_BYTES` (the converter refuses a file above it) and no longer has `WORLD4_Mxx_START` or `WORLD4_BYTES`. A file name is
10 characters with `.pk` inside the directory `data` (AmigaDOS limit 27 plus `.pk`, `pack.py`). The block is unchanged from v1.48 (same parts, same order, same bytes inside), so the proofs of 14.6 carry over.
**Where the files live, and the AROS boot (v1.49): `disk/data/`, a directory on the floppy.** `agk build` packs a file of a subdirectory of `disk/` to `build/disk/SUB/NAME.pk`, the floppy gets a
directory `data` (the kit's `tools/build`, one level) and the engine loads `agkLoadFile("data/w4_m10.bin.pk", ...)`: `WORLD4_M10_FILE` is `"data/w4_m10.bin.pk"`, and so on. The first cut put the three
files in the root of the floppy (`world4_m10.bin`, `_m11`, `_m12`) and the 4-profile gate found `tests/memory.agk` `bootvbl` (bound 2300, which main meets exactly) at **2369** on a500-aros (a500, a500-ks31
and a1200: 59/59; the executable was the same 310,776 B, and v1.48's single `world4.bin.pk` gave 2300). The cause is the floppy read pattern of AROS's boot, measured with a head-step and track-read trace
in vAmiga (a local patch that prints every DSKLEN read and head step; not in the kit): the boot reads **one extra track for each root-directory entry that shares a hash slot with a name the boot looks up and misses**
(the walk of a slot's chain reads the header block of each file in it to compare names; slots 22 and 4 match `Devs`/`Tools` and `Storage`/`Trashcan`, system names AROS asks the root for: consistent with the data, but which AROS call asks is not identified). The root's
header blocks of the data files sit in cylinders 0-8, the program and the boot files in 39-73, so each such read is a head seek of 35-65 cylinders and back plus a revolution of reading: the trace
shows two bursts, one at about frame 575 (cylinder 3, then 5, before the startup-sequence is read; +56 frames against the directory layout) and one as the game starts (cylinder 8, then 5); together bootvbl is 70 frames later. The new names
collided: `world4_m10.bin.pk` is in slot 22 (`Devs`), `world4_m12.bin.pk` in slot 0; `world3.bin.pk` (slot 4, `Storage`) already paid the same toll in main's 2300. Proof from the trace and ADF
surgery (one `agk test -p a500-aros --only memory` each; deterministic, 2369 twice): v1.48's ADF with the files' data in the unreachable region **2298**; only m10 reachable from the root **2353**,
only m12 **2334**, m10 + m11 **2353** (m11, slot 11, is never looked up), all three **2369**; the three root slots pointed at an unreadable block of cylinder 10 **2355**, at one of cylinder 79 **2305**,
header-only files **2369**, a bad header checksum **2373** (the header is read whether valid or not; the file's data is not); the entries moved to unused slots **2367** (m10 alone), **2353** (m12 alone),
**2334** (all three: other looked-up names collide with other slots, so choosing names is luck, not a fix: the earlier try with the names hashing to 60, 49 and 38 gave 2368); the three files in a
directory **2299** (the root has one entry for them, whose header is read only if its slot collides: **the directory's name matters**: `world4` (slot 30) shares a slot with `m_fanfare.mod.pk` and the Kickstart 1.3 profile (a500) stops after `AGK ready`; `w4` (slot 9) gives 2331 and `world4d` (slot 55) 2332 on AROS; `data` (slot 54) passes on a500 and AROS at 2299), and with `world2*.bin`, `world3.bin` moved in as well **2259**. a500-ks31 shows the same effect smaller
(1529 with the three files in the root, 1505 with all low data files in a directory); no profile but a500-aros has a bound that notices. **Result: bootvbl 2299 (bound 2300, unchanged), 59/59 on all four profiles.**
**The margin, v1.50: the older world files are in `disk/data/` too.** `world2.bin`, `world2x.bin`, `world2x5.bin`, `world2x6.bin` and `world3.bin` (their converters, `make_world_disk.py` and `make_world3_disk.py`, write `disk/data/`) pack to `data/NAME.pk`, and `src/main.c` loads
`"data/world2.bin.pk"` and so on (bytes identical, only the names change; `world1.bin.pk` and the title, logo and `diskart` files stay in the root: the boot reads them). Their root hash slots (`world3.bin.pk` in slot 4, `Storage`) no longer collide with names AROS looks up: **`memory` bootvbl 2299 -> 2259, 41 frames of margin under the unchanged bound 2300**
(about 3.7 KB of program at AROS's 11 frames a KB; the executable grew 24 B, 310,800, for the longer names). The bound stays 2300: it is not lowered, so the margin is the room for the engine pilot's code. `tools/check_w4disk.py` demands the layout (red first: 15 FAIL with the files in the root and the old names). Whether this boot cost is real on WinUAE's AROS or a real Amiga is unproven (14.6): vAmiga's floppy timing and AROS's
`afs.handler` are what the trace shows; a real Kickstart 1.3/3.1 boot has no such bound. Not a vAmiga-only artefact in principle (the same lookups are read by any AROS), but the bound only counts the vAmiga frames.
Each file is a **self-contained mission block** (M10, M11, M12; offsets and sizes in `world4_art.h`), loaded into the shared world arena at its
mission card, replacing the previous art, never adding. A block, every part 8-byte aligned:
`far` (the skyline, 42 rows, a 320 px loop stored twice = 640 px, as World 3's renderer wants), `tiletab`/`tiles` (the top tiles this mission's map uses, 16 x 24, 6 B a
row, the art's own order), `filltab`/`fills` (the fills it uses, each from its **stored row**: WATER 118-125, SHIP 40-125, every other 21-125; the table says each
fill's first row and row count), `plan` (3 B a column: tile index, fill index, the tile's top row in the ring; 224 columns), `skyocs`/`hazeocs` (106 and 126 OCS
12-bit lines, the copper model's `color00`, line-dithered), `skyaga`/`hazeaga` (the AGA 24-bit lines, `logicGrad24`'s rule from the three ends), `wisps` (two shapes of four
16 px sprites, 40 B each with control words, reused at four positions: `g_pW4WispPos`), and the mission's BOBs (3 interleaved planes; a mask part for the masked ones).
BOB sets as STYLE-world4 sections 5 and 7: M10 penthouse x3 (closed, shot, burning; unmasked like World 3's lodge, the open state is the engine's lamp), searchlight base,
five heads, crane, beam pool x2, flare, AA nest x3, pad 64; M11 penthouse x3, fire x4, smoke, beacon x2, enemy helicopter x4 (rotor 0, 1, tell, hit; right-facing, the left is the
mirror), pad 64; M12 penthouse x3, AA nest x3, pool x2, pad 64 and **the gunship parts last in M12's block only** (body 80 x 40 x4 frames, rotor 96 x 8 x2: 10,752 B, loaded at its card).
The header has every offset, count, the per-mission palettes (far, strip, beam core and halo, wisp, sky top, mid, H, V, the AGA ends) and `W4_BEAM_MAX_LINES`.

**The boot cost, v1.52: the program's extension blocks (kit `harness/agk/adflayout.py`, run by `tools/build`).** The jumps of the AROS `memory` `bootvbl` with program size (312,016 B 2291, 315,056 B 2279, 316,556 B 2313, 317,256 B 2314, 319,056 B 2335) were not the root hash collisions (those went with `disk/data/`) but the executable's own extension blocks: a file of more than 72 blocks needs one extension block per 72 data blocks, xdftool parked all nine of ours next to the file header (cylinder 39) and AmigaDOS seeked back there before every 72nd block (a track read, two seeks and a lost rotation each; the DSKLEN trace shows ten visits to cylinder 39 among the program's tracks). The kit now moves each extension block to just in front of its 72 data blocks (a permutation of the file's own blocks; bitmap, directory and bytes unchanged; `tests/test_adflayout.py`, red first), so the load is one sequential sweep. No game code or data changed. **`memory` bootvbl on a500-aros, bound 2300 unchanged:** the build as it is (312,044 B with a 1-byte pad) 2082; +3 KB of dead data 2071; +4.5 KB 2085; +6 KB 2086; +9 KB 2088; +12 KB 2109; +20 KB 2130 (it was 2291 at 312,016 B, margin 9; now margin 218 and about 2 frames a KB, no +-30 steps). Real WinUAE and hardware boot timings are unproven (14.6).

### 14.3 Memory: the real arena (measured by `--report`) against STYLE-world4 section 13b
The STYLE table is a formula; the converter's bytes replace its formula parts. The parts that are not converter data keep STYLE's constants (the ring 17,922, the copper
growth 2,100, the wisp repositions 130, the lamps 120, M11's shared windsock and rope 2,208, M10's beam copper). Bytes:

| | STYLE 13b | converter, formula parts replaced | with the levers taken |
|---|---|---|---|
| M10 | 63,110 | 64,670 (+1,560; 1,182 over the 63,488 target) | **63,486 (2 B under the target)** |
| M11 | 57,694 | **58,036** (5,452 under) | same |
| M12 | 60,910 | **58,114** (5,374 under; the gunship's 10,752 is in it) | same |

Why the figures differ from STYLE: **(1)** the far skyline is stored as a 640 px ring (10,080 B), not 320 px (5,040 B): World 3's renderer fetches 336 px from anywhere in the loop
(+5,040 in every mission; the 320 px figure needs an engine that wraps the loop); **(2)** the plan is 3 B a column (672 B), not 2 (448 B), because the fill index is not derivable from the tile
(+224); **(3)** each mission stores only the tiles and fills its map uses (M10 27 tiles and 19 fills, M11 18 and 19, M12 10 and 15) instead of all 34 and 21: 2,304 / 3,522 / 6,660 B less than the whole bank,
which is what keeps M10 and M12 under the target (with `--full-bank`: M10 65,790 even with the beam lever, M11 61,558, M12 64,774); **(4)** the penthouse (the rooftop barracks) is stored without a mask, as World 3's lodge (-1,620 B a mission);
the gradients (1,392 B a block) were not in STYLE's table and are left out of the formula column.
**Levers taken, in the coordinator's order:** beams capped at **100 lines** (`W4_BEAM_MAX_LINES`; M10's measured beams are 137 and 87 lines, so only the first loses 37 lines x 32 B = **-1,184 B**: M10 64,670 -> 63,486).
**Not taken** (M10's margin is 2 B, which is nothing next to the formula's own constants): a body variant dropped (-630 B and an art change); fills stored from row 30 instead of 21 (every parapet is at row 18 or lower,
so rows 21-29 are never read: -918 B in M10, -972 in M11, -810 in M12; the converter would refuse a taller tower); halo off (-3,584, not preferred).
**What the engine really allocates beside the file** (World 3's measured ring 18,306 B and gradients 2,784 B, section 13.4): M10 66,654 B, M11 61,204 B, M12 61,282 B: all under the arena as it is (69,832 B, section 13.4)
and under the 72,704 B WinUAE cap by 6,050 B or more; so **World 4 needs no arena growth** whatever the 62 KB target says. The three mission files are 38,656 + 36,968 + 39,256 B (blocks of 38,622, 36,948 and 39,234 B plus alignment), **49,515 B
packed** (World 3: 30,304 -> 16,293); disk 1 had 575 OFS blocks free with it (280,600 B of file data; the "543,744 of 901,120 B used, 357,376 B free" this line first said was the image size minus the file sizes, 77 KB too many: 14.39), so the art needs no second disk (the plan's second disk is not built).

### 14.4 The maps (`src/world4_m10_map.h`, `world4_m11_map.h`, `world4_m12_map.h`; shared constants in `src/world4_map.h`)
Per mission, from the style pass's 224-column maps (3584 px; seeds 40, 41, 42): the walkable top of each column (px above `GROUND_Y`, 0-100, **flat across the column's 16 px**: the art draws
vertical walls, so a step between neighbours is a wall at the joint; World 3's map is a height at the left joint with straight lines between, so `floorAt` needs its own reading for World 4), a flag byte
a column (pad bed, water soft stop as World 2's sea, pier, winch roof rail, burnt roof, ship hull, barge, street or quay), the buildings (first and last column, parapet row, setback) and the pad and
winch-roof spans. The start x is the middle of the widest pad bed. The maps are the **mock-up maps**; real level design, scenery and enemy placement come with the engine job.

### 14.5 Display facts the engine job needs
Band table and seams as section 13.3 minus the ceiling strip (`STYLE-world4` section 2); the strip ring and 16 px columns are World 3's. New in World 4: the beams (COLOR00 spans, 8 copper entries a line, 4 px grid, odd lines staggered 2 px; the
angle rule 20-70 degrees from vertical), the haze wisps (sprite channels 4-7, behind both playfields, repositioned by the copper at lines 100, 118, 140, 160; fallback 32 px on channels 6-7: the same shapes' middle columns), the
lit-chopper flash and the flare. The tile bank is 34 tiles of 40 and 21 fills; per-mission indices are in `plan`, so a block is only meaningful with its own `tiletab` and `filltab`.

### 14.6 Proof, and what is not proven
`tools/check_w4disk.py` reads only the three `disk/world4_mNN.bin` files and the header offsets (v1.49: it also fails when a file is missing, bigger than the 69,832 B arena or than 20,000 B packed, when
the header does not name it or give its size, when the header still has `WORLD4_Mxx_START` or `WORLD4_BYTES`, or when `disk/world4.bin` exists; it was red on v1.48's single file before the converter change), rebuilds each mission's strip through a 22-column ring and compares it with the art's raster: **0 differing pixels of 126 x 320 at 15 camera
offsets per mission (ring refilled each time) and over one streamed sweep (100 windows)**, the far ring's fetch window at a quarter of the camera, the gradients, the wisp sprites, every BOB (pens and masks), the maps
against the art's surface rows. Red check: flipping one tile bit or shifting one plan row in M11 or M12 fails it. `make_world4_disk.py --check` is the staleness gate.
**Prove It (WinUAE or a real A500; Paul or anyone running the pilot; vAmiga passing is not proof):** STYLE-world4 section 13b's list: (1) the beams on the copper's 4 px grid, the stagger, the WAIT positions in the right half of the line;
(2) the copper list with the strip's palette loads, the haze gradient, two beams (now at most 100 lines each: 5,984 B in the mock-up's case, 6,400 B worst) and the wisp repositions, and the per-frame rewrite; (3) wisps on channels 4-7 free, BPLCON2 priority behind
both playfields with the chopper in front (else the 32 px fallback); (4) the per-line palettes and 12-bit gradients, and the AGA 24-bit gradients on an A1200; (5) the strip streaming without popping, especially the ship and pier columns and the mission-start fill;
(6) the chopper flash and the flare against the sky, the pads' lit H and the winch hover; (7) the real arena for M10-M12 on the a500 and under WinUAE's smaller chip (`tests/chipwinuae.agk`); (8) the gunship at 80 x 40 with the 96 px rotor on M12's copper and blitter budget.

### 14.7 The World 4 load and strip renderer, mission 10 (v1.51; pilot job 2, branch `w4-strip-renderer`)

**What this is:** the first World 4 *code*: the mission block loaded into the arena, the terrain strip drawn from it, the world's band table, its
terrain heights and a chopper that can fly over them, behind a debug entry. **Not here (later pilot jobs):** the sky and haze work beyond a plain copy of the block's
gradient lines, the wisps (job 3), the beams, the flash and the flare (job 4), any mission rule: lodges, pads drawn, enemies, people, the card's map, the HUD radar (job 6). Missions 11 and 12 follow on the same loader.

**Decisions (the engine's shape; Paul approved the pilot on 2026-11-29, the shape below is the engineer's: flag it if the plan wanted otherwise):**
1. **World index 3 is `W4_WORLD`; `WORLD_COUNT` stays 2** (the campaign does not reach it; `WORLD_DEBUG_COUNT` is 4). It is a *variant of the world 3 engine*, not a copy: everything World 3 owns (the strip ring in the arena, the far range at 1/4, the copper layout, the radar at 3/64,
   `w3WorldUpdate`, the draw list) runs for index 3 as well. The tests that said `world == W3_WORLD` say `world >= W3_WORLD` (the same single compare for worlds 1 and 2), `logicIsW3()` is true for both, and
   only what differs is told apart by `world == W4_WORLD`: the map and its flat reading, the width, the start, the band table row, the data tables (palettes, gradients, the block's own plan). Mission 10 is world 3's mission index 0.
2. **Debug entry: Ctrl+L, W, H** (H for harbour). Ctrl+L, W, 4 is taken (it starts World 2's mission 4: the mission keys 1-9 are `world = (m-1)/3`), 0 is the beam level. `H` is free in the "after W" state (it is the hall-of-fame key only
   in the plain Ctrl+L state; the "after W" block returns before the rest of the keys are read, so it is read once a picture). The level is **stripped** like the beam test level (`tGame.beamTest`, set by every mission start of world index 3): no pads, lodges, hangar, roofs, nests or radar strip;
   it is the terrain, the sky, the far skyline and the chopper.
3. **Loader** (`worldLoad(W4_WORLD)`): `agkLoadFile(WORLD4_M10_FILE, pArena, WORLD4_M10_BYTES)` replaces the previous world's art in the arena; behind it, 8-byte aligned, the gradient lines in World 3's layout (sky, sky low nibbles, haze, haze low nibbles: 464 words, copied from the block's `skyocs`/`hazeocs`, or on the A1200 converted from its `skyaga`/`hazeaga`
   24-bit lines) and the strip's ring (3 planes of 6,102 B, cleared). The block stays at offset 0 (the far skyline is part 0, as World 3's, so the far bitmap made at boot is the same). End 57,890 B of the 69,832 B arena (asserted at build time). The mission's pointers (`tiletab`, `tiles`, `filltab`, `fills`, `plan`) are set at the load; the world has one
   row (mission 10); asking it for 11 or 12 prints `AGK ERR world4 mission not built` and loads 10.
4. **Tile, fill and plan indirection** (`logicStripCol4`, logic.c, host-tested): per column a 3-byte plan entry (tile index, fill index, the tile's top row in the ring), `tiletab` entries `{UWORD offset, UBYTE rows, pad}` and `filltab` entries `{UWORD offset, UBYTE first stored row, UBYTE rows}` (all big endian, offsets inside `tiles`
   and `fills`). It returns what the three blits need: rows to clear above, the tile's offset and rows (clipped to the ring), and the fill's offset (biased so row `r` of the ring is at `fill + 6 r`) and its first row. A plan whose fill would start above its first stored row is refused, as the converter refuses it. World 3's
   column routine does the drawing unchanged: 3 planes x (clear, tile, fill) = 9 blits, A to D; only the fill's address comes from the table. The ring is the 22-column ring of worlds 2 and 3; the map is 224 columns (3584 px), a column past the map is clear.
5. **Band table:** `logicBands(W4_WORLD)` is the world 3 row **without the ceiling strip**: sky to line 129, no ceiling band, the far skyline at line 88 (42 rows, 1/4 speed, loop 320 px, stored twice = 640), the terrain strip at line 130 (126 rows, 1:1). The copper list is World 3's builder (631 entries OCS / 1,333 AGA; world 3's list capacity is enough), written at the world load into both lists,
   with World 4's palettes (`g_pW4FarPal`, `g_pW4StripPal`, `g_pW4WispPal` for the sky-dot colours 29-31).
6. **Terrain, flat per column (14.4):** the map's height is the column's own 16 px (`logicW4UseMap`, installed at every world 4 mission start and removed at any other): `logicW3SurfaceY(x)` = `GROUND_Y - height[x / 16]` with no interpolation, so a step between neighbours is a wall at the 16 px joint; `logicW3FloorAt` is the highest column under the skids (x - 10 .. x + 10);
   a wall is any leading edge inside a column higher than the skids (a flank is vertical, so there is no 45-degree slide); a **pad** is the map's `W4_F_PAD` flag (World 3's `W3_FLAG_PAD` is the same bit), water columns are height 0 and not pads (a soft stop). The width is `W4_W` = 3584 px; the chopper starts at `W4_M10_START_X` (3472, the middle of the pad bed) on the bed's floor.
7. **Costs the other worlds must not pay.** The new code lives in `noinline` `optimize("Os")` functions behind one-byte guards or in a world 4 only branch; no new per-picture call in worlds 1-3 (a `>=` replaces a `==`); the debug key is read in the "after W" block that already exists, not in the main key list. The executable grew 1,216 B and the AROS boot margin went from 41 frames to 9 (14.8).
8. **`HI_VICTORY` stays 10 for this job:** a debug mission 10 game that ends would enter the hall of fame as "reached 10" = a victory (`hiInsert`, `g->world * MISSION_COUNT + g->mission + 1`). The 10 -> 13 change is done in 14.38 (v1.72); before it the debug entry is for looking (do not enter initials).

**Proof (red first):** `tests/unit/test_logic.c` `testW4*` (the band row, the world and its width, the start on the pad bed, the flat floor, wall and pad reading, a world 3 start putting World 3's map back, and `logicStripCol4` decoded against the real `disk/data/w4_m10.bin` for all 224 columns: the three blits cover the ring's 126 rows exactly, nothing
reads outside the tile and fill data, no fill starts above its stored rows); `tests/w4strip.agk` (the card, the start, a flight along the map with `expect-color` pixels and screenshots) with goldens on all four profiles, and `tools/check_w4strip.py` (the screenshots against the art's own raster, as `check_w3strip.py`).
**Frame limit:** `tests/w4strip.agk` carries `expect-max-load` set from the measured worst frame plus a modest margin (14.8: worst 58, limit 64). **Not proven here:** WinUAE or a real A500: Prove It of 14.6, item (5) the strip streaming without popping and item (7) the real arena, and the gradient lines on a CRT, remain Paul's.

### 14.8 Measured (v1.51; vAmiga, the merged-branch build; nothing here is WinUAE or real hardware)
- **Executable:** 310,800 B (main 410eaef) to **312,016 B (+1,216 B)**: the new code is `stripColumn4` 248, `logicStripCol4` 208, `world4Gradients` 220, `world4Load` 172, the map's heights and flags 448, the key, map switch and pointer helpers about 330. A first cut that put World 4's reading *inside* World 3's height helpers
  grew the program 8.7 KB (GCC inlined the larger helpers into `w3ShotsUpdate`, `floorAt` and `logicAltitude`); the world 3 helpers `logicW3SurfaceY` and `logicW3FloorAt` are now `noinline` (World 3's frames pay a call instead of the inlined body) and World 4's readings are `noinline` `optimize("Os")` functions behind one byte (`s_ubFlat`).
- **AROS boot (`tests/memory.agk` `bootvbl`, bound 2300): 2259 to 2291.** The boot cost is **not linear in program size**: padding this build with dead data gave 312,016 B 2291, 315,056 B 2279, 316,556 B 2313, 317,256 B 2314, 319,056 B 2335 (and main's 310,800 B 2259): about 9 frames a KB with steps of +-30. **The margin is 9 frames and the next job's growth may cross the bound by chance:** the bound (raised 2100 to 2300 on 2026-11-24 by the coordinator) needs Paul's decision, or the AROS floppy read pattern a fix, before jobs 3, 4 and 6 add their code. Not loosened here.
- **Worlds 1-3:** `w2frtr` a500-ks31 worst **97** (limit 98, as main), a500 98 (as main); `w3m7` a500 79 (limit 85; main 78), `w3pilot` a500 78 (limit 85). Chip free in play 105 KB at the lowest (a500, as main); the world 4 level has the same chip as world 3 (151 KB, `w4 chipbytes` 155,584) because the arena is the same block.
- **The level (`tests/w4strip.agk`: 10 pictures at 9 camera positions, the camera running from 3256 to 0, a 1,240 frame flight west):** copper list 631 entries (OCS) of the 661 the list holds; **worst picture a500 58 %, a500-ks31 58 %, a500-aros 54 %, a1200 28 %**, flight windows 21-27 % average and at most 48 % worst, no dropped frame. **`expect-max-load 64`** (the worst 58 plus 6: the card's first seconds are the heaviest pictures, as in World 3; the limit was shown to bite: 50 fails with `a frame used 58% of the frame time, limit 50%`). The world 4 picture is the lighter one because nothing is drawn but the terrain and the chopper; the mission's own cost (people, tower, nest, radar) is job 6's to set.
- **Pixels:** `tools/check_w4strip.py`: 0 differing rock pixels of 6,000-29,000 at each of the 9 camera positions (3256, 2843, 2393, 1943, 1493, 1043, 593, 143, 0), on a500; the same strip on all four profiles through the goldens. Red checks: a fill read one row low fails it (45 % of the rock pixels differ) and 8 of the 9 `expect-color` fill-row pixels; the old build fails the scenario at the first line (no entry).
- **What this job did not do (the next jobs):** wisps and the sky's other items (the A1200 shows World 3's far-sky dashes in channel 6, in the wisp colours), any beam, the mission's BOBs (none are bound: `bobsBind` skips World 4), the card's map (a plain bar), the HUD radar, the pad slab, `HI_VICTORY` 10 to 13. The level's three missions share one loader row (mission 10).

### 14.9 The World 4 sky, haze and wisps, mission 10 (v1.53; pilot job 3, branch `w4-sky-haze`)

**What this is:** the world's horizon (the copper's COLOR00 on lines 24-255) and the haze wisps. **Not here (later jobs):** the beams, the chopper flash and the flare (job 4), mission rules (job 6). Paul's pilot decisions (2026-11-29) stand: wisps on **sprite channel 6 only**, four 16 px, stacked in the channel's DMA list, no copper entries; disk 1; M10 first. **One of them does not hold on an OCS Agnus (point 5): the decision is Paul's.**
The look to meet is a hand-made Amiga horizon: smooth banding whose edges are dithered, a glow at the skyline, **no seam** where the sky ends and the haze starts, no line that is a different hue from its neighbours.

**Decisions (the engineer's; the data is the block's, the converter writes it, the engine copies it as before):**
1. **One curve, 232 lines.** The sky (lines 24-129: top, mid, H) and the haze (130-255: H, V) are one monotone cubic (PCHIP) per channel through the four stops of STYLE-world4 section 3, so the slope is continuous at the mid stop and at H and the horizon is a soft glow (the brightest line is H, with zero slope there); the old model joined two linear runs at H and gave two equal lines at the seam. The stops are unchanged (M10: top 002, mid 225, H 965, V 321; the other missions' own). The zero slope at H makes a flat glow of about 25 lines around the horizon (one colour, 7 lines above H and about 20 below it) before the haze's dither starts: that is the curve, not a defect; a steeper horizon is a one-number change in `art/tools/w4sky.py`.
2. **OCS (12 bits, one COLOR00 colour a line):** the colour of each line is chosen by vector error diffusion down the picture over the eight floor/ceil corners of the ideal colour, the error weighed as the eye weighs a fine line texture: luma 1, the two chroma axes 2 each (a luma stripe is allowed, a coloured line is not: the old per-channel thresholds drew green and magenta lines in the navy sky). Measured against the ideal curve with a fixed ruler (luma 1, chroma 0.45 each; per line, 12-bit levels squared) for M10: worst line **1.75 -> 0.99**, mean 0.35 -> 0.18; the hue error alone worst **1.28 -> 0.60**, mean 0.27 -> 0.12 (M11: 3.14 -> 0.88 and 3.58 -> 0.70; M12: 3.36 -> 0.86 and 2.36 -> 0.82). One copper entry a line as before: **no entry added** (a500 631 of 661, a1200 1,333 of 1,340, as job 2).
3. **AGA (24 bits):** the same curve, 8 bits a channel, rounded to nearest, no dither. STYLE-world4 gives the AGA ends only (top, H, V: 001122, BB7755, 332211 for M10) and says "the picture is the same"; the old AGA ramp went straight from the top to H, which left out the sky's mid stop (a grey-brown ramp, not OCS's navy and mauve). **The AGA mid stop is now the OCS mid (x 17) shifted by the AGA tint** (the AGA top's and H's offsets from their OCS values, weighted by where the mid sits: 353355 for M10, 3377AA M11, BB5577 M12). A flag for Paul: the A1200's sky now has the navy and mauve of the OCS and mock-up pictures.
4. **Wisps (channel 6, colours 29-31 = pens 1-3: light top, body, dark underside, the mission's `wisp` palette):** four 16 px x 8 row sprites, **four different lens shapes** (drawn by the converter for one 16 px sprite: per-row spans, blue-noise ragged tips), one per wisp, stacked one under the other in channel 6's DMA list at game lines **100, 118, 140, 160** (gaps of 18 lines or more: the list reads the next control words after an item ends), the CPU rewriting only the control words (x and y). They drift at **1/8 of the camera** and loop in 384 px: `x = (base - cam/8 + 64) mod 384 - 64`, hidden (parked past the right edge) when x < -16 or x >= 320 (`logicW4WispX`, host-tested). They are behind both playfields (BPLCON2), so towers and the skyline cover them, and the chopper (channels 0-3) is in front. The file's wisp part is 4 items of 40 B (was 8: two 64 px shapes cut into four columns, 320 B): **-160 B** a mission file.
5. **OCS Agnus: no wisps (measured).** An OCS Agnus gives the bitplanes sprite 6's second DMA slot at DDFSTRT $30 (the game's early fetch, DDFSTRT_SCROLL): the channel is fetched ONE word a line (the sprite's DATA register gets the list's words one by one, DATB keeps whatever it held, here 0x0180 left from World 1's dash), and the next item's control words are misread, so the first wisp is a garbled lens beside a two pixel pole and the other three never appear. Evidence: `regs` of the a500 profile after the picture (SPRxDATA 0x7fff, SPRxDATB 0x0180, SPRxCTL 0x9801 while the list holds no such pair), the screenshot rows (DATA rows 0, 2, 4, 7 of the shape at rows 0-7: DATA(row) = list word(row)), and one build with DDFSTRT $38: all four wisps drawn cleanly on the a500 profile. The ECS Agnus profile (a500-ks31) and AGA (a1200) draw them correctly, the OCS profiles (a500 on Kickstart 1.3, a500-aros) do not. **The engine therefore checks VPOSR bit 13 (set from the ECS Agnus on) once at the first World 4 load, prints `AGK w4 wisps=0|1`, and on an OCS Agnus points channel 6 at the list's end (a null sprite): no wisp, no garbage.** This is a pre-existing limit of every channel-6 item list at DDFSTRT $30 (World 1's and World 3's far-sky dashes show only their first, garbled, dash on the OCS profiles: `tests/golden/parallax/flying.png` against `a500-ks31/flying.png`); Paul's decision of 2026-11-29 ("channel 6 only, zero copper") was taken from a spike whose pictures showed the first item. **Options for Paul** (nothing built): (a) accept: the wisps are an ECS/AGA extra, the A500 OCS gets the new sky only; (b) wisps poked by the copper on OCS (3 bands of 2-3 lines, SPR6POS/CTL and DATA/DATB written on the lines the gradient already waits on: about 9 entries a wisp, 27 for three of the 30 the OCS list has free; the AGA list has 7 free, so AGA keeps the DMA list); (c) the wisps as art in the far skyline's ring (zero DMA and copper, they would drift at 1/4 with it, lines 88-129 only); (d) DDFSTRT $38 and a different early-fetch scheme (a redesign of the strip's fine scroll: not for this pilot).
6. **World 3's far-sky dashes are gone from World 4.** The six dashes (`g_pSkyDots`, 3 rows, y 27-112) were drawn in World 4 too, in the wisp colours (visible on the A1200 only: the OCS limit of point 5 hid them on the A500). World 4 draws its own four wisps from the block into two chip lists (2 x 148 B) **made at the first World 4 load** (not at boot: worlds 1-3 keep their chip), the sprite pointer set by the same `skyUpdate`.
7. **Costs the other worlds must not pay:** one byte compare at the top of `skyUpdate` (World 4 only past it, in `noinline` functions), no new per-picture call, no new boot allocation, the old tables untouched; the debug entry is unchanged (Ctrl+L, W, H).

**Proof (red first):** `tests/unit/test_logic.c` `testW4WispsDriftAtAnEighthAndLoop` (the drift, the loop, the hidden range; did not link before, goes red with the drift at 1/16); `tools/check_w4disk.py` (the gradient model and its quality bounds, the AGA mid stop, the four wisp shapes, the positions in `src/logic.c` against the header's; 15 FAIL on the old files, 0 now); `tools/check_w4sky.py` (the screenshots against the block's own lines and wisp shapes, every pixel: the sky rows, the haze where the terrain is empty, each wisp where `logicW4WispX` puts it behind the terrain and the far skyline; on the OCS profiles no wisp-coloured pixel at all; shown red on the old build, and red with a wisp one pixel off); `tests/w4sky.agk` (the entry, five pictures along the flight and one at rest, `AGK w4 wisps=0|1`, the copper budget, no dropped frame) with goldens on four profiles and **`expect-max-load 65`** (14.10).
**Not proven here:** WinUAE or a real A500 and a CRT: the dithered banding as the eye sees it (the line texture on a real monitor), the wisps' priority behind PF2 and the chopper in front, the OCS Agnus finding on a real A500 (vAmiga is cycle exact; WinUAE with `cycle_exact=false`, as Paul's presets have it, may not steal the slot at all and may draw the sprite on OCS too: the engine's VPOSR check would hide it there, so PLAYTEST-w4sky also carries an ECS Agnus preset) and the A1200's ramp on a real display (Prove It, Paul).

### 14.10 Measured (v1.53; vAmiga, the gated build; nothing here is WinUAE or real hardware)
- **Executable:** 312,016 B (w-aros-boot 4230709) to **313,016 B (+1,000 B)**: `world4WispLists` + `skyUpdate4` + the lists' statics in main.c, `logicW4WispX` and the table in logic.c, the wisp part of the file 320 -> 160 B (data, packed into the ADF). No world 1-3 function grew: one byte compare at the top of `skyUpdate`.
- **AROS boot (`tests/memory.agk` `bootvbl`, bound 2300):** job 2's branch base 2082 at 312,016 B with the kit's ADF layout -> **2068** at 313,016 B (the boot is not linear in size, about 2 frames a KB with noise of a few frames): margin **232** frames.
- **Worlds 1-3 (limits not touched):** `w2frtr` a500-ks31 worst **97** (limit 98, as before), a500 **98** (limit 98, as before); `w2play` 86 / 86 (limit 88); `w2deck` 97 / 97; `w3m7` 79 / 79 (limit 85); `w3pilot` 78 / 77; `beamquiet` 76 / 76 (limit 85); `beamload` 96 / 95 (a500 / a500-ks31; aros 86, 64, 79, 60, 60, 58, 72; a1200 51, 37, 50, 36, 34, 27, 49 in the same order). **Gate: 62 of 62 on a500, a500-ks31, a500-aros and a1200** (the 61 of job 2 plus `w4sky`), no golden touched by the gate runs, no limit loosened. Chip free in play 105 KB at the lowest (a500), the A1200 1,149 KB; the wisp lists are 2 x 148 B at the first World 4 load only.
- **The level (`tests/w4sky.agk`, `tests/w4strip.agk`):** copper list **631 of 661** (OCS, ECS) and **1,333 of 1,340** (AGA): the wisps cost no entry; worst picture `w4sky` a500 60 %, a500-ks31 58 %, a500-aros 54 %, a1200 27 % (the same first-seconds picture as `w4strip`: 60 / 58 / 54 / 27 against 58 / 58 / 54 / 28 before: the a500 is one point up, nothing is added to a frame after the card; job 2's limit 64 stands); **`expect-max-load 65`** for `w4sky` (the measured 60 plus 5; shown to bite: a limit of 50 fails with "a frame used 60% of the frame time, limit 50%"). No dropped frame.
- **Gradients:** the numbers of decision 2 (`tools/check_w4disk.py`: worst line cost 0.99 against a bound of 1.10, mean 0.18 against 0.26, hue error 0.60 / 0.12 against 0.90 / 0.22; the old file 1.75 / 0.35 and 1.28 / 0.27). `tools/check_w4sky.py` on the gate's own screenshots: every sky row (20,480 pixels a picture) and every haze pixel the terrain leaves empty is exactly the block's line colour on all four profiles; the wisps on a500-ks31 and a1200 equal the prediction of `logicW4WispX` pixel for pixel in all five pictures (exactly in the two at rest, with a lag of one pixel of camera/8 allowed in the moving ones); no wisp-coloured pixel on a500 and a500-aros. `tools/check_w4strip.py`: 0 differing rock pixels at all camera positions on all four profiles (the strip is untouched).
- **What this job did not do:** the beams, the flash, the flare (job 4: `skyPointer` writes into the play list the sprite manager made; the beam level's own lists will need the same pointer, noted for job 4), mission rules (job 6), M11 and M12 (one loader row; `world4WispLists` copies M10's wisp part: the other two missions' palettes are in the header, their wisp parts are in their files and need a row each), the OCS wisps (the decision of 14.9, point 5).

### 14.11 The searchlight beams in mission 10 (v1.54; pilot job 4, branch `w4-beams-m10`)

**What this is:** World 3's beam engine (`beamLogic`, the beam lists with their 5-entry chains, the 68000 chain writer, the stipple through the blit queue, the lock; section 11, "World 4 searchlight beams") running in World 4 mission 10 as the world's atmosphere, over the stripped terrain, with job 3's sky, haze and wisps intact. **Not here (later jobs):** the towers (the beams' bases are the engine's two screen positions, not the map's towers: job 6 places them), the chopper flash and the flare (the lock is the engine's: warm beam, dead sticks), mission rules, M11 and M12 (no beams: beams and the gunship never share a mission, beam peak 82 against the limit of 85).

**Decisions (the engineer's; flag any):**
1. **World 4 is a beam world.** `beamLogic` tested `world == W3_WORLD`; it, and the end of the beam level at a world load, now test `world >= W3_WORLD` (`logicBeamsWorld()`, host-tested). The engine is not copied.
2. **The entry: Ctrl+L, W, B** (B for beams; free in the "after W" state) starts mission 10 with the beams on, **Ctrl+L, W, H is unchanged and has none** (so the pictures and limits of jobs 2 and 3 do not move: `tests/w4strip.agk`, `tests/w4sky.agk` and their goldens are untouched). Starting a beam level needs a world load (the beam lists are made there): from the title, or from another world. Ctrl+L, V cycles copper / stipple / off, Ctrl+L, F freezes the sweep, Ctrl+L, A arms the frame-budget fallback, as in World 3. When the mission is assembled (job 6) the beams are this mission's default; the entry stays for looking.
3. **The sky under the beams is the block's.** The beam list's COLOR00 lines are the block's 232 gradient lines (the ones the plain World 4 list writes), not World 3's night gradient: the halo and core colours are blended toward each line's own colour (`logicBeamTints`, host-tested, from the mission's beam colours `g_pW4BeamPal`: core BDF, halo 7AD; the lock's FFD and FC8 are the engine's) with the engine's falloff, computed at the world load once the block's gradient is in the arena. The palettes (far and strip) are World 4's own; they equal the beam spike's.
4. **Geometry is the engine's:** two beams in lines 24-123 (A 100 lines, B 87), 3 planes down to line 87 and 6 planes from line 88 (the far skyline), the plane switches at lines 85 and 87, the fan 20-70 degrees. World 4's band row has the same far-skyline line (88) as World 3's (unit-tested), so the writer's tables are the same.
5. **The copper list (counted, SPEC 14.5 asked):** a chain is 5 entries, 187 chains (100 + 87 lines), **935 entries**; the beam level's list holds the plain list's capacity plus those 935 (7,480 B of chip for the two lists, made at the world load, freed at the next). OCS and ECS: 631 + 935 = **1,566 of 1,596 (30 spare)**; AGA: 1,333 + 935 = **2,268 of 2,275 (7 spare)**; the beams need nothing from the 7 spare entries of the plain AGA list, they have their own 935. The scenario asserts the printed counts (`world4 copper_used=(1566|2268) copper_max=(1596|2275)`), and the engine prints `AGK ERR copper list overflow` if they ever do not fit (14.12).
6. **AGA, the look.** A COLOR00 MOVE with LOCT clear writes both nibbles of the 12-bit value, so on the A1200 a beam's spans are 12-bit colours (as on OCS) and the sky to the right of a beam on that line is the line's 4-bit high nibbles, not its 24-bit colour; the left of the beam is the 24-bit line. Restoring the low nibbles needs 3 more entries a chain (LOCT, COLOR00, LOCT) and a wider chain in the 68000 writer: not built (the sky in lines 24-123 on the A1200 shows a fine step at a beam's edge: 14.12 measures it; a decision for Paul if he dislikes it).
7. **The wisps and the beam list swap.** The beam level's lists are new chip lists that copy the first `COP_TOP_POS` entries (the sprite pointers' MOVEs); `skyUpdate4` writes channel 6's pointer into the back list at the first picture (`s_pShownKey` is reset at the world load, which also makes the lists), so the wisp pointer, and the OCS null sprite, are the plain list's. Proven by the pixels (`tools/check_w4beams.py`: the four wisps where `logicW4WispX` puts them on a500-ks31 and a1200, none on a500 and a500-aros, behind both playfields and the beams).
8. **Costs the other worlds must not pay:** one compare changes in `beamLogic` and one in the world load; the new code is `noinline`, `optimize("Os")`; no new per-picture call in worlds 1-3.

**Proof (red first):** `tests/unit/test_logic.c` `testW4Beams*` (`logicBeamsWorld`, `logicBeamTints` against the engine's blend and falloff, World 4's far line equals World 3's; did not link before); `tests/w4beams.agk` (the entry, a frozen sweep, the sweep in flight, the lock and its release, the stipple fallback, the copper counts, `expect-max-load` from the measured peak plus 5) with goldens on four profiles; `tools/check_w4beams.py` (every sky pixel of lines 24-87 against the model of the chain writer, the beams' colours in lines 88-123 only where a chain is, nothing beam-coloured below line 123, the wisps; shown red on a build with a beam one cell off and on the old build).
**Not proven here:** WinUAE or a real A500 and a CRT: the beams' 4 px steps and the dithered sky behind them, the lock's warm colour, the stipple's look; the A1200 edge of point 6 on a real display; the writer's cost on a real 68000 (Prove It, Paul).

### 14.12 Measured (v1.54; vAmiga, the gated build; nothing here is WinUAE or real hardware)
- **Executable:** 313,016 B (w4-sky-haze) to **313,488 B (+472 B)**: `logicBeamTints` and the world 4 tint call, the entry key, `beamTints`. No world 1-3 function grew.
- **AROS boot (`tests/memory.agk` `bootvbl`, bound 2300):** 2068 to **2069** (margin 231). **Worlds 1-3 (limits not touched):** `w2frtr` a500-ks31 worst **97** (limit 98), a500 **98** (limit 98); `w2play` 86 / 86 (limit 88); `w2deck` 97 / 97; `w3m7` 79 / 79 (limit 85); `beamquiet` 76 / 76 (limit 85); `beamload` 96 / 95. **Gate: 63 of 63 on a500, a500-ks31, a500-aros and a1200** (the 62 of job 3 plus `w4beams`); the gate runs touched no golden and created none; `w4strip` and `w4sky` match their goldens (Ctrl+L, W, H has no beams).
- **The copper list (counted):** 5 entries a chain, 187 chains = **935 entries** (the beam level's two lists are 6,388 B each on OCS and ECS, 9,104 B on AGA, made at the world load). OCS and ECS **1,566 of 1,596** (the plain list's 631 plus 935, against its 661 plus 935: 30 spare), AGA **2,268 of 2,275** (1,333 plus 935 against 1,340 plus 935: 7 spare); printed as `world4 copper_used=... copper_max=...` and asserted by `tests/w4beams.agk` on every profile. No `AGK ERR copper list overflow`.
- **Chip:** the beam level's lists add 2 x 3,740 B (OCS) to the plain level's; chip free at the lowest in `w4beams` 105 KB on the a500 (as every level), 139 / 145 KB on a500-ks31 / aros, 1,149 KB on the a1200 (`expect-min-chip-free 96`).
- **Frame load of the beam level (`tests/w4beams.agk`, 10 pictures, worst single picture): a500 85 %, a500-ks31 89 %, a500-aros 67 %, a1200 30 %**; the mean of the per-second averages 35.6 / 36.0 / 31.6 / 12.4 % (average limit 70 %: met; worst under 100 %: met, by 11 points on the ks31). The plain level (`w4sky`) was 60 / 58 / 54 / 27. **`expect-max-load 94`** (89 plus 5; shown to bite: a limit of 10 fails with "a frame used 85% / 89% / 67% / 30% of the frame time" on the four profiles, and the World 3 beam limit of 85 would fail on the ks31). **This is above `beamquiet`'s 85** (World 3's beams over a lighter picture: 76); the premise "beam peak 82 against the gunship's 85" no longer holds for World 4, and mission 10's own content (towers, people, radar, a nest or two) is still to come on top: **a decision for Paul, nothing built (report, reports\w4-pilot-job4.md)**. No dropped frame.
- **Pixels (`tools/check_w4beams.py`, the gate's own screenshots, all four profiles, 0 differing pixels):** lines 24-87 exactly (the block's line or a chain's halo / core colour from the engine's own blend), lines 88-123 where the far skyline leaves the backdrop bare, lines 124-255 untouched by the beams, the wisps where `logicW4WispX` puts them on a500-ks31 and the A1200 and absent on the OCS profiles, the stipple on the beams' three lines, the beams off giving job 3's sky. **Measured copper timing the model needed** (the engine's `PX_OFF` is the 3-plane rule only): in 6-plane lines the chain's first MOVE lands on the first slot of an 8 px grid (x = 7 mod 8) at or after the WAIT's x + 5, each MOVE lasts 16 px; a second chain on a line starts at least 6 MOVE slots (48 px in 3 planes, 96 in 6) after the first chain's first MOVE, so crossing beams jog apart; the A1200 lands every chain 1 px later and the first beam line (24) cannot land left of x = -8.
- **Red / mutation:** `agk unit` did not compile before `logicBeamsWorld` and `logicBeamTints`; a core tint without its falloff and a World-3-only predicate each fail it. The checker on the old build (Ctrl+L, W, H shots, no beams): FAIL on every beam check; on a build with the beams one 4 px cell off (`logicBeamAcc0`): 1,824 of 20,480 pixels differ in lines 24-87; on a build with World 3's night gradient in the beam list: 10,976-13,828 pixels differ (and the haze). The scenario's own serials fail on the old build (no entry).
- **AGA edge (point 6), measured:** the sky right of a chain on its line is the line's high nibbles x 17 (the checker's model matches the A1200 pictures exactly with it); with the beams off or stippled the stale chains keep the step. Not built: the 3 more entries a chain.
- **What this job did not do:** towers, the flash, the flare, the lock's red lens (job 5-6), M11 and M12 (no beams), the fix of the A1200 edge, WinUAE.

### 14.13 The searchlight towers in mission 10 (v1.55; pilot job 6 part 1, branch `w4-m10-towers`)

**What this is:** the beams' bases are the map's towers instead of two screen positions, the beams are mission 10's default, and a beam whose centre leaves the window is hidden. **Not here (job 6's rest, named so it is not lost):** the tower BOBs and the head frames, the flash and the flare, the AA nest and the volley, the crossing, the 64 people in the penthouses, the radar scale for 3584 px, the card text and map (a job of 2-3 days of its own, and the frame budget below must be re-measured with each of them).

**The frame-budget profile (asked for first; `AGK perf` lines of `tests/w4beams.agk` against the events printed in the same second, a500-ks31 at the baseline b7ce572):** the worst second of the scenario (maxload 89) is the second in which **`AGK beam caught` is printed in flight (camera 2,863)**; the other lock and release seconds are 77 / 82 / 84 (the chopper on the spot, camera 3,256); the card (the first second, the typing, the strip's fill) is **57-64**, plain flight with no event **46-50**, the average second **38-39**. So the peak is **not the card and not the flight: it is the picture in which the lock changes the beams' colours** (`beamColors` rewrites the halo, core and restore values of 187 chains in a list, once per list, so in two pictures), and in flight it lands on top of a scrolling picture's own load. Consequence for this job: a beam being hidden or shown is the same rewrite (`s_ubBeamGen`), so it costs what a lock costs and may not coincide with the lock's 89 by more than the 5 points the limit keeps.

**Decisions (the engineer's; flag any):**
1. **The towers.** M10's map has 24 buildings and no tower records; the engine's tower table (`g_pW4M10Towers`, logic.c) names three of them: x in world px, the building it stands on, and the beam slot. Slot 0 is beam A (100 lines, base on line 123, leans right, 20-70 degrees), slot 1 is beam B (87 lines, base on line 110, leans left), so a pair leans toward each other as the engine always had them. **T0** the 88 px tower at columns 206-210 (x 3,336, slot 0), **T1** the east end of the pad building at column 222 (x 3,560, slot 1): the start's gauntlet, the two beams crossing over the pad (the start screen has them at x 80 and 304; the old screen-fixed ones were at 64 and 232); **T2** the tower at columns 133-136 (x 2,160, slot 0), alone mid-map. A slot draws one tower at a time, so the towers of one slot are at least 700 px apart (unit-tested: a window and the beams' reach never hold two). The beam's base on the screen is `x - camera` every picture (the camera of the picture, as the terrain's). **Not the roof:** the beams are copper lines 24-123 above the terrain strip (line 130 on), so a beam's base is on line 123 (A) or 110 (B) above its tower, not on the parapet; the head BOB that joins them is job 6's.
2. **Hidden when the centre leaves the window.** The centre of a beam is its axis at half its length; it is hidden when that is more than **12 px** (the halo's half width there) left of the window or right of it, shown otherwise (`logicW4BeamPlace`, host-tested at the margin). A hidden beam cannot catch the chopper (no hit test), is not stippled, and its chains cost the list nothing extra: they stay in the list **parked at the right edge** (the writer's table clamps there, 281 px or more) **with the line's own colour** in every value, so the copper does the same work and nothing is drawn. The two chains of a line are sorted left to right by the writer, so the colours go by group: with both beams visible the groups show; with one hidden the parked chain, the right-most, is the second group, which has the line's colour (`logicBeamGroupHidden`); with both hidden both groups have it. Where only beam A has a chain (lines 111-123) group 0 follows A. No assembly and no timing changed: the writer, its tables and the chain are the engine's.
3. **Beams are the default.** The world load of mission 10 (world 4, mission index 0) turns the beam level on (the lists with room, `beamTints` of the block's sky, copper mode), unless the debug entry **Ctrl+L, W, H** said "no beams", which stays and still gives the plain level (`tests/w4strip.agk`, `tests/w4sky.agk` and their goldens do not change). **Ctrl+L, W, B** stays (the same as the default). The "no beams" request is cleared when a world other than 4 loads. The beams' own debug keys (V, A, F, C) work as before. M11 and M12 have no beams (not loaded yet).
4. **World 3's beam level is not touched.** `Ctrl+L, W, 0` keeps the two screen-fixed beams at x 64 and 232 (`beamquiet`, `beamload`, `beamlock`, `beamauto`, `beamdiag` and their goldens do not move); the towers are for `world == W4_WORLD` only.
5. **The writer's guard** (`beamWriteChain` returns when a beam's tip or base is beyond its table, -384..764 px, leaving both beams' chains as they were) can no longer be met: a shown beam's centre is within 12 px of the window, so its ends are within 150 px of it, and a hidden one is parked at x 500.

**Proof (red first):** `tests/unit/test_logic.c` `testW4Towers*`: the table (every tower on its building, slots, the 700 px spacing, three towers), `logicW4BeamPlace` (x0 = tower x - camera at the start, T2 centred, all hidden at camera 0, the margin one pixel either side of 12, a hidden beam gets no x0), `logicBeamGroupHidden` (the three cases), the parked cell clamps to the right in every writer table; did not compile before. `tests/w4beams.agk` is rewritten for the towers (the default entry, still, the lock, the flight across the T0/T1 gauntlet to T2's window and back, the hide at the window's edge, the stipple, off) with its goldens re-recorded on four profiles (intended: the beams' bases move) and `expect-serial` of the tower placement; `tools/check_w4beams.py` knows the towers: every sky pixel of lines 24-123 against the model with the tower's x for the camera found from the picture, hidden beams showing nothing; shown red on the old build.
**Not proven here:** WinUAE or a real A500 and a CRT (Prove It, Paul): that a beam leaving the window does not leave a pinned stub or a colour glitch at the edges, the hide and show on real copper timing, the frame rate with the towers on a real 68000; the A1200 edge (14.11 point 6) is unchanged and deferred.

### 14.14 Measured (v1.55; vAmiga, the gated build; nothing here is WinUAE or real hardware)
- **Entry:** `Ctrl+L, W, D` starts mission 10 as the game does (the world 4 load turns the beams on; added so a scenario exercises the default path); `H` none, `B` kept. **Executable** 313,488 B to **315,652 B (+2,164 B)**: the tower table, `logicW4BeamPlace`, the hide handling, `w4BeamsOn`, the D key. **AROS boot** `bootvbl` **2071** (bound 2300; 2069 before). **Worlds 1-3 (limits not touched):** `w2frtr` a500-ks31 worst **97** (limit 98), a500 **98**, `w2play` 86 (limit 88), `w3m7` 78 / 79 (limit 85), `beamquiet` 76 / 76 (limit 85).
- **Gate: 63 of 63 on a500, a500-ks31, a500-aros and a1200**, unit 1/1, lint clean. Only the goldens of `w4beams` changed (the bases moved, shots added: 33 re-recorded, 15 new, on four profiles); no limit changed, no aros override. World 3's beam level (`beamquiet`, `beamload`, `beamlock`, `beamauto`, `beamdiag`) and `w4strip`, `w4sky`, `w4load` match their goldens.
- **Frame load of the beam level (`tests/w4beams.agk`, worst single picture):** a500 **76**, a500-ks31 **79**, a500-aros **60**, a1200 **28** (job 4's scenario: 85 / 89 / 67 / 30); `expect-max-load 94` unchanged and passing. The drop is the colour rewrite: `beamColors` unrolled by group (the group loop and its `i < BEAM_B_LINES ? 2 : 1` test are out of the 187-chain loop) made the lock and hide seconds 60-65 where the same lock seconds were 77-89; an A/B build with the old screen-fixed bases and the new code gave 60 at the lock, so the geometry is not what moved it. The scenario has locks in flight (the free sweep catches the chopper) and the hide transitions (79 at T2's entry on the ks31), so the old 89 coincidence is covered. The levels job 6's rest will add (tower BOBs, AA, people, radar) still have to fit in the 15 points left.
- **Pixels (`tools/check_w4beams.py`, all four profiles, 0 differing pixels outside the listed exceptions):** the model now takes the camera from each picture and the towers' x0, hides beams by the same rule and shows a hidden beam's parked chain as the line's own colour; every state is seen (both shown, one hidden, both hidden). New copper timing measured and in the model: **in 6-plane lines the copper gets all its slots from x about 303 (304 on AGA), so a chained MOVE lasts 8 px, not 16, from there** (a chain near the right edge ends early: B's base at the start); **a WAIT left of the window lands its first MOVE on the 8 px grid at or after p0 + 4** (p0 + 5 from the window on). Exceptions (not judged, listed in the checker): a WAIT at x = 3 mod 8 in a 6-plane line lands on p0 + 4 on one line and p0 + 12 on the next with the same byte; on the A1200 the first 6-plane line (88) under a beam pinned at the left edge, and line 88's first 16 px when a beam is hidden (the parked chain's LOCT-clear restore spills into the next line: one line of 4-bit sky, one level of green: the deferred AGA edge, 14.11 point 6).
- **Red / mutation:** `agk unit` did not compile before the tower functions; a window margin of 0 and a tower in the wrong slot fail it. The checker fails with a tower 4 px off (1,728 pixels in `still1`) and with a hidden beam drawn in beam colours (about 1,550 in `leave2`). **Not run:** the old build against the new scenario (the D key and the `hide` lines do not exist there: it would stop at `wait-serial "AGK world 4 loaded"`).
- **What this job did not do (job 6's rest):** the tower BOBs and heads, the flash and the flare, the AA nest and the volley, the crossing, the people (64 in penthouses), the radar scale for 3584 px, the card text and map, the hall of fame number. Beams still end on lines 123 / 110: above the tower, not on it.

### 14.15 The 64 people in mission 10's penthouses (v1.56; pilot job 6b, branch `w4-m10-people`)

**What this is:** the rescue loop of mission 10 on World 3's lodge rules: four penthouses of 16 people (BARRACKS_COUNT x HOSTAGES_PER_BARRACKS = 64, the figure of section 4 "4 rooftop and dock barracks (64)"), a pad bed beside each, home on the map's pad. Reused unchanged from 13.8: the penthouse's hit points (2: a cannon hit 1, a bomb within 30 px 2; open at 0), `W3_OUT_MAX` = 4 people out at once, 8 frames between two people out, the call range `W2_CALL_RANGE` (160), the boarding at 1.25 px a frame, the run into the base at 2 px a frame, `UNLOAD_FRAMES`, the roof as a floor to stop on (`W3_LODGE_ROOF` 28 above the roof), a pad that is not home boards and does not unload or mend, the mission ends when 64 are saved or dead and nobody is aboard (`missionDone`), 100 points a person. **Not here:** tower BOBs and lock rules, the AA nest, the crossing (6c), the radar scale (the strip stays clear, 6d), the card text and map (6e), a hangar BOB.

**What the map forces (the only new rules; flagged for Paul):**
1. **Sites.** The mock-up map (14.4) has one pad bed (columns 213-220) and no roof wider than 6 columns, so a penthouse (48 px) and a World 3 pad (64 px bed) do not fit side by side. Each site is a **6-column flat roof**: the penthouse on its left 3 columns, a **48 px pad bed on its right 3 columns** (flag `W4_F_PAD` set in a RAM copy of the flag bytes, `logicW4Sites`), the pad BOB (`BOB_PAD64`, the M10 block's own art, centred on the bed, 8 px over each side) drawn first, the penthouse over it. Roofs: columns **42** (x 672, 28 px up, the dock end), **78** (x 1,248, 75 px), **106** (x 1,696, 76 px), **181** (x 2,896, 78 px); the tower T2 (x 2,160) is between sites 2 and 3, so a beam is never in the window at a site (14.13: hidden when the centre is 12 px outside). The 48 px bed is the width of skill 5's pad in World 2 (section 4.4) on every skill: a chopper lands with its centre between `penthouse x + 34` and `+ 61` (28 px: both skids, 10 px either side, on the three columns). The penthouse's roof is a floor within 32 px of its centre (not World 3's 36, which would cover the bed's first 4 px). Wider roofs are level design (the map generator), not engine work.
2. **People stay on their roof.** World 3's people wander 56 px either way of `wx`; on a 96 px roof that is a fall. In world 4 they wander 40 px of the roof's centre (`wx`), so x stays within the 6 columns. They come out at the penthouse's door (x - 8 .. x + 7) as in World 3.
3. **Home** is the pad bed of columns 213-220 (x 3,408-3,535, the start x 3,472); **there is no hangar BOB**: `logicHangarX` is x 3,536 and a person is saved at x 3,548, inside the base roof's stair head (art that is 6c/6e's). Repair only at home. The World 3 hangar's roof (x 208) and base pad constants are not used in world 4.
4. **Debug entry:** Ctrl+L, J in world 4 hovers 30 px over the next site's pad (four sites, then home), as in World 3.

**The frame budget (asked for first). Baseline (b7ce572 plus towers, 9cffb05, `tests/w4beams.agk`, worst single picture, vAmiga): a500 76, a500-ks31 79, a500-aros 60, a1200 28; `expect-max-load 94`; plain flight 46-50, the card 57-64.** The beam level draws **no BOB** today. World 3 measured one BOB at about 5 points of an A500 frame (13.8). **Predicted cost, a500 / ks31: 5 points a BOB (a penthouse, a pad, a person), so a site in the window costs 10 and each person out 5: a plain-flight picture at a site with 4 out is 48 + 10 + 20 = about 78; at home under the beams (no site BOB, up to 4 people running in) 4 x 5 = 20 on top of 48-79, so about 68-99 where a lock's colour rewrite coincides.** Measures: draw only what is in the window (people are only the ones out, at most 4; a penthouse or pad less than 8 px on screen is not drawn); no new per-frame loop over the map; the base roof's people count like any other. **Stop rule:** a beam-level worst picture above about 90 on the ks31 means the number out at once drops in world 4 (never the 64 on the map) and is reported; no limit is loosened. Measured numbers: 14.16.

**Proof (red first):** `tests/unit` `testW4People*`: the sites table (on 6 flat columns, in a building, 4 distinct sites, 48 px bed and 3-column penthouse, spacing, no beam window at a site), the 64 people homed 16 a penthouse, the wander range inside the roof, the pad bed landable and the penthouse not, home, the unloading and the hangar x, the rescue loop (open, 16 out, aboard, home, 16 saved), the roof as a floor, the cannon and bomb, the draw (penthouse, pad, people at the surface), 64 saved ends the mission; none compiled or passed before. `tests/w4people.agk`: the scenario (a golden and `expect`s); `tools/check_w4people.py` where the pixels can be judged.

### 14.16 Measured (v1.56; vAmiga, the gated build; nothing here is WinUAE or real hardware)
- **Gate: 64 of 64 on a500, a500-ks31, a500-aros and a1200** (63 plus `w4people`), `agk unit` 1/1, `agk lint` clean, build 0 errors, executable 315,652 B to **317,368 B (+1,716 B)**. Goldens: `w4people` is new (9 pictures, four profiles); `w4beams` changed in four of its sixteen pictures (`leave2`, `fly1`, `back`, `east1`, on all three golden sets: the flight west passes the roof of site 4, so its penthouse, pad bed and the bomb hint are now in the picture); `w4sky`, `w4strip`, `w4load` and every other golden are unchanged. No limit changed. **Copper counted as before:** OCS and ECS 1,566 of 1,596, AGA 2,268 of 2,275 (asserted by `w4beams`); no list entry added. **AROS boot** (`memory`, bound 2300) `bootvbl` **2089** (2071 before; margin 211).
- **Frame load, worst single picture, against the baseline of 14.14 (9cffb05):**

| | a500 | a500-ks31 | a500-aros | a1200 |
|---|---|---|---|---|
| `w4beams` (the beam level's flight, now past site 4), limit 94 | 76 -> **85** | 79 -> **85** | 60 -> **63** | 28 -> **36** |
| `w4people` (new: all four sites, 16 people out and home, under the beams at home), limit 87 | **79** | **82** | **62** | **32** |
| `w4sky`, `w4strip` (the plain level: unchanged) | 60 | 59 | 55 | 27 |
| `w2frtr` (limit 98; World 2, layout noise only) | 98 (98) | 98 (97 before) | 86 (85) | 50 (51) |
| `w2play` 86 / 86 / 63, `w3m7` 79 / 79 / 60, `beamquiet` 77 / 76 / 58 | | | | |

  **The prediction (14.15: 5 points a BOB, a site 10, a person 5) held for a500 and ks31 at a site (about 48 + 10 + 4 x 5 = 78; measured 79 and 82) and was too small for the flight of `w4beams` at the lock: the lock's colour rewrite (79 before) now coincides with the penthouse and pad in view (+6 on ks31, +9 on a500, +8 on the a1200), and 85 is the worst picture of the beam level on ks31 and a500.** Under the stop rule (about 90 on the ks31): not reached, so no simplification and no cap on the people out at once (`W3_OUT_MAX` 4, World 3's, as it is). 5 points of headroom to 90, 9 to the limit 94; `w2frtr` on the ks31 is at its limit of 98 (97 before): the layout of a 1.7 KB longer program, not code that World 2 runs (the world 2 frame is unchanged); the same two limits as before, nothing loosened. Where each cost comes from: a penthouse or a pad is a plain copy of 48 x 30 or 64 x 46 px and is drawn only while 8 px or more of the roof and pad are in the window (`testW4PeopleDraw`); the people are the ones out (at most 4, World 3's cap); nothing is looped over the map.
- **Two costs found on the way (kept as lessons):** (1) a 224-byte loop copying the map's flags at the world load (to add the pad beds) cost the **load picture** 10 points (w4sky 58 -> 68, limit 65), by itself: the beds are now a static table (`g_pW4M10FlagsP`, unit-tested against the sites) and the plain level (Ctrl+L, W, H) points at the map's own flags; (2) binding the two BOBs' templates cost that picture 4-9 points more, so the plain level binds none (`s_ubW4NoBeams`), and only the mission pays for them. The mission's own load picture (`w4load` 70 / 71 / 57 / 28, limit as before) is not above any limit.
- **Pixels (`tools/check_w4beams.py`, all four profiles, 0 differing pixels outside the listed exceptions):** the beam level's checks unchanged, one rule added: a site's penthouse and pad bed (104 px from the roof's first column, from `g_pW4M10Sites`) are not the haze's pixels. The people pictures are judged by their goldens, `expect-serial` of the loop (`barracks open=0`, `aboard=16`, `saved=16`) and the unit tests; there is no pixel model of the BOBs (the draw positions are unit-tested: `testW4PeopleDraw`).
- **Red / mutation:** `agk unit` did not compile before `logicW4Site*`; mutants that fail it: wander range 56 (894 checks), the roof radius 36 (2), no pad bed flag (36, and 45 with the table pointed at the map's flags), home lost (3), the boom at world 1's height (1), no 8 px cull (2), no roof (4). **Not run:** the old build against `w4people` (it has no sites: the scenario would stop at its first `barracks open=0`).
- **What this job did not do:** tower BOBs and heads, lock rules and the flare (6c), the AA nest and the crossing (6c), the radar scale and people dots (6d), the card text, the map and fairness (6e), a hangar BOB, pad art of 48 px, wider roofs, the hall of fame number.

### 14.17 The lit gauntlet, the tower BOBs, the crane's AA nest and the crossing in mission 10 (v1.57; pilot job 6c, branch `w4-m10-lock`, off `w4-m10-people`)

**What this is:** the rules and the pictures that make the beams of 14.13 a threat: the beam rests on the chopper (dwell), the lock, the flare 12 frames later, the nest's volley at the lit position; the towers drawn (base and head) so a beam ends on a lens; the AA nest on the dock crane; the water of the crossing. **Not here:** the chopper's flash (15 colour MOVEs in the copper list's vertical blank: a copper change, **needs amiga-hw**; the lock's warm beam and the flare are the tells that are built), the A1200 beam-edge fix, radar scale and people dots (6d), card text, the map card and fairness numbers (6e).

**Baseline (asked for first; 205cb31, `tests/w4beams.agk` and `tests/w4people.agk`, worst single picture, vAmiga, from 14.16):** beam level a500 85 / a500-ks31 85 / a500-aros 63 / a1200 36 against `expect-max-load 94`; `w4people` 79 / 82 / 62 / 32 against 87; plain level (`w4sky`, `w4strip`, load picture limit 65) 60 / 59 / 55 / 27; `w2frtr` ks31 98 of its limit 98; aros `bootvbl` 2,089 of 2,300; copper OCS 1,566 of 1,596, AGA 2,268 of 2,275. **Stop rule:** the beam level's worst picture on the ks31 past about 90, or `w2frtr`, `bootvbl` or the `w4sky` load picture over their limits: simplify (fewer BOBs at once, cull off the window) or drop the item to a follow-up (6c2); no limit is loosened.

**Decisions (the engineer's; flag any):**
1. **The lock rules are the rows of section 6 (14.13 left them unbuilt), in world 4 only; World 3's beam level (`Ctrl+L, W, 0`) keeps the engine's instant lock and dead sticks, so its scenarios and goldens do not move.**
   - **Dwell.** A beam that has the chopper in its core stops sweeping (the sweep phase is held) and counts: +1 a picture, -2 a picture when it does not have it; at **60 / 50 / 40 / 34 / 28 frames (skill 1-5; GODMODE as normal)** it locks. Rest is how "the beam must rest on you" is made true: a beam that keeps sweeping crosses a chopper in under 14 frames, so no dwell of 28-60 frames could ever be met by a chopper that stands still. A chopper that leaves the core loses the count in half the time it took to gain it.
   - **Lock.** The beams turn warm (the engine's lock colours) for **90 frames**; no second lock while lit. **Forced change from World 3: the sticks are not dead in world 4.** The volley fires at the lit position and only a chopper that can move can leave it.
   - **Flare.** **12 frames after the lock** a flare (16 x 16, the block's) pops at the chopper's position at that moment, the **lit position**, and stays there for 30 frames.
   - **Volley.** Only while an AA nest is alive (shooting the crane's nest is the counterplay; **the searchlights call it by radio, so the nest answers at any distance** and flashes when the volley starts: the one nest of the level stands at the dock, 1,300 px or more from any tower, and a volley bounded by sight would never fire). **2 shots on skill 1-3, 3 on skill 4-5**, each a ranging puff on the lit position (the nest's flak: `tFlak`, burst after the nest's tell, **26 / 22 / 18 / 16 / 14 frames**, 18 px radius) offset **-14 / 0 / +14 px** on x, the next one 12 frames after the one before, waiting when both flak slots are in use. The puff is the marker and the tell; the chopper that has left the box when it bursts is not hurt.
2. **Tower BOBs.** At each tower of `g_pW4M10Towers` the block's tower base (18 x 30, masked) stands on the building's roof (the parapet row of `g_pW4M10Buildings`), centred on the tower's x, and the head (16 x 14, 5 frames: sweeping, locked, dead...) sits on it, **the beam's base is the head's lens**: the beams' base lines stay 123 and 110 (copper lines 24-123 above the strip, 14.13), so the head is drawn on the tower and shows the state by its frame (sweeping, locked red, dark when the beam is hidden): **the beam still ends on line 123 / 110 above the head (a copper limit), not on the lens; a beam that ends on the lens is the copper job for amiga-hw.** A tower is drawn only while 8 px or more of it are in the window. **Measured (14.18): they do not fit, so they are OFF by default, built and tested behind `Ctrl+L, W, T`.**
3. **The crane's AA nest.** The dock crane (56 x 84, the block's) stands on **columns 61-63 (x 972-1027, a 27 px quay roof, `W4_CRANE_X`): the only three flat columns of the map 330 px or more from every site's window**, so that no picture holds the crane or the nest together with a penthouse, a pad bed and people (the dock site is the level's heaviest picture, 82 % on the ks31, and a crane and nest are 13 points more); it is 228 px east of the dock shed's pad bed, out of the nest's 220 px reach of any site's landed chopper, a hazard of the way and the volley's battery, not a site's guard. **One nest** stands on its counterweight deck (row 14 of the 84) (the block's nest, 30 x 24, 3 frames: idle, tell, flash), World 3's nest rules unchanged (3 hits, a bomb kills, 100 points, tell by skill, flak at the chopper within `NEST_RANGE` and on screen; the ground-threat fairness R1-R3 unchanged), a nest table of world 4 (`g_pW4M10NestX`, `g_pW4M10NestTop`) in place of World 3's; it guards no site (no zone bonus). **A cannon kills it; a bomb on the ground cannot reach its deck** (the bomb's blast is 30 px high at the ground). The crane is scenery (no collision: the chopper flies through its lattice) and stays when the nest is down. **Measured (14.18): the crane's BOB is too big (56 x 84, masked: about 20 points) for a level whose worst picture is 86-87, so it is OFF by default behind the towers' flag (`Ctrl+L, W, T`): without it the nest stands on the quay roof (y 185, `g_pW4M10NestTopGround`), with it on the counterweight deck (y 115).**
4. **The crossing.** The map's 33 water columns (0-32, flags `W4_F_WATER`, pier, ship and boats solid) get World 2's sea rule: skids on water are a **soft stop and a splash event** (no damage, no landing), once a touch. **The splash picture and the wake are art not in the block** (World 2's splash is another block): the event is the sound's. No beam crosses the water (no tower west of x 2,160) and no enemy but the crane's nest covers it.

**Predicted frame cost (a500 / ks31, from 14.16: 5 points a plain 48 x 30 or 64 x 46 copy, 85 the worst picture today):** the rules cost nothing a frame (a few compares and a counter) and the flare 5 points for 30 pictures that do not coincide with the lock's colour rewrite (the rewrite is the first picture of the lit state, the flare 12 pictures later). **Tower BOBs: masked, so more than a copy: 6 points a base and 4 a head, 10 a tower; two in view at the start (T0, T1) is +20 on the picture of the lock at the start: 79 + 20 = about 99, over the stop rule.** First answers if measured so: one BOB a tower (base and head composed at the world load into 5 frames), or the head only; **if neither fits, the tower BOBs are 6c2**. Crane 8 points and nest 5 when in the window with the dock site's penthouse (5) and pad (5) and 4 people (20): at the dock, 82 + 13 = about 95 on the ks31, **over the limit 94: the nest and crane are drawn only while in the window and the site's people are the cap; if it measures over, the crane's nest is 6c2.** The crossing: nothing drawn, nothing looped: +0.

**Proof (red first):** `tests/unit` `testW4Lit*`: the dwell table, the dwell counter (gain 1, loss 2, lock at the skill's number, GODMODE as normal), the lit timeline (lock at 0, flare at 12, volley starts, 2 / 3 shots, offsets, none with the nest dead, none in World 3, the sticks free in world 4 and dead in World 3), the sweep phase held; `testW4Nest*` (the table on the crane's deck, the nest's hits, the draw cull); `testW4Water*`; `tests/w4lock.agk` (dwell, lock, flare, volley and dodge, the nest shot down, the tower BOBs in the picture) with goldens on four profiles and `expect` asserts on the serial lines and on pixels (`expect-color`) of the flare and a tower head; mutants run against the new rules.

### 14.18 Measured (v1.57; vAmiga, the gated build; nothing here is WinUAE or real hardware)
- **Lock rules (commits "lit rules" and "lit gauntlet in the engine"):** `logicLitDwell`, `logicLitStart`, `logicLitUpdate`, `logicLitFlare` and the tables (logic.c, host-tested: `testW4Lit*`, did not compile before; mutants that fail them: a dwell loss of 1 instead of 2, a volley that fires with no nest, sticks held in world 4, 3 shots on every skill, a dwell table off by 2 on skill 5; the constants LIT_FLARE_DELAY 12, LIT_VOLLEY_DX 14 and the others are asserted as the spec's numbers, after two mutants on them survived the first tests). main.c: the beam level's sweep phase is held while a beam has the chopper (`s_uwBeamPhase`, `logicBeamPhase`), the hit counts the dwell instead of locking at once, the sticks stay live in world 4 (`logicBeamHoldsSticks`), the flare is a BOB (`BOB_W4_FLARE`, the block's, bound with the beams only). World 3's beam level is unchanged (its scenarios and goldens did not move).
- **`tests/w4lock.agk` (new; goldens on four profiles):** the chopper climbs into the sweep, `beam rest=40 k=1` (skill 3), the beams stay cool 25 frames into the dwell (picture `rest2`), `beam caught` and `beam lock=90 x=3472 y=78` 40 frames after the rest, the sticks free (the chopper climbs: the flare pops at `y=58`, the lock's y was 78), 12 frames after the lock; the flare's core pixel is asserted (`expect-color flare 215 57 0xFEC`). A screenshot costs this harness about 80 game frames afterwards (found the hard way: a `hold up` after a screenshot started 76 frames late): the scenario keeps every timed step before the next picture.
- **`tests/w4beams.agk` changed:** the old climb-into-a-frozen-beam lock no longer locks (a chopper that moves does not dwell), so after `still1` (frozen, unchanged) the sweep is freed and the chopper hovers until a beam rests on it; the stipple, off and back shots moved to the start (the sweep phase at the old place hid the beam in the stipple's picture); goldens re-recorded on four profiles: card and still1 unchanged, the 12 pictures from `caught` on changed (the chopper's place, the sweep's phase, the flare), nothing else. `tools/check_w4beams.py`: the frozen set is `still1` only (caught, locked and freed find their sweep frame from the picture), 0xFC3 (the flare's rays) is exempt: **exact on four profiles** (a500 89, a500-ks31 134, a500-aros 89, a1200 134 checks, 0 FAIL).
- **Frame load of the beam level, worst single picture (vAmiga), against the baseline of 14.17:** `w4beams` a500 85 -> **86**, a500-ks31 85 -> **86**, a500-aros 63 -> **64**, a1200 36 -> **37**; `w4lock` 64 / 64 / 55 / 28; no dropped frame; `expect-max-load 94` unchanged. The prediction held: the rules cost nothing a frame and the flare's picture does not coincide with the lock's colour rewrite (+1 point from the flare's template at the world load and one more compare a picture).
- **Tower BOBs: measured, over the stop rule, therefore OFF by default (a flag: `Ctrl+L, W, T`, `tGame.w4Towers`, `logicW4Towers`; the templates are bound only with it, so the game's load picture and the other levels pay nothing).** First build (always on, base 18 x 30 and head 16 x 14 on each of the three towers, `tests/w4beams.agk`, a500-ks31): the steady flight at the start went from **40 to 59-60 %** (the pair T0 and T1 in view: 4 BOBs, **+20 points, 10 a tower as predicted**) and the worst picture **102 %** (the card's, **one dropped frame**; the lock under the pair 98, a hide 91), against the stop rule's 90 and the limit 94. Simplified, as the brief says, by **dropping the bases** (heads only, one BOB a tower, 5 points each): steady 50, worst **93**, still over 90 (the card's picture 93, a lock 89): the beam level's worst picture is 86-87 before any tower BOB, so the 5 points of room hold **one** BOB at the worst picture, not two. **A third answer is not engine work:** the tower art baked into the map's strip tiles (a static lattice and head at the three tower columns, drawn by the strip renderer with nothing to blit: a job for amiga-art and the converter, 0 frame cost, no lit lens) or a budget job that gives the 20 points back (the beam list's colour rewrite, the penthouse and pad BOBs). With the flag on (both pieces drawn, bound at the world load) the level measures, `tests/w4towers.agk` (card, the start, a lock): a500 **99**, a500-ks31 **99**, a500-aros **76**, a1200 **39**, no dropped frame (that scenario skips the first flight's busiest picture; the one dropped frame above was in `w4beams` with the always-on build); it asserts no `expect-max-load` (it would be over 94). The pictures show the towers right: T0's base and head on the 88 px tower's roof under beam A's base, T1's on the base roof; **T1's beam B ends 45 px above its head** (the base roof is 36 px high, the beam's base line is 110: a copper limit, not a placement one); the heads' lens frames follow the lean (R for beam A, L for beam B) and the red lens frame at the lock.
- **The crane's AA nest (commit "AA nest at the dock crane"):** one nest, box at x 998-1027 (the crane's right edge, `W4_CRANE_X + 26`), World 3's rules (`nestsUpdate`, `nestTarget`, `nestHit`) over its own table (`g_pW4M10NestX`, `...Top`, `...TopGround`), no site (no zone bonus; `testW4NestShotDownAndScore`: three cannon hits, +100). **The crane's BOB measured too big: with it, `tests/w4people.agk` (ks31) went 82 to 103 % with 3 dropped frames in the J pan past the dock (crane 56 x 84 masked about 17 points, nest 4); with the nest alone 86 (limit 87, held).** So the crane is behind the towers' flag (`Ctrl+L, W, T`) and the nest stands on the quay roof (y 185) by default, on the counterweight deck (y 115) with the flag (the picture was checked: the nest sits on the deck; `logicW3NestTop` follows the flag). The crane and nest are 228 px east of the dock shed's pad bed, so no landed chopper at a site has either in its picture (`testW4NestOnTheCrane` proves it for every landing x of every site); a flight past the shed toward the nest still shows the penthouse, the pad and the nest together for about 100 frames (the J pan of `w4people` is that picture: 86).
- **The lit gauntlet, nest included (unit: `testW4VolleyHitsTheOneWhoStays`; scenario `w4lock`):** a lock, the flare 12 pictures later, the nest's puffs on the lit position (`-14 / 0 / +14` px): the chopper that stays in them is hit (the game's first hit damages, the second destroys), the one that has left is not. The pictures show the puffs and bursts; `check_w4beams.py` does not model them: **it exempts a box of 89 x 79 px around each lit position (read from the run's own `AGK flare x= y=` lines) in the shots after the first lock (`LIT_AFTER`: locked, freed, stip, off, back), nothing elsewhere; a checker with the model's PX_OFF one px off still fails 18 checks including `still1` and `locked`.** `w4beams`, `w4lock` and `w4towers` fly in ghost mode (`Ctrl+L, G`) so that no volley ends a scenario.
- **The crossing (commit "water crossing"):** the 33 columns' open water is a soft stop and one `AGK splash` event a touch (`logicW4OnWater` from the map's `W4_F_WATER`; the pier, the ship and the boats are not water), no damage, no landing, **no splash picture and no wake (that art is World 2's block, not M10's: for amiga-art)**; `testW4WaterIsASoftStop` (four mutants), `tests/w4nest.agk` (`water`: the chopper at x 429, y 236, wet, one splash). It costs nothing a frame (a flag test in the terrain function of worlds 3 and 4 and in the wet flag's end).
- **Gate (vAmiga, one profile per call under flock): build 0 errors (321,136 B, +3,768 B), lint clean, unit 1/1, `agk test` 67 of 67 on a500-ks31, a500-aros and a1200 and on the a500 (one stall of `world2` at 0.0 s in the first a500 pass, "emulator stopped making progress", which passes alone and in the second full a500 pass).** Goldens: new `w4lock`, `w4nest`, `w4towers`; `w4beams` 3 pictures of 15 on each of the three sets (`locked`, `off`, `back`: the volley's puffs); `w4people` `site0` (the nest in the J pan); nothing else. Copper counts unchanged (asserted: OCS 1,566 of 1,596, AGA 2,268 of 2,275); aros `bootvbl` 2,091 of 2,300 (2,089 before).
- **Frame load, worst single picture, against the baseline of 14.17 (205cb31):**

| | a500 | a500-ks31 | a500-aros | a1200 |
|---|---|---|---|---|
| `w4beams` (limit 94, kept) | 85 -> **88** | 85 -> **88** | 63 -> **64** | 36 -> **40** |
| `w4people` (limit 87, kept) | 79 -> **84** | 82 -> **86** | 62 -> **64** | 32 -> **35** |
| `w4lock` (new, limit 94) | **64** | **69** | **55** | **27** |
| `w4nest` (new, limit 94) | **86** | **90** | **67** | **31** |
| `w4towers` (new, towers and crane ON, no limit) | **100** (1 dropped) | **100** (1 dropped) | **78** | **43** |
| `w4sky`, `w4strip` (plain level, load picture limit 65) | 60 | 59 | 55 | 27 |
| `w2frtr` (limit 98) | 98 | 98 | 86 | 51 |

  **The stop rule (beam level past about 90 on the ks31) was not reached: 88; `w4nest` touches 90 (shots, a burst and the nest in one picture, a combat picture like World 3's); `w2frtr`, `bootvbl` and the `w4sky` load picture are inside their limits; no limit was loosened.** What the stop rule dropped: the towers' BOBs and the crane's BOB (both OFF by default, see above); 3 of the 4 items ship on, the fourth is built and flagged.
- **Red / mutation:** `agk unit` did not compile before the lit functions, the crane constants or `logicW4OnWater`; mutants that fail it: a dwell loss of 1, a volley with no nest, sticks held in world 4, 3 shots on every skill, a dwell table off by 2 (lit); a tower's base 1 px off, a head frame, swapped slots, both cull margins (towers); the nest's x and top, the nest in the plain level, the crane off by 1 px, the nest's world-3 centre (nest); no touch, the old wet-clear, the pier counted as water, a splash on every frame (water). Survivors: the flare and dx constants (killed by asserting the spec's numbers), the crane cull and the plain-level start (killed by boundary tests), and one equivalent mutant (the nest-site table's entry 0 is -1 in both worlds).
- **Not proven here:** WinUAE or a real A500 (Prove It, Paul): the dwell's feel (does a beam that stops on you read as "it has you"? 28-60 frames), free sticks under a volley, the puffs' marker, the flare, the nest on the quay, the soft stop on the water, the frame rate at the dock (the nest, the shed, the pad and people together), the A1200 picture. **Not built, for others:** the chopper's flash (15 colour MOVEs in the copper list's vertical blank: **needs amiga-hw**), a beam that ends on the tower's lens (the copper's base lines 123 / 110: **needs amiga-hw**; T1's beam ends 45 px above its head), the towers and the crane drawn in the strip's tiles (amiga-art and the converter: 0 frames), the splash and wake art (amiga-art), the A1200 beam edge, the radar scale and people dots (6d), the card text, map and fairness numbers (6e).

### 14.19 The radar, the landing hints, the burning penthouse and the sound check in mission 10 (v1.59; pilot job 6d, branch `w4-m10-radar`, off main 9ec5a69; v1.58 is claimed by job 6f's branch)

**What this is:** Paul's playtest of `PLAYTEST-w4lock` (WinUAE, 2026-12-02): "no animation on the flaming burning barracks once bombed, there is no chopper sound effects, the background has no animation or interesting elements, and there is no indication of how to land / where to land to offload your passengers. The radar is not functioning currently." Four things, none of them copper, blitter-queue, sprite or art spend: the HUD radar for the 3,584 px map, the landing guidance, the penthouse's burn (frames that exist), and the sound investigation. **Not here:** new art, the background's animation (reported with costs, wired only if Paul approves), the card text and map (6e), the beam copper (6f).

**Baseline (asked for first; main 9ec5a69, the numbers of 14.18, worst single picture, vAmiga):** `w4beams` a500 88 / a500-ks31 88 / a500-aros 64 / a1200 40 against `expect-max-load 94`; `w4people` 84 / 86 / 64 / 35 against 87; `w4nest` 86 / 90 / 67 / 31 against 94; plain level (`w4sky`, `w4strip`, load picture limit 65) 60 / 59 / 55 / 27; `w2frtr` 98 / 98 / 86 / 51 against its limit 98; aros `bootvbl` 2,091 of 2,300; copper OCS 1,566 of 1,596, AGA 2,268 of 2,275. **Stop rule:** the beam level's worst picture on the ks31 past about 90, `w4people` over 87, `w4nest` over 94, `w2frtr` over 98, `bootvbl` over 2,300 or the `w4sky` load picture over 65: the item is built behind a debug key, OFF, and reported; no limit is loosened.

**Decisions (the engineer's; flag any):**
1. **The radar (world 4 with people; the plain level `Ctrl+L, W, H` keeps its blank strip, so `w4sky` and `w4strip` do not move).** Scale `logicRadarX4`: `x * 3500 >> 16`, 192 px for the 3,584 px map (18.7 world px a radar px; x 3,583 is 191, a 16 x 16 multiply like World 2's). Rows as World 3's (SPEC 13.8): row 0 the camera's brackets (17 px wide = 320 px), the chopper (2 px, pen 6) on rows 0-4 by altitude, row 3 the people out (pen 4, one px each, the dead not shown), row 4 the AA nest while it lives (pen 5, red) as World 3's nests on the tank row; rows 5-6, redrawn only when a penthouse opens or the mission changes (World 3's rule, one key): the four penthouses (2 x 2 px, pen 7 closed, pen 5 open), the **home pad** (the bed's 128 px = 7 px, pen 7, rows 5-6) and the three **towers** (1 x 2 px, pen 3). **Home blinks:** while anybody is aboard a 3 px marker (pen 6) flashes over the home pad on row 4, 16 frames on, 16 off (it is on the cleared rows: no static redraw). **Cost:** the strip is cleared by the blitter every picture as World 3's (the clear was queued in the beam level already), so the added work is the CPU's dots: the brackets, the chopper, up to 4 people out plus the nest and the blink: predicted **+2 points** a picture; the static redraw (60-90 raster lines, flagged `s_ubRadarHeavy`) only in the picture a penthouse opens and not in the first six pictures of a card; predicted +4 in that picture. The jets, mines, tanks and boats loops of World 3's function are not run in world 4 (none exist in it).
2. **Landing guidance: two hints in the bomb prompt's line (the existing hint system: one line, 150 frames, `HINT_COOL` 500 frames between two of a kind, held 60 frames at the start of play, none while landed).** World 4 with people only.
   - **LAND** (`HINT_LAND`, key 4): "LAND ON THE BED, THEN HOLD": a penthouse is open (hit points 0), people are still to board there (not all 16 released, or someone is out), the cabin is not full, and the chopper is airborne within 200 px of the bed's centre (the penthouse's x + 48). At most 3 times a game. It is what the player needs right after the bomb prompt's target opens.
   - **HOME** (`HINT_HOME`, keys 5 and 6): anybody aboard and the chopper airborne: "FLY HOME >>> LAND ON THE HOME PAD" (home is to the right of the chopper by more than 200 px: the map ends at home, so there is no left-hand variant), "LAND ON THE HOME PAD" (within 200 px). The arrows are the text's. At most 4 times a game.
   - The bomb prompt keeps its rules in worlds 1-3 and in world 4 (it stops after `HINT_USES` bombs in worlds 1-3 only changed: in world 4 that stops the bomb prompts, not the landing ones); a landing hint never replaces a showing prompt. Serial: `AGK hint=land`, `AGK hint=home`.
   - **The home pad's marker:** the radar's blink (above) and, in the picture, the block's pad BOB (`BOB_PAD64`, as at the sites, centred on the bed) over the home bed **while anybody is aboard and it is in the window**: a 5-point BOB in the pictures where it matters; **if it measures over the stop rule it is OFF behind `Ctrl+L, W, P` and reported.**
3. **The burning penthouse flickers (frames that exist):** the block's penthouse has three frames (intact, shot, burning), the flame frame static; an open penthouse now alternates burning (frame 2) with shot (frame 1, no flames, same size, the same BOB) in 8-frame groups, two of every eight groups dark (period 64 frames, `logicW4BurnFrame`): **0 points** (the same BOB, a frame number). The separate flame art (FIRE1-4, 24 x 30, 4 frames, the SMOKE column) exists in the art sheet and in M11's block (2,880 bytes of chip with its mask) but **not in M10's block**: wiring it is a converter and art-block job (reported in 14.20 with its cost); not done.
4. **The sound check.** `tests/w4sound.agk` (new): mission 10 started with `Ctrl+L, W, D`: the rotor plays on the ground and in the air and the cannon sounds (`expect-sound`, `AGK sfx cannon`); the result and the WinUAE finding are in 14.20.

**Predicted frame cost (a500 / ks31):** radar +2 (more in the picture that opens a penthouse: +4), hints +1-2 while a line types, flicker 0, the home pad BOB +5 where it shows (aboard, near home: the lock under the beams may coincide: 88 + 5 = 93, over the stop rule 90: **then OFF**). `w4people` (86 of 87) has no room for the radar's +2 and the hint's text on the ks31: **expected to need either a lowered cost elsewhere or its limit lifted by Paul; the stop rule says OFF, so the measured rows below decide.**

**Proof (red first):** `tests/unit` `testW4Radar*` (the scale: both ends, monotonic, never past 191, 18-19 px a step; the marks for the sites, the towers, home and the nest are inside the strip and distinct), `testW4Hint*` (land: shows near an open penthouse with people, never closed, never full, never landed, 3 times at most, 500 frames apart; home: aboard only, the three keys by side and distance, 4 times at most; the bomb prompt unchanged in world 1 and stops after `HINT_USES` in world 4 without stopping the landing hints), `testW4BurnFrame` (the pattern, only frames 1 and 2, closed frames unchanged); `tests/w4radar.agk` (pixels of the strip, the hint lines, the pad) with goldens on four profiles; mutants run against all of them.

### 14.20 Measured (v1.59; vAmiga, the gated build; nothing here is WinUAE or real hardware)
- **Gate: 69 of 69 on a500 and 207 of 207 on a500-ks31, a500-aros and a1200 (the three in one `agk test` call, 69 each)**, `agk unit` 1/1, `agk lint` clean, build 0 errors, executable 321,136 B to **324,828 B (+3,692 B)**. New: `tests/w4radar.agk` (the strip's pixels with `expect-color`, the hints in the serial, three screenshots) and `tests/w4sound.agk`. Goldens re-recorded in one `--update` call over the four profiles, limited with `--only` to the six scenarios that show the radar (`w4beams` all 16 pictures, `w4people` 9, `w4lock` 2, `w4nest` 3, `w4towers` 2, new `w4radar` 3): the strip changed in each (the radar is on); `w4people` `boarded` changed more than the strip (the open penthouse's flicker); the full gate afterwards found every other golden unchanged. Copper counted as before (OCS and ECS 1,566 of 1,596, AGA 2,268 of 2,275: no list entry added); aros `bootvbl` **2,114** of 2,300 (2,091 before: +23 for 3.7 KB of code).
- **Frame load, worst single picture (vAmiga), against the baseline of 14.19 (main 9ec5a69):**

| | a500 | a500-ks31 | a500-aros | a1200 |
|---|---|---|---|---|
| `w4beams` (limit 94, kept) | 88 -> **90** | 88 -> **90** | 64 -> **66** | 40 -> **42** |
| `w4people` (limit 87, kept) | 84 -> **87** | 86 -> **87** | 64 -> **66** | 35 -> **35** |
| `w4nest` (limit 94, kept) | 86 -> **88** | 90 -> **92** | 67 -> **69** | 31 -> **31** |
| `w4lock` (limit 94) | 64 -> **67** | 69 -> **70** | 55 -> **55** | 27 -> **28** |
| `w4radar` (new, limit 90) | **83** | **87** | **64** | **34** |
| `w4sound` (new) | **65** | **70** | **55** | **28** |
| `w4sky`, `w4strip` (plain level, load picture limit 65) | 60 | 59 | 55 | 28 (27) |
| `w2frtr` (limit 98) | 98 | 98 | 86 | 52 (51) |

  **The stop rule: not past.** The beam level touches exactly 90 on the ks31 (the rule says past about 90), `w4people` is at its limit 87 on the a500 and ks31 (it was 84 and 86: **no room left there**), `w4nest` 92 of 94; `w2frtr`, `bootvbl` and the plain level's load picture are inside their limits. The predictions of 14.19 (+2 a picture for the radar, +1-2 while a line types, 0 for the flicker): held for the plain flight; the picture that opens a penthouse while the hint begins and the chopper lifts off read 94 in a first scenario (the camera's pan is in that picture too), 87 once the steps were spaced. **What the stop rule took out: the home pad's BOB** (5 points where it matters, the lock under the beams and a landing at home coincide): **built, unit-tested (`testW4HomePadMarker`), OFF by default behind `Ctrl+L, W, P`**; the radar's flashing home marker and the prompts carry the guidance meanwhile. With it on, `w4people` was measured at 93 on the ks31 (a first build, always on).
- **What is cheap and what is not:** the static strip rows are redrawn only for a mission change; when a penthouse opens only its 2 x 2 px turn red (the full redraw was no cheaper in the worst picture: it is not what the 94 was). The strip is cleared by the blitter every picture as in World 3 (already queued in the beam level); a draw only when a blip changes cell would need the clear skipped too, which needs the picture's state before the logic ran: not done, the measured cost is inside the rule.
- **Sound (item 2): not a bug in the game that vAmiga shows.** `tests/w4sound.agk`: mission 10 started with `Ctrl+L, W, D` the rotor plays on the pad (RMS 347 of 32768 in the captured audio), in the air (542) and the cannon sounds (633, `AGK sfx cannon`); no world-4 branch touches the rotor, the effects, ptplayer or the audio DMA (the rotor's code is world-agnostic, `logicRotorUpdate`, `rotorUpdate`; `world4Load` and the beam code write no audio register); the `.uae` presets of `PLAYTEST-w4lock` and of the working World 3 build `PLAYTEST-w3m7` have identical sound lines (`sound_output=exact`) and CPU lines. **So the silence Paul heard is WinUAE-side or in a path vAmiga does not take; not reproduced, not verified.** One suspect, not proven: ACE's `systemUse()` (every world load with the OS on) clears the audio DMA and `systemUnuse()` restores only the bits registered with `systemSetDmaBit`; vAmiga plays after the same sequence, so either ptplayer re-enables the channel or vAmiga differs from WinUAE here. Paul's listening result on `PLAYTEST-w4radar` decides whether to add a `rotorClaim()` after the world load (a few points of the load picture, to be measured then).
- **The burn (item 4):** M10's block has **3 penthouse frames** (48 x 30: intact, shot, burning) and **no fire frames**; the art sheet draws FIRE1-4 (24 x 30) and SMOKE, and **M11's block carries them** (`WORLD4_M11_FIRE_OFFS`: 1,440 + 1,440 bytes mask, 4 frames; smoke 576 + 576 bytes) but M10's file (38,496 B) has no part for them: adding both is a converter and art-block job of **4,032 bytes** (M10's arena end is 57,890 of 69,832: room), plus a BOB template and **about 5 points a fire BOB at an open site** (24 x 30 masked, like the nest's 4-5), which `w4people` (87 of 87) cannot afford without giving 5 points back. World 3's lodge (52 x 32) has the same three still frames (intact, shot, burning): **nothing to reuse** with the 48 x 30 size either. Wired: the free flicker between the block's burning and shot frames (`logicW4BurnFrame`), 0 points.
- **The background (item 4), reported, nothing wired:** zero-cost class: palette cycling of the lit windows (the windows' yellow is a shared palette entry: one copper colour MOVE changed in the vertical blank, a few words a picture, no blit): **a copper list change, needs amiga-hw**, and the yellow is shared with other pixels, so it twinkles more than the windows unless the art isolates a colour (amiga-art). Costly class: BOB lights or smoke columns (5 points each, over the rule at every busy picture), a redrawn far skyline (a blit of the band each time: measured by the sky job, not free).
- **Red / mutation:** `agk unit` did not compile before the radar scale and the hint API; eight mutants fail the tests: land range 199, cabin-full ignored, home threshold off by one, burn mask all flame (34 checks), home prompt with nobody aboard (8), radar scale 3,600 (94), landing prompt for a closed penthouse (4), hints in World 3 (3). The scenario found what the unit tests could not: the home prompt's `>>>` drew as blanks (the HUD font has no `>`); fixed with a glyph in the extra table and `testHintTextsAreInTheFont`.
- **Not proven here:** WinUAE or a real A500 (Prove It, Paul): the radar's readability (1 px dots), the prompts' wording and timing, the flicker, **the sound**, the frame rate at the dock and at an opening penthouse (w4people 87 of 87). **Not built, for others:** fire art and the background (above), the card text and map (6e), the home pad's picture (flag off), the beam copper (6f).
### 14.21 The beams' look on WinUAE, a beam that ends on its tower's lens, the chopper's flash (v1.60; pilot job 6f, branch `w4-m10-beamfix`, rebased on main 5736040)

**What this is:** Paul's WinUAE playtest of PLAYTEST-w4lock (OCS A500 preset, 2026-12-01) found the beams of mission 10 "really messed up": (a) coarse stair-stepped bands ending in a bright blob above the skyline instead of on a tower, (b) wider, blockier and brighter at the bottom, (c) faint full-width streaks in the sky and the brown haze, strongest in and near the beams, (d) WinUAE's status bar at 34.0 and 11.7 FPS, CPU 139 % and 425 %. Then the two copper items job 6c escalated: (i) a beam that ends on its tower's lens, (ii) the chopper's flash at the lock.

**Diagnosis (measured before any change):**
1. **(a)-(c) are not a WinUAE timing difference and not a regression of 6c: WinUAE draws exactly what vAmiga draws.** Paul's two screenshots, mapped to game pixels (2 x 2 per pixel, the offset found from the HUD: 0 differing HUD pixels), pass `tools/check_w4beams.py`'s model of the engine pixel for pixel: screenshot 2 (both beams, camera 3256, sweep frame 357) **0 of 20,480 pixels differ in lines 24-87, 0 in 88-123, 0 in the haze**; screenshot 1 (one beam, camera 2069, frame 68) 32 differing pixels, all a volley puff (a smoke BOB the checker does not model) at x 86-94, y 53-59. So the 6-plane copper-slot timing, the right-edge chains and the WAIT-byte cases of 14.12 and 14.14 hold on WinUAE's A500 (cycle_exact=false) as on vAmiga. The look is the engine's since job 4 (14.11):
   - **The blob (a, b): in the 6-plane lines (88-123) a chained MOVE lasts 16 px, not 8, so the 5-entry chain (halo, core, halo) doubles from 24 to 48 px at line 88**, and a beam that ends on line 123 or 110 (the copper list's base lines, not the towers') floats above the far skyline as a wide bright block.
   - **The stripes in the beams (c): the halo and core of each line are blended from that line's own sky colour, and the OCS sky is line-dithered** (half steps: lines 40-42 are 215, 114, 125), so the beam's colours alternate line by line too (458, 357, 358 in lines 36-38) and the beam is striped across. The sky's own dither (job 3's, approved, the same on vAmiga) is the faint streak of the sky and the haze; the A1200 has no dither.
   - Lines 85 and 87 (the plane switch) clamp a chain that would end after WAIT byte 0xCC: a beam right of x 256 jogs left on those two lines (the engine's since job 4; not changed here, see "not here").
2. **(d) is the host, not the game.** WinUAE's FPS and CPU are the emulator's own speed (frames emulated a host second, host time a frame), not the game's frame rate. On 2026-12-02 the PC (6 logical CPUs) was at 100 % load: two WinUAE instances left running since 2026-11-27 and 2026-11-29 (`devpac2-ks13.uae`, `assempro-1988-ks13.uae`, not paused, about 1.6 cores each), Creative Cloud (1.9 cores) and the agents' vAmiga runs in WSL. The game's own frame load is vAmiga's measurement (beam level worst 88 % on the ks31, no dropped frame), the same program on WinUAE. **For Paul: close or pause the idle WinUAE windows before a playtest**; this job stops no WinUAE.

**Decisions (the engineer's; flag any):**
1. **The beam narrows toward its lamp in the 6-plane lines (world 4 only).** A chain in a line from 88 down is 3 entries: WAIT, one MOVE of the core colour, the line's own colour: a **16 px core** (one 6-plane copper slot), not 48 px of halo, core, halo. Above line 88 the chain is World 3's 5 entries (24 px: halo 8, core 8, halo 8). So the beam is 24 px in the sky and 16 px near the lens, as a lamp's beam widens away from it. World 3's beam level (`Ctrl+L, W, 0`) keeps its 5-entry chains everywhere (its pictures do not move).
2. **The beam's colours come from a smoothed sky (world 4 only).** The halo and core of line i are blended (the engine's blend and falloff, `logicBeamBlend12`, `logicBeamFalloff`) from the mean of the 8 sky lines around it (i - 4 .. i + 3, clamped at the ends, per nibble, rounded: `logicBeamSmoothBg`), not from the dithered line; the chain's last MOVE is still the line's own colour, so the sky beside the beam is unchanged. The beams are no longer striped; the sky's dither is job 3's and stays.
3. **Each beam ends on its tower's lens.** The tower table gets the lens line (`tW4Tower.lens` in `g_pW4M10Towers`: the source of truth for the art job that bakes the towers into the strip's tiles): **T0 107, T1 110, T2 107** (the head art's lens is its row 3: head top 104 on T0's roof at 148; T2's roof is at 152, so its baked tower is 4 px taller than T0's, the lens at 107; **T1 is a 93 px mast on the base roof (200), lens 110**). A slot's beam stands on the lens line of its towers (`logicW4BeamBase`, unit-tested equal for both towers of slot A): **beam A lines 24-107 (84 lines), beam B lines 24-110 (87 lines, its 6c line)**. *(Changed after measuring, 14.22: the first build put T1's lens where its 30 px BOB tower puts it, line 159, so beam B ran through the strip's palette line and the haze, 136 lines; that cost **+7 points of every picture** on the a500 (the 68000 writer's 49 more lines run while the 6-plane fetch starves the bus: steady flight 41 to 48, worst picture 87 to 93), over the stop rule. A taller mast at T1 costs nothing a frame: it is art baked into the tiles. The list writer keeps the line-129 and haze paths for a lower lens; nothing uses them now.)* The falloff is full from line 107 down (the pair's base) and fades over 84 lines to the tips at line 24. The towers' debug BOBs (`Ctrl+L, W, T`) put the head at the lens line - 3 (T2's base BOB stays on its roof: a 4 px gap under T2's head in that debug view only).
   - **Beam B passes the strip's palette line (129) and the haze (130-159):** on line 129 the strip's 7 palette MOVEs come before the chain (in the line's blank, before the 6-plane fetch) and the chain ends before the strip's pointer switch at 0xD8 (WAIT byte at most 0xCC, as on lines 85 and 87); in the haze lines the chain follows the haze's own MOVE and restores the haze colour. World 3's lists are unchanged (no chain below line 123 there).
   - **The copper list (counted):** World 3's lists keep 935 entries for the chains (A 100 + B 87 lines of 5); world 4's take **769** (pair lines 24-87: 64 x 10; pair lines 88-107: 20 x 6; B alone, lines 108-110: 3 x 3), inside the 935 the beam list is made with: **OCS 1,400 of 1,596, AGA 2,102 of 2,275** (166 fewer than 6c's 1,566 / 2,268; no capacity moved; the lens at 159 measured 915: 1,546 / 2,248). A unit test holds the count within the reservation.
   - **The writer:** the pair lines' second chain is 20 bytes after the first (5 entries) or 12 (3); the 68000 pair loop takes that from its context (`tBeamRun.uwGroup`); the solo lines are beam B's in world 4 (beam A's in World 3): the C wrapper hands the solo beam's walk to the solo loop.
   - **Gameplay:** beam B is 6c's (lines 24-110). Beam A no longer reaches below line 107 (its tower's lens; 6c's went to 123). The hide rule (centre at half the length, 12 px) is unchanged.
4. **The chopper's flash (STYLE-world4 section 6: "+55 % toward white, 40 frames"):** for the first **40 pictures of a lock** (`LIT_FLASH_FRAMES`, `logicLitFlash`) the chopper's 11 colours (17-27) are each blended 55 % toward white (`logicFlashColor`: `logicBeamBlend12(c, 0xFFF, 140)`), then put back. **Not copper MOVEs: CPU writes of the 11 colour registers right after the vertical blank** (the main loop's wait for the swap's vblank), only on the two pictures where the state changes: on OCS any time works; on the A1200 the copper's BPLCON3 is the OCS bank with LOCT clear through the vertical blank (the list's top sets it, and every sky and haze line's LOCT pair ends with it), so a 12-bit CPU write there sets both nibbles. No copper entry, no list rewrite. World 3 has no flash.

**Predicted frame cost (ks31, the beam level's worst picture 88, stop rule about 90, limit 94):** the writer runs 136 lines a picture instead of 100 (84 pairs and 52 solo against 87 and 13: about +2,000 cycles, +1.5 points); the lock's colour rewrite writes 696 words instead of 748 (-0.5 at the lock's picture, the level's peak); the flash: two pictures of 11 writes (+0). **Stop rule:** past 90 on the ks31, beam B's lower end goes back up to line 123 and only decisions 1, 2 and 4 ship; no limit is loosened.

**Proof (red first):** `tests/unit` `testW4BeamLens*` (the lens table against the roofs and the head art, both towers of a slot on one line, the slot's base and lines), `testW4BeamSmooth*` (the smoothed tints do not step back and forth along the beam on the block's real OCS sky; the old tints do, many times), `testW4BeamCopper*` (world 4's chain entries within the 935, World 3's 935), `testW4BeamGroupHidden` with the solo beam, `testW4Flash*` (40 pictures from the lock, 55 % toward white); `tests/w4beams.agk` asserts the new copper counts; `tests/w4lock.agk` asserts a flashed chopper colour at the lock and the plain one after (`expect-color`); `tools/check_w4beams.py` models the narrow chains, the smoothed tints, lines 88-160, line 129 and the haze lines (red on the old build's pictures, mutation-checked).
**Not here:** the plane-switch jog on lines 85 and 87 (moving the switch MOVEs into line 88's blank is a list change for worlds 3 and 4, its own job); the A1200 beam edge (14.11 point 6: now also on B's haze lines); STYLE-world4 12(d)'s stagger (the copper's 4 px grid is the engine's); the towers in the strip's tiles (amiga-art and the converter: they match `g_pW4M10Towers`' lens lines).

### 14.22 Measured (v1.60; vAmiga, the gated build rebased on main 5736040; the diagnosis of 14.21 is WinUAE's own pictures)
- **Diagnosis, repeated on the build:** `tools/check_w4beams.py --dir` on Paul's two WinUAE screenshots of PLAYTEST-w4lock: 0 of 20,480 pixels differ in lines 24-87, 0 in 88-123, 0 in the haze (screenshot 2); 32 pixels, one volley puff the checker does not model (screenshot 1). WinUAE (cycle_exact=false) places every chain where vAmiga does. Host at 100 % on 2026-12-02 (6 logical CPUs): two unpaused WinUAE windows from 27 and 29 November about 1.6 cores each, Creative Cloud 1.9.
- **The engine (logic, main.c, beamwrite.s):** `beamGeom` per world (World 3: A 24-123, B 24-110, 5-entry chains, its pictures and goldens unchanged); world 4: A 24-107, B 24-110 to the lens lines of `g_pW4M10Towers` (T0 107, T1 110, T2 107), 3-entry chains from line 88 (16 px of core), tints from `logicBeamSmoothBg`; the pair loop takes the second chain's offset from `tBeamRun.uwGroup` (20 or 12 bytes), the solo lines follow the longer beam; `beamColors` picks each group's colour column once (branch-free; the first version with three flags in the loop grew to 10 KB under GCC's loop unswitching); `chopFlash` writes colours 17-27 after the vblank wait (`AGK chopper flash=1`, `=0` 40 pictures later). Executable 328,556 B on main 5736040 (+3.8 KB on 9ec5a69, of which beamColors 1.6 KB, beamGeom 0.5 KB).
- **The lens at line 159 was built and measured first, and dropped (stop rule):** beam B through the strip's palette line and the haze, 136 lines: copper 1,546 / 2,248 (fits), but **steady flight 41 to 48 % and the worst picture 87 to 93 % on the a500** (A/B: the same build with T1's lens at 110 gives 41 and 87): the 68000 writer's 49 more lines run while the 6-plane fetch starves the A500's bus. So T1 is a 93 px mast, lens 110 (14.21, decision 3).
- **Copper (asserted by `tests/w4beams.agk`):** world 4's beam list **OCS 1,400 of 1,596, AGA 2,102 of 2,275** (769 chain entries of the 935 reserved; was 1,566 / 2,268); World 3's unchanged.
- **Red first / mutation:** `agk unit` did not compile before the new functions; 11 mutants fail it (smoothing window, falloff base, T1 and T2 lens lines, flash frames 41, flash condition, 50 % flash blend, solo beam ignored, narrow from line 65, the head BOB at the roof again, smoothing without rounding). `tests/w4lock.agk` asserts the flashed red stripe (`expect-color flare 208 42 0xE99`; 0xD22 without the flash) and the two serial lines. `tools/check_w4beams.py`: exact on four profiles; red on 6c's pictures (still1 25 stray pixels, caught 3,301 + 1,132 + 180); mutants killed: wide chains in the 6-plane lines, tints from the dithered sky, beam B one line longer, 6c's 100-line falloff.
- **Gate (vAmiga, one profile a call under flock): build 0 errors, lint clean, unit 1/1, `agk test` a500 69/69, a500-ks31 69/69, a1200 69/69, a500-aros 67/69 in the full pass (attract and beamauto stalled at 0.0 s creating the boot snapshot, "emulator stopped making progress", as in 14.18) and 2/2 in the rerun of the two (so 69/69); checker 0 FAIL on four profiles.** Goldens re-recorded once for all four profiles after the rebase: w4beams (16 a set), w4lock (2), w4nest (a1200 3), w4people (3, a1200 9), w4radar (base; a1200 3), w4towers (2); nothing else.
- **Frame load, worst single picture (main 5736040 baseline -> now), a500 / a500-ks31 / a500-aros / a1200:** `w4beams` (limit 94) 90/90/66/42 -> **89 / 90 / 66 / 36**; `w4people` (limit 87) 87 of 87 on ks31 -> **87 / 87 / 64 / 35**; `w4nest` **85 / 89 / 66 / 32**; `w4lock` **70 / 70 / 57 / 28**; `w4sky` / `w4strip` (load picture 65) **60 / 59 / 55 / 27**; `w2frtr` (98) **98 / 98 / 87 / 52**; aros `bootvbl` **2,133** of 2,300. No dropped frame but `w4towers` (debug flag, no limit, 103 / 102 with one, as before). **No limit moved.**
- **Not proven here (Prove It, Paul on WinUAE):** the narrow core and the lens ends on a CRT/LCD; the flash at 50 fps; the frame rate with no other emulator on the host. The towers are not in the tiles yet (amiga-art: they match the lens lines; T1 a 93 px mast).
### 14.23 The baked tower and crane art, the burn flicker and the splash in mission 10 (v1.61; pilot job 6c3, branch `w4-m10-bake`, off `w4-m10-art` d7b2e30 on main 9ec5a69; v1.58 is job 6f's, v1.59 and sections 14.19, 14.20 are job 6d's (main 5736040), job 6f takes 14.21 and up, so this one is 14.23 and 14.24; job 6f's v1.60 and sections 14.21, 14.22 merged first, this row is v1.61)

**What this is:** Paul approved the baked art on 2026-12-02 (14.17 items 2 and 3 are superseded by this section): the dock crane, the three searchlight towers and the hangar door are **strip tiles** now, not BOBs; the burning penthouse flickers between two flame frames; the splash is drawn while the skids are wet. Decisions of his, kept: the 16 x 16 three-frame splash as drawn, the vertical lamp lens (baked heads do not aim; the tell is a tile swap), no boom tile on the crane, and a **stronger burn frame B** (redrawn by hand in `art/world4/tools/w4bake.py`, same 48 x 30 and same bytes: its tall tongues stand in frame A's valleys and its window glow is inverted, 402 pixels differ from A where there were 222). **Not here:** the beams' bases on the lens (job 6f, copper), the radar, sound and hints (job 6d), the card (6e).

**Baseline (main 9ec5a69, from 14.18, worst single picture, vAmiga; a500 / ks31 / aros / a1200):** `w4beams` 88 / 88 / 64 / 40 against `expect-max-load 94`; `w4people` 84 / 86 / 64 / 35 against 87; `w4nest` 86 / 90 / 67 / 31 against 94; the same flights with the towers' and crane's BOBs on (`w4towers`) 100 (1 dropped) / 100 (1 dropped) / 78 / 43; plain level (`w4sky`, `w4strip`, load picture limit 65) 60 / 59 / 55 / 27; `w2frtr` 98 / 98 / 86 / 51 against 98; aros `bootvbl` 2,091 of 2,300; copper OCS 1,566 of 1,596, AGA 2,268 of 2,275; M10 arena 63,326 B (target 63,488). **Stop rule:** beam level worst picture on the ks31 past 94 (the splash drops behind a flag at +3, i.e. past 91), `w4people` over 87, `w4nest` over 94, `w2frtr` over 98, `bootvbl` over 2,300, the `w4sky` load picture over 65, or the M10 arena over 63,488 B: the item goes behind a flag, OFF, and is reported; no limit is loosened. The window and beacon blinks (item 6) are last and only while the rule holds.

**Decisions (the engineer's; flag any):**
1. **The converter bakes by default.** `make_world4_disk.py` builds the baked set unless given `--no-bake` (the plain plan, which `check_bake.py --no-bake` uses as its red run). `--check --report`: M10 62,288 B, 1,200 under the target; M11 and M12 gain the second flame frame (+540 B each). `check_w4disk.py` and `check_bake.py` stay green.
2. **The BOBs and the flag go.** The block no longer holds the crane, the tower base or the tower head; the engine loses `BOB_W4_CRANE`, `BOB_W4_TBASE`, `BOB_W4_THEAD`, `tGame.w4Towers`, `logicW4Towers`, the third range of `bobsBind`, `Ctrl+L, W, T` and `tests/w4towers.agk`. World 3 is untouched.
3. **The numbers from the art's hand-over (STYLE 14.21 / the 6c2 report).** Crane (48 x 76, columns 61-63) at **x 976**, deck lit line **147**, the nest on the deck always (top `209 - 76 + 14 - 24` = **123**, x 998 as before; the quay-roof nest is gone); T2 at **x 2168** (its column's centre; T0 3336 and T1 3560 stay); baked lens lines **T0 138, T1 160, T2 142** in their own field `tW4Tower.bakedLens` (exposed by `logicW4TowerLens`); job 6f's `lens` field stays the beam's END line (107 / 110 / 107: moving it to the baked lenses would extend the beams and cost +4..+7 points a picture); the strip starts at line 130, so 107 / 110 cannot be baked; a later amiga-hw job reconciles the two, `testW4BeamLensTable` asserts both sets; the hangar door is column 221's tile (the people still run to x 3,548, `W4_M10_HANGAR_X + 12`, inside that column: asserted).
4. **The tell is a tile swap, not a BOB:** when a lock starts, the lamp tile at T0 and T2 (ring row `surface - 12`) and the head tile at T1 (column 222, ring row 26) are blitted over by their tell variants (amber lens, four rim lamps); when it ends, the plain tiles come back; a tower column that streams in while lit takes the tell tile. Two or three tile blits an event, none a frame.
5. **The burn flickers by frame number only:** an open penthouse (hit points 0) alternates frame 2 (A) and frame 3 (B) every **7 frames** (`logicW4Flame`); one BOB, 0 frame points. It is the same in every mission that has the second frame.
6. **The splash:** one BOB (`BOB_W4_SPLASH`, 16 x 16, 3 frames: column, crown, drops; masked) drawn **only while the skids are wet** (`tGame.wet`), centred on the chopper, rows 0-12 above the water line (y 226): at the touch the three frames run 6 pictures each, then frames 2 and 3 alternate every 8 while the skids stay in the water. Nothing is drawn dry. The BOB is bound with the level's other BOBs (not in the plain level).
7. **Window and beacon blinks (last):** one lit window (29 rectangles of pen 6, 2 px or more) and one rooftop beacon (14, pen 7) at a time are poked dark (pen 1) in the ring and back, from a converter table of 43 entries (215 B): a window 12-27 pictures every 24, a beacon 20 pictures every 40; only entries on screen and two columns inside the ring's ends, forgotten when their column leaves the ring (its cell is another column's), a column that streams in is clean; never in the baked tiles (crane, towers, hangar door, home pad), never in the plain level. `W4_BLINKS` is the switch (14.24 says which way it ships).
8. **The home pad is baked (coordinator's item 1, after the 6d merge):** five new top tiles (`pad_post`, `pad_chev_r`, `pad_chev_l`, `pad_h_l`, `pad_h_r`, 40 of 40) laid over the bed's columns 213-220 as post, chevron, chevron, H, chevron, chevron, post: a raised slab whose lit lip is two rows over the roof (where the skids rest, as the BOB's slab top was), amber chevrons, a lit H, and a lamp post with a hot lamp at each end; +720 B (arena 62,880 B, 608 under the target). It replaces the 64 x 46 BOB of job 6d (5 points, behind `Ctrl+L, W, P`); that flag stays, off.
9. **The hangar door is where the people vanish (item 2):** they run along the roof into the baked door and are saved at its centre, x 3,544 (`W4_M10_DOOR_X`, the tile's door frame is x 3-12; was 3,548), not at the screen's edge; no door-open frame (not affordable): they vanish at the door tile. `testW4HangarDoor`, a `door` shot in `tests/w4people.agk`.
10. **The nest's place is a switch, `W4_NEST_DECK`:** 1 on the baked crane's counterweight deck (top 123, the hand-over's), 0 on the quay roof (top 185, as before the bake). 14.24 says which way it ships and why.
11. **Job 6d's burn flicker is replaced:** main's `logicW4BurnFrame` (the shot and burning frames, two of eight groups dark) goes, the two flame frames alternate instead (`logicW4Flame`); `testW4BurnFrame` goes with it.

**Predicted frame cost (a500 / ks31):** baking: **0 at the default** (the towers' and the crane's BOBs were already OFF there, so the bake gives the art for no frame points and gives none back); the tell swap +1 in the picture of a lock (two blits; measured +7, 14.24); the flicker 0; the splash +3 in a picture that has the water edge (x 528): the dock site (x 672) shares a picture with it only in a sliver; blinks 0.5-1 each (measured +1).

**Proof (red first):** `tests/unit`: `testW4Nest*` (crane 976, nest 123 on the deck, no ground variant), `testW4Tower*` (T2 2168, lens table, no tower BOB in any draw, `tGame` has no towers flag), `testW4Tell*` (the swap's tiles and rows), `testW4Flame` (7-frame period, frames 2 and 3 only, closed and shot frames unchanged, open only), `testW4Splash*` (only while wet, centred, the frame sequence, off in the plain level), `testW4HangarDoor` (the vanish x inside column 221); `tests/w4nest.agk`, `w4people.agk` and `w4beams.agk` pictures with `expect` asserts on baked pixels; `tools/check_w4beams.py` learns the baked tower and crane pixels (mutation-checked); mutants on every new number.

### 14.24 Measured (v1.61; vAmiga, the gated build; nothing here is WinUAE or real hardware)
- **What shipped:** the converter bakes by default; the dock crane (x 976), the three towers (T2 at x 2168), the hangar door and the home pad are strip tiles (40 of 40 top tiles, arena **62,880 B**, 608 under the 63,488 target; M11 58,416, M12 58,494); the crane and tower BOBs, `tGame.w4Towers` and `Ctrl+L, W, T` are gone; the burning penthouse alternates its two flame frames every 7 pictures (job 6d's `logicW4BurnFrame` replaced); the splash is drawn while the skids are wet; the lock swaps the three towers' tiles for their tell tiles; the people are saved at the door's centre (x 3,544). Executable 324,704 B (main 5736040: 324,924).
- **The two switches, measured (on main 5736040, before the rebase onto fe67608) and left OFF (both are one define in logic.h):** on the ks31, `w4people` (limit 87), worst picture: main 87; this build with the nest on the quay roof and no blinks **87**; nest on the deck 88; roof and blinks 88; deck and blinks 89. The beam level 90 / 90 / 90 / 91 / 91, `w4lock` 70 / 77 / 77 / 78 / 78. So `W4_NEST_DECK 0` (the deck's nest straddles line 130, the band edge: +1 to +2 on the people picture) and `W4_BLINKS 0` (+1 on every w4 picture) ship; the stop rule keeps `w4people` at 87. **Paul decides:** a limit of 88-89 buys the nest on the deck (the hand-over's) and the blinking windows.
- **Frame load, worst single picture, main fe67608 (job 6f merged, measured again on this VM) -> this build (vAmiga, a500 / ks31 / aros / a1200):**

| | a500 | a500-ks31 | a500-aros | a1200 |
|---|---|---|---|---|
| `w4beams` (limit 94) | 89 -> **90** | 90 -> **90** | 66 -> **66** | 36 -> **37** |
| `w4people` (limit 87) | 86 -> **87** | 87 -> **87** | 64 -> **64** | 35 -> **36** |
| `w4nest` (limit 94) | 85 -> **85** | 89 -> **89** | 66 -> **66** | 32 -> **33** |
| `w4lock` (limit 94) | 70 -> **74** | 70 -> **74** | 57 -> **59** | 28 -> **28** |
| `w4radar` (limit 90) | 81 -> **82** | 84 -> **84** | 64 -> **64** | 35 -> **36** |
| `w4sky`, `w4strip` (plain level, load picture limit 65) | 59 -> **60** | 59 -> **59** | 55 -> **55** | 27 -> **28** |
| `w4load` | 71 | 71 | 57 | 28 |
| `w2frtr` (World 2, limit 98) | passes | passes (99 before the layout pad, below) | passes | passes |

  **Honest reading (the towers' and the crane's BOBs were already OFF in the default configuration, so baking gives the art for 0 points; it gives no frame points back in the default):** the default configuration, main fe67608 -> this build, is the table above: the worst pictures of the start (`w4beams`), the dock (`w4people`, `w4nest`) and the plain level move by 0 to 1 point and stay inside every limit (`w4people` 87 of 87 on the a500 and the ks31). For reference only, the same flight with the BOBs forced ON (`w4towers` on main fe67608, the flag is gone) measured 102 (1 dropped) / 102 (1 dropped) / 81 / 45; the baked towers on that flight measure 74 / 74 / 59 / 28, so the art that did not fit the frame is now in the picture at no cost. **What the bake cost:** the lock's picture, +4 (a500 and ks31), +2 (aros), 0 (A1200) (`w4lock`), found by variants of the build run in one lock turn: it is the tell swap (6 tile blits in the picture of the lock); no limit moved: the beam level's worst picture is the same 90 (a lock picture there is below the worst). Flicker, splash, home pad, hangar door: 0 (variants without them measure the same). The splash's own pictures are about 50 (the chopper over the water edge); at x <= 528 the camera is at x <= 368, where the dock penthouse (x 672) shows less than 8 px, so the splash and the dock's BOBs never share a picture. `agk lint` clean (the blink pick wraps by compare, the next start counts down: no libgcc maths).
- **Lens y for the beam job:** `tW4Tower.lens` is job 6f's beam END line (T0 107, T1 110, T2 107), unchanged; the baked heads' lens lines are the separate field `bakedLens` (T0 **138**, T1 **160**, T2 **142**, `logicW4TowerLens`); the strip starts at line 130, so 107 / 110 is above the strip and not bakeable; extending the beams to the baked lenses is a separate amiga-hw job (6f measured +7 points at a lens of 159).
- **Gate:** `agk build` 0 errors (328,284 B executable, main fe67608: 328,556), `agk lint` clean, `agk unit` 1/1, `agk test` **70 of 70 on a500, a500-ks31, a500-aros and a1200** (one profile a call under flock; on the last scenario, `world2`, a stall "emulator stopped making progress" came up in four of the full runs (the host was loaded by other emulators): each of the a500, ks31 and aros ones passed alone, and the full runs of the final build passed all 70 there; on the a1200 `world2` stalled in the final full run and three times alone, **and main fe67608's own build stalls the same way in a control run in the same hour**: the emulator log shows the script ran to its `shutdown` and the harness's 300 s wall-clock watchdog fired on a loaded host; the a1200 full run of the same code before the layout pad and `hangarEnd` passed 70 of 70, and the other 69 scenarios of the final run passed); aros `bootvbl` 2,133 of 2,300; the copper lists are untouched. The two switches' numbers above were measured on main 5736040 before the rebase and not repeated.
- **A layout pad, `disk/data/a_pad.bin` (512 random bytes), for `w2frtr`:** after the rebase onto main fe67608 World 2's `w2frtr` measured 99 against its limit 98 on the ks31 with no World 2 code changed: variants of the build run in one lock turn showed that it is not the program (the stripUpdate guard, the BOB table, a RAM frame table, the hangar test, padding the executable to main's size: all 99) but the floppy's layout (the three World 4 files changed size, so every file after them moved: the window of the worst picture differs by one point; with main's three files 99 again, with a 512 or 1,024 byte file in front of them 98, 2,048 99). The pad file moves nothing in the game and costs 0.5 KB of disk; the lesson of 14.6 (`bootvbl` is not linear in the layout) holds for frame loads too. If the layout moves again and `w2frtr` reads 99, change the pad's size before touching code.
- **People saved at the door:** `tGame.hangarEnd` (set at a mission's start: the hangar's x + 12, world 4: the door's centre 3,544) replaces the per-hostage world test, one load a frame; `testW4HangarDoor` holds it.
- **Goldens:** recorded once, in one call with `--only` over the w4 scenarios, on four profiles; every changed picture differs in the strip rows only (the baked crane, towers, hangar door, home pad, the splash and the flame frames), except `w4towers` (the head BOBs' pixels above the strip are gone), the five late `w4beams` shots (`enter1`, `fly2`, `fly3`, `east1`, `east2`: the sweep's phase moved with the frame timing, the checker finds it from the picture) and `w4people` `saved`; new: `w4bake` (the burning penthouse's two flame frames, the splash, the dry picture), `w4people` `door`. Job 6f's branch changes the same goldens and the beam copper: **after its merge the goldens of `w4beams`, `w4lock`, `w4people`, `w4nest`, `w4towers` must be re-recorded on all four profiles in one call.**
- **Checkers:** `tools/check_w4beams.py` 0 FAIL on four profiles (a500 110 checks, ks31 155, aros 110, a1200 155); it models the baked raster and the tell tiles (a locked shot against the raster with the three tiles swapped; every tower tile wholly in the window pixel for pixel); a mutant that does not model the swap fails 6 checks. `tools/check_w4disk.py` (rows 0-2 empty, rows 3-5 only in the crane's columns; the tell and blink tables; the pad flag on the new tiles), `art/world4/tools/check_bake.py` (57 checks, 0 failures; red on the plain plan: 10) green.
- **Proof, red first:** `agk unit` did not compile before the engine (27 errors) and the later tests (pad, door) failed or did not compile on the old code; unit mutants killed: crane x, nest top and x, T2 x, the lens table, flame period and frames, splash y, drawn dry, splash loop, splash ageing, the tell swap, a tell row, the hangar x, a burn that does not flicker; one survivor (the timer not set at the touch) killed by asserting the sequence.
- **Not proven here:** WinUAE or a real A500 (Prove It, Paul): that the baked towers, crane and pad read against the haze; the tell swap tearing in the visible ring; the 7-picture flicker; the splash's size; the people vanishing at the door; the frame rate at the start and the dock; the A1200 picture. **Not built:** beams on the lens (job 6f; its tower table says lens 107 / 159 / 107, the baked heads' lens lines are 138 / 160 / 142, `logicW4TowerLens`: the two must be reconciled in the merge), no door-open frame, the window and beacon blinks and the deck's nest (switches, off).

### 14.25 The beams against the approved look: the crossing, the window's edges, the tip, the lamp (v1.62; pilot job 6g, branch `w4-m10-beamlook`, off job 6c3's `w4-m10-bake` rebased on main fe67608; 6c3 holds v1.61, 14.23 and 14.24)

**What this is:** Paul played PLAYTEST-w4beamfix (14.21) and found "the beams are not fixed". Job 6f proved the engine's raster equals WinUAE's (14.22), so what is wrong is the look the engine draws, not an emulator difference. This job compares the engine's pictures (the gate's vAmiga shots of main fe67608 and of 6c3, 3x crops in `reports/w4-beam-look/`) with what Paul approved on 2026-11-25 (round 1-3b mock-ups: `w4-searchlight-states`, `w4-beam-angle-rule`, `w4-m10-lit-gauntlet`; the art pilot's `w4-bake-towers-beams-*`): a beam is a straight wedge that leaves its tower's lamp narrow and bright, crosses the haze and the far skyline and fades out at its far end; two beams cross as an X.

**Diagnosis (from the pictures, before any change):**
1. **Crossing beams draw as two chevrons.** The start's pair (A leans right from T0, B leans left from T1, 224 px east) cross over the start in most pictures. On a pair line the second chain cannot start until 6 MOVE slots after the first (48 px in 3 planes, 14.12), so wherever the centres are closer than that the right-hand chain is pushed right: over about 30 lines around the crossing the X becomes ">" and "<" (still1, caught, locked; Paul's WinUAE `Capturerr2`). The stipple shot of the same picture draws the true X.
2. **A beam that leaves the window piles up against its edge.** The writer's table clamps a chain to the window (x -32 on the left, x 284 on the right, 256 on lines 85 and 87): a beam whose foot is outside the window becomes a vertical slab at the edge (enter1: lines 62-95 at x -29..-5), and on the two plane-switch lines a beam right of x 256 jogs left (the horizontal streak of fly2).
3. **The tip is cut by the HUD.** The falloff leaves 96/255 of the beam's colour at line 24, so the beam ends flat against the HUD's rule; the mock-ups fade the far end out.
4. **The foot floats.** Each beam ends on line 107 or 110, in the middle of the far skyline, 31-50 lines above the lamps baked into the strip (14.23: T0 138, T1 160, T2 142), and its axis runs through (tower x, line 107): at 70 degrees from vertical it points up to 85 px beside its lamp. The 16 px core of the 6-plane lines ends there as a bright stub (Paul's "blob").
5. **Not the problem (left as approved or as 14.21 made it):** the 4 px stair steps (approved: "copper COLOR00 spans on the 4-px grid"), the colour stripes (gone since 14.21), the beam's width (24 px in the sky, 16 px in the 6-plane lines: the copper's MOVE pace).

**Decisions (the engineer's; flag any):**
1. **A crosses in front.** On the pair lines where the two chains collide (centre cells closer than 16, 64 px: the 6-plane lines' limit, used for every pair line so that one stretch a picture is enough; *amended after measuring: a second stretch for the 3-plane lines' 48 px cost a point*), beam A is drawn alone and the first chain is **parked in the line's horizontal blank**: its WAIT byte is HP 0 (`BEAM_HIDE_HP`), already passed when the copper reaches it, so its four MOVEs run right after the line's own sky MOVE (OCS by about colour clock 0x1E, AGA 0x2A), before the left border shows (about 0x2E). The X stays an X; B passes behind A with a short gap. The colliding stretch is found once a picture from the two walks (`logicBeamCross`: the centres' difference is linear in the line, two 16-bit DIVUs), only when it can exist (`beamMayCross`: no beam hidden and the centres closer than the gap at one end of the pair lines), and the 68000 writer runs a third loop there (`beamCrossAsm`). **Lines 86-88 are the exception (measured):** the plane switches' MOVEs at the end of lines 85 and 87, and line 86's clamped chains, run into the next line's blank, so a chain parked there lands in the window (x 0-26); those three lines keep the clamping tables and a hidden beam's colours (World 3's rule), and at a crossing their first chain is parked at the left border's start (WAIT byte 0x31, x -29..-5) instead.
2. **A beam leaves through the window's edge.** World 4's writer tables (`logicBeamStartTabW4`) park a chain the clamps would move in the blank, so the part of a beam outside the window is not drawn (no slab, no jog on lines 85 and 87: a gap of those two lines instead). World 4's last byte on a line without a plane switch is 0xDC (was 0xDA: the chain still restores the sky before the line ends), so a beam reaches the right edge. A hidden beam's parked chains land in the blank too, so world 4's chains keep the beam's colours when a beam hides (no colour pass is needed for it); World 3's tables and colours are unchanged.
3. **The tip fades into the sky, and starts 8 lines under the HUD.** World 4's beams start on line 36 (`BEAM_FIRST_W4`; the writer's 12 top pair lines were nearly the sky's colour once faded) and their tints rise from the line's own sky there to full over 40 lines (`logicBeamFade`, `BEAM_FADE_W4`; full from line 76 down); the lock's colours fade the same way. World 3 keeps its lines and falloff. **Feel change for Paul:** a beam no longer reaches the 12 lines under the HUD (its hit test follows what is drawn). *(Added after measuring: decisions 1, 2 and 4 cost +3 to +4 points on the steady pictures; the 12 lines (8 measured not enough on the ks31: w4people 88 of 87), the inline collision function and the stride loop below pay it back.)*
4. **The beam points at its lamp.** A beam's x0 (its centre on its last line) is where the axis through the tower's baked lens crosses that line: `x0 = tower x - camera + (bakedLens - base line) * slope / 64` (`logicW4BeamPlace`). The hit test uses the same beam, so what catches the chopper is what is drawn.
5. **The lens: measured before deciding (stop rule).** A beam drawn all the way to its baked lens (`W4_BEAM_LENS 1`: A lines 24-138, B 24-160) needs 81 more chain lines a picture in the 6-plane region and 1,012 copper entries (77 over the reservation of 935); at the spike's measured +17 points for 187 chain lines (`docs/W4-BEAM-SPIKE.md`) and 6f's +7 for 49 (14.22) that is about +7 to +11 points on the A500, against w4people at its limit (87 of 87). It is built behind `W4_BEAM_LENS` (off), measured (14.26) and offered to Paul with the limit raise it needs; the default ships decisions 1-4, which cost nothing a frame or save some (14.26 measures).
6. **The A1200:** a chain parked in the blank restores with LOCT clear, so on the A1200 a line with a parked chain shows its 12-bit high nibbles across the window (14.11 point 6, the A1200 edge, now also on those lines).

7. **The stride loop (measured gain):** a pair run whose lines' chains are a fixed number of bytes apart (worked out once a list) runs `beamPairStrideAsm`: the first offset read once, then the list pointer steps, no offset read and no index add a line.

**Predicted cost:** the collision stretch, two `logicBeamCross` calls a picture with at most four DIVUs (about 700 cycles, 0.5 point); the cross loop is cheaper than the pair loop on its lines (one table read, no sort), so a picture with a crossing pays less; the tables and tints are made at the world load. Copper entries unchanged (OCS 1,400, AGA 2,102). **Stop rule:** no limit moves; past the limits (w4beams 94, w4people 87, w4lock 94, w4nest 94, w4radar 90) decision 1's loop is dropped first.

**Proof (red first):** `tests/unit` `testW4BeamTabParksAtTheEdges`, `testW4BeamCrossSpan` (against the plain loop on a sweep of angles and bases), `testW4BeamFadesToTheSky`, `testW4BeamPointsAtItsLamp` (the axis meets the baked lens within a pixel at every angle; did not compile before the new functions); `tools/check_w4beams.py` ports the parked chains (and the A1200's 12-bit line), the cross rule, world 4's last byte, the fade and the aim, and stays exact on four profiles (red on the 6c3 pictures); the scenarios' goldens show the X, the edges and the fade.
**Not here:** a wider merged chain at the crossing (it needs per-line colour writes); the lamp glow sprites (channels 4-5, STYLE-world4: set dressing, a later art job); the A1200 edge fix (14.11 point 6).

### 14.26 Measured (v1.62; vAmiga, the gated build, head 52e6223 on main 63046a2; nothing here is WinUAE or real hardware)
- **Paul played PLAYTEST-w4look and accepted the look** (default build; the beams do not run to the lamps, `W4_BEAM_LENS` stays 0).
- **Gate (one profile a call under flock):**
  - **a500 69/70.** The one failure is `preview` stalling at 0.0 s on the boot snapshot. `world2` passed with a build, 283.7 s.
  - **a500-ks31 70/70.**
  - **a500-aros 69/70.** The one failure is `world2` stalling at 0.0 s, as on main's builds (14.24).
  - **a1200 70/70.**
  - Build 0 errors, lint clean, unit 1/1.
  - `world2` run alone with `--no-build` stalls at 0.0 s on every profile, also with an unchanged build: the boot-snapshot stall of 14.18 and 14.24, a harness effect. With a build it passes on a500, and it passes inside the full gates of a500-ks31 and a1200.
- **The checker:** `tools/check_w4beams.py` passes on all four profiles: a500 96 checks, ks31 141, aros 96, a1200 141.
- **Goldens:** recorded in one all-profile call (28 of 28). The w4lock flight was then fixed and w4lock re-recorded on four profiles.
- **Two defects found by measuring, after 14.25:**
  1. **The visible beam lost lines 86-88 when the other beam hid.** The colour patch for the clamped lines took its colours from pointers already switched to the sky by world 4's parked-first rule. `check_w4beams` caught it in leave1, fly2 and east2 on every profile (a 3-line gap where the beam crosses the top of the skyline). Fix: those lines use the beam's own colours. Only those four shots' goldens changed.
  2. **On the A1200, two chains parked in one line's blank can show in the window's first 8-40 px.** The line's four 24-bit sky MOVEs come first. This happens when one beam hides and the other's line is off the left edge (leave1, lines 72 and 89). OCS keeps it in the border. Documented with 14.11 point 6: the checker does not judge the first 48 px of such a line on the A1200 only, and a mutant with the old hidden-colour rule still fails 8 checks there.
- **Flights:**
  - `w4lock` drops 15 frames back into the sweep after the lock: the beams start on line 36, and the climb had left the chopper above them.
  - `w4beams` climbs above the beams before the stipple, off and back pictures: the aimed beams caught the hover point again, and a lock in stipple mode dropped a frame.
- **Frame load, worst single picture, a500 / a500-ks31 / a500-aros / a1200 (main 63046a2 in brackets, 14.24):**
  - `w4beams` (limit 94): 89 / 89 / 66 / 36 (90 / 90 / 70 / 42)
  - `w4people` (limit 87): 86 / 86 / 64 / 36 (87 / 87 / 66 / 35)
  - `w4lock` (limit 94): 77 / 76 / 60 / 29 (74 / 74 / 59 / 28)
  - `w4nest` (limit 94): 88 / 91 / 69 / 33 (89 / 92 / 69 / 32)
  - `w4radar` (limit 90): 81 / 85 / 64 / 35 (83 / 87 / 65 / 35)
  - `w4towers`: 77 / 76 / 60 / 28
  - `w4bake`: 81 / 85 / 63 / 34
  - `w2frtr` (limit 98): 98 / 98 / 88 / 52
  - aros `bootvbl`: 2,132 of 2,300.
  - **No limit moved.** The `w2frtr` 99 of one a500-ks31 gate run was not the branch: an A/B on the same host gave 98 for this branch and 98 for main 63046a2.
- **What the look costs and what paid for it:**
  - The cross-and-park writer costs about +4 points in steady pictures where the beams converge. The cost is C work (the collision stretch and the run splits), not the 68000 loops: the profiler gives pair+cross 15.5 % against pair alone 15.7 %.
  - Paid back by: the beam starting on line 36 (12 faded pair lines fewer for the writer), the inline collision function, and the stride pair loop.
  - Executable: 331,488 B (main 328,284 B).
- **Copper:** world 4's beam list is OCS 1,280 of 1,596 and AGA 1,982 of 2,275 (649 chain entries; was 769).
- **The beams to the lamps (`W4_BEAM_LENS 1`):** measured +10 to +14 points on the A500 (w4people 97, w4beams 101 with dropped frames), off. A generated, unrolled writer is estimated at -27 % per pair line and -46 % per solo line, which would bring it to about +3 to +6. That still needs a w4people limit of about 90-92. Not built.
- **Not proven here (Prove It, Paul on WinUAE PLAYTEST-w4look):** the parked chains stay out of a real display's left overscan; 50 FPS with the host idle; the A1200 picture.

### 14.27 Mission 10's card text, its map card, and the fairness review (v1.63; pilot job 6e, branch `w4-m10-card`, off main bf47304)

**What this is:** the card before mission 10 still said "WORLD 4: THE TERRAIN STRIP" and "THE TERRAIN ONLY: NO ENEMIES YET", over a map that drew land, one pad and the chopper. The mission is built now (people 14.15, lit gauntlet 14.17, radar and hints 14.19, baked art 14.23, beams 14.25). This section gives the card its words and its map, and records a fairness review of the mission's rules with the cheap fixes. Written before the code; the measured half is 14.28.

**1. The card (World 3's and World 2's pattern: line 0 the mission, line 1 its name, the strip map, then two lines of brief; the card is 40 columns, a brief line at most 33).**

| line | text |
|---|---|
| 0 | `MISSION 10` |
| 1 | `NIGHT DOCKS` |
| (map) | the strip map, below |
| 2 | `64 HELD IN 4 PENTHOUSES` |
| 3 (the brief) | `THREE SEARCHLIGHTS AND AN AA NEST` (33) |

- The words are ours, honest about what is out there (World 2's rule, 2026-11-17: "the card must be honest"): three searchlight towers (T0, T1 and T2), one AA nest on the dock's quay roof. No count of beams: two are lit at a time. `logicBrief` returns the brief; `logicW4CardName` and `logicW4CardHeld` return lines 1 and 2, so the unit test holds them. Every letter is in the HUD font. M11 and M12 are not built: they keep showing mission 10's card until their jobs.
- Typing cost: 6 letters more than before on lines 2-3; the card's typing budget is per picture (`MSG_TYPE_PER_FRAME`), so no picture gets heavier.

**2. The map card (`routeMap3`, world 4; the same 256 x 10 px panel as the other worlds; x / 16, the 224 columns centred: `W4_CARD_X0` 16).** Back to front:

1. the land (`ROUTE_ISLAND`) in runs of the columns that are not water, so the sea's four gaps (columns 0-3, 9-14, 20-23, 26-32: the dock's and the quay's water) show as gaps: the same "crossing" the player will meet;
2. the base roof (`ROUTE_HOME`, blue, ours): columns 209-223;
3. the AA nest (`ROUTE_ENEMY`, red hatch, 5 px) at the quay roof, x 998;
4. the four penthouses (`ROUTE_BARRACKS`, World 3's lodge hut) at the sites' middle columns;
5. the three searchlight towers (`ROUTE_RADAR`, the 3 px tick, as World 2's radar sites) at their x;
6. the pad beds: the four 48 px site beds (`ROUTE_PAD`, 3 px) and the home pad (8 px, columns 213-220);
7. the hangar door (`ROUTE_HANGAR`, 2 px) at x 3,544;
8. the chopper's arrow (`ROUTE_HERE`).

**A defect found by looking at the first screenshot (it predates this job): the card's strip map was World 1's** (four huts, a fence, the blue base, drawn in the card's first pictures from the previous world's map image, before the world's load made this one's; `routeShow` marks the buffers drawn, so the right map never replaced it; the old golden `w4beams/card` shows it). `routeShow` now waits for the world to be loaded (`s_sGame.world == s_ubWorld`), one compare a picture of the card, nothing for world 1. Nineteen marks of `ROUTE_MARKS`. No new art, no new drawing code (the kinds exist), no Retro Diffusion call: the RD balance is untouched (3.47). It is made once at the world's load (`routeCreate`), as every world's. The approved mock-ups in `reports\w4-art-pilot\` are the baked art's; there is no separate mock-up of a mission map card: this one follows World 3's card map exactly (hut, tick, pad, hangar).

**3. The fairness review (the rules of 14.17-14.19 against the design playbook: tells >= 12 frames, a way out, nothing unseen).**

| rule | finding | action |
|---|---|---|
| dwell 60/50/40/34/28 pictures by skill, the sweep rests on the chopper | readable only as "the beam stopped on me": the player is told nothing, and a beam that stops is new to anybody who played World 3 | **fix 1:** a prompt, `BEAM HAS YOU: MOVE`, when a beam has rested `HINT_BEAM_DWELL` (4) pictures, in the air, `HINT_BEAM_SHOWS` (2) times a game, 500 pictures apart, ends when the beam lets go and no lock is on, so the words stay through the lock's flare and volley (the landing prompts' machinery, 14.19: the same text line, never over a showing prompt) |
| the lock | warm beams, the chopper's flash and, 12 pictures later, the flare: all visual; a player watching the pad or the penthouse hears nothing | **fix 2:** the alert sound (`SOUND_SFX_JETWARN`, the one World 2 uses for a jet) at the lock, once a lock (90 pictures): one effect, no extra channel policy |
| flare 12 pictures, then the nest's tell 26/22/18/16/14 pictures to the first burst | 38-26 pictures from the lock to the first burst: above the playbook's 12 | none |
| the volley: 2 puffs (skill 1-3) or 3 (skill 4-5), 14 px apart, 12 pictures apart | the puffs are the markers: a chopper that leaves is not hit; sticks are free | none |
| free sticks | the one forced change from World 3 (14.17), it is what makes the volley fair | none |
| the dwell decays 2 a picture when the beam loses the chopper | a brush does not add up | none |
| the nest answers at any distance | the nest is 1,300 px or more from any tower: the player never sees it fire; the puffs and the flare show where, not who | **for Paul** (below), not changed |
| the pad bed, 48 px on every skill | World 3's skill 5 pad; no roof is wide enough for 64 | **for Paul**, not changed |
| a landed chopper is lit | the start's pad is under both beams, and a landed chopper that stays is locked, flared and volleyed | not changed: the prompt is in the air only (a landed player is loading or unloading; the lock's alert sound now tells them) |
| skills 1-5 | dwell 60 / 50 / 40 / 34 / 28, tell 26 / 22 / 18 / 16 / 14, volley 2 / 2 / 2 / 3 / 3: every tell >= 12, monotonic | none; the unit tests of 14.17 hold them |
| the landing prompts and the radar | 14.19; no unreadable case found | none |

**Decisions for Paul (the conservative option is built):** (a) the nest answering "by radio" at any distance, or a second nest near the towers (feel, a map change, 6c's question again; unchanged); (b) the 48 px bed on every skill (unchanged); (c) whether a landed chopper under a beam should be locked (unchanged; it is the gauntlet, and the home pad is under it); (d) the prompt wording and the alert sound.

**Frame budget (asked for first).** Card text: none (typing is budgeted). Map: eleven more marks drawn once at the world's load (a few spans each; measured by `w4load` and the card pictures of `w4beams`, `w4people`). Prompt: one more text key, the same cost as the landing prompts (`w4people` is 87 of 87: the prompt shows with a beam on the chopper, which is the beam level's picture, 89 of 94; measured in 14.28). Alert sound: one `soundPlay` a lock. **Stop rule:** any limit over (`w4people` 87, beam level 94, `w2frtr` 98, aros `bootvbl` 2,300) drops the part that did it and reports it.

**Proof (the unit tests, written first and red on bf47304):** `testW4CardText` (the three strings, 33 columns at most, in the font, the placeholders gone), `testW4CardMap` (the marks: counts, columns, land runs equal the non-water columns, the home bed, the arrow last), `testW4BeamHint` (the dwell threshold, the end, two shows 500 apart, none landed, none in a lock). Screens: the card's pictures (`card` in `w4beams`, `w4people`, `w4towers`, `w4bake`, `w4load`'s `w4card1-3`) change and are re-recorded once on four profiles; a new scenario `tests/w4card.agk` asserts the card's pixels (the map's marks by `expect-color`) and the hint.

**Not proven here (Prove It):** WinUAE or a real A500 (Paul): whether the card's words and map read, whether the prompt's 18 letters (typed a letter a picture, so complete 18 pictures after it starts, 10 before a skill 5 lock; they stay through the lock) are read in time, and the alert sound's loudness against the rotor.

### 14.28 Measured (v1.63; vAmiga, the gated build, branch `w4-m10-card` off main bf47304; nothing here is WinUAE or real hardware)

- **Red first:** the unit tests of 14.27 did not compile on bf47304 (`logicW4CardName`, `HINT_BEAM` ... undeclared: 0/1) and pass on the branch (1/1). `agk lint` clean. Build 0 errors (executable 331,380 B; main 331,488 B).
- **Gate (one all-profile `agk test --update` call, then `w4card` and `w4lock` run plain on all four profiles against the new goldens): 284 of 284** (71 a scenario on a500, a500-ks31, a500-aros, a1200; no boot stall this time). No dropped frame anywhere.
- **A defect found by looking at the first screenshot, fixed here:** the card's strip map was World 1's on the cards of worlds 2, 3 and 4 (14.27, item 2). The old goldens showed it (the huts and fence of World 1 under "FOOTHILLS", "REEF RUN", "TYPHOON STRAIT", "NIGHT DOCKS"). The fix is one compare in `routeShow`'s call; the goldens of every card changed in the map band only (rows 138-147 of the full frame): `w2dest`, `w2play`, `world2`, `w3m7`, `w3pilot`, `w3load/m7card`, `w4load` (`w2` and `w4card1-3`), `w4sky`, `w4strip`, `w4towers`, `w4beams` `card`, and the new `w4card`. The goldens with the beam prompt (`w4beams` `caught` and `locked`, `w4lock` `flare`, `w4towers` `lit`) changed in the text line only (870 pixels). All 56 changed or new files were compared by pixel bounding box: nothing outside those bands moved.
- **Frame load, worst single picture, a500 / a500-ks31 / a500-aros / a1200 (main bf47304 in brackets, job 6g's gated numbers on the same commit):**
  - `w4people` (limit 87): 86 / 86 / 65 / 35 (86 / 86 / 64 / 36)
  - `w4beams` (limit 94): 89 / 89 / 67 / 36 (89 / 89 / 66 / 36)
  - `w4lock` (limit 94): 88 / 88 / 68 / 31 (77 / 76 / 60 / 29): **+11 / +12 / +8 / +2, the prompt's 18 letters typed during a lock** (and the alert sound); under the limit and under the stop rule's 90, but it is the one real cost of this job
  - `w4towers`: 84 / 80 / 63 / 29 (77 / 76 / 60 / 28): the same, in its `lit` picture
  - `w4nest` (limit 94): 88 / 92 / 69 / 32 (88 / 91 / 69 / 33)
  - `w4radar` (limit 90): 81 / 85 / 63 / 35 (81 / 85 / 64 / 35)
  - `w4bake`: 81 / 85 / 63 / 33 (81 / 85 / 63 / 34)
  - new `w4card`: 67 / 71 / 59 / 29
  - `w2frtr` (limit 98): 98 / 98 / 87 / 51 (98 / 98 / 88 / 52)
  - aros `bootvbl`: 2,134 of 2,300 (2,132). **No limit moved.**
- **What the card's map fix cost:** nothing measurable: the world 2, 3 and 4 card pictures are within the limits above (`w4card` 67 / 71 / 59 / 29, the card of `w4people` 86 inside its flight). The map is copied one or two pictures later (after the load picture) instead of in it.
- **Not proven here (Prove It):** WinUAE or a real A500 (Paul): see 14.27. The alert's loudness against the rotor and the prompt's readability on skill 4-5 are only an argument here (the text is typed a letter a picture: complete 18 pictures after the beam's fourth, 10 before a skill 5 lock).

### 14.29 The beams to the lamps, paid for by a generated, unrolled writer (v1.64; pilot job 6h, branch `w4-m10-lamps`, rebased on job 6e's `w4-m10-card` 224b32b, which holds v1.63, 14.27 and 14.28)

**What this is:** Paul approved (2026-12-05) running World 4 mission 10's beams down to the lamps baked into the strip (14.23: T0 138, T1 160, T2 142, `tW4Tower.bakedLens`), the `W4_BEAM_LENS 1` geometry of 14.25 decision 5, if a cheaper writer pays for it. 14.26 measured that geometry at +10 to +14 A500 points with the 68000 loops of `src/beamwrite.s` (w4people 97, w4beams 101 with dropped frames) and estimated a generated, unrolled writer at -27 % a pair line and -46 % a solo line.

**Where the time goes (measured before any change: `agk profile tests/w4people.agk -p a500` of main bf47304 with `W4_BEAM_LENS 1`):** the four 68000 loops are 20.0 % of the working time (`beamPairStrideAsm` 10.5 %, `beamPairAsm` 4.7 %, `beamCrossAsm` 2.4 %, `beamSoloAsm` 2.4 %), at an average load of 71 %: about 14 points of a frame; in the heaviest pictures (a collision) `beamPairAsm` 9 %, `beamCrossAsm` 6 %. The loops do per beam line: an offset read (or the stride add), per beam a copy, a swap, a table read and an add.l, a compare and a branch (the sort), two byte writes, the dbra. The 81 new chain lines are all in the 6-plane lines, where the CPU shares the bus with six planes and the copper, so each memory access counts double.

**Decisions:**
1. **The geometry is 14.25's `W4_BEAM_LENS 1`, unchanged:** each slot's beam ends on its first tower's baked lens (A on T0's line 138, B on T1's 160; T2, slot A, points its axis at 142 through line 138, 14.25 decision 4), from line 36 (`BEAM_FIRST_W4`), the fade, the X at a crossing, the parking at the edges and lines 86-88 as 14.25. A runs through the strip's palette line 129 into the haze like B. Copper: 1,012 entries reserved (14.25 decision 5).
2. **A generated writer for world 4 (World 3 keeps its loops):** `tools/gen_beamunroll.py` writes `src/beamunroll.s` (committed, `--check` compares; the kit's pattern for generated sources, as `art/tools/make_world4_disk.py` writes `src/world4_m10_map.h`). Four kinds of beam line, each a block of straight-line code, 8 blocks a loop with a Duff entry (a stretch of n lines starts at block (8 - n mod 8) mod 8):
   - **AB:** no sort; the table byte goes straight from the table to the list (`move.b (a2,d1.w),(a0)`), both beams; **BA** is the same code with the two walks exchanged (four EXGs once a stretch);
   - **SORT:** the plain pair rule (the smaller byte first), as `beamPairAsm`;
   - **CROSS:** the collision rule of 14.25 decision 1, as `beamCrossAsm`;
   - **SOLOB:** beam B alone (the lines under A's lamp).
   The walk is the engine's 16.16 one split in two words: `add.w` of the step's fraction, `addx.w` of its whole cells (bit for bit the `add.l`). One dispatcher (`beamUnrAsm`) loads the walks once a picture and runs a list of stretches (pointer, table, stride, group, passes, entry, kind, parked byte): one MOVEM a picture instead of one a run.
3. **Which kind (exact, not a guess):** a stretch is AB or BA when its order can not change: on a table that parks (14.25 decision 2), when both beams' cells stay inside the table's unparked cells over the pair lines (cells are monotone in the line, so the two ends decide) and A's walk is left of B's (or right of it) at both ends (the walks are linear, so the two ends decide); a beam parked on every line of a stretch goes first; on the clamping tables of lines 86-88 (no parking, monotone) the order of the walks decides. Otherwise SORT. `logicBeamUnrKind` (logic.c, unit-tested against the plain sort on every line of a sweep of walks and both kinds of table). The ends are worked out once a picture (one MULS a beam); a picture with a collision stretch decides the lines before it and after it separately.
4. **Checks that it writes what the C writer writes:** `Ctrl+L, C` (diag) gets a mode 5 that checks every picture against `beamWriteChainC` (the C reference) and prints `AGK beam check=0` at the first difference, and a mode 6 that runs world 4 on the old loops (for A/B frame numbers in one build); the new scenario `tests/w4lamps.agk` flies through the crossing, both edges and a hidden beam with mode 5 on.
5. **The lamps are on by default only if the gate is green** (`W4_BEAM_LENS` defaults to 1 then); otherwise it stays 0 and this section's 14.30 says why (stop rule).

**Predicted cost:** an AB line 14 memory accesses against about 25 for the stride loop (-44 %), a SORT line about 20 (-20 %), a CROSS line about 19, a SOLOB line 7 against 13 (-46 %); the dispatcher about 100 cycles a stretch, one MOVEM pair a picture; the decision about 300 cycles a picture (more with a collision). Code about 0.9 KB, data 0.7 KB. Net for the lamps: about +3 to +6 points on the A500 (14.26's estimate); the writer also gets cheaper for the shipped beams.

**Stop rule and limits (Paul, 2026-12-05):** w4people may rise to at most 92, w4beams and w4nest only as needed and never above 94, and as little as the measurement allows; World 2 and 3 limits do not move (w2frtr 98, aros bootvbl 2,300). If the lamps still cost more than that with the new writer, `W4_BEAM_LENS` stays 0 and the new writer ships for the shipped beams (if it is green).

**Proof (red first):** `tools/check_w4beams.py` learns the lamp end (`W4_BEAM_LENS` from logic.h, or `--lens 0|1`: each slot's beam ends on its first tower's `bakedLens`) and is red on main's pictures with `--lens 1`; `tests/unit` `testW4BeamUnrKindMatchesTheSort` (did not compile before `logicBeamUnrKind`); the diag-5 check in `tests/w4lamps.agk`; the goldens of the w4 scenarios show the beams reaching the lamps.

**Not here:** the lamp glow sprites (channels 4-5, an art job); a wider merged chain at the crossing; the A1200's 12-bit edge (14.11 point 6).

### 14.30 Measured, and the lamps on (v1.64; vAmiga, branch `w4-m10-lamps` on main 224b32b (job 6e merged); nothing here is WinUAE or real hardware)

**Result: `W4_BEAM_LENS` defaults to 1. World 4's beams reach the baked lamps (A line 138, B 160; T2 through 138 toward 142) on every profile, inside the limits Paul allowed.**

**What the every-picture check found, and the fixes (each red first):**
1. **The kind rule was not exact over a list of tables** (`tests/w4lamps.agk`, diag 5: 62-73 of 950 pictures written in the wrong order after the lock, lamps on and off). `beamSegBuild` intersects the unparked cells of the pair lines' parking tables (the chain widths and the plane-switch lines differ), and `logicBeamUnrKind` called a beam parked when both ends were outside that intersection. Outside the intersection is not outside every table: a cell a wider table leaves unparked gets a real byte there, and the parked-first order was wrong. The rule now takes the intersection (inside every table: the walks' order is the bytes') and the hull (outside every table: parked on every line). Red: `testW4BeamUnrKindHoldsForEveryTableOfAList` (lBad != 0 with the old call). After: 950 checks, bad=0, on both builds.
2. **The colour pass in 68000 assembly** (`src/beamcolor.s`): with the lamps, the lock's full pass dropped a frame (w4lock and w4beams 101-102 % on the A500, 2 dropped). gcc spent about 125 cycles a chain on the address (offset read, long index, two LEAs); the new pass reads a line's offset once and writes both chains of a pair line from it (`move.w d0,6(a0,d2.w)`). Diag 5 also compares every colour pass with the C loops over every group (a rotating sum of every chain's words: "AGK beam colour checks=N bad=M"); a mutant offset in `beamColWide2Asm` gives bad=4.
3. **The release and the prompt's erase on one picture** (97 % on the A500): world 4's beams cool one picture after the lock's 90 (`s_uwBeamLock = LIT_FRAMES + 1`, serial `beam lock=91`; World 3 keeps 90).
4. **The lock picture at 94 (the limit), and a beam shown again (a500-ks31 w4people 92):** when a colour pass changes whole beams and none of the changed groups becomes hidden (the lock, its release, a beam shown again), the 6-plane lines from line 89 wait for the list's next picture (`beamColorsW4Rest`); never when a group becomes hidden (a parked chain must carry the sky at once, 14.25), and never line 88 (a clamped line, written whole by every pass with World 3's hidden rule: diag 5 caught 2 bad passes when the deferred part included it). The player sees the warm colour (or a beam shown again) reach the beams' lower part 2 pictures (40 ms) after the top. `w4beams caught` and `w4towers lit` are shot 4 pictures after the lock (was 2).
5. **Lines 129 and 130** (`tools/check_w4beams.py` red on `enter1`): they start with copper work of their own (the strip's 7 palette MOVEs; the strip band's pointers), so a chain parked in the blank runs late: a beam leaving by the left edge showed 16 px of core at x 15-38. `beamLateFix` gives a parked chain on those two lines the line's own colour, each picture (at most four words). The checker's model of a 6-plane chain left of the window was off by 4 px (`LAND_OFF` 4 -> 8, measured: p0 -16 / -20 / -24 / -28 land at -1 / -9 / -9 / -17 or before); it still passes job 6e's lamp-off pictures.

**Gate:** one all-profile `agk test --update` call on the final commit (efd9f9a): **288 of 288** (72 a profile: a500, a500-ks31, a500-aros, a1200; the new `w4lamps` on all four), no dropped frame, no boot stall. Build 0 errors, `agk lint` clean, `agk unit` 1/1 (and 1/1 with `W4_BEAM_LENS 0`), `gen_beamunroll.py --check` ok. `tools/check_w4beams.py` ok on all four profiles' pictures (and still ok on job 6e's lamp-off pictures with `--lens 0`). Goldens: 98 files, all World 4 (`w4beams`, `w4people`, `w4lock`, `w4towers`, `w4card`, `w4radar`, `w4bake`, `w4nest`, new `w4lamps`): the beams' rows down to line 160 changed; the w4beams shots after the lock also by the one-picture shift of the flight (lock 91). A first update call on the commit before (7193573) gave the same 98 files byte for byte.

**Frame load, worst single picture, a500 / a500-ks31 / a500-aros / a1200 (job 6e's gated numbers, lamps off, in brackets):**
  - `w4people` (limit 87 -> **88**): 87 / 88 / 68 / 37 (86 / 86 / 65 / 35); with the old loops and the lamps it was 97 on the A500\n  - `w4beams` (limit 94): 90 / 89 / 68 / 44 (89 / 89 / 67 / 36); the old loops with the lamps: 101 and dropped frames\n  - `w4lock` (limit 94): 90 / 86 / 68 / 33 (88 / 88 / 68 / 31)\n  - `w4towers` (limit 94): 90 / 86 / 68 / 32 (84 / 80 / 63 / 29)\n  - `w4nest` (limit 94): 84 / 87 / 68 / 34 (88 / 92 / 69 / 32)\n  - `w4radar` (limit 90): 84 / 87 / 68 / 36 (81 / 85 / 63 / 35)\n  - `w4bake`: 84 / 87 / 68 / 35 (81 / 85 / 63 / 33)\n  - `w4card`: 85 / 85 / 68 / 32 (67 / 71 / 59 / 29): the first play pictures after the card\n  - `w2frtr` (limit 98): 98 / 98 / 87 / 51 (the same)\n  - aros `bootvbl`: 2,191 of 2,300 (2,134)\n  - `w4lamps` runs diag 5 (the C writer and the C colour loops every picture): its load is not judged

**Limits:** only `w4people`'s, 87 -> 88 (Paul allowed up to 92). `w4beams`, `w4lock`, `w4nest`, `w4towers` stay at 94, `w4radar` at 90; World 2 and 3 limits untouched (`w2frtr` 98, aros `bootvbl` 2,300).

**Copper:** world 4's list with the lamps uses 1,522 of 1,673 entries on OCS and 2,224 of 2,352 on the A1200 (lamps off: 1,280 / 1,596 and 1,982 / 2,275). The executable is 338,240 B (job 6e 331,380 B).

**Not proven here (Prove It; Paul on WinUAE, `PLAYTEST-w4lamps`):** the beams reach the lamps and read as their light; 50 FPS through a lock and its release; the 2-picture warm wipe at the lock is not seen as a glitch; no core-coloured sliver at the left border (lines 86-88's parking in the border, and a beam leaving by the left edge on lines 129-130).

### 14.31 A landed chopper is not caught by a beam (v1.65; pilot job `w4-m10-landed`, branch `w4-m10-landed` on main 23057cd)

Paul's decision (2026-12-09): the home pad is under both beams, so a lock while the chopper is on it blocks the unloading. Rule: **a chopper that is LANDED (`chop.landed`) is neither caught nor counted by a beam.**
1. `logicLitHit(g, isHit)` is the hit as the lock sees it: `isHit` and not landed. The sweep rests on the chopper only while this is 1 (so a landed chopper does not stop the sweep either).
2. `logicLitDwell` while landed clears the count to 0 and never locks. Taking off under a beam therefore starts the normal dwell fresh (skill 3: 40 pictures); the count does not decay or carry over.
3. Airborne behaviour is unchanged: dwell, the decay of 2 a picture out of the core, the lock (91 pictures), the flare, the volley, the prompt `BEAM HAS YOU: MOVE` (it needs a dwell of `HINT_BEAM_DWELL`, so it never shows landed) and the alert sound. A lock that has already begun runs its 90 pictures to the end if the chopper lands in them.
4. Tests (red first): `testW4LitLandedNotCaught` (unit); `tests/w4landed.agk` (land under a beam, hold well past the dwell: no `beam rest`, no `beam caught`, no `lock alert`; take off: the lock comes after the normal dwell).
5. **Finding (measured, vAmiga a500, tests/w4landed.agk): in the shipped geometry a landed chopper was never inside a beam.** The beams stand on their baked lamps (A line 138, B line 160) and run up the screen; `logicBeamHit` needs the chopper's centre (`chop.y - 10`) at or above the beam's base. The home pad's chopper centres at y 190, 30 or more lines below the lower lamp, and the beam locks seen in `w4lock` are at y 78-79. With the old code the scenario held the chopper on the home pad for 900 pictures (skill 3, dwell 40) and saw no `beam rest`, no lock. So the rule is a guard that changes nothing on the pad today (no golden changes but the new `w4landed`); it holds if a lamp or a pad is moved. The decision's premise (the pad is under both beams) holds for the picture, not for the hit test.
6. **Measured (v1.65, vAmiga, branch `w4-m10-landed` on main 23057cd):** gate 74 of 74 on a500, a500-ks31, a500-aros, a1200 (73 scenarios + the new `w4landed`); unit 1/1; lint clean; no golden changed except the new `w4landed`. Worst picture a500 / ks31 / aros / a1200: w4people 88/88/66/37 (limit 88; main 87/88/68/37), w4beams 90/89/68/43, w4lock 90/86/66/33, w4towers 90/86/66/32, w4nest 84/88/66/34, w4radar 84/87/66/36, w4bake 84/87/66/35, w4card 85/85/66/32, w2frtr 98/98/87/51, aros bootvbl 2,173 (limit 2,300); no dropped frames. No limit moved.
7. **The lock's alert over the rotor** (`tests/w4alert.agk`, a500, audio.wav, RMS per 20 ms window): the rotor chops with a 200 ms period, its windows run 1,080 (peak) down to 115; the alert's first two windows are 1,496 and 1,274, then it is gone (a short blip, about 40-60 ms). It is 2.8 dB above the rotor's chop peaks, not below the rotor, so the sound is unchanged. It is a short, modest blip: Paul to judge on WinUAE; if too quiet, a longer or louder effect is the change.
8. Prove It: vAmiga only. On WinUAE (Paul, `PLAYTEST-w4landed`): land on the home pad while a beam crosses it, unload, nothing locks; lift off in a beam, the lock still comes after the skill's dwell.

### 14.32 The beams against the layers: diagnosis, the 6-plane lines' light, options for the skyline (v1.66; job 6i, branch `w4-m10-beamfix2` on main 4571436)

**What this is:** Paul's playtest of `PLAYTEST-w4landed` (2026-12-13): the lock, flare and warning are right, but the beams still look wrong against the background layers (strip tiles, baked towers and crane, sky, parallax). Paul's WinUAE screenshots (`reports/w4-beam-winuae-1213/CaptureZZ1-4.PNG`, ECS preset) show the same picture as vAmiga: the beam's lower part a flat pale blue while the upper part is banded, a hard break at the skyline, the beam not clearly meeting the baked lamps. The diagnosis is from vAmiga (a500, `tests/w4beams.agk` and `tests/w4lock.agk` on main 4571436, every shot pixel-identical to its golden) and the checker's model of the chains.

**Measured (new `tools/check_w4layers.py`: every pixel the model of the chains would change on a bare backdrop, classed by what covers it in the picture):**

| Band (lines) | What is there | Share of the beam's pixels shown, 12 shots | Hidden by |
|---|---|---|---|
| sky 36-87 | COLOR00 gradient only | 91-100 % | the chopper, puffs, the prompt's text (correct) |
| far skyline 88-129 | PF2 far range, silhouettes on 91-125 (pens 2 and 3 are 87 % of its pixels) | **44-61 %** (one shot 100 %: the beam above the skyline) | **the far skyline, 36-55 %** |
| haze 130-160 | COLOR00 haze, the strip's tiles | 92-100 % | the lamp housing at the beam's foot, 3-6 % (correct) |

**Causes (no emulator difference: the shots match the goldens and 14.22 proved WinUAE draws what vAmiga draws):**
1. **The beams are COLOR00 spans** (`cwBeamSpans`: every chain MOVE writes COLOR00; the colour pass `src/beamcolor.s` only rewrites those values), so a beam is the rearmost layer and shows only on backdrop pixels. STYLE-world4 chose that ("towers and the far skyline occlude them") when every beam ended above the skyline. Since 14.29 each beam stands on a lamp baked into the near strip (lines 138, 160) and must cross the far skyline (88-129) on its way up: **the light of a near lamp passes behind the far city.** The beam leaves the lamp, breaks into fragments between the far buildings (and into dots in the skyline's dithered bottom rows 118-125), then reappears above it.
2. **The crossing hides beam B for up to about 30 lines.** Where the two chains collide (centres within 64 px, 14.25 decision 1) only beam A is drawn. Two shallow beams crossing at a narrow angle stay within 64 px for long: in `still1` lines 80-108 (29 lines). Together with cause 1, B's upper end floats in the sky, joined to nothing.
3. **From line 88 the beam is a hard bar.** In the 6-plane lines a chain is one 16 px MOVE of full core (14.21 decision 1) on the copper's 8 px grid, against 8 px of core between two 8 px halos above line 88, so the beam turns into a brighter, wider, coarser-stepped bar from the skyline down to the lamp.
4. Not causes: the strip, the baked towers, crane and lamps are in front of the beam where they should be (only the lamp housing covers the beam's foot); the HUD is 12 lines clear of the faded tip. A 3-line beam sliver at the left of lines 86-88 at a crossing lies in the overscan border (x -28 to -10), outside the 320 px window.

**Built (cause 3, frame-neutral):** in the 6-plane lines (from line 88) the chain's one MOVE carries **the mean colour of the 24 px chain it stands for**: per nibble the rounded mean of halo, halo and core (`logicBeamNarrowLight`, applied to world 4's tints at the world load, both the plain and the lock column). So each line adds the light a pixel that the halo-core-halo chain of the same line would, and the beam no longer turns into a brighter, paler bar from the skyline down: measured on the model, line 88 against line 87 1.20 -> 0.92 (plain) and 1.09 -> 0.95 (lock); the worst 6-plane line 1.57 -> 0.98 (plain, line 121) and 1.24 -> 1.01 (lock). No per-picture work changes (the colour pass writes the same words), no copper entry, no limit. The lamp end is unchanged: the last lines of each beam are behind the lamp housing in the strip (3-6 % of the haze band), so "meeting the lamp" is the lamp art's job (a lens glow in the tiles or the glow sprites of STYLE-world4: amiga-art).
**Proof (red first):** `tools/check_w4beams.py` checks the light a pixel the drawn chain adds against the 24 px chain's (within 12 %, every 6-plane line, plain and lock) and the step at line 88: red on main (1.57, 1.20, 1.24: three FAIL), and its exact-pixel model follows the new colours; `tests/unit` `testW4BeamNarrowCarriesTheChainsLight` (did not compile before the function).

**Measured (v1.66; vAmiga, head 1428fee on main 4571436; nothing here is WinUAE or real hardware):**
- Gate: one all-profile `agk test --update` call (295/296: w4people a500-ks31 90 %, see the next point), then the final build verified with one all-profile `agk test`: **296 of 296** on a500, a500-ks31, a500-aros, a1200, no dropped frame, no golden changed. Build 0 errors, `agk lint` clean, `agk unit` 1/1, `check_w4beams` ok on all four profiles (with the light check), `gen_beamunroll.py --check` ok. Goldens: 78 files, all World 4 (`w4beams`, `w4card`, `w4lamps`, `w4landed`, `w4lock`, `w4people`, `w4radar`, `w4towers`; a500-aros shares a500's), the changed pixels only in lines 88-160 (the a500 diffs' boxes).
- **The first build was not frame-neutral, found by the gate and an A/B:** `x * 171 >> 9` compiled to the 68000's multiply library call, about 440 of them in the world load's last picture: the a500-ks31 picture after the load went from 77 % (main, three runs) to 90 % (three runs), over w4people's 88. With x / 3 by a 48-entry table the same picture is 77 % again, and every later second of w4people is within +-4 points of main's (A/B, same host, three runs each).
- Frame load, worst picture, a500 / a500-ks31 / a500-aros / a1200 (main 4571436, 14.31, in brackets): `w4people` 88 / 88 / 65 / 37 (88 / 88 / 66 / 37; limit 88; the same-host A/B gave main 87 / 88 and this branch 88 / 88), `w4beams` 89 / 89 / 68 / 41 (90 / 89 / 68 / 43), `w4lock` 90 / 86 / 66 / 32 (90 / 86 / 66 / 33), `w4towers` 90 / 86 / 65 / 32, `w4nest` 84 / 88 / 65 / 34, `w4radar` 84 / 87 / 65 / 36, `w2frtr` 98 / 98 / 87 / 51 (limit 98), aros `bootvbl` 2,191 (2,191). **No limit moved.** Executable 338,456 B (main 338,152 B).
- Prove It (Paul, WinUAE, `PLAYTEST-w4beamfix2`): the lower beam reads as the same beam as the upper part, with no pale bar and no bright step at the skyline's top, plain and locked; 50 FPS through a lock with the host idle.

**Cause 1 is not changed here:** nothing the copper writes into COLOR00 can be in front of PF2, and no fix is frame-neutral by construction (w4people is at its limit, 88 on the A500). The options (job 6i report, `reports/w4-pilot-job6i.md`, simulated pictures):
- **(a) The skyline lines as PF1 spans:** in lines 88-129 drop the chains and write each beam's span (the same walk, 16 px) into one single-plane PF1 pen whose colour the copper sets per line (one MOVE in each line's existing WAIT group, +42 entries). PF1 is in front of the far skyline and behind the chopper; a crossing there needs no collision rule. Estimate: the 42 fewer 6-plane chain lines save about as much as the spans and their erase cost (+-2 points); unmeasured. Needs a free PF1 pen in those lines and the BOB restore order (erase the old spans after the BOB restore, draw before the saves). About two days of amiga-hw with a stop rule.
- **(b) The crossing interleaved:** in the collision stretch even lines draw A, odd lines B, so both beams stay whole (each at half density). Same work per line in the generated writer (one table read, one byte, the other chain parked); a change of 14.25 decision 1.
- **(c) A softer lower beam:** built above (the chain's mean colour; amends 14.21 decision 1's full core).
- Rejected: relighting the skyline's pen 2 inside the chain (two more MOVEs a chain: a 32 px band offset 16 px from the beam, blotchy in the simulation, +140 copper entries); the full PF1 stipple (+25 points, 14.11); sprites (no free channel on OCS).
- **Decision for Paul (open question 18).**

**Proof prepared for cause 1:** `tools/check_w4layers.py --min-far 90` is red on main: 8 of 10 w4beams shots below 90 % in the far band (44-57 %). A fix of cause 1 must make it green on all four profiles; `tools/check_w4beams.py` stays the exact-pixel check of the chains.

### 14.33 The crossing interleaved: both beams stay whole (v1.67; job 6j, branch `w4-m10-beamfix2`, after 14.32)

**What this is:** Paul played `PLAYTEST-w4beamfix2` and (2026-12-15) approved both remaining fixes of 14.32, the crossing first (option (b), cause 2), then the skyline (option (a), 14.34). This section **amends 14.25 decision 1** (A crosses in front); Paul accepted the change.

**Decision (amends 14.25 decision 1):** on the pair lines where the two chains collide (the same stretch as before: centres closer than `BEAM_GAP_CELLS`, found once a picture by `logicBeamCross`), the beams **take turns line by line**: on an even beam line (line index from `BEAM_TOP` even, so an even raster line) the second chain draws beam A, on an odd one beam B; where the beam whose turn it is has its own byte parked (it has left the window there), the other beam draws, as before. The first chain stays parked in the line's blank (lines 86-88: at the left border's start), as in 14.25. So neither beam is missing for more than one line at a crossing (was up to about 30 lines for B: `still1` lines 80-108), and each shows at half density through the crossing: the X reads as two crossing beams, not one beam and a floating end.
- `logicBeamCrossPick(i, a, b)` (logic.h) is the rule, used by the C reference (`beamWriteChainC`) and unit-tested.
- The generated writer (`tools/gen_beamunroll.py`) gets a second collision kind: `BEAM_UNR_CROSS` draws A in its even blocks and B in its odd ones, `BEAM_UNR_CROSSX` the other way round. A stretch's block of its line j is (entry + j) mod 8, so `beamSegSplit` picks CROSS when the stretch's first line plus its Duff entry is even, CROSSX when odd; no test a line. The old loop `beamCrossAsm` (diag 6) takes the first line's parity in bit 8 of `uwPark` and flips it a line.
- Same work a line as before in both writers (one table read and a compare more on a parked byte, as before; the generated kind is the same instructions with the two walks' registers exchanged), so it is frame-neutral by construction; measured in 14.34's gate.
- Colours need nothing: both beams share one colour column (14.11), and no beam is hidden in a collision stretch (`beamMayCross`).

**Proof (red first):** `tools/check_w4beams.py` models the turns (its exact-pixel model of the chains, `chains()`), and a model check `crossing_checks` demands that over a sweep of frames and cameras no beam that is in the window is left out for more than one line of a collision stretch: red on the old rule (worst 44 lines over the sweep, 29 in `still1`), and the shots with a crossing (`still1`, `caught`, `locked`) differ from the old pictures. `tests/unit` `testW4BeamCrossTakesTurns` (did not compile before `logicBeamCrossPick`). Diag 5 (`tests/w4lamps.agk`) still compares every picture of the generated writer with the C reference (`beam check bad=0`).

**Measured (v1.67; vAmiga, head d7f2edb on main 4571436; nothing here is WinUAE or real hardware):**
- Gate: one all-profile `agk test` (264 of 296: the 32 failures are the eight World 4 beam scenarios on four profiles, golden differences only, in rows 37-115, no frame limit and no other failure), then one all-profile `agk test --update` of those eight: 32 of 32, 60 golden files (a500-aros shares a500's). Build 0 errors (338,860 B, was 338,456 B), `agk lint` clean, `agk unit` 1/1, `gen_beamunroll.py --check` ok, `check_w4beams` ok on all four profiles (with `crossing_checks`: worst 1 line), diag 5 `beam check` bad=0 over 950 pictures; the old loops (`beamCrossAsm` with the parity bit) checked the same way in a scratch build that runs them under diag 5: bad=0 over 950.
- Frame load, worst picture, a500 / a500-ks31 / a500-aros / a1200 (14.32 in brackets): `w4people` 88 / 88 / 69 / 36 (88 / 88 / 65 / 37; limit 88), `w4beams` 90 / 89 / 69 / 41 (89 / 89 / 68 / 41), `w4lock` 91 / 86 / 69 / 33 (90 / 86 / 66 / 32), `w4towers` 91 / 86 / 69 / 32, `w4nest` 85 / 88 / 69 / 34, `w4radar` 85 / 87 / 69 / 36, `w4card` 86 / 86 / 69 / 32, `w2frtr` 98 / 98 / 87 / 51 (limit 98), aros `bootvbl` 2,176 (2,191). No dropped frame (only `w4lamps`, which runs diag 5 and is not judged). **No limit moved.**
- Prove It (Paul, WinUAE, `PLAYTEST-w4beamfix3`): at the start the two beams cross over the skyline as an X of two whole beams and neither ends in the sky; the interleaved lines at the crossing do not flicker or read as a fault.

### 14.34 The skyline lines as PF1 spans: measured, not frame-neutral, stopped (v1.68; job 6j, after 14.33)

**What this is:** option (a) of 14.32 (cause 1: the far city hides a near lamp's beam), approved by Paul with a stop rule: frame-neutral (w4people a500 at its limit, 88 of 88; w2frtr 98 of 98) or stop and report the options with measured costs; no limit moves. And it needs a PF1 pen no BOB uses in those lines; art is not changed here.

**Design (built and measured on the local branch `w4-m10-beampf1-measure`, behind `W4_BEAM_PF1`; not on this branch, not for merge):**
1. **Lines:** the far skyline's art has pixels on lines 91-125 in all three missions (M10-M12, measured from `far_plane`), so only those 35 lines change (`W4_PF1_TOP` 91, `W4_PF1_END` 126). Lines 88-90 and 126-129 keep their chains: there the far range is bare, the chain shows.
2. **The spans:** in those lines each beam is drawn by the CPU into the PF1 frame buffer's plane 1 (pen 2 alone), on exactly the pixels its chain would light (the chain's table byte, the 6-plane landing on the 8 px grid, 16 px, 8 px past x 303: a per-cell table of one long's offset and mask made once, `beamSpanInit`). PF1 is in front of the far skyline (PF2) and behind the sprites; the BOBs are drawn after the spans, so every BOB stays in front of the beam. A crossing needs no rule there (the two spans are ORed).
3. **The colour:** pen 2's colour is set per line by the copper, in the line's own chains: both chains of a pair line are parked in the blank and never written, the second's first MOVE writes COLOR02 (the narrow core colour the colour pass already keeps, lock or not), the other MOVEs are copper no-ops (register $1FE), so no COLOR00 write happens on those lines (the A1200's 24-bit sky stays whole). Line 126 puts pen 2 back to the BOBs' olive. One copper entry more.
4. **The order in a picture:** the BOB erases (blits) and the message and route clears must be done before the spans, and the BOB draws must come after them. So `beamLogic` (the sweep) runs before `objectsQueue`, then `beamSpans` waits for the blit queue to empty, clears the back buffer's last spans (one `clr.l` each, the longs saved when drawn) and ORs in this picture's (`src/beamspan.s`); the generated writer skips those lines (a new kind, `SKIP`: the walks move on, no byte written).

**Stop rule:** measured on the A500 profiles (same host, the same scenarios, 14.33's build against this one) before any golden, goldens and the default only if w4people, w4beams, w4lock stay inside their limits with no dropped frame and pen 2 is free in lines 91-125.

**Measured (vAmiga, same host, one lock session; worst picture / highest per-second average; 14.33's build in brackets):**

| Build | w4people a500 (limit 88) | w4people ks31 | w4beams a500 (94) | w4lock a500 (94) |
|---|---|---|---|---|
| PF1 spans, as designed | **99** / 89, 0 dropped (88 / 76) | **99** / 88, 4 dropped (88 / 76) | **100** / 81, 3 dropped (90 / 69) | **100** / 81, 2 dropped (91 / 69) |
| without the wait for the blit queue (wrong order: the CPU work alone) | 99 / 89 | | 100 / 80 | |
| the wait and the writer's SKIP lines, no span drawn | 87 / 75 | | 89 / 67 | |

- **The span work itself costs about 12 points of an A500 frame** (99 against 87), every picture with both beams in view: 70 spans a picture (35 lines, two beams), each a table read, an OR of a long into the chip frame buffer and its save, plus the clear of the last picture's 70 longs, in the 6-plane lines' bus. The wait for the blit queue costs nothing measurable (the queue is already empty there); skipping the chains of those 35 lines saves about 1 point.
- The picture is right: the beams are whole in front of the far city, on the chains' pixels in the chains' colour (diag 5 `beam check bad=0` with the new `SKIP` kind; pictures in `reports/w4-beam-job6j/a-skyline-measured-not-shipped/`).
- **Pen 2 is not free in lines 91-125** (checked, no art changed): the BOB art that uses olive 0x564 includes the shot, smoke, boom, bomb, shell and hostage, which can all be in those lines in play (the cannon, the volley's puffs and bursts, people on the winch rope); pens 1 (outline, the message shadow) and 4 (cream, the message ink on lines 96-117) are in use too. With pen 2 lit per line, those BOBs' olive pixels in lines 91-125 would take the beam's colour.
- **Stopped (the stop rule):** +11 points on the A500 against a limit with no room (w4people 88 of 88), and no free pen. Nothing of it is on this branch; no limit moved.

**Options for Paul (open question 19):**
1. **Keep the cut** (as shipped since 14.29): the far city hides 36-55 % of the beam in lines 91-125. Free.
2. **(Chosen 2026-12-18, section 14.36) Art: no beam crosses the far skyline** (the approved mock-up's composition, 14.32): the lamps high enough, or the far skyline lower or sparser where the towers stand. No frame cost; an amiga-art job with a new mock-up.
3. **PF1 spans as measured** (+11 points A500): only after a World 4 frame diet frees about 12 points in w4people, w4beams and w4lock, and an art change that frees one PF1 pen in lines 91-125 (for example World 4 copies of the shot, smoke, boom and hostage without olive). About 2 days of amiga-hw after both.
4. **Half the spans** (one line in two in 91-125: a stipple through the skyline): not measured; about half of option 3, so still over the limit without a diet.

### 14.35 The lens glow: the beam meets the lamp (v1.69; job 6j, branch `w4-m10-lensglow` on `w4-m10-beamfix2` 1ce3c53; art only, no engine code)

**Why:** Paul's WinUAE pictures of `PLAYTEST-w4beamfix2` and job 6i (14.32) found that each beam's last lines run behind the baked lamp housing (the beam is a COLOR00 span: behind every strip pixel, and only the housing's 3-6 % of the haze band covers its foot), so the beam stops at a dark silhouette and does not read as coming from the lamp. The approved mock-up (`w4-m10-lit-gauntlet`) has a bright lens with sparks at the beam's root. Paul approved a lens glow, as art.

**Decisions (the art's; no copper, sprite or DMA change):**
1. **The glow is baked into the three lamp tiles** (T0 and T2 `lamp`, T1 `sl_head`, and their tell tiles): an ellipse 7.5 px wide and 5.2 px high round the lens, drawn only on pixels that were transparent, so the housing's outline and body are untouched: the cream pen 7 core (hidden by the hood), hot pen 6 out to 0.64 of the radius, dim pen 5 to 0.8, then a sparse pen 5 dither, symmetric about the tile's centre, plus a two-pixel tip on the top row. The tell tiles carry an amber, wider, solid pen 5 bloom with no hot pen (the lens goes red-hot, not white) and keep their four rim lamps. Every pixel is pen 5, 6 or 7 of the strip palette: **no new colour and no palette change** (pens 5-7 are COLOR13-15 of PF2, the strip's lit-light pens that the windows and lamps already use; M10 strip palette C93, FC6, FFD).
2. **The tiles start 3 rows higher** (`GLOW_ROWS`): the lens line did not move (T0 138, T2 142, T1 160; `bakedLens`, the beam writer and the hit test are unchanged), the housing art sits 3 rows lower in its tile, and the tile's top row is strip row 3 at T0 (line 133, the band rule's first allowed row; T2 line 137; T1 line 153). The legacy tile's last three rows (plain wall) no longer fit: T0 and T2 use two custom fills `LAMP0`, `LAMP2` (their fill `B9` with those rows put back, stored from the tile's new end), T1's `MAST` fill is stored 3 rows earlier. The map plan's ring rows for the three towers (`g_pW4M10Tells`) follow.
3. **Cost:** M10's file 38,032 -> 39,224 B raw (+1,192: fills 13,604 -> 14,794 B, 23 -> 25 fills; tiles 39 of 40, unchanged), 16,951 -> 17,371 B packed. Arena (the converter's STYLE formula) 62,880 -> 64,070 B: **582 B over the STYLE target 63,488, 8,634 B under the WinUAE cap 72,704**; the file is 30,608 B under the 69,832 B world arena. Not a frame cost: the same tile and fill blits, per-picture work unchanged, no copper entry.
4. **The seam margin (a flag for Paul):** 14.23 kept strip rows 3-5 (lines 133-135) empty except the crane's mast tip. T0's glow starts at strip row 3, so its top three rows (pens 5 and 6 only, no outline, never above row 3: rows 0-2 stay empty on the whole map) stand inside that margin, 3 rows under the band edge (line 130). It is light, not a silhouette, and no silhouette touches a band edge; `tools/check_w4disk.py` now allows exactly that (column 208, light pens) and nothing else in rows 3-5. T2 starts at row 7 and T1 at row 23. If the margin is to stay empty, T0's glow loses its top three rows (the housing sits at the margin already: its hood top is line 136) and keeps its sides.
5. **Slot conflicts to watch (for the beam writer's owner):** the glow reads PF2 pens 5-7 in lines 133-160. It conflicts only if a change recolours COLOR13-15 or COLOR00-relighting in those lines. The beam writes COLOR00 only; the beam pen / PF1 colour that the amiga-hw job may reassign is PF1 (COLOR01-07), a different slot; the chopper's sprite colours (17-31) are untouched.

**Rulings (2026-12-16, coordinator's recommendations, Paul to confirm on WinUAE):** (a) decision 4: T0's glow MAY use strip rows 3-5 (kept; the glow is light, not a silhouette; check_w4disk allows exactly that); (b) the amber lock glow stays as is next to the cream lock beam (the rim lamps carry the tell); retune via `_glow` in w4bake.py only if Paul's eye says so.

**Measured (v1.69; vAmiga, rebased on beamfix2 1ce3c53, re-gated 2026-12-16: 296/296 x4 plain verify, w4people 88/88/69/36, w4beams 90/89/69/41, w4lock 91/86/69/33, w2frtr 98/98/87/51, executable 338,860 B, 117 goldens differ from beamfix2 only in lines 133-160; originally measured on b1ef6d2; nothing here is WinUAE or real hardware):**
- Gate: one all-profile `agk test --update` call (296 of 296 on a500, a500-ks31, a500-aros, a1200, every `expect-color`, `expect-no-dropped-frames` and `expect-max-load` of the run held), build 0 errors (338,456 B, the same executable size as b1ef6d2), `agk lint` clean, `agk unit` 1/1 (the tell-row test took the new rows 7, 3, 23), `gen_beamunroll.py --check` ok, `check_w4disk.py` 0 failures, `check_bake.py` 0 failures, `check_w4beams.py` ok on all four profiles (the exact-pixel beam model still holds: the glow only covers beam pixels behind the lamps).
- Goldens: 117 files in 11 World 4 scenarios (w4beams, w4card, w4lamps, w4landed, w4load, w4lock, w4people, w4radar, w4sky, w4strip, w4towers); every changed pixel of every file lies in game lines 133-160, the lamps' rows (checked file by file against the old goldens).
- Frame load, worst picture, a500 / a500-ks31 / a500-aros / a1200 (b1ef6d2, 14.32, in brackets): `w4people` 88 / 88 / 66 / 37 (88 / 88 / 65 / 37), `w4beams` 90 / 89 / 68 / 41 (89 / 89 / 68 / 41), `w4lock` 90 / 86 / 66 / 32 (90 / 86 / 66 / 32), `w4towers` 90 / 86 / 66 / 32, `w4nest` 84 / 88 / 66 / 34, `w4radar` 84 / 87 / 66 / 36, `w4card` 81 / 86 / 66 / 32, `w2frtr` 98 / 98 / 87 / 51. Within one point of b1ef6d2 everywhere (the tile and its fill still blit the same rows a column), **no limit moved**.
- Prove It (Paul, WinUAE, a build of this branch): the beam ends in the amber-yellow bloom at the lens at every angle (steep and shallow, both sides), in the sweep and in the lock (amber, wider); the lamps' outlines still read; the bloom does not look like a hat or a halo stuck on the housing.

**Proof (red first):** `art/world4/tools/check_bake.py`: per tower, at least 14 pen 5-7 pixels in the five rows above the lens, and every beam axis (20-70 degrees from vertical, both sides) ends on a pen 5-7 pixel, not on the dark housing: 6 failures on the baked set of b1ef6d2, 0 after; the legacy housing is intact (moved down 3 rows, nothing else changed but glow pens), the parapet seam to the plain roof, the custom fills equal `B9` below the three restored rows, strip rows 0-2 empty. `tests/w4towers.agk`: `expect-color` on six glow pixels of `card` and `lit` (red on the gate screenshots of the build without the glow: haze or beam colours there). Reference pictures: `reports/w4-beam-job6j/`.

### 14.36 The far skyline lowered: no beam crosses it (v1.70; branch `w4-m10-opt2-art` on main 1264ff5; art and converter only, no engine, copper, sprite or DMA change)

**Why:** open question 19, option 2 (Paul, 2026-12-18, after the mock-up `reports/w4-opt2-mockup.md`, variant A): the beams are COLOR00 behind every playfield pixel, so the far city (lines 91-129) hid 17.3 % of a whole beam (43.9 % of it inside lines 88-129) and the beam looked cut. Lamps higher or a gap "where the towers stand" cannot clear it (the strip starts at line 130 and the far ring moves at 1/4 speed under towers that move at 1:1: a local gap would have to be 83 % of the ring); only the far layer's own extent can change.

**Decisions:**
1. **`far_band(..., squash=k)` in `art/world4/tools/w4city.py`** (`squash_band`; `FAR_SQUASH_M10 = 0.42`): the finished band (same raw `far_a_0`, same pens, same lit left rims and blue-noise foot) is squashed vertically about its foot row (row 38), per column, output-driven: a destination row takes the source block it covers, any art in a block keeps the first pen from the top, a lit window pen (5-7) wins where blue noise (0.8) allows, an all-sky block stays sky. Per column, so the 320 px loop seam is unchanged. **Variant A, k 0.42: the first art line is 112 (was 91); the band's art lies in lines 112-126.** Rows 0-2 and 39-41 stay empty (band rule). `squash=None` leaves a band as it was: **M11 and M12 are not converted** (their far rows still start at line 91, `far_a_1` and `far_a_0` with shifts 40 and 80; they take `FAR_SQUASH_M10`'s treatment when their beams are measured, one `make_world4_disk.py` spec each).
2. **No new colour, no copper entry, no BOB:** the far pens are the shipped band's (2-7; the palette, the strip's, the haze gradient and the copper list are untouched: OCS copper stays 631 of 661, the palette load at line 87 is the same 7 words). The consumers follow: `make_world4_disk.py`, `tools/check_w4disk.py`, `tools/check_w4beams.py`, `tools/check_w4sky.py` and `check_world4.py` build M10's far band with the squash.
3. **Measured on the engine's own beam spans** (mock-up tool `w4opt2mock.py`, all three towers, every camera that shows the lamp, five angles both sides): beam pixels hidden by the far skyline 17.3 % -> **7.9 %** (T0 8.2, T1 5.8, T2 7.9), of the beam inside lines 88-129 43.9 % -> 20.2 %, beam lines with a far pixel on them 32.1 % -> 14.2 %. The near strip still hides 2.4 % (lamp housings and roofs: correct). The remaining hidden pixels are the dotted foot of the low skyline (lines 112-126). The price is a smaller depth cue: the far city is a low line of distant lit roofs across the haze. (Variants A55 k 0.55 = more city, 10.0 %, and E = no far band, 0 %, were shown to Paul and not taken.)
4. **Bytes:** the far block is 320 x 42 x 3 planes x 2 (the ring stored twice) = 10,080 B raw in every variant, so **M10's file stays 39,224 B raw and the arena (the converter's STYLE formula) stays 64,070 B** (582 B over the 63,488 target, 8,634 B under the WinUAE cap); the packed file `data/w4_m10.bin.pk` is **16,232 B, 1,128 B smaller than before (17,360 B)**: the disk-1 fit gains that. The executable is unchanged (338,860 B). No frame cost (the same fetch of the same 42 rows).

**Proof (red first):** `tools/check_w4disk.py` reads M10's far ring from the file: no pixel above line 112, rows 0-2 and 39-41 empty, pens 2-7 only (FAIL on the old file: first art line 91; 0 FAIL now), and its far checks compare the file with `far_plane(..., squash)`; `tests/w4sky.agk` has two `expect-color` on the start picture (pen 2 0x435 at x 212, line 119 and pen 4 0x657 at x 193, line 115: the same on every profile; they were pen 3 0x546 in the old far band; shown red on the old file, green on the new), and `tests/w4strip.agk`'s four far-skyline pixels (pens 2 and 4, they stood at lines 92-102) moved to the new band, lines 115-119. The haze that replaces the old band is proved per profile and per pixel by `check_w4sky.py` (the haze is dithered on OCS and 24-bit on the A1200, so no one `expect-color` serves all four). `check_w4beams.py` and `check_w4sky.py` model the new band and held on all four profiles. Gate: build 0 errors (338,860 B, unchanged), `agk lint` clean, `agk unit` 1/1, `gen_beamunroll.py --check` ok, `make_world4_disk.py --check` ok, `check_w4disk.py` 0 failures, `check_bake.py` 0 failures, `check_w4beams.py` and `check_w4sky.py` ok on all four profiles (the exact-pixel beam and sky models hold with the lowered band), one all-profile `agk test --update` then a plain verify (296 of 296 on a500, a500-ks31, a500-aros, a1200; the scenarios `w4sky` and `w4strip` were re-run on all four profiles after their expect-colors moved), no dropped frame anywhere. **Goldens:** 213 files differ from main 1264ff5, in 13 World 4 scenarios (w4bake, w4beams, w4card, w4lamps, w4landed, w4load, w4lock, w4nest, w4people, w4radar, w4sky, w4strip, w4towers), and every changed pixel lies in game lines 91-126 (the old and the new far band's rows), checked file by file. **Frame load, worst picture**, a500 / a500-ks31 / a500-aros / a1200 (limits in brackets): `w4people` 88 / 88 / 69 / 36 (88), `w4beams` 90 / 89 / 69 / 41 (94), `w4lock` 91 / 86 / 69 / 33 (94), `w2frtr` 98 / 98 / 87 / 52 (98): the same as 14.35, **no limit moved**.

**Not proven here (Prove It):** nothing is WinUAE or real hardware. Paul on WinUAE, a build of this branch (`PLAYTEST-w4farA`): the beam reads as one bar from lamp to sky at a steep and a shallow angle at T0, T1 and T2; the low far city still gives enough depth; no seam or cut in the far band while scrolling. If not enough city: A55 (`FAR_SQUASH_M10 = 0.55`, one constant and a regenerate).

### 14.37 The far skyline's squash is one number per mission; M11 and M12 have no beams and stay as drawn (v1.71; branch `w4-m11m12-far` on `w4-m10-opt2-art` a013ef6; converter and checkers only, no art, engine, copper, sprite or DMA change)

**Why:** 14.36 lowered M10's far city and said M11 and M12 "take `FAR_SQUASH_M10`'s treatment when their beams are measured". Before converting them, the question was whether they have beams at all: they do not.
1. **Evidence:** STYLE-world4 section on the beams: "M11 and M12 have no beams: the list is made per mission". `src/main.c` turns the beam level on by default for mission index 0 only (`s_sGame.mission == 0) w4BeamsOn()`, SPEC 14.13); M10's towers (`g_pW4M10Towers`, three lamps) and the tells exist only in M10's map and block; SPEC 14.12 says "M11 and M12 (no beams)". The debug entry Ctrl+L, W, B can still draw M10's sweep over another mission's sky (a developer view, not the game). The reason to lower a far skyline (a COLOR00 beam behind it, 17.3 % of the beam hidden) does not exist where no beam is drawn, and the far city is M11's and M12's depth cue: lowering it would cost depth for nothing.
2. **Decision:** M11 and M12 keep their far rows as drawn (first art line 91; `w4_m11.bin` and `w4_m12.bin` are byte-identical after the regenerate: `git status` clean on `disk/data/`). The squash becomes **a per-mission table**, `FAR_SQUASH = {"m10": 0.42, "m11": None, "m12": None}` in `art/world4/tools/w4city.py`, replacing the constant `FAR_SQUASH_M10` and the `key == "m10"` tests. `make_world4_disk.py`, `check_w4disk.py`, `check_w4beams.py`, `check_w4sky.py` and `check_world4.py` read `FAR_SQUASH[key]` (the two beam checkers read it for the mission they check, `MISSION_SPECS[0]`; they model M10's beams and its file and stay M10 tools). The day a mission gets towers its number is set from the same measure as M10's (`w4opt2mock.measure()`, every tower, camera and angle, aim about 8 % of the beam pixels hidden; M10: k 0.42 gives 7.9 %), the table row is filled, the file regenerated and the goldens re-recorded: a one-line change plus the measure.
3. **Rules the checker now holds** (`tools/check_w4disk.py`, `far_squash_rules` and the far-band rule): the table has a row for every mission; no consumer names the old constant and every far-band call reads the table; every mission the engine turns beams on for by default (parsed from `src/main.c`) has a squash (so a future `s_sGame.mission == 1) w4BeamsOn()` without a number in the table fails the check); the file's far ring starts at line 112 or lower where there is a squash and at line 91 where there is none; rows 0-2 and 39-41 empty and pens 2-7 only in every mission's file.
4. **Bytes and frame:** none change (far block 10,080 B raw in every mission; M11 and M12 files and arenas as before; no code).

**Proof (red first):** on a013ef6 the new rules fail (3 FAIL: no table, every consumer still hard-codes the M10 constant, M10 has default beams but no table row); with the table and the consumers moved they pass (`check_w4disk.py` FAILS 0, `make_world4_disk.py --check` ok, `check_w4beams.py` and `check_w4sky.py` ok on every profile, which model M10's far band through the table). Mutations (each fails the checker): M11 set to 0.42 without a regenerate (the file's far ring is not the art; line 91 rule), M10 set to None (first art line 91 where a squash is due), `main.c` beams for mission 1 (M11 has default beams but no squash).

**Not proven here (Prove It):** no emulator was run for this job; the goldens do not change (the art of M10 is unchanged and M11 and M12's files are unchanged). Nothing is WinUAE or real hardware: M11 and M12's far cities are as they were; whether they should be lowered anyway for depth or taste is Paul's call by eye on a build of M11 or M12.

### 14.38 The hall of fame knows World 4: `HI_VICTORY` 10 -> 13 (v1.72; branch `w4-hi-victory` on a013ef6; logic and one table word, no art, copper, sprite or DMA change)

**Why:** a hall of fame entry's `reached` byte is the mission, `world * MISSION_COUNT + mission + 1`. World 4's missions 10-12 are 10, 11 and 12, and "all done" (`GS_VICTORY`) was `HI_VICTORY` = 10: a game that ended in mission 10 (game over) and a game won would both enter as 10, and the table would call a mission 10 loss "ALL" (14.7 point 8 stopped the number at 10 for the debug entry, to be changed by this job). The SPEC (13.8, 14.7) states the same rule as for 7 -> 10: "all done" is the number after the last mission.

**Decisions:**
1. **`HI_MISSIONS` 9 -> 12, `HI_VICTORY` 10 -> 13** (`src/logic.h`). `g_sHiConfig.ubReachedMax` follows (13): the file takes 1-13 and refuses 14 and a damaged byte as before. The save file keeps its name, magic ("RRH1"), size (56 B) and layout: **no migration code**. A table saved with 10 meaning "all done" would read as mission 10 afterwards; no released game could save it (World 4 is reached only by the debug entry, `WORLD_COUNT` stays 2), so none is converted (the same ruling as v1.45 for 7 -> 10).
2. **The table's word** (`logicReachedText` in `logic.c`, moved out of `main.c`'s `scoreRow` so the host test reaches it): "MSN 1" to "MSN 9" as before, "MSN 10" to "MSN 12" new (six columns, `HI_REACHED_W` 6, exactly filled), "ALL" for 13. Rows with `reached` 1-9 are byte-identical to the old output, so **no golden changes** (the hall of fame scenarios show missions 1-3 only).
3. **Cost:** executable 338,860 -> 338,892 B (+32); the function runs only when the table's rows are rebuilt (cached in `msgMenu`), nothing per frame, no chip, no copper entry, no `w4people` effect.

**Proof (red first):** `testW4HallOfFameIndex` in `tests/unit/test_logic.c` (new) and the changed `testW3M7HallOfFameIndex` / `HI_VICTORY` checks: on a013ef6's logic they FAIL 5 (`HI_VICTORY == 13`, `HI_MISSIONS == 12`, the file round trip of 12/13/10, the words "MSN 10" and "MSN 12"); after the change `agk unit` 1/1. The test also plays a game over in World 4's missions 10, 11 and 12 (entry `reached` 10, 11, 12) and a victory (13).

**Not proven here (Prove It):** no emulator was run. On vAmiga or WinUAE: `Ctrl+L, W, H` (World 4), let the chopper die (the lowest skill is fine), enter initials: the table must show "MSN 10", not "ALL". Anyone with the debug entry can run it; real hardware adds nothing here (a text row).

### 14.39 Disk 1 guard and the optimal-parse packer (v1.73; branch `disk1-guard` on main 6a23581, kit branch `disk1-packer-guard`; no game code, art, copper, sprite or DMA change)

**Why:** the disk-1 fit study (`reports\w4-disk1-fit.md`) found that the commercial scope fits disk 1 only just (+58 KB spare to -3 KB), and that this SPEC's figure for the free space (14.3: "543,744 of 901,120 B used, 357,376 B free") was the image size minus the file sizes. The disk is OFS: a data block carries 488 of its 512 bytes, and every file costs a header block (and an extension block per 72 data blocks), so the free space is the free blocks in the bitmap times 488.

**Decisions:**
1. **Space is quoted in OFS blocks free** (bitmap), with bytes = blocks x 488. Disk 1 before this job: **575 blocks free = 280,600 B** (not 357,376 B; 64-77 KB less). After it: **589 blocks = 287,432 B**.
2. **The guard is a build step, not a lint rule:** `agk build` ends with `harness/agk/adfspace.py` on the finished image (after the project's post-adf step), because only the built ADF has a bitmap (`agk lint` reads the objects, and `agk unit` and `agk test` do not build). `agk.toml [disk]` here: `min_free_blocks = 100` (the build FAILS below it: about 48 KB, the margin at every milestone gate), `warn_free_blocks = 140` (a warning line). Output: `disk space: 589 blocks free of 1760 (OFS) = 287432 bytes of file data`. Below 40 blocks the plan is disk 2 (the 2026-12-26 ruling, 4.3). A project with no `[disk]` table only prints the figure.
3. **The packer takes the shortest path through each file** (kit `harness/agk/pack.py`: a literal is 9 bits, a match 17, the longest match within 4096 bytes at every position, every shorter length allowed): the same AGKZ format, `agkUnpack` (C, no 68000 version exists) and `unpack()` untouched, byte-exact round trips. The 18 packed files go **217,229 -> 209,999 B (-7,230 B, 3.33 %)**, data blocks 454 -> 440, per file in the report. `agk build` repacks a file only when its source or the packer changed (`build/disk/.packsum`), because the parse takes about 25 s for the whole disk.
4. **No pixel changes:** the unpacked bytes are identical, so no golden moves; the load-time numbers can (a smaller file reads in fewer blocks, a decoder reading tokens runs the same): `bootvbl` is re-checked below.

**Proof (red first):** kit `tests/test_adfspace.py` (the bitmap count, 488 vs 512 bytes, the fail at 99 and pass at 100 and the warning at 139, config, exit codes; did not import before), `tests/test_pack_optimal.py` (round trip on 15 shapes including a match overlapping itself and the 4096 window edge, never bigger than the old packer, at least 1 % smaller on picture-like data, the parse's cost equals an independent brute-force minimum on 25 random strings: 278 bits against 270 on the old packer; the C unpacker built with ASan/UBSan reads every sample; the unchanged-source cache). The guard on this disk with `min_free_blocks = 1000`: `agk build` exit 1, "589 blocks free is below the minimum of 1000"; with 100 it builds. Every one of the 18 files: Python round trip and the C `agkUnpack` output equal to the source; the old packer's output equals the files of the old build byte for byte (so the comparison is against what shipped).

**Not proven here (Prove It):** the packed files on a WinUAE KS1.3 A500 and the free-block figure in AmigaDOS: `Info` on the disk in WinUAE must say 589 blocks free (575 for the old build), and a hall-of-fame write needs only a few; Paul or amiga-chore with the PLAYTEST launcher. AROS boot time with the new files is read from `bootvbl` (below); real hardware would add the drive's speed, unmeasured.

### 14.40 The PAL wrap in a patched list, and the lock flash by table (v1.74; branch `w4-hw-wrapfix` on main 41f0518; copper values and CPU only: no copper entry, art, sprite or DMA change)

**Why:** the M12 storm spike (`reports\w4-m12-storm-spike.md`, findings 1 and 2) found two latent problems that World 4's mission switching (M11, M12) and the production storm would make worse.
1. **The PAL wrap.** After display line 255 (game line 211) the game's copper list has one more entry, the `$FFDF` WAIT (`cwFastWait`). `w3Mission`, the patch that gives a world 3 or 4 list a new mission's colours without writing it again (`copperMission`), found the haze's COLOR00 MOVEs from line 130's slot by a fixed stride (2 entries a line on OCS, 5 on AGA), so for game lines 212-255 (44 lines) it wrote one entry early: on OCS the colour went into the next line's WAIT mask (and the line kept the old mission's colour: the overscan border below line 255 showed mission 7's haze in missions 8 and 9), on AGA the low nibbles went into a BPLCON3 MOVE (the bank and PF2OF changed: black and red rows across the terrain at lines 211-255 on the A1200). **This is shipped:** world 3's 7 -> 8 and 8 -> 9 (`tests/w3load.agk` recorded it in its m8 and m9 pictures). World 4 is not reached by it yet (its beam list returns early from `w3Mission`, and missions 11 and 12 are not built), but M11/M12 switching would use the same loop. The sky (lines 24-129, a slot recorded per line) and worlds 1 and 2 (their floor and sea end above line 211) were not affected.
2. **The lock flash.** `chopFlash` lifted colours 17-27 through `logicFlashColor` = `logicBeamBlend12(c, 0xFFF, 140)` in the vertical blank of the lock's first picture.

**Decisions:**
1. **`w3Mission` checks each haze target's register word:** not COLOR00, the next entry (the `$FFDF` WAIT is the only extra entry in a plain list's haze); AGA also needs COLOR00 two entries on. A line that still does not match is not written and `AGK ERR haze slot` is printed. No new table (a per-line slot table would be 504 B of BSS); the check runs only at a mission change.
2. **A checker that does not share the writer's address model, outside the game:** `tests/w3wrap.agk` saves chip RAM and COP1LC (`dump-mem`, `regs`) with both game lists at mission 7 (whole), 8 and 9 (patched), and 8 and 9 again as whole lists (from world 1); `tools/check_wrap.py` finds each list by its head (the 16 sprite pointer MOVEs) and decodes it as the copper does: every WAIT's mask `$FFFE`, the line count past 255 at the `$FFDF` WAIT, each display line's first COLOR00 after its WAIT at x 0 (AGA: and the BPLCON3 / low nibbles / BPLCON3 after it). It uses none of the game's slots, strides or colour tables: each patched list must have all 232 lines and equal the whole list of its mission line by line. An in-game version (a Ctrl+L, W, C key, 660 B of code) was built first and measured: it put a500-ks31's w4people and w4radar from 88 / 87 to 91 / 91 % (limits 88 / 90; a500-ks31 has 7 KB of fast RAM free, and the same build without it measured 88 / 87 again), so the game carries none. The gate runs `tools/check_wrap.py` after `agk test`.
3. **`logicFlashColor` by table:** the blend is per nibble and the target is white, so `n + ((15 - n) * 140 + 128 >> 8)` for n = 0-15 is a 16-byte table (8, 9, 9, 10, 10, 10, 11, 11, 12, 12, 13, 13, 14, 14, 15, 15) and the flashed colour is three lookups. Bit for bit the same colours for all 65,536 words (unit test); `logicBeamBlend12` itself is unchanged. (Colours precomputed at the start were tried too: the lock picture came out the same length, so the table alone is kept.)
4. **No look change intended in World 4. World 3's missions 8 and 9 change** where they were wrong: below display line 255 (the border and, on AGA, the terrain rows of lines 211-255), now the same as a whole list of that mission.

**Proof (red first):**
- `tests/w3wrap.agk` + `tools/check_wrap.py` (new): on 41f0518's `w3Mission` every patched list (missions 8 and 9, both buffers) has **188 of 232 lines** and **44 lines differ** from the whole list, display lines 256-299 = game lines 212-255, a500 and a1200 (OCS: the colours went into WAIT masks, so 22-25 of those WAITs have a mask that is not `$FFFE`, and the others, an odd colour in the mask, have become SKIPs); mission 7's lists 232 / 0. Fixed: every list 232 lines, 0 bad masks, 0 lines differ, a500 and a1200. Broken on purpose: the checker without its `$FFDF` step fails every list on the fixed dumps (188 lines).
- `tests/w3load.agk`: four `expect-color` pixels in the terrain at lines 212-220 of its m8 and m9 pictures (12-bit, the same on every profile). Red on the a1200 with 41f0518's loop (0x000, 0xD42, 0x36B, 0xD42 for 0xA86, 0x765, 0x445, 0x445); OCS showed the bug only in the border, which `expect-color` cannot reach, so OCS's red test is the list check. Independent pixel check (host, outside `agk test`): the fixed patched m8 and m9 pictures against a whole list of the same mission (Ctrl+L, W, 8 / 9 from world 1), full 716x285 frames with the border: 0 pixels differ on the a500 and a1200 (one a1200 m9 run differs by 44 rotor-blade pixels at lines 196-205, the rotor's phase, not the haze).
- `testW4FlashColorsBitIdentical`: `logicFlashColor` against the blend written out in the test and against `logicBeamBlend12`, for all 65,536 inputs, plus an FNV-1a checksum of 41f0518's results (0xCB0F9DC5). Green on 41f0518 too (it guards the look, it is not the red test of the speed); red with one table entry changed (15 -> 14).
- **The flash's cost, twin runs of `tests/w4lock.agk` with the same ticks** (a temporary per-picture probe, not committed): the lock's first picture on the a500 **302 -> 243 raster lines (96.5 % -> 77.6 %, -59 lines)**, a500-ks31 311 -> 255; the 11 writes alone measured 52 lines -> 11 (the 11 include the interrupts of that vertical blank: the unflashed copy measures 4, precomputed colours measured the same 11). Other pictures: ks31 within 1 line; a500 mean +1.2 (jitter in the world load's first pictures, up to 16 lines, not at the lock).

- **Gate (a4f3f0e, confirm-only, no `--update`):** build 0 errors, **executable 339,048 B (+156 B on 338,892), 589 OFS blocks free (unchanged)**; lint, unit, `gen_beamunroll --check`, `check_w4disk`, `check_bake` clean; `tools/check_wrap.py` PASS on all 4 profiles. `agk test` 74 of 75 on a500, a500-ks31, a500-aros and a1200: the one failure is `w3load`, whose m8card, m8, m9card and m9 goldens differ only at game lines 211-255 (OCS: 11,220 px, the overscan border below line 255; a1200: 12,756 / 13,128 px, the border and the terrain rows the BPLCON3 corruption had changed) because they recorded the bug; not re-recorded (the coordinator decides). Named loads (limit): a500 w4people 88 (88), w2frtr 98 (98), w4beams 90 (94), w4lock 91 (94); a500-ks31 88 / 98 / 89 / 87; a500-aros 69 / 88 / 69 / 69; a1200 37 / 51 / 42 / 33; dropped 0 in all of them.

**Not proven here (Prove It):** WinUAE or a real A1200: world 3, clear mission 7 (or Ctrl+L, W, 7 then Ctrl+L, W, 8), and look at the bottom 44 lines and the border below line 255; before the fix an A1200 shows black and red rows across the terrain there. Paul or amiga-chore with a PLAYTEST launcher.

## Open questions for Paul

(Numbers are kept from before. Questions 2, 4, 5 and 7 are decided, decided by Paul, 2026-11-11: see v1.2.)

1. Fire-to-play time from a real floppy is not measured (318.2 KB executable plus logos, art and songs). What is
   the budget? (The 1 MB requirement stands: decided by Paul, 2026-11-12, v1.5.)
3. Jet pacing is measured (v1.3, section 5); the tank and mine pacing is not. Is a full pacing run wanted?
9. Jet fairness (v1.3) is studio tuning, pending Paul's playtest: skill 1 landed at a barracks with jets around; a jet pair on
   skill 4; the warning (radar flash and alert). Studio decision: skill 1-2 never get pairs, skill 3 gets them in mission 3. Is that wanted, or should skill 3 stay single there too?
6. Add `docs/STYLE.md` (a copy of the pilot's) after the art lands?
8. Decided in v1.5: a credits screen and an animated ending are in the plan (section 10).
11. ~~**Patrol boats**~~ Decided by Paul, 2026-11-13 (v1.15): patrol boats stay unarmed in mission 4; from mission 5 they fire, with a tell (art drawn: `art/world2/patrol_boat.txt` frames 4 and 5), under the gunboats' fairness rules (tell frames by skill, only low and near choppers, ground grace, dwell, post-take-off grace, one attack at a time, skill scaling), a little weaker (section 6). (Original question, v1.13: (v1.13) are unarmed: their art has no tell frame and a shot needs a tell. Should `amiga-art` draw one (a bow gun flash, 2 frames, about 0.5 KB) so they can shoot, or stay scenery and targets (50 points)?)
12. ~~**People out at once**~~ Decided by Paul, 2026-11-13 (v1.15): keep `W2_OUT_MAX` = 6 people out at once. (Original question, v1.13: world 2's barracks release at most 6 at a time and the unloading run is 2 px a frame, because 16 on a beach beside a pad dropped frames. Does the rescue still feel like a rescue at 6, or is a bigger crowd worth a cheaper pad (art) or a cheaper person (the radar dot, the erase)?)
13. ~~**Pad width on skill 4-5**~~ Decided by Paul, 2026-11-13 (v1.15): keep 48 px pads on skills 4-5 with no nudge, and no HUD PAD tick. (Original question, v1.13: 48 px on every island (the 56 and 48 of the table land on the 16 px grid at 48), 6 px of tolerance, no nudge. Too tight, or the intended edge? And the HUD's PAD tick (not built): wanted, given the lamps?)
14. ~~**Missions 5 and 6**~~ Decided by Paul, 2026-11-13 (v1.15): the mission 5/6 interim (mission 4's islands plus more gunboats) is accepted for the playtest build. (Original question, v1.13: (v1.13) are mission 4's four islands with more gunboats until the winch, the deck, the freighter, wind, radar and the destroyer are built: is that a fair interim for a playtest gate, or should they wait?)
15. ~~**World 2's jets**~~ Decided by the coordinator on Paul's behalf, 2026-11-17 (v1.17), **flagged for Paul's playtest confirmation**: mission 4 at skill 3 gets jets from the first trip (trip 0), 3 a trip, one at a time, the first one late
    (10 s of flying); skill 4 follows from trip 0 (4 a trip) and skill 5 stays 0 / 5; skills 1-2 in mission 4 keep none (gentle, as the table says). The mission card's brief says "AND JETS" where jets can appear at the skill in force
    (it changes the world 2 card goldens). Paul to confirm after a WinUAE playtest: is 3 jets a trip, the first at about 12 s, enough "airplanes" for "not enough things to dodge"? (Each is one number in `s_pW2JetsFrom` / `s_pW2JetsTrip` /
    `W2_JET_FIRST`.) (Original question, v1.16: from the second trip? "AND JETS" on the card? skill 1-2 none or one a trip?)
16. **The strait destroyer** (v1.24, slice E; studio defaults for Paul's playtest, decided by Paul 2026-11-24: the hull edit, one facing, the list frame kept, no destroyed state for the AA): it keeps station (no patrol: one facing is drawn); both turrets down disables the ship and silences the AA and the barrage (the plan says only "disable both turrets to open the way"); the AA is under its own limits (air only, one or two flak shots live) and not under the landed-chopper token; the barrage is 40 s of the chopper within 360 px, then every 30 s, and the turrets open (cut to 2 HP) at 90 s but keep firing; the turret's rest between shells 170 / 140 / 120 / 100 / 85 frames; a turret pays 150, the disabled ship 100 more (400); the zone bonus is +100 when the last radar site falls (no medal yet); the strait's two mission 6 gunboat slots are the destroyer's. Are the guns and the barrage fair and readable? Is the barrage too early or too soon repeated?
10. Studio defaults awaiting a playtest gate (v1.5): the upgrade list and currency (4.5); the field pad on maps over 4000 px; world and mission names; the ending thresholds (90% / 60%) and tone, no named villain; music (own themes on cards, ending, credits); the tunnel; the scoring caps (first 6 kills a mission for trucks, AA and boats).

17. **World 3 mission 7** (v1.43; studio defaults for Paul's playtest): (a) the shadow on the terrain is built but OFF: one more BOB costs about 7 points of a500 frame load and `tests/w3pilot.agk`'s flight is held to 85 % (peaks 90 % with it): turn it on and move the world 3 limits, or keep it off? (b) mission 7 has ONE threat, the nest (5 of them); missile trucks, AA guns on the benches and jets need art the world 3 set does not have: add them, or is the nest enough for the first world 3 mission? (c) the pad is the one 64 px width at every skill (world 2 scales it 96 -> 48 by skill; the art has one width). (d) the hangar is world 1's and 2's (white, a red cross): fine in the Highlands? (e) the nest never fires at a chopper landed on the base pad ("home is safe"): wanted?

18. **World 4's beams against the far skyline** (v1.66, section 14.32): the beams are the backdrop, so the far city hides a near lamp's beam (36-55 % of it in lines 88-129). Options: (a) the skyline lines as PF1 spans (in front of the far city; estimated about frame-neutral, unmeasured, about two days), (b) the crossing interleaved (both beams whole at a crossing, no frame cost expected), (c) a softer lower beam (built in v1.66). Which of (a) and (b), in what order? *Decided by Paul, 2026-12-15: both, (b) first (14.33, v1.67), then (a) (14.34). (b) is built; (a) was measured at +11 A500 points with no free PF1 pen and stopped: question 19.*
19. **World 4's beams behind the far skyline, after the measurement** (v1.68, section 14.34): PF1 spans in front of the far city cost +11 points of an A500 frame (w4people 99 against its limit 88, dropped frames in w4beams and w4lock) and need a PF1 pen that no BOB uses in lines 91-125 (none is free: pen 2 is olive in the shot, smoke, boom and hostage). Options: (1) keep the cut, (2) an art change so no beam crosses the far skyline (no frame cost), (3) the spans after a World 4 frame diet and a pen freed by art, (4) half the spans (still over without a diet). Which? **Closed 2026-12-18 (Paul): option 2, variant A (section 14.36, v1.70).**

## Version history

| version | date | change |
|---|---|---|
| v1.0 | 2026-11-11 | retroactive: the game as it is at `main` 2c0c4f9, with the approved new art noted as landing |
| v1.1 | 2026-11-11 | the pilot art landed on `main` (567e6c5, 065a44d): section 8 and the milestones updated |
| v1.2 | 2026-11-11 | decided by Paul, 2026-11-11: A damage instead of instant loss; B shell 1.5 and missile 2.5 px/frame, a jet tell, no off-screen fire; C a tank score quota of 10 a mission; D GODMODE's tables equal normal's, unit-tested; E the 512K test (measurement only, result in section 2). Open questions 2, 4, 5, 7 removed |
| v1.3 | 2026-11-12 | (Paul's playtest, 2026-11-12; studio tuning, pending Paul's playtest): jet fairness (ground grace, one jet at a time, a warning and a longer tell, an easier skill 1), jet pacing measured; section 5, 6, 7 |
| v1.4 | 2026-11-12 | decided by Paul, 2026-11-12: the plain between the mountains and the hills, a true perspective floor (each line its own speed, / 4 to / 2), sections 4, 8, 11; art contract `docs/plain-spec.md`. Art v4 approved by Paul: no mesas, blue-noise wandering foot, perspective texture between and under the hills, no full-width solid or dithered rows (checked by `art/tools/plain_check.py`) |
| v1.5 | 2026-11-12 | approved by Paul: commercial content plan (`docs/CONTENT-PLAN.md`): twelve missions in four worlds (desert, islands, mountains, city), height-map terrain with no vertical scroll, pads and winch and wind, ground threats under shared fairness rules, lives refill per world with a continue, an animated ending and credits, two disks with one swap, 1 MB kept; sections 1, 2, 4-7, 9-12. Not built |
| v1.6 | 2026-11-12 | (Paul's playtest, 2026-11-12; studio proposal, pending his playtest): volleys never become bombs (the bomb stance needs a 20-frame down hold with no fire, section 3), eased turn through front with lean frames and a front-facing sway |
| v1.8 | 2026-11-13 | content plan phase 0, songs (T26), not a design change: the three songs are floppy files loaded a frame each at boot, the theme starting after them (50-200 frames later); program 348,940 -> 318,184 bytes; sections 2, 4, 9, 10, 11; `tests/songs.agk` |
| v1.7 | 2026-11-12 | content plan phase 0 (T25, program diet), not a design change: the chopper's frames, the BOBs and the bands are a floppy file loaded during the splash; the chopper's sprite DMA reads small per-buffer blocks; chip free in play and the boot times in sections 2, 4 and 11; `tests/memory.agk` |
| v1.10 | 2026-11-13 | the hall of fame moves to the kit's `hiscore` technique (`src/hiscore.c/.h`, `hiscore_disk.c`, `hiscore_keys.c`): keyboard initials entry (section 10), the game's keys not read in the entry, the table lines from `hiRow`; file format and floppy save unchanged; `tests/hiscorekeys.agk`, `tests/unit/test_logic.c` |
| v1.9 | 2026-11-13 | the frame-budget pass (section 11): skill-5 crash 180% -> 96%, hall of fame 135% -> 83%, perf 81% -> 70%; hovering damaged, a smoke puff every 6 frames, and the puffs go in the crash's explosion (section 3); the wait for the vertical blank after the swap (review A3); the land palette at the start of line 179 (review A2) |
| v1.11 | 2026-11-13 | world 2's display engine (section 11, "World 2's display"): `g->world`, the sea (28 perspective lines), the terrain strip, the per-mission palettes, the world arena and its loads, copper lists sized per world, the debug keys Ctrl+L, W, 1-6; measured copper timing, chip and frame. Not a design change (STYLE-world2, approved) |
| v1.12 | 2026-11-13 | world 1's mission cards patch the copper lists' colours instead of writing them again (section 11, "Copper lists", "The copper writer"): 4 dropped pictures per card -> none, worst 250 % -> 82 %; world 1's list has a sky MOVE on every line (596 of 661 entries); `tests/w1card.agk`. Not a design change |
| v1.13 | 2026-11-13 | world 2's gameplay slice (section 11, "World 2's gameplay"; sections 4.1, 4.4, 6, 2, 12): islands and pads and their guide, the island barracks and people (at most 6 out at once), water as a soft stop with a splash, patrol boats (unarmed: no tell frame) and gunboats under the shared ground-threat rules, mission 3 on to mission 4 and mission 6 to the end, the card's brief and strip map, the hall of fame's six missions; the BOB set on the floppy over world 1's BOB chip; **the unused ACE code linked out (325 -> 248 KB)**; not built: wind, winch, radar and jets, the timed freighter, the destroyer (missions 5-6 are mission 4's islands with more gunboats until then) |
| v1.14 | 2026-11-13 | decided by Paul: Esc in the hall-of-fame initials ends the entry at once and keeps the score with the initials so far (as the 30 s timeout does); it never discards the score and never quits from the entry. Sections 2 (keys) and 10; the kit's `hiscore` technique the same; `tests/hiscoreesc.agk`, `tests/unit/test_logic.c` testHighScoreEsc |
| v1.15 | 2026-11-13 | decided by Paul, 2026-11-13: open questions 11-14 resolved (patrol boats armed from mission 5 with the tell the art now has; 6 people out at once; 48 px pads on skills 4-5, no nudge, no PAD tick; the mission 5/6 interim accepted for the playtest). Section 6 (the patrol boat row), section 11 (boats, memory: the set gains the 2 tell frames, +1,088 bytes, chip free 98 KB on the a500 in play): `logicPatrolArmed`, `logicPatrolTell` (the gunboat's table + 4), a 30-frame longer rest, the bow gun as muzzle; `tests/w2patrol.agk`, `tests/w2patrol4.agk`, `tests/unit/test_logic.c` testW2Patrol* |
| v1.16 | 2026-11-16 | Paul's playtest, 2026-11-14 ("mission 4 at skill 3: nobody firing, not enough to dodge, no airplanes"; studio tuning, pending his playtest). Also records what `c4b5fbc` (merged in 9886ad1) did and the spec never said: the patrol boat is armed in mission 4 from skill 3 (`logicPatrolArmed`; unarmed on skill 1-2), boats fire faster from skill 3 (`logicBoatGap`, `s_pBoatCool`: 0 / 0 / 0 / -15 / -25 / -30 frames on the tank's pause). Jets come to world 2 (section 6, "Jets in world 2"; section 7 table; section 11: `BOB_W2_JET`, +1,152 bytes of chip, a500 chip free 98 -> 97 KB, `TPL_MAX` 58; open question 15; section 12): mission 4 skill 3 from the second trip, 3 a trip, scaled up by skill and mission, nothing on skill 1-2 in mission 4, one attack at a time across jets and boats. Every chip allocation in `main.c` is checked and a squeeze hook (Ctrl+L, Q / E) with `tests/chipwinuae.agk` reproduces WinUAE's smaller chip |
| v1.17 | 2026-11-17 | decided by the coordinator on Paul's behalf, 2026-11-17 (open question 15; flagged for his WinUAE playtest): world 2's jets begin on the first trip in mission 4 at skill 3 and 4 (`s_pW2JetsFrom` row 4: 0 / 255 / 255 / 0 / 0 / 0; budgets 3 / 4 / 5 unchanged), the first jet of a world 2 mission comes after `W2_JET_FIRST` (500 frames) of flying, and the mission card's brief says AND JETS where jets can appear at the skill in force (`logicJetsPossible`; the world 2 card goldens change on all 4 profiles; no chip). Skill 1-2 stay gentle. Tests: `testW2FirstTripJetComesLate`, `testW2BriefSaysJetsExactlyWhenTheyCanAppear`, the table and monotone checks, `tests/w2jets.agk`. Merge note: `rotor-sound` also bumps the version (expect a docs conflict) |
| v1.18 | 2026-11-16 | rotor v4 (merged after v1.17; numbered v1.16 on its branch `rotor-sound`; Paul's playtest 2026-11-14, studio tuning, pending his ears): the rotor loop is stored at twice the rate (Paula period = the logic's / 2: sampling lines at 12 kHz, the same 4.8 KB of chip), a softer, lower slap, descending settles lower, the empty take-off peaks at 7.8 a second (was 9.8 with a climb); the approved empty hover and cruise numbers unchanged. Section 9 (cause measured in WinUAE and vAmiga), 12; `logicRotorSynth`, `logicRotorHwPeriod`; tests; `sound/tools/check_rotor_audio.py`, `make_rotor_v4.py` |
| v1.19 | 2026-11-17 | Paul's playtest, 2026-11-17 (the Windows native build: "can't figure out how to bomb on rotor rescue with keyboard controls"); he approved teaching it in the game. First-use bomb prompts (section 10, "first-use prompts"; section 3's fire 2 row now says it is the quick way to the stance; section 12): a timed `HOLD DOWN, THEN FIRE: BOMB` / `BTN 2, THEN FIRE: BOMB` line while a tank or a closed barracks is ahead, and `FIRE: BOMB   UP AND FIRE: GUNS` in the stance, F-35's rules (4 shows a kind, 500 frames apart, 150 long, off after 3 bombs, kept through a continue, reset by a new game). No gameplay change; chip free unchanged (a500 105 KB at the lowest on the title and in world 1, 97 KB in world 2, 74 KB squeezed; the program grows 1.8 KB in fast RAM: fast free 127 -> 126 KB). `tests/hint.agk`, `testHint*` in `tests/unit/test_logic.c`; README controls |
| v1.20 | 2026-11-21 | World 2, slice 2 (missions 5 and 6 finished), branch `w2-slice2`: the slice list and build order (section 11, "World 2, slice 2": A radar sites and the jet zone rule, B wind and the windsock, C the ship-deck winch, D the timed freighter, E the strait destroyer and the zone bonus), the jet zone rule (jets start only inside a live radar site's 1200 px zone in missions with sites; mission 4 and world 1 unchanged) and the chip lever: the boot splash's 47 KB are freed when world 2 loads (world 2 chip free in play 99,544 -> 147,384 bytes on the a500; no floor lowered; `tests/w2chip.agk`). Studio proposal pending Paul's playtest. (v1.19 is the bomb prompt on branch `bomb-hint`, not merged: expect a docs conflict in this table.) |
| v1.21 | 2026-11-21 | World 2 slice B (branch `w2-slice2`): wind gusts (0.25 px/frame sideways for 3 s every 12-20 s, 50 frame tell, none on skill 1, not near barracks on skill 2-3, never landed or just after take-off or in the first 18 s) and the windsocks (section 11, "World 2, slice 2"); no new sound; +480 bytes of chip in the slice 2 block. Studio proposal pending Paul's playtest. |
| v1.22 | 2026-11-21 | World 2 slice C (branch `w2-slice2`): the ship-deck winch rescue in mission 5 (section 11, "World 2, slice 2"): a moored cargo ship replaces the third island's barracks, 16 people climb a rope in a 24 x 20 px hover box at 1 a second, paused not reset when you drift out, the winch is a landed-class state for the ground grace, take-off grace, one-attack-at-a-time and the gusts; the card's map now made whole per mission; +7,632 bytes of chip, `tests/w2chip.agk` floor 130 -> 128 KB. Studio proposal pending Paul's playtest. |
| v1.23 | 2026-11-21 | World 2 slice D (branch `w2-slice2`): the sinking freighter in mission 6 (section 11, "World 2, slice 2"): 16 people, a timer of 120 / 105 / 90 / 75 / 60 s by skill split into four sinking stages, the winch box follows the tilt, the people left when it sinks are lost, a pen 5 timer bar under the HUD radar, the card says what is out there; +14,688 bytes of chip (world 2 on the a500 116 KB free; the per-mission set lever measured, not taken), `tests/w2chip.agk` floor 128 -> 114 KB; a real mission clear -> next card scenario (`tests/w2clear.agk`, hook Ctrl+L, K). Studio proposal pending Paul's playtest. |
| v1.24 | 2026-11-24 | World 2 slice E (branch `w2-slice2`): the strait destroyer in mission 6 (section 11, "World 2, slice 2"): two turrets of 6 HP and four AA guns, turret shells under the ground-threat rules with a tell of 28 / 24 / 20 / 18 / 16 frames, flak with a ranging puff, a barrage at 40 s (30 frame tell) and the turrets open at 90 s, the listing hull and 400 points when both turrets are down, the zone bonus (+100 when the last radar site falls), whitecaps in the Typhoon; one facing, decided by Paul; the per-mission BOB set (the SPEC v1.23 lever, taken: mission 6 113,800 bytes of chip free on the a500, 15,496 over the 96 KB floor), `TPL_MAX` 104, the hull whole or in pieces (no pop-in), the hull without a mask (mission 6 113,800 bytes of chip free). Studio proposal pending Paul's playtest. |
| v1.30 | 2026-11-24 | decided by Paul, 2026-11-24 (World 3 questions): peaks 100 px and 192 px flyable, no vertical scroll; the tunnel in mission 8 (lit rock roof and a portal BOB, no dark fade); the cloud ceiling in M8 and M9 only; the perspective floor dropped in World 3; valley haze as drawn; the flipped second enemy-helicopter facing and no trucks or AA guns in M8 accepted. New section 13 (display band table, the 62 / 71 KB arena target, the 40-tile bank limit, `floorAt` / `ceilAt` semantics, the air-gap rule, nest tells by skill, the pilot behind `W3_PILOT`); CONTENT-PLAN sections 2 and 6.2 amended. Branch `w3-pilot`: the band layout table (T3), the height map (T4 slice), the terrain strip (T5), `disk/world3.bin` |
| v1.31 | 2026-11-24 | world 2's sea is animated (Paul's native playtest 2026-11-24: "the sea layer could use some animation, to show movement in the water, more interesting and 3D"; studio decision, pending his playtest; branch `w2-sea-anim`, numbered v1.31 because other branches hold v1.19-v1.24 and v1.30). Section 11, "Sea animation": a per-line swell (the near water, lines 12-26, drifts up to 3.8 px, the camera's own 1/z ratio, a wave running toward the player; the far water is still) and a shimmer of the sea palette's pens 4-7, both pure functions of the frame counter (`logicSeaPhase`, `logicSeaDrift`, `logicSeaPen`; the 16-bit wrap is seamless), written into copper values the list already has: no new copper entry, no chip; budget rules (a blit-count gate for the swell alone, a hold after a list is written) in the section. World 1 unchanged. `logicSeaScroll` takes the phase; `tests/unit/test_logic.c`, `tests/w2sea.agk`; every world 2 golden that shows the sea changes |
| v1.40 | 2026-11-24 | frame headroom for the skill-5 crash (section 11) and the boot logo's 46 KB freed after the splash (section 11, memory): not a design change, no golden changes (jetsload goldens recorded from the old build); `tests/jetsload.agk`, `tests/splashfree.agk`, `testDrawPeopleRunAndGroundFirst`. Other branches use v1.19-v1.24, v1.30, v1.31: expect docs conflicts, see `docs/JETS-HEADROOM-MERGE.md` |
| v1.41 | 2026-11-24 | integration of v1.19-v1.31 with v1.40 (branch `integration`; section 11, "The merged build"): not a design change; the frame fixes above (typing plan in play and for erases, fix path, typing waits behind a radar redraw on a card, the freighter bar's shrink), world 3 kept apart from world 2's rules (`logicIsW2`), the splash free at `worldLoad` removed (the free at the title stands); goldens of 14 world 2 / world 3 scenarios re-recorded (the sea band, card text typing phase, a radar-row dot, w3load's card map); unproven on WinUAE or real hardware: see the PLAYTEST-integration checklist |
| v1.42 | 2026-11-24 | the rotor's Paula channel is claimed in ptplayer (section 9, "Rotor channel claim"): a third effect at once (the HQ drop-off) no longer takes channel 2 and leaves the "saved" arpeggio looping where the rotor was; not a design change, no rotor number changes, +2 bytes of chip; `tests/hqsound.agk`, `sound/tools/check_rotor_back.py`, debug key Ctrl+L, J; `tests/w2patrol.agk` `expect-max-load` 85 -> 90 (decided by Paul, 2026-11-25): the claim adds about 4 points (83 -> 86-87 on the a500 and a500-ks31) to the first 50-frame window after world 2 loads, where `musicFor` stops the theme and re-claims the rotor channel; steady-state load and the average (40) are unchanged and no frame drops; deferring the re-claim was tried and broke the a500 world-2 load wait, so the limit moved instead |
| v1.43 | 2026-11-25 | the base ocean animation (section 11, "Base ocean animation"): the terrain strip water in three colour-cycled pens (swell, counter-wave, breathing), art regenerated (terrain_tiles.txt, disk/world2.bin), 3 palette MOVEs patched in quiet pictures, the two lists kept within one step of each other (flicker fix, `logicBasePenKey`, `bspread`); no chip, no copper entry, no feel numbers; tests/w2base.agk, testBaseWave, testBaseFlicker, tests/w2play.agk bspread; goldens of the strip rows (208-255) re-recorded in world 2 scenarios on all four profiles; `w2play` limit 85 -> 88 by Paul 2026-11-26 (main 84, ocean +1, rotor claim +1); a500 load 369 ticks on main, 402 here, world-2 load waits 525 |
| v1.44 | 2026-11-25 | World 2 winch and loading polish (branch `w2-freighter-ux`; section 11, "Winch and loading polish"; Paul's playtest 2026-11-25): the winch window by skill (box 56 / 48 / 40 / 32 / 24 px wide, 36 / 32 / 28 / 24 / 20 tall, hover speed 1.5 / 1.25 / 1.0 / 0.75 / 0.5 px/frame, rope kept 24 / 18 / 12 / 6 / 0 frames out of the box, a capture ring and a settle on skill 1-3; skill 5 is as before), lamps that show the winch's state (red, fast yellow, steady yellow), and the people on deck loading one at a time (the group thins, a person runs to the rope, climbs, boards: ABOARD and the board sound per person). Same rate, no chip. Studio proposal pending Paul's playtest. (v1.42 is on the branches `hqsound-fix` and `w2-base-ocean`, not merged: expect a docs conflict in this table.) |
| v1.45 | 2026-11-25 | World 3 mission 7 as a mission (branch `w3-m7`; section 13.8): the 4096 px map with the base, the hangar and four sites at four heights, the lodges and their people, the AA nest (tell, ranging puff, burst, ground-threat fairness, zone clear), the shadow on the terrain, `logicAltitude`, the radar at 3/64, the card and its map, the hall of fame's mission index 7-9 (`HI_VICTORY` 10). The converter re-run against the round-4 art. Debug entry only; trucks, AA guns, jets and wind not built (no art). `tests/w3m7.agk`, `tests/unit/test_logic.c` testW3M7*; debug key Ctrl+L, J is the HQ sound test (v1.42) in worlds 1 and 2 and the hover over the next pad in world 3 (the rebase had both, the first one won everywhere) |
| v1.46 | 2026-11-26 | frame notes only (section 11, "Cost note, 2026-11-26"): the world 2 scenes' +2-3 points on the a500 traced to `drawAdd` no longer being inlined (`always_inline` restores it); the measured worst frames and the headroom (0-3 points; mission 6's flight none). No design change, no golden change, no limit moved |
| v1.47 | 2026-11-26 | World 4 searchlight beams, hardware phase 2 (section 11, "World 4 searchlight beams"; branch `w4-beam-spike`, not merged): 68000 chain writer, chains of 5 entries, the beam level's copper lists made at the world load, the stipple through a line queue, the fan 20-70 degrees and the 100-line cap; new scenarios `beamquiet` (`expect-max-load 85`), `beamlock`, `beamload`, `beamdiag`, `beamauto`, `beamchip` with goldens; the six World 2 load waits 400 -> 525 as on main; the beam test level stripped of mission 7's buildings, radar and nests (`logicBeamLevel`, `tGame.beamTest`), limits kept at 85 and no drops; not a design change otherwise (v1.43 is the base ocean, on main) Numbered v1.47 on purpose: v1.45 and v1.46 are reserved for branch `w3-m7` (not yet merged); this row sits after v1.44 until then (rebase onto main afd2332). |
| v1.48 | 2026-11-29 | World 4 data, branch `w4-converter` (section 14; first written as v1.43, renumbered at the rebase onto main 45d9a42 because v1.43-v1.47 were taken): `art/tools/make_world4_disk.py` writes `disk/world4.bin` (three mission blocks, 114,880 B, 49,488 B packed), `src/world4_art.h` and `src/world4_map.h` from the approved round 3b art, refusing to write unless its column plan reproduces the art's strip; `tools/check_w4disk.py` proves 0 differing strip pixels from the file alone. The real arena per mission (M10 63,486 B with the beams capped at 100 lines, M11 58,036, M12 58,114), the differences from STYLE-world4's table (far ring 640 px, 3 B plan, per-mission banks) and the levers taken or not. No game code, no program growth (the headers are not included yet), no golden affected; unproven on WinUAE or real hardware (section 14.6) |
| v1.49 | 2026-11-29 | World 4 data, one file per mission (branch `w4-mission-files`, section 14.2): `art/tools/make_world4_disk.py` writes `disk/data/w4_m10.bin`, `w4_m11.bin`, `w4_m12.bin` (a directory on the floppy: the AROS boot bound, 14.2) (38,656 / 36,968 / 39,256 B; 16,771 / 16,588 / 16,156 B packed) instead of the single `disk/world4.bin` (114,880 B), which cannot load into the 69,832 B arena; offsets are relative to each file; the header names each file (`WORLD4_Mxx_FILE`, `"data/w4_m10.bin.pk"`) and drops `WORLD4_Mxx_START` / `WORLD4_BYTES`; the maps split into `world4_m10_map.h`, `_m11_`, `_m12_` plus the shared `world4_map.h`; `tools/check_w4disk.py` demands the layout (red first) and keeps every v1.48 proof; the converter's `--check` and `--report` handle the files (and the leftover single file). Same bytes inside a block, no game code, program unchanged (310,776 B), no golden affected; the three files live in a directory of the floppy because three root files put the AROS boot at `bootvbl` 2369 against the bound 2300 (cause and measurements in 14.2; needs the kit's `disk/SUB/` support, kit commit 1296208 and its follow-up); unproven on WinUAE or real hardware (14.6) |
| v1.50 | 2026-11-29 | Floppy layout, no game rule: the older world data files `world2.bin`, `world2x.bin`, `world2x5.bin`, `world2x6.bin`, `world3.bin` move from the root of `disk/` into `disk/data/` beside World 4's mission files (their converters write there; `agkLoadFile("data/world2.bin.pk", ...)` and so on in `src/main.c`); the AROS boot (`tests/memory.agk` `bootvbl`, bound 2300 unchanged) goes 2299 -> 2259 on a500-aros, 41 frames of margin for the engine pilot's code (section 14.2); world data byte-identical; `tools/check_w4disk.py` demands the layout; unproven on WinUAE or real hardware (14.6) |
| v1.51 | 2026-11-29 | World 4 load and strip renderer for mission 10 (pilot job 2, branch `w4-strip-renderer`, section 14.7): `W4_WORLD` (index 3, `WORLD_COUNT` stays 2) as a variant of the world 3 engine, the debug entry Ctrl+L, W, H, the mission block loaded into the arena, the plan/tile/fill indirection (`logicStripCol4`), the band table without the ceiling strip, flat-per-column terrain and the pad, the stripped level; no beams, wisps, flash or mission rule; new `testW4*` unit tests and `tests/w4strip.agk` with goldens on four profiles; frame limit from a measured value (14.8); program growth and the AROS boot bound reported there |
| v1.52 | 2026-11-30 | Floppy layout, no game rule (branch `w-aros-boot`, section 14.2): the kit's `tools/build` re-lays the executable's extension blocks in front of the data they index; AROS `memory` bootvbl 2291 -> 2082, no size jumps (measured to +20 KB of program: 2130), bound 2300 unchanged |
| v1.53 | 2026-11-30 | World 4 sky, haze and wisps for mission 10 (pilot job 3, branch `w4-sky-haze`, sections 14.9 and 14.10): one 232-line gradient curve (OCS vector error diffusion, AGA 24 bits with the OCS mid stop), four 16 px wisps on sprite channel 6 stacked in its DMA list (no copper entry), World 3's far-sky dashes removed from World 4; new unit tests, `tools/check_w4sky.py`, `tests/w4sky.agk` with goldens on four profiles; frame limit from a measured value |
| v1.54 | 2026-11-30 | World 4 searchlight beams in mission 10 (pilot job 4, branch `w4-beams-m10`, section 14.11): the World 3 beam engine runs for World 4 (`beamLogic` and the world load test `world >= W3_WORLD`), the beam list takes the block's sky gradient (`logicBeamTints`), the entry Ctrl+L, W, B (Ctrl+L, W, H unchanged, no beams: jobs 2 and 3 untouched), the copper count (OCS 1,566 of 1,596, AGA 2,268 of 2,275), the channel-6 wisp pointer across the list swap; new unit tests, `tests/w4beams.agk` with goldens on four profiles and a frame limit from the measured peak, `tools/check_w4beams.py` |
| v1.55 | 2026-11-30 | World 4 searchlight towers in mission 10 (pilot job 6 part 1, branch `w4-m10-towers`, section 14.13): the frame-budget profile (the 89 % peak is the lock's colour rewrite in flight, not the card), the beams' bases on three map towers (`g_pW4M10Towers`), a beam whose centre leaves the window hidden (parked right with the line's colour), the beams the default of mission 10 (Ctrl+L, W, H = none, Ctrl+L, W, B kept); World 3's beam level untouched; `tests/w4beams.agk` and `tools/check_w4beams.py` for the towers |
| v1.56 | 2026-11-30 | World 4 mission 10: the 64 people in four penthouses (pilot job 6b, branch `w4-m10-people`, section 14.15): World 3's lodge rules on four 6-column roofs with a 48 px pad bed each, home on the map's pad, no hangar BOB, the people stay on their roof; baseline and predicted frame cost before the code |
| v1.57 | 2026-12-01 | World 4 mission 10: the lit gauntlet (pilot job 6c, branch `w4-m10-lock`, section 14.17): the beam rests on the chopper (dwell by skill), the lock with free sticks, the flare 12 frames later, the nest's volley at the lit position, the tower BOBs, the dock crane's AA nest and the water crossing's soft stop; baseline and predicted frame cost before the code |
| v1.59 | 2026-12-02 | World 4 mission 10: the radar for the 3,584 px map, the landing and home prompts, the home pad's marker, the burning penthouse's flicker and the sound check (pilot job 6d, branch `w4-m10-radar`, section 14.19; v1.58 is job 6f's): baseline, stop rule and predicted frame cost before the code |
| v1.60 | 2026-12-02 | World 4 mission 10: the beams' look on WinUAE and the lens (pilot job 6f, branch `w4-m10-beamfix`, section 14.21): Paul's WinUAE pictures match the engine's model pixel for pixel (not a WinUAE timing difference; the FPS was the host's load); the beam narrows to a 16 px core in the 6-plane lines, its colours come from a smoothed sky (no stripes), each beam ends on its tower's lens (lens lines in `g_pW4M10Towers`: A 24-107, B 24-110 on a 93 px mast at T1; a lens at 159 measured +7 points a picture), the chopper flashes 55 % toward white for 40 frames at a lock (CPU colour writes in the vertical blank, no copper); copper 769 of the 935 reserved; World 3's beam level unchanged |
| v1.61 | 2026-12-02 | World 4 mission 10: the baked art goes in (pilot job 6c3, branch `w4-m10-bake`, section 14.21; v1.58 is job 6f's, v1.59 job 6d's): the converter bakes by default, the dock crane, the three towers and the hangar door are strip tiles, the crane and tower BOBs and `Ctrl+L, W, T` are removed, the crane at x 976 with the nest on its deck (top 123), T2 at x 2168, a lens table (138 / 160 / 142), the tell as a tile swap, the burning penthouse alternates its two flame frames every 7 frames, the 16 x 16 splash is drawn while the skids are wet; baseline, stop rule and predicted frame cost before any code |
| v1.62 | 2026-12-03 | World 4 mission 10: the beams against the approved look (pilot job 6g, branch `w4-m10-beamlook`, section 14.25): crossing beams stay an X (beam A drawn alone where the chains collide, the other chain parked in the line's horizontal blank), a beam leaves through the window's edges instead of piling up against them, the tip fades into the sky over 40 lines, the beam's axis points at its tower's baked lens; the beam to the baked lens built behind `W4_BEAM_LENS` (off) and measured; 14.26 measured: gate a500 69/70, ks31 70/70, aros 69/70, a1200 70/70 (the failures are boot-snapshot stalls), w4people 86 of 87, the lines 86-88 colour fix and the A1200 double-park guard |
| v1.63 | 2026-12-05 | World 4 mission 10: the card's text and its map, the fairness review (pilot job 6e, branch `w4-m10-card`, section 14.27): the placeholders replaced (`NIGHT DOCKS`, `64 HELD IN 4 PENTHOUSES`, `THREE SEARCHLIGHTS AND AN AA NEST`), the strip map drawn with the sea's gaps, the nest, penthouses, towers, pad beds, the home bed and door, the beam prompt `BEAM HAS YOU: MOVE`, the lock's alert sound; decisions for Paul listed |
| v1.64 | 2026-12-05 | World 4 mission 10: the beams to the baked lamps (pilot job 6h, branch `w4-m10-lamps`, section 14.29; job 6e holds v1.63, 14.27 and 14.28): the `W4_BEAM_LENS 1` geometry of 14.25 (A to line 138, B to 160) paid for by a generated, unrolled writer for world 4 (`tools/gen_beamunroll.py` writes `src/beamunroll.s`: no-sort, sort, collision and solo blocks, 8 a loop, one dispatcher a picture; `logicBeamUnrKind` proves when a stretch needs no sort), checked against the C writer every picture (diag 5, `tests/w4lamps.agk`); default on only if the gate is green, limits as Paul allowed (w4people at most 92, w4beams and w4nest at most 94); 14.30 measured: the lamps ON by default (`W4_BEAM_LENS 1`), the kind rule fixed (the hull of the tables), the colour pass in 68000 assembly (`src/beamcolor.s`) and spread over two pictures, the lock 91 pictures in world 4, lines 129-130 parked chains carry the sky; w4people limit 87 -> 88 |
| v1.65 | 2026-12-09 | World 4 mission 10: a landed chopper is not caught by a beam (pilot job `w4-m10-landed`, branch `w4-m10-landed`, section 14.31): `logicLitHit`, the dwell cleared while landed, airborne rules unchanged; measured in 14.31: the shipped geometry never hit a landed chopper (a guard, no golden but the new `w4landed`), gate 74/74 x4, alert 2.8 dB over the rotor's chop peaks |
| v1.66 | 2026-12-13 | World 4 mission 10: the beams against the layers, diagnosis only (job 6i, branch `w4-m10-beamfix2`, section 14.32): the far skyline hides 36-55 % of each beam (COLOR00 spans are the rearmost layer, the beams now start on near lamps below it), the crossing parks beam B for up to about 30 lines, the 6-plane lines drew a hard 16 px core: their one MOVE now carries the 24 px chain's mean colour (`logicBeamNarrowLight`, frame-neutral); new `tools/check_w4layers.py` (red on main with `--min-far 90`) and a light check in `tools/check_w4beams.py`; options (a), (b) for the skyline and the crossing, open question 18 |
| v1.67 | 2026-12-15 | World 4 mission 10: the crossing interleaved (job 6j, branch `w4-m10-beamfix2`, section 14.33; amends 14.25 decision 1, accepted by Paul): in a collision stretch the beams take turns line by line (A on even lines, B on odd; the other where one is parked), so both stay whole; `logicBeamCrossPick`, a second generated collision kind (`BEAM_UNR_CROSSX`), the old loop's parity bit; open question 18 decided (both, (b) first) |
| v1.68 | 2026-12-15 | World 4 mission 10: the skyline lines as PF1 spans measured and stopped (job 6j, section 14.34): +11 A500 points (w4people 99 of 88, dropped frames), pen 2 not free in lines 91-125 (the shot, smoke, boom, hostage use olive); not built on this branch (local measurement branch `w4-m10-beampf1-measure`); 14.33 measured; open question 19 |
| v1.69 | 2026-12-15 | World 4 mission 10: the lens glow (job 6j, branch `w4-m10-lensglow`, section 14.35): the beam's last lines hid behind the lamp housing, so each baked lamp (T0, T2, T1, plain and tell tiles) gets a pen 5-7 bloom drawn on its transparent pixels, the tiles start 3 rows higher (the lens lines do not move), two custom fills `LAMP0`, `LAMP2`; no new colour, no engine code; M10 file +1,192 B (arena 64,070 B: 582 B over the STYLE target, 8,634 B under the cap); the seam margin note for T0's top three rows; 117 goldens, lines 133-160 only |
| v1.70 | 2026-12-18 | World 4 mission 10: the far skyline lowered, no beam crosses it (branch `w4-m10-opt2-art`, section 14.36; open question 19 closed as option 2, variant A): `far_band(..., squash=0.42)` in `w4city.py` squashes the far band about its foot row (first art line 112, was 91), same raw and pens, loop seam unchanged; M10 only (M11 and M12 keep their far rows until converted); no new colour, copper entry or BOB; M10 file 39,224 B raw and arena 64,070 B unchanged, `w4_m10.bin.pk` 17,360 -> 16,232 B; beam pixels hidden by the far city 17.3 % -> 7.9 % (measured on the engine's spans); goldens: game lines 91-126 only on World 4 scenarios |
| v1.71 | 2026-12-18 | World 4 mission 11 and 12 far skyline checked (branch `w4-m11m12-far`, section 14.37): they have no beams (STYLE-world4, `main.c` beams default for mission 0 only), so their far rows stay as drawn (first art line 91; `w4_m11.bin` and `w4_m12.bin` byte-identical); the squash becomes a per-mission table `FAR_SQUASH` in `w4city.py` (m10 0.42, m11 and m12 None) read by the converter and the checkers instead of `FAR_SQUASH_M10` and `key == "m10"`; `check_w4disk.py` holds: a row per mission, no hard-coded consumer, a squash wherever main.c turns beams on, first art line 112 or lower with a squash and 91 without; no art, engine, golden or byte change |
| v1.72 | 2026-12-21 | The hall of fame knows World 4 (branch `w4-hi-victory`, section 14.38): `HI_MISSIONS` 12, `HI_VICTORY` 10 -> 13 (a mission 10 game over was "all done"); `logicReachedText` gives "MSN 10"-"MSN 12" and "ALL"; save format unchanged (no released game depends on a 10 meaning "all done"); +32 B executable; no golden changes (missions 1-9 read as before); numbered 14.38 / v1.72 to follow 14.37 / v1.71 of `w4-m11m12-far` |
| v1.73 | 2026-12-27 | Disk 1 guard and the optimal-parse packer (branch `disk1-guard`, section 14.39): space is quoted in OFS blocks free (575 before, 589 after; 14.3's 357,376 B was image minus files, 77 KB too many); `agk.toml [disk]` min 100 / warn 140 blocks fails or warns the build; the packed files 217,229 -> 209,999 B with the same format and decoder; no game code, golden or pixel change |
| v1.74 | 2026-12-29 | The PAL wrap in a patched list and the lock flash by table (branch `w4-hw-wrapfix`, section 14.40): `w3Mission` checks each haze MOVE's register word (the `$FFDF` WAIT after display line 255 put game lines 212-255 one entry off: world 3 missions 8 and 9 had the old haze in the border and, on AGA, wrong rows in the terrain); `tests/w3wrap.agk` dumps + `tools/check_wrap.py` list check (no checker in the game); `logicFlashColor` is a 16-byte nibble table, bit-identical: the lock picture 302 -> 243 A500 lines; w3load's m8/m9 goldens change below line 211 |
