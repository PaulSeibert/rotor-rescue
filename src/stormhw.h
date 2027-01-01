// ROTOR RESCUE - the M12 storm's hardware half (SPEC 14.42): src/stormhw.c and src/stormcopy.s, linked LAST and built only with W4_STORM
// (CMakeLists.txt; the OFF build has neither, byte for byte the shipped build). main.c calls these from a few hooks under #if W4_STORM.
// (c) 2026 Desert Palms Software. Game by Paul Ross Seibert.
#ifndef STORMHW_H
#define STORMHW_H

#include <stddef.h>
#include <ace/managers/copper.h>
#include <ace/utils/extview.h>
#include <agk/asm.h>
#include "logic.h"

#define STORMHW_SKY 106     // the sky's COLOR00 lines (game lines 24-129: main.c's W3_SKY_LINES)
#define STORMHW_HAZE 126    // the haze's (130-255: W3_HAZE_LINES)
#define STORMHW_PENS 14     // the far and the strip pens, colours 9-15 twice (the MOVEs at lines 87 and 129)

// Where main.c's list writer put things (its own statics, by address): the storm reads them, checks every target's register word
// in the list itself (never a stride past display line 255: SPEC 14.40) and keeps its own offsets
typedef struct {
	const UWORD *pSky[2];        // s_pSkySlot[b]: each sky line's COLOR00 MOVE (an entry index)
	const UWORD *pHaze;          // s_uwHazeSlot: each list's first haze line's COLOR00 MOVE
	const UWORD *pPal[2];        // s_pPalSlot[b]: [0] the far pens' first MOVE, [1] the strip pens'
	const UBYTE *pBeamOn;        // s_pBeamListOn: a beam list has its own colours (no storm there)
	tVPort *const *ppVPort;      // the chopper's colours: (*ppVPort)->pPalette[18..27]
	const UBYTE *pIsAga;
	const ULONG *pFrameVbl;      // s_ulFrameVbl: the picture's start tick (the probe)
} tStormHwIo;

extern UBYTE g_pStormListNew[2];   // main.c's copperUpdate sets it when it writes list b again (a whole list or a mission's colours)
extern UBYTE g_ubStormHwLive;      // a list or the chopper may still hold a flash: the hooks run until both lists and the colours are back
extern UBYTE g_ubStormProbe;       // Ctrl+L, W, K armed the per-picture probe ("AGK pl" lines)

void stormHwList(const tStormHwIo *pIo, tGame *g, tCopCmd *pList, UBYTE ubBfr, UBYTE isGameList);   // after copperUpdate: the back list's flash level
void stormHwPicEnd(const tStormHwIo *pIo, const tGame *g);   // the probe, just before the swap
void stormHwAfterSwap(void);                                 // the strike's thunder, after the swap (ptplayerSfxPlay: 3-16 A500 lines)
void stormHwVbl(const tStormHwIo *pIo, const tGame *g);      // after the vertical blank: colours 18-27 for the list now on screen; the probe's print
void stormHwKey(tGame *g, UBYTE ubKey);                      // Ctrl+L, W, K (0): a tell as soon as the rules allow, and the probe; Ctrl+L, W, Y (1): the mode
enum { STORMHW_RAIN_ON, STORMHW_RAIN_STILL, STORMHW_RAIN_OFF };
UBYTE stormHwRain(void);                                     // the rain: on; shown but not moved (mode 3); off (mode 2): the twins that measure its cost
void stormHwDestroy(void);


#endif
