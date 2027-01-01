// ROTOR RESCUE - the M12 storm's engine (SPEC 14.41): portable C, tested on the host by agk unit (agk.toml unit_sources).
// (c) 2026 Desert Palms Software. Game by Paul Ross Seibert.
//
// Its own file, linked LAST (CMakeLists.txt): 660 bytes of storm code inserted into logic.o, which the linker puts before main.o,
// moved a500-ks31's w4people, w4beams and w4lock by 2-4 points with the storm off (measured, SPEC 14.41); after everything else it shifts nothing.

#include "logic.h"

#if W4_STORM

#if defined(__GNUC__) && !defined(__clang__)
#define COLD __attribute__((noinline, optimize("Os")))
#else
#define COLD __attribute__((noinline))
#endif

static inline int16_t absw(int16_t v) { return v < 0 ? (int16_t)-v : v; }
static inline uint8_t chopperHurtable(const tChopper *c) { return c->alive && !c->invuln; }
// logic.c's subStep: move a value by v/16 px a frame, the remainder kept
static inline int16_t subStep(int16_t *pPos, int16_t v, uint8_t *pFrac) {
	int16_t t = (int16_t)(*pFrac + (v & 15));
	int16_t whole = (int16_t)((v >> 4) + (t >> 4));
	*pFrac = (uint8_t)(t & 15);
	*pPos = (int16_t)(*pPos + whole);
	return whole;
}

// World 2's gust gap and barracks rule (logic.c's gustGap / gustClear: the same numbers and the same xorshift on g->gustSeed; they stay
// static there, so that logic.c's code, which the linker puts before main.c's, does not move: SPEC 14.41)
static inline uint16_t gustMod(uint16_t v) {
#if defined(__mc68000__)
	uint32_t r = v;
	__asm__("divu.w %1,%0" : "+d"(r) : "dmi"((uint16_t)(GUST_GAP_MAX - GUST_GAP_MIN + 1)));
	return (uint16_t)(r >> 16);
#else
	return (uint16_t)(v % (GUST_GAP_MAX - GUST_GAP_MIN + 1));
#endif
}
COLD static uint16_t gustGap(tGame *g) {
	uint16_t s = g->gustSeed;
	s ^= (uint16_t)(s << 7);
	s ^= (uint16_t)(s >> 9);
	s ^= (uint16_t)(s << 8);
	g->gustSeed = s;
	return (uint16_t)(GUST_GAP_MIN + gustMod(s & 511));
}
COLD static uint8_t gustClear(const tGame *g) {
	if(g->difficulty >= 4) return 1;
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		if(absw((int16_t)(g->chop.x - g->pBarracks[b].x)) < GUST_BARRACKS_CLEAR) return 0;
	}
	return 1;
}

// ---- The M12 storm engine (SPEC 14.41): mission-agnostic, off until logicStormStart. Everything here is COLD and runs only while storm.on.
static const uint8_t s_pStormTell[DIFFICULTY_MAX + 1] = {50, 50, 44, 38, 32, 26};
COLD uint8_t logicStormTell(uint8_t ubSkill) { return s_pStormTell[ubSkill <= DIFFICULTY_MAX ? ubSkill : DIFFICULTY_MAX]; }

// Frames from a strike to the next tell: 9-15 s from strike to strike (the tell's own frames taken off), from the game's LFSR
COLD static uint16_t stormGap(tGame *g) {
	uint16_t r = logicRandom(g);
	return (uint16_t)(STORM_GAP_MIN + (r & 255) + ((r >> 8) & 31) - logicStormTell(g->difficulty));
}

COLD void logicStormStart(tGame *g, int16_t wBaseX) {
	g->storm = (tStorm){0};
	g->storm.on = 1;
	g->storm.base = wBaseX;
	g->storm.timer = stormGap(g);
	if(!g->gustSeed) g->gustSeed = 0xB5E1;
	g->storm.gTimer = (uint16_t)(GUST_FIRST + gustGap(g) - GUST_GAP_MIN);   // (as a mission's start: no gust's tell before 18 s)
}

// A tell that ends without its strike (a landing, a death, the clearing): the token back, a new gap
COLD static void stormDropTell(tGame *g) {
	tStorm *s = &g->storm;
	if(!s->tell) return;
	s->tell = 0;
	if(g->atkLast == ATK_STORM) g->atkWait = 0;
	s->timer = stormGap(g);
}

// The strike: the flash begins, the token goes back and, if the chopper is under the column (its x within STORM_HIT_HALF of the aim), one hit
COLD static void stormStrike(tGame *g) {
	tStorm *s = &g->storm;
	const tChopper *c = &g->chop;
	if(g->atkLast == ATK_STORM) g->atkWait = 0;
	s->flash = 1;
	s->timer = stormGap(g);
	g->events5 |= EV5_STORMSTRIKE;
	if(chopperHurtable(c) && absw((int16_t)(c->x - s->aim)) < STORM_HIT_HALF) {
		g->events5 |= EV5_STORMHIT;
		logicChopperDestroy(g);
	}
}

// One attack at a time (the token, the guns' pair gap and their tells), none on a landed, winching or dead chopper or within 2 s of lift-off
COLD static uint8_t stormMayTell(const tGame *g) {
	const tChopper *c = &g->chop;
	if(c->landed || g->winch || !c->alive || g->airGrace || g->atkWait || g->aaWait) return 0;
	for(uint8_t i = 0; i < W3_NEST_MAX; ++i) if(g->nestTell[i]) return 0;
	int16_t sx = (int16_t)(c->x - g->cam);
	return sx >= STORM_AIM_MIN && sx <= SCREEN_W - STORM_AIM_MIN;
}

// ---- The clearing (draft "Where it triggers", mock-up "The clearing"): 21 steps of 20 frames (8 s) from the storm's tables (step 0) to Last Light's
// (step 20). The tables are the art job's: here the interface and the timing. A blend is a + (b - a) * f / 256 per nibble (OCS) or channel (AGA);
// the converter nudges a blended pen's blue where it lands on a haze word (a unit test holds the reference), so no pen ever equals one.
static const uint16_t s_pStormStepF[STORM_CLEAR_STEPS] = {0, 13, 26, 38, 51, 64, 77, 90, 102, 115, 128, 141, 154, 166, 179, 192, 205, 218, 230, 243, 256};
static const uint8_t s_pStormRain[STORM_CLEAR_STEPS] = {13, 13, 13, 10, 10, 10, 10, 10, 6, 6, 6, 6, 6, 3, 3, 3, 3, 3, 0, 0, 0};   // 13 / 10 / 6 / 3 / 0 at 0 / 25 / 50 / 75 / 100 %

COLD void logicStormClear(tGame *g) {
	tStorm *s = &g->storm;
	if(!s->on || s->clear) return;
	s->clear = 1;
	s->clearT = 0;
	stormDropTell(g);          // (a tell in progress never strikes; a flash in progress finishes its pictures)
	s->gTell = s->gOn = 0;
}

COLD uint8_t logicStormClearStep(const tGame *g) {
	return (uint8_t)(g->storm.on && g->storm.clear ? g->storm.clear - 1 : 0);
}

COLD uint16_t logicStormStepF(uint8_t ubStep) {
	return s_pStormStepF[ubStep < STORM_CLEAR_STEPS ? ubStep : STORM_CLEAR_STEPS - 1];
}

// (every product is a 16 x 16 -> 16 bit one: a * (256 - f) + b * f is at most 255 * 256, MULU.W on the 68000)
COLD uint8_t logicStormMix(uint8_t ubA, uint8_t ubB, uint16_t uwF) {
	uint16_t uwP = (uint16_t)((uint16_t)ubA * (uint16_t)(256 - uwF));
	uint16_t uwQ = (uint16_t)((uint16_t)ubB * uwF);
	return (uint8_t)((uint16_t)(uwP + uwQ + 128) >> 8);
}

COLD uint16_t logicStormBlend12(uint16_t uwA, uint16_t uwB, uint16_t uwF) {
	uint16_t uwW = 0;
	for(uint8_t s = 0; s < 12; s = (uint8_t)(s + 4))
		uwW |= (uint16_t)((uint16_t)logicStormMix((uint8_t)((uwA >> s) & 15), (uint8_t)((uwB >> s) & 15), uwF) << s);
	return uwW;
}

COLD uint8_t logicStormRainItems(const tGame *g) {
	return g->storm.on ? s_pStormRain[logicStormClearStep(g)] : 0;
}

COLD uint8_t logicStormScud(const tGame *g) {
	return (uint8_t)(g->storm.on && logicStormClearStep(g) < 10);   // (the storm's scud until 50 %, then the lens wisps)
}
// ---- The flash (draft "Flash", mock-up "Flash sequence"; ruling 4): 8 pictures, each a lift toward white in 1/256 and the bolt shape drawn on it.
// Normal: 45 % (a one-picture lead-in: at 90 % the bolt all but vanishes in the near-white sky), 90, 62 (two pictures above 60 %: WCAG 2.3.1), 42, 27, 16, 8, 3.
// Reduced: 25, 35 (a lead-in twice as long), 50 (the peak, at most half level, nothing above 60 %), 35, 24, 14, 7, 3. Shapes: 1 lead-in, 2 forked peak, 3 thin.
static const uint8_t s_pStormFlash[2][STORM_FLASH_PICS] = {{115, 230, 159, 108, 69, 41, 20, 8}, {64, 90, 128, 90, 61, 36, 18, 8}};
static const uint8_t s_pStormBolt[2][STORM_FLASH_PICS] = {{1, 2, 3, 0, 0, 0, 0, 0}, {1, 1, 2, 3, 0, 0, 0, 0}};

COLD uint8_t logicStormFlashF(const tGame *g) {
	return g->storm.flash ? s_pStormFlash[g->stormReduced != 0][g->storm.flash - 1] : 0;
}

COLD uint8_t logicStormBolt(const tGame *g) {
	return g->storm.flash ? s_pStormBolt[g->stormReduced != 0][g->storm.flash - 1] : 0;
}

// The rain's lean: calm it leans left like World 1's night rain; the gust's tell and push swing it toward the push (the tell has no windsock in M12)
COLD int8_t logicStormSlant(const tGame *g) {
	const tStorm *s = &g->storm;
	if(!s->on) return 0;
	return (int8_t)((s->gTell || s->gOn) ? 3 * s->gDir : -2);
}

// The rain's data (logicWeather would hand it to the drawing; today only World 1 does): it slides 4 px a frame, its wind is the slant (2 x, 1/4 px)
COLD static void stormWeather(tGame *g) {
	g->wxFall = (uint16_t)(g->wxFall + 16);
	int16_t d = (int16_t)(g->wxDrift + 2 * logicStormSlant(g));
	if(d >= 4 * SCREEN_W) d = (int16_t)(d - 4 * SCREEN_W);
	else if(d < 0) d = (int16_t)(d + 4 * SCREEN_W);
	g->wxDrift = d;
}

// The gust: World 2's numbers, gap and barracks rule (windUpdate), none on skill 1, pushing AWAY from the base; its own state, so the windsocks
// and World 2's fields are not touched. EV3_GUSTTELL / EV3_GUST are World 2's events (main.c prints them)
COLD static void stormGust(tGame *g) {
	tStorm *s = &g->storm;
	tChopper *c = &g->chop;
	if(g->difficulty == 1) { s->gTell = s->gOn = 0; return; }
	if(s->gTell || s->gOn) {
		if(c->landed || g->winch || !c->alive) {   // (a landed or winching chopper is never pushed: what is left is dropped, then a calm)
			s->gTell = s->gOn = 0;
			s->gTimer = gustGap(g);
			return;
		}
		if(s->gTell) {
			if(!--s->gTell) { s->gOn = GUST_FRAMES; g->events3 |= EV3_GUST; }
			return;
		}
		if(gustClear(g)) {
			subStep(&c->x, (int16_t)(s->gDir * GUST_PUSH), &s->gFx);
			if(c->x > logicWorldW(g) - 24) c->x = (int16_t)(logicWorldW(g) - 24);
			else if(c->x < 24) c->x = 24;
		}
		if(!--s->gOn) s->gTimer = gustGap(g);
		return;
	}
	if(s->gTimer) { --s->gTimer; return; }
	if(!c->landed && !g->winch && c->alive && !g->airGrace && gustClear(g)) {
		s->gTell = GUST_TELL_FRAMES;
		s->gDir = (int8_t)(c->x >= s->base ? 1 : -1);
		g->events3 |= EV3_GUSTTELL;
	}
}

COLD void logicStormUpdate(tGame *g) {
	tStorm *s = &g->storm;
	const tChopper *c = &g->chop;
	if(s->flash && ++s->flash > STORM_FLASH_PICS) s->flash = 0;   // (a flash runs its 8 pictures out, in the clearing too)
	if(s->clear) {   // (the clearing: no gust, no strike; the rain thins and goes on slanting calm; over at step 20)
		if(s->clear < STORM_CLEAR_STEPS) {
			if(s->clear == 1 && !s->clearT) g->events5 |= EV5_STORMCLEARING;
			if(++s->clearT == STORM_CLEAR_STEP_FRAMES) {
				s->clearT = 0;
				if(++s->clear == STORM_CLEAR_STEPS) g->events5 |= EV5_STORMCLEAR;
			}
			stormWeather(g);
		}
		return;
	}
	stormWeather(g);
	if(g->state != GS_PLAY || c->landed || g->winch || !c->alive) stormDropTell(g);
	if(g->state != GS_PLAY) return;
	stormGust(g);
	if(s->tell) {
		// the aim is a place (the glyph's roof) that the screen edge drags along when the camera scrolls it out: the bolt is always on the screen
		int16_t wLo = (int16_t)(g->cam + STORM_AIM_MIN), wHi = (int16_t)(g->cam + SCREEN_W - STORM_AIM_MIN);
		s->aim = s->aim < wLo ? wLo : s->aim > wHi ? wHi : s->aim;
		if(!--s->tell) stormStrike(g);
		return;
	}
	if(s->timer) { --s->timer; return; }
	if(!stormMayTell(g)) return;
	s->aim = c->x;
	s->tell = logicStormTell(g->difficulty);
	g->atkWait = (uint8_t)(s->tell + 1);
	g->atkLast = ATK_STORM;
	if(g->aaWait < s->tell) g->aaWait = s->tell;   // (no gun starts a tell inside it)
	g->events5 |= EV5_STORMTELL;
}

// ---- the storm's hardware half (SPEC 14.42): portable pieces, tested on the host. src/stormhw.c (the Amiga side, linked after this) draws with them.
// The rain: World 1's night rain (main.c's WX_RAIN lists on sprite channels 4-5, colour 25 only) in World 4 while the storm runs; logicWeather's
// arithmetic on the storm's own fall and drift (stormWeather). logicWeather itself keeps World 4 dry: logic.c is not touched (SPEC 14.41's layout rule)
COLD uint8_t logicStormWeather(const tGame *g, tWeatherFrame *pW) {
	if(!g->storm.on || g->world != W4_WORLD || (g->state != GS_PLAY && g->state != GS_LOST)) return 0;
	uint16_t uwPos = (uint16_t)(g->wxFall >> 2);
	pW->off = (uint8_t)(uwPos & (WX_PITCH - 1));
	pW->wraps = (uint8_t)(uwPos >> 4);
	int16_t c = g->cam;
	while(c >= SCREEN_W) c = (int16_t)(c - SCREEN_W);
	while(c < 0) c = (int16_t)(c + SCREEN_W);
	int16_t sh = (int16_t)((g->wxDrift >> 2) - c);
	if(sh < 0) sh = (int16_t)(sh + SCREEN_W);
	pW->shift = sh;
	return 1;
}

COLD uint8_t logicStormChopF(uint8_t ubF) { return ubF < STORM_CHOP_CAP ? ubF : STORM_CHOP_CAP; }

// A level table: every colour lifted through a 16-entry nibble table (logicStormMix toward 15): about 70 cycles a word on the 68000,
// where logicStormBlend12 itself is about 600. The flash's 8 levels are made once, at the storm's first picture (stormhw.c)
COLD void logicStormLiftN12(const uint16_t *pSrc, uint16_t *pDst, uint16_t uwN, uint8_t ubF) {
	uint8_t pL[16];
	for(uint8_t n = 0; n < 16; ++n) pL[n] = logicStormMix(n, 15, ubF);
	for(uint16_t i = 0; i < uwN; ++i) {
		uint16_t c = pSrc[i];
		pDst[i] = (uint16_t)((pL[(c >> 8) & 15] << 8) | (pL[(c >> 4) & 15] << 4) | pL[c & 15]);
	}
}

// AGA: a colour is two words, its high and its low nibbles (BPLCON3 LOCT); each 8-bit channel toward 255
COLD void logicStormLiftN24(const uint16_t *pSrc, uint16_t *pDst, uint16_t uwPairs, uint8_t ubF) {
	uint8_t pL[256];
	for(uint16_t v = 0; v < 256; ++v) pL[v] = logicStormMix((uint8_t)v, 255, ubF);
	for(uint16_t i = 0; i < uwPairs; ++i) {
		uint16_t uwH = pSrc[2 * i], uwL = pSrc[2 * i + 1], uwOh = 0, uwOl = 0;
		for(uint8_t sh = 0; sh < 12; sh = (uint8_t)(sh + 4)) {
			uint8_t v = pL[(((uwH >> sh) & 15) << 4) | ((uwL >> sh) & 15)];
			uwOh = (uint16_t)(uwOh | ((v >> 4) << sh));
			uwOl = (uint16_t)(uwOl | ((v & 15) << sh));
		}
		pDst[2 * i] = uwOh;
		pDst[2 * i + 1] = uwOl;
	}
}

#endif   // W4_STORM
