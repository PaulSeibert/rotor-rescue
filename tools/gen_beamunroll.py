#!/usr/bin/env python3
"""Writes src/beamunroll.s: world 4's generated, unrolled beam writer (SPEC 14.29).

The loops of src/beamwrite.s spend most of a beam line on loop work: the offset read (or the stride add), per beam a copy, a swap and an add.l (the 16.16 walk), the
sort, the dbra. With the beams down to the baked lamps (W4_BEAM_LENS) there are 81 more chain lines a picture, all in the 6-plane lines where the bus is full and every
memory access counts, so world 4's writer is generated here: each kind of beam line is a BLOCK of straight-line code, UNROLL blocks make a loop with a Duff entry (a
stretch of n lines starts at block (UNROLL - n % UNROLL) % UNROLL and makes (n + UNROLL - 1) / UNROLL passes), and one dispatcher, beamUnrAsm, loads the walks once a
picture and runs the picture's list of stretches (tBeamSeg, made by main.c).

Registers through all the stretches of a picture:
  d0 / d1 / d2 / a3   beam A's walk: the centre's fraction (16 bits), its cell (16 bits), the step's whole cells, the step's fraction; the engine's 16.16 walk
                      (logicBeamAcc0 / logicBeamAccStep) in two words: add.w of the fractions, then addx.w of the cells, is the add.l bit for bit
  d3 / d4 / d5 / a4   beam B's
  d6, d7              scratch; d7 is the parked byte in a CROSS stretch
  a0                  the WAIT's HP byte of the line's first chain (its second chain's is a6 bytes on)
  a1                  the next stretch
  a2                  the stretch's start table, biased to cell 0
  a5                  the stretch's stride: bytes from a line's first chain to the next line's
  a6                  bytes from a line's first chain to its second (20: five entries; 12: world 4's three in the 6-plane lines)
  (sp)                passes left; 2(sp) the walks exchanged; 4(sp) / 5(sp) the kinds of the two table classes

Kinds (the order of BEAM_UNR_* in src/logic.h):
  AB     A's byte in the first chain, B's in the second: no sort (logicBeamUnrKind proved the order for the stretch), straight from the table to the list.
         BA is AB with the walks exchanged (four EXGs, once, by the dispatcher)
  SORT   the plain rule of beamPairAsm: the smaller byte first
  CROSS  the collision rule of beamCrossAsm (SPEC 14.25, 14.33): the first chain parked (d7), the second the beams in turns: A's byte in the even blocks, B's in
         the odd ones, the other's where that one's is parked; CROSSX the other way round (main.c picks by the stretch's first line and Duff entry)
  SOLOB  beam B alone (the lines under A's lamp)

    python3 tools/gen_beamunroll.py            writes src/beamunroll.s
    python3 tools/gen_beamunroll.py --check    exit 1 if src/beamunroll.s is not what this script writes
"""
import os
import sys

UNROLL = 8
HIDE_HP = 0x01   # BEAM_HIDE_HP (src/logic.h)
KINDS = ["AB", "BA", "SORT", "CROSS", "SOLOB", "CROSSX"]   # BEAM_UNR_AB .. BEAM_UNR_CROSSX
CODE_KINDS = ["AB", "SORT", "CROSS", "SOLOB", "CROSSX"]    # (BA runs AB's code)

STEP_A = ["\t\tadd.w\ta3,d0", "\t\taddx.w\td2,d1"]
STEP_B = ["\t\tadd.w\ta4,d3", "\t\taddx.w\td5,d4"]
NEXT = ["\t\tadda.w\ta5,a0"]


def block(kind, k):
    lab = "beamUnr%s_s%d" % (kind, k)
    if kind == "AB":
        return ["\t\tmove.b\t(a2,d1.w),(a0)", "\t\tmove.b\t(a2,d4.w),(a0,a6.w)"] + STEP_A + STEP_B + NEXT
    if kind == "SORT":
        return ["\t\tmove.b\t(a2,d1.w),d6", "\t\tmove.b\t(a2,d4.w),d7", "\t\tcmp.b\td6,d7", "\t\tbcc.s\t%s" % lab, "\t\texg\td6,d7",
                "%s:\tmove.b\td6,(a0)" % lab, "\t\tmove.b\td7,(a0,a6.w)"] + STEP_A + STEP_B + NEXT
    if kind in ("CROSS", "CROSSX"):   # (SPEC 14.33: the beams take turns; CROSS draws A in its even blocks, CROSSX in its odd ones)
        mine, other = ("d1", "d4") if (k & 1) == (kind == "CROSSX") else ("d4", "d1")
        return ["\t\tmove.b\t(a2,%s.w),d6" % mine, "\t\tcmpi.b\t#$%02X,d6" % HIDE_HP, "\t\tbne.s\t%s" % lab, "\t\tmove.b\t(a2,%s.w),d6" % other,
                "%s:\tmove.b\td7,(a0)" % lab, "\t\tmove.b\td6,(a0,a6.w)"] + STEP_A + STEP_B + NEXT
    if kind == "SOLOB":
        return ["\t\tmove.b\t(a2,d4.w),(a0)"] + STEP_B + NEXT
    raise ValueError(kind)


DISPATCH = r"""
; ---- the dispatcher ----
; In:  a0 = tBeamUnr (main.c): LONG accA, stepA, accB, stepB (16.16 cells, at the first beam line); UBYTE the kinds of the park and clamp table classes;
;      const tBeamSeg *: the stretches, in line order, ended by a null pointer
; tBeamSeg (18 bytes): UBYTE *pAt (the first line's WAIT HP byte), const UBYTE *pTab (biased), UWORD stride, group, passes; UBYTE the first block (0-7),
;      the kind (BEAM_UNR_*, or $80 / $81: the park / clamp class's kind from the header); UWORD the parked byte (CROSS)
; The walks run on from one stretch to the next (the stretches are consecutive lines); a SOLOB stretch moves B's alone.
		section	.text,code
		xdef	_beamUnrAsm
_beamUnrAsm:
		movem.l	d2-d7/a2-a6,-(sp)
		movea.l	a0,a1
		move.l	(a1)+,d1		; A's walk: the fraction in d0, the cell in d1
		move.w	d1,d0
		swap	d1
		move.l	(a1)+,d2		; A's step: the fraction in a3, the whole cells in d2
		movea.w	d2,a3
		swap	d2
		move.l	(a1)+,d4		; B's
		move.w	d4,d3
		swap	d4
		move.l	(a1)+,d5
		movea.w	d5,a4
		swap	d5
		move.w	(a1)+,-(sp)		; 4(sp) / 5(sp): the park and clamp classes' kinds
		movea.l	(a1),a1			; the stretches
		clr.w	-(sp)			; 2(sp): the walks are exchanged (a BA stretch)
		subq.l	#2,sp			; (sp): passes left
beamUnrNext:
		move.l	(a1)+,d6		; the first line's byte (0: done)
		beq.w	.done
		movea.l	d6,a0
		movea.l	(a1)+,a2
		movea.w	(a1)+,a5
		movea.w	(a1)+,a6
		move.w	(a1)+,(sp)
		moveq	#0,d6
		move.b	(a1)+,d6		; the first block
		moveq	#0,d7			; (the kind indexes the table as a word)
		move.b	(a1)+,d7		; the kind
		bpl.s	.kind
		btst	#0,d7
		bne.s	.clamp
		move.b	4(sp),d7
		bra.s	.kind
.clamp:		move.b	5(sp),d7
.kind:		cmpi.b	#BEAM_UNR_BA,d7
		bne.s	.notba
		moveq	#BEAM_UNR_AB,d7		; (BA: AB's code with the walks exchanged)
		tst.w	2(sp)
		bne.s	.go
		not.w	2(sp)
		bra.s	.swap
.notba:		tst.w	2(sp)
		beq.s	.go
		clr.w	2(sp)
.swap:		exg	d0,d3
		exg	d1,d4
		exg	d2,d5
		exg	a3,a4
.go:		lsl.w	#3,d7
		add.w	d6,d7
		add.w	d7,d7
		add.w	d7,d7			; (kind * UNROLL + block) * 4
		move.l	.tab(pc,d7.w),-(sp)
		move.w	(a1)+,d7		; the parked byte
		rts				; (into the stretch's first block: the stretch ends with a jump to beamUnrNext)
.tab:
"""

DONE = r"""
.done:		addq.l	#6,sp
		movem.l	(sp)+,d2-d7/a2-a6
		rts
"""


def generate():
    out = ["; GENERATED by tools/gen_beamunroll.py: do not edit (SPEC 14.29). Change the script, run it, commit both; `--check` compares.",
           "; ROTOR RESCUE - world 4's unrolled searchlight beam writer: %d kinds of beam line, %d blocks a loop (the registers and kinds: the script's docstring)."
           % (len(KINDS), UNROLL),
           "; (c) 2026 Desert Palms Software.",
           "",
           "BEAM_UNROLL\tequ\t%d" % UNROLL,
           "HIDE_HP\t\tequ\t$%02X" % HIDE_HP]
    for i, k in enumerate(KINDS):
        out.append("BEAM_UNR_%s\tequ\t%d" % (k, i))
    out += DISPATCH.strip("\n").split("\n")
    for kind in KINDS:
        code = "AB" if kind == "BA" else kind
        out.append("\t\tdc.l\t" + ",".join("beamUnr%s_e%d" % (code, k) for k in range(UNROLL)) + "\t; " + kind)
    out += DONE.strip("\n").split("\n")
    out.append("")
    for kind in CODE_KINDS:
        out.append("; %s" % kind)
        out.append("beamUnr%s:" % kind)
        for k in range(UNROLL):
            out.append("beamUnr%s_e%d:" % (kind, k))
            out += block(kind, k)
        out.append("\t\tsubq.w\t#1,(sp)")
        out.append("\t\tbne.w\tbeamUnr%s" % kind)
        out.append("\t\tbra.w\tbeamUnrNext")
        out.append("")
    return "\n".join(out)


def main(argv):
    root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    path = os.path.join(root, "src", "beamunroll.s")
    text = generate()
    if "--check" in argv:
        cur = open(path, encoding="utf8").read() if os.path.exists(path) else ""
        if cur != text:
            print("src/beamunroll.s is not what tools/gen_beamunroll.py writes: run it")
            return 1
        print("src/beamunroll.s ok")
        return 0
    with open(path, "w", encoding="utf8", newline="\n") as f:
        f.write(text)
    print("wrote %s (%d kinds, %d blocks a loop)" % (path, len(KINDS), UNROLL))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
