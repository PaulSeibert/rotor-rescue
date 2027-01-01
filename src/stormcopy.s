; ROTOR RESCUE - the M12 storm flash's copper write (stormHwList in src/stormhw.c, SPEC 14.42). Built only with W4_STORM.
; (c) 2026 Desert Palms Software.
;
; A flash level is the values of the plain list's 232 sky/haze COLOR00 MOVEs (AGA: + their low-nibble MOVEs) and 14 pen MOVEs. Each goes
; to its own place in the list, given as a byte offset from the list's start (made and checked by register word in stormSlots). gcc's
; indexed loop was 32-42 cycles a word (spike-w4-storm); a pointer-table copy 24; this one MOVE.W (a0)+,d1 (8) + MOVE.W (a1)+,0(a2,d1.w)
; (18), eight a DBF pass: about 27 cycles a word with half the table's bytes (the offsets are under 32 KB: AGA's list is 5,360 B).
;
; In:  a0 = const UWORD * (the offsets), a1 = const UWORD * (the values), d1.l = the list, d0.w = count (0 is allowed)
; Out: nothing; d0-d1/a0-a1 trashed (a2 and d2 saved)

		section	.text,code
		xdef	_stormCopyAsm

_stormCopyAsm:
		movem.l	d2/a2,-(sp)
		movea.l	d1,a2
		move.w	d0,d2
		and.w	#7,d2			; the count's odd part first
		lsr.w	#3,d0
		bra.s	.oddt
.odd:		move.w	(a0)+,d1
		move.w	(a1)+,0(a2,d1.w)
.oddt:		dbf	d2,.odd
		bra.s	.t8
.l8:		move.w	(a0)+,d1
		move.w	(a1)+,0(a2,d1.w)
		move.w	(a0)+,d1
		move.w	(a1)+,0(a2,d1.w)
		move.w	(a0)+,d1
		move.w	(a1)+,0(a2,d1.w)
		move.w	(a0)+,d1
		move.w	(a1)+,0(a2,d1.w)
		move.w	(a0)+,d1
		move.w	(a1)+,0(a2,d1.w)
		move.w	(a0)+,d1
		move.w	(a1)+,0(a2,d1.w)
		move.w	(a0)+,d1
		move.w	(a1)+,0(a2,d1.w)
		move.w	(a0)+,d1
		move.w	(a1)+,0(a2,d1.w)
.t8:		dbf	d0,.l8
		movem.l	(sp)+,d2/a2
		rts
