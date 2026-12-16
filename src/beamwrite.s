; ROTOR RESCUE - the searchlight beams' per-picture copper writes in 68000 assembly (beamWriteChain in main.c;
; its C version is beside it, beamWriteChainC, and the game checks one against the other: Ctrl+L, C, C).
; (c) 2026 Desert Palms Software.
;
; A beam is a CHAIN in the copper list: a WAIT, then four MOVEs of COLOR00 (halo, core, halo, the line's own colour). Each
; picture only the WAIT's horizontal byte changes: the byte at offset 1 of the chain's first word (the vertical byte is the
; line's and stays). The byte comes from a table indexed by the beam's centre cell (4 px): the clamps that keep the chain
; inside the window and before the line's plane switch are in the table (logicBeamStartTab in logic.c), so the loop has none.
; The centre cell walks down the beam as a 16.16 number: one add and a swap a line.
;
; This runs in the 6-plane lines from slow RAM, where the bus is full: the loop is written for the fewest instruction
; words, not for the fewest cycles (the C version of the spike cost about 0.5 frame-load points a beam line).
;
; In:  a0 = tBeamRun (main.c, offsets below; checked there by _Static_assert)
; Out: its accA, accB (the next line's), nothing else
; beamPairAsm: two beams on these lines; the one that is further left goes first (min / max a line: a crossing needs no state)
; beamSoloAsm: beam A alone
; beamCrossAsm: world 4's pair lines where the two chains collide (SPEC 14.25, 14.33): the first chain is parked in the line's blank (HIDE_HP), the second draws
;   the beams in turns, A on even lines and B on odd ones (bit 8 of BR_PARK: the first line is odd), the other where that one's own byte is parked

BR_LIST		equ	0		; UBYTE *: the copper list (chip)
BR_OFF		equ	4		; const UWORD *: per line, the byte offset of its first chain in the list
BR_TAB		equ	8		; const UBYTE *: the start table, already biased: entry for cell 0
BR_ACCA		equ	12		; LONG: beam A's centre cell, 16.16
BR_STEPA	equ	16
BR_ACCB		equ	20
BR_STEPB	equ	24
BR_COUNT	equ	28		; UWORD: lines
BR_GROUP	equ	30		; UWORD: bytes from a line's first chain to its second (20: 5 entries; 12: world 4's 3 in the 6-plane lines, SPEC 14.19)
BR_STRIDE	equ	32		; UWORD: beamPairStrideAsm only: bytes from a line's first chain to the next line's (SPEC 14.25)
BR_PARK		equ	34		; UWORD: beamCrossAsm only: the first chain's WAIT byte (HIDE_HP, or the left border's on lines 86-88); bit 8: the first line is B's turn

		section	.text,code
		xdef	_beamPairAsm
		xdef	_beamSoloAsm
		xdef	_beamCrossAsm
		xdef	_beamPairStrideAsm

HIDE_HP		equ	$01		; BEAM_HIDE_HP (logic.h): a WAIT byte already passed when the copper meets it

_beamPairAsm:
		movem.l	d2-d7/a2-a4,-(sp)
		movea.l	a0,a3
		movea.w	BR_GROUP(a3),a4
		movea.l	BR_LIST(a3),a0
		movea.l	BR_OFF(a3),a1
		movea.l	BR_TAB(a3),a2
		move.l	BR_ACCA(a3),d0
		move.l	BR_STEPA(a3),d1
		move.l	BR_ACCB(a3),d2
		move.l	BR_STEPB(a3),d3
		move.w	BR_COUNT(a3),d7
		subq.w	#1,d7
		bmi.s	.pdone
.ploop:		move.w	(a1)+,d4		; the line's chain
		move.l	d0,d5
		swap	d5
		move.b	(a2,d5.w),d5		; beam A's start byte
		move.l	d2,d6
		swap	d6
		move.b	(a2,d6.w),d6		; beam B's
		cmp.b	d5,d6
		bcc.s	.pord			; B is not left of A
		exg	d5,d6
.pord:		move.b	d5,1(a0,d4.w)		; the leftmost chain's WAIT byte
		add.w	a4,d4			; the second chain
		move.b	d6,1(a0,d4.w)
		add.l	d1,d0
		add.l	d3,d2
		dbra	d7,.ploop
.pdone:		move.l	d0,BR_ACCA(a3)
		move.l	d2,BR_ACCB(a3)
		movem.l	(sp)+,d2-d7/a2-a4
		rts

_beamSoloAsm:
		movem.l	d2-d7/a2-a3,-(sp)
		movea.l	a0,a3
		movea.l	BR_LIST(a3),a0
		movea.l	BR_OFF(a3),a1
		movea.l	BR_TAB(a3),a2
		move.l	BR_ACCA(a3),d0
		move.l	BR_STEPA(a3),d1
		move.w	BR_COUNT(a3),d7
		subq.w	#1,d7
		bmi.s	.sdone
.sloop:		move.w	(a1)+,d4
		move.l	d0,d5
		swap	d5
		move.b	(a2,d5.w),d5
		move.b	d5,1(a0,d4.w)
		add.l	d1,d0
		dbra	d7,.sloop
.sdone:		move.l	d0,BR_ACCA(a3)
		movem.l	(sp)+,d2-d7/a2-a3
		rts

_beamCrossAsm:
		movem.l	d2-d7/a2-a4,-(sp)
		movea.l	a0,a3
		movea.w	BR_GROUP(a3),a4
		movea.l	BR_LIST(a3),a0
		movea.l	BR_OFF(a3),a1
		movea.l	BR_TAB(a3),a2
		move.l	BR_ACCA(a3),d0
		move.l	BR_STEPA(a3),d1
		move.l	BR_ACCB(a3),d2
		move.l	BR_STEPB(a3),d3
		move.w	BR_COUNT(a3),d7
		move.w	BR_PARK(a3),d6		; the first chain's byte
		subq.w	#1,d7
		bmi.s	.cdone
.cloop:		move.w	(a1)+,d4		; the line's chain
		btst	#8,d6
		bne.s	.cturnb
		move.l	d0,d5
		swap	d5
		move.b	(a2,d5.w),d5		; beam A's start byte
		cmpi.b	#HIDE_HP,d5
		bne.s	.cown
		move.l	d2,d5			; (A is parked there: B)
		bra.s	.cother
.cturnb:	move.l	d2,d5			; (B's turn, SPEC 14.33)
		swap	d5
		move.b	(a2,d5.w),d5
		cmpi.b	#HIDE_HP,d5
		bne.s	.cown
		move.l	d0,d5			; (B is parked there: A)
.cother:	swap	d5
		move.b	(a2,d5.w),d5
.cown:		eori.w	#$100,d6		; (the next line is the other beam's turn)
		move.b	d6,1(a0,d4.w)		; the first chain: in the blank (or the left border)
		add.w	a4,d4
		move.b	d5,1(a0,d4.w)
		add.l	d1,d0
		add.l	d3,d2
		dbra	d7,.cloop
.cdone:		move.l	d0,BR_ACCA(a3)
		move.l	d2,BR_ACCB(a3)
		movem.l	(sp)+,d2-d7/a2-a4
		rts

; beamPairStrideAsm: beamPairAsm for a run whose lines' chains are BR_STRIDE bytes apart (world 4, SPEC 14.25): the first line's offset is read once, then a0
; walks the list (no offset read and no index add a line: fewer bus accesses in the 6-plane lines)
_beamPairStrideAsm:
		movem.l	d2-d7/a2-a5,-(sp)
		movea.l	a0,a3
		movea.w	BR_GROUP(a3),a4
		movea.w	BR_STRIDE(a3),a5
		movea.l	BR_LIST(a3),a0
		movea.l	BR_OFF(a3),a1
		adda.w	(a1),a0
		addq.l	#1,a0			; (the WAIT's HP byte)
		movea.l	BR_TAB(a3),a2
		move.l	BR_ACCA(a3),d0
		move.l	BR_STEPA(a3),d1
		move.l	BR_ACCB(a3),d2
		move.l	BR_STEPB(a3),d3
		move.w	BR_COUNT(a3),d7
		subq.w	#1,d7
		bmi.s	.tdone
.tloop:		move.l	d0,d5
		swap	d5
		move.b	(a2,d5.w),d5		; beam A's start byte
		move.l	d2,d6
		swap	d6
		move.b	(a2,d6.w),d6		; beam B's
		cmp.b	d5,d6
		bcc.s	.tord
		exg	d5,d6
.tord:		move.b	d5,(a0)			; the leftmost chain's WAIT byte
		move.b	d6,(a0,a4.w)		; the second chain's
		adda.w	a5,a0
		add.l	d1,d0
		add.l	d3,d2
		dbra	d7,.tloop
.tdone:		move.l	d0,BR_ACCA(a3)
		move.l	d2,BR_ACCB(a3)
		movem.l	(sp)+,d2-d7/a2-a5
		rts
