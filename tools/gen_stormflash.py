#!/usr/bin/env python3
"""SPEC 14.42: writes the storm flash's scenarios (tests/storm/w4flash*.agk, w4cost*.agk) from one template, so that their ticks are the same.

    python3 tools/gen_stormflash.py [--check]

The mode (Ctrl+L, W, Y, pressed 0-3 times at the same ticks in every file): 0 the storm as built; 1 the flash off; 2 the flash and the
rain off; 3 the flash off and the rain shown but not moved.
  w4flash.agk, w4flash1.agk, w4flash2.agk   modes 0, 1, 2 with chip RAM saved at 10 moments of two strikes (normal, then reduced) and
                 4 pictures, the same saves in all three (a save costs game frames: twins must save alike). tools/check_storm.py compares
                 w4flash's lists and pictures with w4flash1's, and its rain with w4flash2's.
  w4cost.agk, w4cost1.agk, w4cost2.agk, w4cost3.agk   modes 0-3 with no saves and no pictures: tools/storm_pl.py takes the flash's cost
                 per picture (w4cost - w4cost1), the rain's (w4cost1 - w4cost2), and of it the DMA's (w4cost3 - w4cost2).
Every run arms the per-picture probe (Ctrl+L, W, K: "AGK pl" lines, raster lines from a picture's start to its swap) before the first
strike. --check: exit 1 if the files on disk are not what this writes.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'tests', 'storm')

CTRL_L = 'key 0x63\nkey 0x28\nwait 5\n'
MODES = ('the storm as built', 'the flash off', 'the flash and the rain off', 'the flash off, the rain shown but not moved')


def moment(name, saves, shot=False):
    t = ''
    if saves:
        t += f'regs {name}r copper\ndump-mem {name}m 0 0x200000\n'
        if shot:
            t += f'screenshot {name}\n'
    return t


def scenario(mode, saves):
    what = 'w4flash' if saves else 'w4cost'
    t = (f'# The M12 storm (SPEC 14.42), mode {mode}: {MODES[mode]}. One of the twins {what}*.agk with the same ticks, written by\n'
         '# tools/gen_stormflash.py (edit that, not this). NEEDS THE STORM COMPILED IN: agk build -D W4_STORM=ON, then\n'
         f'# agk run -f tests/storm/{what}{mode or ""}.agk -p PROFILE (the default build has no storm; agk build -D W4_STORM=OFF after).\n'
         '# Ctrl+L, W, H: World 4\'s plain level; Ctrl+L, G ghost (the strikes only show); Ctrl+L, I the storm on; Ctrl+L, W, Y the mode; Ctrl+L,\n'
         '# W, K a tell as soon as the rules allow, and the per-picture probe; the strike, its 8 flash pictures and the put-back; Ctrl+L, U the\n'
         '# reduced flash and a second strike; then flying in the rain. tools/check_storm.py and tools/storm_pl.py read the results. No goldens.\n'
         'wait-serial "AGK t0" 1000\n' + CTRL_L + 'key 0x11\nwait 5\nkey 0x25\n'
         'wait-serial "AGK world 4 loaded" 525\nwait 60\npress fire 2\nwait 100\n'
         + CTRL_L + 'key 0x24\nwait 5\npress up 40\nwait 20\n'
         + CTRL_L + 'key 0x17\nwait-serial "storm=1" 60\nwait 40\n')
    for k in range(3):   # (vAmiga holds a key 25 frames: a sequence 30 frames after the last, or its Ctrl+L is not a new press)
        t += CTRL_L + 'key 0x11\nwait 5\n' + ('key 0x15\n' if k < mode else '') + 'wait 30\n'
    t += moment('b0', saves, shot=True)
    t += CTRL_L + 'key 0x11\nwait 5\nkey 0x27\nwait-serial "AGK storm strike" 200\n'
    at = 0
    for n in (0, 1, 2, 7, 8, 9, 12):   # (a moment a picture after the strike's, then on: one list holds picture n's level, the other n + 1's)
        if n > at:
            t += f'wait {n - at}\n'
            at = n
        t += moment(f's{n}', saves, shot=n in (1, 12))
    t += 'wait 30\n' + CTRL_L + 'key 0x16\nwait-serial "storm reduced=1" 60\nwait 30\n'
    t += CTRL_L + 'key 0x11\nwait 5\nkey 0x27\nwait-serial "AGK storm strike" 200\n'
    t += 'wait 2\n' + moment('r2', saves, shot=True) + 'wait 10\n' + moment('r12', saves)
    t += 'press right 120\nwait 30\npress left 140\nwait 30\npress right 100\nwait 80\n'
    t += ('expect-serial "AGK storm slots list=0 words=\\d+ skip=1 bad=0"\n'
          'expect-serial "AGK storm slots list=1 words=\\d+ skip=1 bad=0"\n'
          'expect-serial "AGK storm tables reduced=0[\\s\\S]*AGK storm tables reduced=1"\n')
    t += f'expect-serial "AGK storm hw mode={mode}"\n' if mode else 'expect-no-serial "storm hw mode"\n'
    t += ('expect-serial "AGK storm thunder ch=3[\\s\\S]*AGK storm strike[\\s\\S]*AGK storm thunder ch=3[\\s\\S]*AGK storm strike"\n'
          'expect-no-serial "ERR"\n'
          'expect-no-serial "chopper lost"\n'
          'expect-max-load 94\n')
    if not saves:
        t += 'expect-no-dropped-frames\n'
    return t


def files():
    for saves in (1, 0):
        for mode in ((0, 1, 2) if saves else (0, 1, 2, 3)):
            yield ('w4flash' if saves else 'w4cost') + (str(mode) if mode else '') + '.agk', scenario(mode, saves)


def main(argv):
    check = '--check' in argv
    bad = 0
    for name, t in files():
        p = os.path.join(OUT, name)
        if check:
            if not os.path.exists(p) or open(p).read() != t:
                print(f'gen_stormflash: {name} is not what the generator writes')
                bad += 1
        else:
            open(p, 'w').write(t)
            print('wrote', os.path.relpath(p))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
