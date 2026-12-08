; ROTOR RESCUE - world 4's beam colour pass in 68000 assembly (beamColorsW4 in main.c, SPEC 14.30).
; (c) 2026 Desert Palms Software.
;
; When the beams' colours change (the lock, its release, a beam hiding or showing) every chain of a list gets its colours again: the
; values of its MOVEs (word 2k + 1 of entry k). gcc's loop spent about 125 cycles a chain on the address (offset read, a long
; index, two LEAs); here a line's offset is read once and both chains of a pair line are written from it, d8(a0,d2.w).
; With the beams to the lamps the full pass at the lock was the picture that dropped a frame (w4lock, w4beams: 101-102 % on the A500).
;
; In:  a0 = tBeamCol (main.c, offsets below; checked there by _Static_assert); BC_COUNT > 0
;      BC_LIST is the list, biased by the caller to the chain written (+20 bytes: a wide line's second chain; +12: a narrow line's)
; Wide lines (5 entries: halo, core, halo, the line's own): halo at byte 6, core at 10, halo at 14; the second chain 20 bytes on.
; Narrow lines (world 4's 6-plane lines, 3 entries: core, the line's own): core at byte 6; the second chain 12 bytes on.
; Out: nothing; d0-d1/a0-a1 trashed (the C caller saves the rest: we save what we use)

BC_LIST		equ	0		; UBYTE *: the copper list (chip), biased to the chain
BC_OFF		equ	4		; const UWORD *: per line, the byte offset of its first chain (from the first line written)
BC_H0		equ	8		; const UWORD *: the halo colour per line (from the first line written)
BC_C0		equ	12		; the core
BC_H1		equ	16		; the second chain's halo (the 2 forms only)
BC_C1		equ	20		; ...and core
BC_COUNT	equ	24		; UWORD: lines

		section	.text,code
		xdef	_beamColWideAsm
		xdef	_beamColWide2Asm
		xdef	_beamColNarrowAsm
		xdef	_beamColNarrow2Asm

; one wide chain a line: halo, core, halo
_beamColWideAsm:
		movem.l	d2/d7/a2-a3,-(sp)
		movea.l	BC_OFF(a0),a1
		movea.l	BC_H0(a0),a2
		movea.l	BC_C0(a0),a3
		move.w	BC_COUNT(a0),d7
		movea.l	BC_LIST(a0),a0
		subq.w	#1,d7
.loop:		move.w	(a1)+,d2
		move.w	(a2)+,d0
		move.w	(a3)+,d1
		move.w	d0,6(a0,d2.w)
		move.w	d1,10(a0,d2.w)
		move.w	d0,14(a0,d2.w)
		dbra	d7,.loop
		movem.l	(sp)+,d2/d7/a2-a3
		rts

; both wide chains of a pair line: the first's colours, then the second's, from one offset read
_beamColWide2Asm:
		movem.l	d2/d7/a2-a5,-(sp)
		movea.l	BC_OFF(a0),a1
		movea.l	BC_H0(a0),a2
		movea.l	BC_C0(a0),a3
		movea.l	BC_H1(a0),a4
		movea.l	BC_C1(a0),a5
		move.w	BC_COUNT(a0),d7
		movea.l	BC_LIST(a0),a0
		subq.w	#1,d7
.loop:		move.w	(a1)+,d2
		move.w	(a2)+,d0
		move.w	(a3)+,d1
		move.w	d0,6(a0,d2.w)
		move.w	d1,10(a0,d2.w)
		move.w	d0,14(a0,d2.w)
		move.w	(a4)+,d0
		move.w	(a5)+,d1
		move.w	d0,26(a0,d2.w)
		move.w	d1,30(a0,d2.w)
		move.w	d0,34(a0,d2.w)
		dbra	d7,.loop
		movem.l	(sp)+,d2/d7/a2-a5
		rts

; one narrow chain a line: the core
_beamColNarrowAsm:
		movem.l	d2/d7/a2-a3,-(sp)
		movea.l	BC_OFF(a0),a1
		movea.l	BC_C0(a0),a3
		move.w	BC_COUNT(a0),d7
		movea.l	BC_LIST(a0),a0
		subq.w	#1,d7
.loop:		move.w	(a1)+,d2
		move.w	(a3)+,6(a0,d2.w)
		dbra	d7,.loop
		movem.l	(sp)+,d2/d7/a2-a3
		rts

; both narrow chains of a pair line
_beamColNarrow2Asm:
		movem.l	d2/d7/a2-a5,-(sp)
		movea.l	BC_OFF(a0),a1
		movea.l	BC_C0(a0),a3
		movea.l	BC_C1(a0),a5
		move.w	BC_COUNT(a0),d7
		movea.l	BC_LIST(a0),a0
		subq.w	#1,d7
.loop:		move.w	(a1)+,d2
		move.w	(a3)+,6(a0,d2.w)
		move.w	(a5)+,18(a0,d2.w)
		dbra	d7,.loop
		movem.l	(sp)+,d2/d7/a2-a5
		rts
