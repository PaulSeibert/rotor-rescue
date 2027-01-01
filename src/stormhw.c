// ROTOR RESCUE - the M12 storm's hardware half (SPEC 14.42): the flash's copper write, the chopper's colours, the thunder, the probe.
// (c) 2026 Desert Palms Software. Game by Paul Ross Seibert.
//
// Built only with W4_STORM and linked LAST (CMakeLists.txt): code placed before main.o moved a500-ks31's frame loads (SPEC 14.41).
//
// The flash changes no copper entry (OCS 631 of 661, AGA 1,333 of 1,340 as before): it rewrites the VALUES of the plain list's 232 sky and
// haze COLOR00 MOVEs (AGA: their high and low-nibble MOVEs) and its 14 pen MOVEs, in the back list only, from a level table made when the
// storm starts (8 levels: one a flash picture, logicStormFlashF; level 0 is the list's own colours, read from it). Each picture writes the
// back list whole (src/stormcopy.s, 16-bit offsets: about 26 cycles a word), so a list on screen is always one level, never half of one,
// and the last two pictures of a flash put both lists back. Every target is found by main.c's slots and then CHECKED by its register word in
// the list (the haze past display line 255 is one entry later: SPEC 14.40); a list that fails is never written ("AGK ERR storm slot").
// The chopper's colours 18-27 follow the list on screen, CPU writes after the vertical blank from a table (at most 55 % toward white:
// STORM_CHOP_CAP); colour 17, the outline, is never written.

#include "logic.h"

#if W4_STORM

#include <ace/managers/memory.h>
#include <ace/managers/ptplayer.h>
#include <ace/managers/system.h>
#include <ace/managers/timer.h>
#include <ace/utils/custom.h>
#include <agk/asm.h>
#include <agk/debug.h>
#include <agk/perf.h>
#include "stormhw.h"

#define COLD __attribute__((noinline, optimize("Os")))
#define REG_C00 0x180
#define REG_BPLCON3 0x106
#define REG_C09 0x192
#define STORM_LEVELS (STORM_FLASH_PICS + 1)        // level 0 (the list's own colours) and one a flash picture
#define STORM_N_OCS (STORMHW_SKY + STORMHW_HAZE + STORMHW_PENS)               // 246 words a level
#define STORM_N_AGA (2 * (STORMHW_SKY + STORMHW_HAZE) + STORMHW_PENS)         // 478
#define STORM_CHOP_FIRST 18                         // colours 18-27 (17, the outline, never)
#define STORM_CHOP_N 10
#define STORM_THUNDER_BYTES 8000                    // a stand-in: 1 s at 8 kHz, made here (no thunder sample yet: ruling 7's art and sound job)
#define HELD_UNKNOWN 0xFF                           // the list's slots and colours not read yet
#define HELD_BAD 0xFE                               // its slots failed the register check: never written

UBYTE g_pStormListNew[2];
UBYTE g_ubStormHwLive;
UBYTE g_ubStormProbe;

void stormCopyAsm(AGK_REG(const UWORD *pOff, "a0"), AGK_REG(const UWORD *pVal, "a1"), AGK_REG(UBYTE *pList, "d1"), AGK_REG(UWORD uwN, "d0"));   // (src/stormcopy.s)

static UWORD s_uwN;                  // words a level
static UWORD *s_pOff[2];             // per list: each value word's byte offset from the list's start
static UWORD *s_pLvl;                // STORM_LEVELS x s_uwN
static UWORD s_pChop[STORM_LEVELS][STORM_CHOP_N];
static UBYTE s_pHeld[2] = {HELD_UNKNOWN, HELD_UNKNOWN};   // the level each list holds
static UBYTE s_ubTabs;               // 0: no tables; else 1 + the reduced setting they were made for
static UBYTE s_ubNext, s_ubChopLvl;  // the level of the list going on screen at this swap; the chopper's colours' level
static UBYTE s_ubMode;               // Ctrl+L, W, Y: 0 the storm; 1 no flash (the twin of the flash's cost); 2 no flash and no rain (the rain's);
                                     // 3 no flash, the rain shown but not moved (its DMA without its CPU update)
static UBYTE s_ubDead;               // no RAM: nothing more
static BYTE *s_pThunder;
static tPtplayerSfx s_sThunder;
static UWORD s_pPL[16];              // the probe: raster lines from the picture's start to its swap, 16 pictures a print
static UBYTE s_ubPLn, s_ubPLOut;
static UWORD s_uwPLFrame;
static ULONG s_ulStrikeFrame;
static UBYTE s_ubStrikeOut;

static inline UWORD regOf(const tCopCmd *pList, UWORD i) { return (UWORD)(pList[i].ulCode >> 16); }

// Every target: the sky's per-line slot, the haze's (from its first line, one entry later once past line 255), the pens'; each one's
// register word checked in the list. 0 (and the list marked bad) if one does not match
COLD static UBYTE stormSlots(const tStormHwIo *pIo, const tCopCmd *pList, UBYTE ubBfr) {
	const UBYTE isAga = *pIo->pIsAga;
	UWORD *pO = s_pOff[ubBfr];
	UWORD n = 0, uwBad = 0, uwSkip = 0;
	for(UBYTE y = 0; y < STORMHW_SKY; ++y) {
		UWORD i = pIo->pSky[ubBfr][y];
		if(regOf(pList, i) != REG_C00 || (isAga && (regOf(pList, i + 1) != REG_BPLCON3 || regOf(pList, i + 2) != REG_C00))) ++uwBad;
		pO[n++] = (UWORD)(4 * i + 2);
		if(isAga) pO[n++] = (UWORD)(4 * i + 10);
	}
	UWORD i = pIo->pHaze[ubBfr];
	for(UBYTE j = 0; j < STORMHW_HAZE; ++j, i = (UWORD)(i + (isAga ? 5 : 2))) {
		UBYTE k = 0;
		while(k < 2 && regOf(pList, i) != REG_C00) { ++i; ++k; }   // (the $FFDF WAIT: once; anything else is a bad list)
		uwSkip = (UWORD)(uwSkip + k);
		if(regOf(pList, i) != REG_C00 || (isAga && (regOf(pList, i + 1) != REG_BPLCON3 || regOf(pList, i + 2) != REG_C00))) ++uwBad;
		pO[n++] = (UWORD)(4 * i + 2);
		if(isAga) pO[n++] = (UWORD)(4 * i + 10);
	}
	for(UBYTE p = 0; p < 2; ++p) {
		UWORD i0 = pIo->pPal[ubBfr][p];
		for(UBYTE k = 0; k < 7; ++k) {
			if(regOf(pList, (UWORD)(i0 + k)) != REG_C09 + 2 * k) ++uwBad;
			pO[n++] = (UWORD)(4 * (i0 + k) + 2);
		}
	}
	if(uwSkip != 1) ++uwBad;   // (exactly one: the PAL wrap's WAIT falls in the haze, game line 211)
	agkState("storm slots list", ubBfr);
	agkState("words", n);
	agkState("skip", uwSkip);
	agkState("bad", uwBad);
	agkEnd();
	if(uwBad) agkPrint("AGK ERR storm slot\n");
	return (UBYTE)(!uwBad && n == s_uwN);
}

// The 8 flash levels from level 0 (the sky and haze as pairs on AGA, the pens as 12-bit colours) and the chopper's
COLD static void stormTables(tGame *g, const tStormHwIo *pIo) {
	const UBYTE isAga = *pIo->pIsAga;
	const UWORD uwSkyHaze = (UWORD)(isAga ? 2 * (STORMHW_SKY + STORMHW_HAZE) : STORMHW_SKY + STORMHW_HAZE);
	const UWORD *pPal = (*pIo->ppVPort)->pPalette + STORM_CHOP_FIRST;
	const UBYTE ubWas = g->storm.flash;
	for(UBYTE i = 0; i < STORM_CHOP_N; ++i) s_pChop[0][i] = pPal[i];
	for(UBYTE l = 1; l < STORM_LEVELS; ++l) {
		g->storm.flash = l;   // (the engine's own sequence, normal or reduced: logicStormFlashF)
		const UBYTE ubF = logicStormFlashF(g);
		UWORD *pL = s_pLvl + (UWORD)(l * s_uwN);
		if(isAga) logicStormLiftN24(s_pLvl, pL, (UWORD)(uwSkyHaze / 2), ubF);
		else logicStormLiftN12(s_pLvl, pL, uwSkyHaze, ubF);
		logicStormLiftN12(s_pLvl + uwSkyHaze, pL + uwSkyHaze, STORMHW_PENS, ubF);
		logicStormLiftN12(pPal, s_pChop[l], STORM_CHOP_N, logicStormChopF(ubF));
	}
	g->storm.flash = ubWas;
	s_ubTabs = (UBYTE)(1 + (g->stormReduced != 0));
	agkPerfSkip();   // (about 1.4 A500 frames, once a storm: at M12's card later)
	agkState("storm tables reduced", g->stormReduced != 0);
	agkState("words", s_uwN);
	agkEnd();
}

// Thunder, a stand-in (no sample yet): a crack of raw noise and a low roll through two low passes, falling to silence over 1 s
COLD static void stormThunderMake(void) {
	ULONG r = 0x2545F491;
	LONG lLp = 0, lLp2 = 0;
	for(UWORD i = 0; i < STORM_THUNDER_BYTES; ++i) {
		r ^= r << 13; r ^= r >> 17; r ^= r << 5;
		LONG n = (LONG)(BYTE)(r >> 24);
		lLp += (n - lLp) >> 3;
		lLp2 += (lLp - lLp2) >> 2;
		LONG v = i < 400 ? n : lLp2 * 4;
		v >>= (i >> 10);   // (half as loud every 128 ms: a shift, not the maths library's multiply)
		if(v > 127) v = 127;
		if(v < -127) v = -127;
		s_pThunder[i] = (BYTE)v;
	}
	s_sThunder.pData = (UWORD *)s_pThunder;
	s_sThunder.uwWordLength = STORM_THUNDER_BYTES / 2;
	s_sThunder.uwPeriod = 443;   // (3546895 / 8000: PAL)
}

COLD static UBYTE stormAlloc(const tStormHwIo *pIo) {
	s_uwN = (UWORD)(*pIo->pIsAga ? STORM_N_AGA : STORM_N_OCS);
	systemUse();
	s_pLvl = memAllocFast((ULONG)STORM_LEVELS * s_uwN * sizeof(UWORD));
	s_pOff[0] = memAllocFast(2UL * s_uwN * sizeof(UWORD));
	s_pThunder = memAllocChip(STORM_THUNDER_BYTES);
	systemUnuse();
	agkPerfSkip();
	if(!s_pLvl || !s_pOff[0] || !s_pThunder) {
		agkPrint("AGK ERR storm: no RAM\n");
		s_ubDead = 1;
		return 0;
	}
	s_pOff[1] = s_pOff[0] + s_uwN;
	stormThunderMake();
	agkState("storm bytes tables", (LONG)((ULONG)STORM_LEVELS * s_uwN * sizeof(UWORD)));
	agkState("offsets", (LONG)(2UL * s_uwN * sizeof(UWORD)));
	agkState("thunder chip", STORM_THUNDER_BYTES);
	agkEnd();
	return 1;
}

// A list (or the chopper) that may still show a flash: the hooks keep running until everything is back
static inline UBYTE stormLive(void) {
	return (UBYTE)((UBYTE)(s_pHeld[0] - 1) < STORM_FLASH_PICS || (UBYTE)(s_pHeld[1] - 1) < STORM_FLASH_PICS || s_ubNext || s_ubChopLvl);
}

__attribute__((noinline)) void stormHwList(const tStormHwIo *pIo, tGame *g, tCopCmd *pList, UBYTE ubBfr, UBYTE isGameList) {
	if(g_pStormListNew[ubBfr]) {   // (the list writer wrote it again: its colours are level 0, its slots may have moved)
		g_pStormListNew[ubBfr] = 0;
		s_pHeld[ubBfr] = HELD_UNKNOWN;
	}
	if(s_ubDead || !isGameList || pIo->pBeamOn[ubBfr] || (!s_pLvl && (!g->storm.on || !stormAlloc(pIo)))) {
		s_ubNext = 0;   // (another world's list, the title's, a beam list: not the storm's; the chopper's colours go back)
		g_ubStormHwLive = stormLive();
		return;
	}
	if(s_pHeld[ubBfr] == HELD_UNKNOWN) {
		if(!stormSlots(pIo, pList, ubBfr)) { s_pHeld[ubBfr] = HELD_BAD; return; }
		const UWORD *pO = s_pOff[ubBfr];
		const UBYTE *pB = (const UBYTE *)pList;
		UBYTE isSame = s_ubTabs != 0;
		for(UWORD k = 0; k < s_uwN; ++k) {   // (level 0: the colours the list holds; a list is read only when it holds no flash)
			UWORD w = *(const UWORD *)(pB + pO[k]);
			if(s_pLvl[k] != w) { s_pLvl[k] = w; isSame = 0; }
		}
		if(!isSame) stormTables(g, pIo);
		s_pHeld[ubBfr] = 0;
	}
	if(s_pHeld[ubBfr] == HELD_BAD) { s_ubNext = 0; g_ubStormHwLive = stormLive(); return; }
	if(s_ubTabs != 1 + (g->stormReduced != 0) && !g->storm.flash && !s_pHeld[0] && !s_pHeld[1]) stormTables(g, pIo);   // (Ctrl+L, U between flashes)
	const UBYTE ubL = (UBYTE)(g->storm.on && !s_ubMode && s_ubTabs == 1 + (g->stormReduced != 0) ? g->storm.flash : 0);
	if(ubL != s_pHeld[ubBfr]) {
		stormCopyAsm(s_pOff[ubBfr], s_pLvl + (UWORD)(ubL * s_uwN), (UBYTE *)pList, s_uwN);
		s_pHeld[ubBfr] = ubL;
	}
	s_ubNext = ubL;
	g_ubStormHwLive = stormLive();
}

__attribute__((noinline)) void stormHwPicEnd(const tStormHwIo *pIo, const tGame *g) {
	if(s_ubPLOut) return;
	UWORD uwL = getRayPos().bfPosY;
	ULONG ulV = timerGet() - *pIo->pFrameVbl;
	while(ulV--) uwL = (UWORD)(uwL + 313);
	if(!s_ubPLn) s_uwPLFrame = (UWORD)g->frame;
	s_pPL[s_ubPLn++] = uwL;
	if(s_ubPLn >= 16) { s_ubPLn = 0; s_ubPLOut = 1; }
}

// The strike's thunder on channel 3 (ruling 5), after the swap like the game's own sounds
COLD void stormHwAfterSwap(void) {
	if(!s_pThunder) return;
	ptplayerSfxPlay(&s_sThunder, 3, 64, 3);
	agkPrint("AGK storm thunder ch=3\n");
	s_ubStrikeOut = 1;
}

static void stormHex(char *p, UWORD v) {
	static const char h[] = "0123456789ABCDEF";
	p[0] = h[v >> 12]; p[1] = h[(v >> 8) & 15]; p[2] = h[(v >> 4) & 15]; p[3] = h[v & 15];
}

COLD static void stormProbePrint(const tGame *g) {
	if(s_ubStrikeOut) {
		s_ubStrikeOut = 0;
		s_ulStrikeFrame = g->frame;   // (this is still the strike picture's turn of the main loop: its swap, its sounds, this vertical blank)
		agkState("stormpl strike f", (LONG)(UWORD)s_ulStrikeFrame);
		agkEnd();
	}
	if(!s_ubPLOut) return;
	char sz[10 + 4 + 16 * 5 + 2];
	UBYTE c = 0;
	for(const char *t = "AGK pl f="; *t; ) sz[c++] = *t++;
	stormHex(sz + c, s_uwPLFrame);
	c = (UBYTE)(c + 4);
	for(UBYTE i = 0; i < 16; ++i) { sz[c++] = ' '; stormHex(sz + c, s_pPL[i]); c = (UBYTE)(c + 4); }
	sz[c++] = '\n';
	sz[c] = 0;
	agkPrint(sz);
	s_ubPLOut = 0;
}

// After the vertical blank (with chopFlash): the chopper's colours for the level now on screen. 12-bit writes: the list's top and every sky and
// haze line leave BPLCON3 with LOCT clear, so on the A1200 a write sets both nibbles (SPEC 14.21 decision 4)
__attribute__((noinline)) void stormHwVbl(const tStormHwIo *pIo, const tGame *g) {
	const UBYTE ubL = s_ubNext;
	if(ubL != s_ubChopLvl) {
		s_ubChopLvl = ubL;
		const UWORD *pC = ubL ? s_pChop[ubL] : (*pIo->ppVPort)->pPalette + STORM_CHOP_FIRST;
		for(UBYTE i = 0; i < STORM_CHOP_N; ++i) g_pCustom->color[STORM_CHOP_FIRST + i] = pC[i];
		g_ubStormHwLive = stormLive();
	}
	if(g_ubStormProbe) stormProbePrint(g);
}

COLD void stormHwKey(tGame *g, UBYTE ubKey) {
	if(!ubKey) {
		if(g->storm.on && !g->storm.tell && g->storm.timer > 1) g->storm.timer = 1;   // (the next picture the rules allow: stormMayTell)
		g_ubStormProbe = 1;
		agkState("storm tell soon", g->storm.on);
	}
	else {
		s_ubMode = (UBYTE)(s_ubMode >= 3 ? 0 : s_ubMode + 1);
		agkState("storm hw mode", s_ubMode);
	}
	agkEnd();
}

UBYTE stormHwRain(void) { return (UBYTE)(s_ubMode == 2 ? STORMHW_RAIN_OFF : s_ubMode == 3 ? STORMHW_RAIN_STILL : STORMHW_RAIN_ON); }

COLD void stormHwDestroy(void) {
	if(s_pLvl) memFree(s_pLvl, (ULONG)STORM_LEVELS * s_uwN * sizeof(UWORD));
	if(s_pOff[0]) memFree(s_pOff[0], 2UL * s_uwN * sizeof(UWORD));
	if(s_pThunder) memFree(s_pThunder, STORM_THUNDER_BYTES);
	s_pLvl = 0;
	s_pOff[0] = s_pOff[1] = 0;
	s_pThunder = 0;
}

#endif   // W4_STORM
