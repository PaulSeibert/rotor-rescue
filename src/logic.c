// ROTOR RESCUE - game rules (portable C, tested on the host by agk unit).
// (c) 2026 Desert Palms Software. Game by Paul Ross Seibert.

#include "logic.h"
#include "world3_map.h"   // world 3's pilot map and its scenery (art/tools/make_world3_disk.py)
#include "world4_m10_map.h"   // world 4's mission 10 map (SPEC 14.4, 14.7): its heights, flags and start

// Code that runs between games (menus, the hall of fame): small, not inlined
// into the per-frame update (the A500's slow RAM is nearly full)
#if defined(__GNUC__) && !defined(__clang__)
#define COLD __attribute__((noinline, optimize("Os")))
#else
#define COLD __attribute__((noinline))
#endif

uint8_t g_pBobW[BOB_TYPES] = {
	[BOB_HANGAR] = 64, [BOB_FENCE] = 16, [BOB_BARRACKS] = 48, [BOB_TANK] = 32,
	[BOB_HOSTAGE] = 16, [BOB_JET] = 32, [BOB_MINE] = 16, [BOB_SHOT] = 16,
	[BOB_BOMB] = 16, [BOB_SHELL] = 16, [BOB_BOOM] = 32, [BOB_FLAG] = 16,
	[BOB_SHADOW] = 32, [BOB_SMOKE] = 16,
	[BOB_W2_BARRACKS] = 51, [BOB_PATROL] = 43, [BOB_GUNBOAT] = 61, [BOB_PAD48] = 48,
	[BOB_PAD64] = 64, [BOB_PAD80] = 80, [BOB_PAD96] = 96, [BOB_PAD_LAMP] = 5, [BOB_SPLASH] = 24, [BOB_W2_JET] = 32,
	[BOB_RADAR] = 33, [BOB_SOCK] = 10, [BOB_DECK] = 124, [BOB_ROPE] = 8, [BOB_HOOK] = 8, [BOB_CLIMB] = 16, [BOB_FRTR] = 128, [BOB_SPRAY] = 24,
	[BOB_DHULL] = 154, [BOB_DHULL0] = 48, [BOB_DHULL1] = 48, [BOB_DHULL2] = 48, [BOB_DHULL3] = 10, [BOB_TURRET] = 32, [BOB_THIT] = 32, [BOB_AAGUN] = 12,
	[BOB_BARRAGE] = 24, [BOB_CAP] = 34,
	[BOB_W3_LODGE] = 52, [BOB_W3_NEST] = 30,
	[BOB_W4_FLARE] = 16, [BOB_W4_SPLASH] = 16,
};
uint8_t g_pBobH[BOB_TYPES] = {
	[BOB_HANGAR] = 40, [BOB_FENCE] = 32, [BOB_BARRACKS] = 28, [BOB_TANK] = 14,
	[BOB_HOSTAGE] = 12, [BOB_JET] = 12, [BOB_MINE] = 12, [BOB_SHOT] = 3,
	[BOB_BOMB] = 6, [BOB_SHELL] = 4, [BOB_BOOM] = 32, [BOB_FLAG] = 24,
	[BOB_SHADOW] = 4, [BOB_SMOKE] = 8,
	[BOB_W2_BARRACKS] = 31, [BOB_PATROL] = 17, [BOB_GUNBOAT] = 30, [BOB_PAD48] = PAD_ROWS,
	[BOB_PAD64] = PAD_ROWS, [BOB_PAD80] = PAD_ROWS, [BOB_PAD96] = PAD_ROWS, [BOB_PAD_LAMP] = 5, [BOB_SPLASH] = 24, [BOB_W2_JET] = 12,
	[BOB_RADAR] = 39, [BOB_SOCK] = 20, [BOB_DECK] = 30, [BOB_ROPE] = 40, [BOB_HOOK] = 12, [BOB_CLIMB] = 12, [BOB_FRTR] = 36, [BOB_SPRAY] = 12,
	[BOB_DHULL] = 44, [BOB_DHULL0] = 44, [BOB_DHULL1] = 44, [BOB_DHULL2] = 44, [BOB_DHULL3] = 44, [BOB_TURRET] = 19, [BOB_THIT] = 19, [BOB_AAGUN] = 12,
	[BOB_BARRAGE] = 12, [BOB_CAP] = 10,
	[BOB_W3_LODGE] = 32, [BOB_W3_NEST] = 24,
	[BOB_W4_FLARE] = 16, [BOB_W4_SPLASH] = 16,
};
// (world 2's frames are the ones the floppy set carries: art/tools/make_world_disk.py picks
// them from the art: one wake frame a facing and the patrol boat's tell a facing, the gunboat's fire frame is its second tell's,
// the pad's lit phase only)
uint8_t g_pBobFrames[BOB_TYPES] = {   // (not const: the lodge slot's frames follow the world's art, world 4's penthouse has a fourth: bobsBind)
	[BOB_HANGAR] = 1, [BOB_FENCE] = 1, [BOB_BARRACKS] = 4, [BOB_TANK] = 10,
	[BOB_HOSTAGE] = 8, [BOB_JET] = 4, [BOB_MINE] = 2, [BOB_SHOT] = 1,
	[BOB_BOMB] = 1, [BOB_SHELL] = 1, [BOB_BOOM] = 5, [BOB_FLAG] = 2,
	[BOB_SHADOW] = SHADOW_SIZES * 2, [BOB_SMOKE] = 3,
	[BOB_W2_BARRACKS] = 4, [BOB_PATROL] = 4, [BOB_GUNBOAT] = 6, [BOB_PAD48] = 1,
	[BOB_PAD64] = 1, [BOB_PAD80] = 1, [BOB_PAD96] = 1, [BOB_PAD_LAMP] = 2, [BOB_SPLASH] = 5, [BOB_W2_JET] = 4,
	[BOB_RADAR] = 4, [BOB_SOCK] = 2, [BOB_DECK] = 2, [BOB_ROPE] = 3, [BOB_HOOK] = 1, [BOB_CLIMB] = 2, [BOB_FRTR] = 4, [BOB_SPRAY] = 3,
	[BOB_DHULL] = 2, [BOB_DHULL0] = 2, [BOB_DHULL1] = 2, [BOB_DHULL2] = 2, [BOB_DHULL3] = 2, [BOB_TURRET] = 4, [BOB_THIT] = 2, [BOB_AAGUN] = 3,
	[BOB_BARRAGE] = 3, [BOB_CAP] = 3,
	[BOB_W3_LODGE] = 3, [BOB_W3_NEST] = 3,   // (the lodge: intact, shot, burning)
	[BOB_W4_FLARE] = 1, [BOB_W4_SPLASH] = 3,
};

// World 2's islands (logic.h): the tile map's "island" lines (art/world2/tilemap.txt), px
const tIsland g_pIslands[W2_ISLANDS] = {
	{64, 512, 160, 256, 64}, {1056, 1664, 1232, 1392, 64}, {1920, 2400, 2080, 2220, 56},
	{2944, 3584, 3120, 3312, 96}, {4000, 4576, 0, 4136, 80},
};

// Barracks positions (centres), far to near
static const int16_t s_pBarracksX[BARRACKS_COUNT] = {420, 1080, 1700, 2240};

const char *const g_pMissionName[MISSION_COUNT] = {
	"DESERT DUSK", "MOUNTAIN NIGHT", "COASTAL DAWN"
};

// Sky: top colour, horizon colour per mission
static const uint16_t s_pSkyTop[MISSION_COUNT] = {0x214, 0x001, 0x237};
static const uint16_t s_pSkyLow[MISSION_COUNT] = {0xE75, 0x235, 0xFB8};

// PF2 band palettes ([0] transparent): distant mountains, near land
const uint16_t g_pMissionMtnPal[MISSION_COUNT][8] = {
	{0x000, 0x413, 0x524, 0x635, 0x746, 0x857, 0xA68, 0xC9A},
	{0x000, 0x012, 0x123, 0x234, 0x345, 0x457, 0x79A, 0xBDE},
	{0x000, 0x546, 0x657, 0x768, 0x879, 0x98A, 0xBAB, 0xEDD},
};
const uint16_t g_pMissionLandPal[MISSION_COUNT][8] = {
	{0x000, 0x310, 0x521, 0x742, 0x963, 0xB84, 0xDA6, 0xEC8},
	{0x000, 0x010, 0x121, 0x232, 0x343, 0x354, 0x576, 0x798},
	{0x000, 0x131, 0x242, 0x363, 0x585, 0x9A6, 0xCC8, 0xEEB},
};

// The far sky (logic.h). Cloud band colours 9-15, dark to light: bodies, then
// the rims lit from below.
const uint16_t g_pMissionCloudPal[MISSION_COUNT][8] = {
	{0x000, 0x312, 0x423, 0x534, 0x745, 0xA55, 0xD86, 0xFB8},   // dusk: sunset-lit
	{0x000, 0x011, 0x112, 0x123, 0x234, 0x346, 0x68A, 0x9BD},   // night: moonlit edges
	{0x000, 0x245, 0x356, 0x568, 0x89A, 0xCAA, 0xFCB, 0xFEE},   // dawn: pink and gold
};
// Sky dots: y ascending, >= 2 lines apart (a sprite DMA list reads the next
// item's control words in the line after one ends)
const tSkyItem g_pSkyDots[SKYDOT_COUNT] = {
	{27, 3, 0, 90}, {42, 3, 0, 300}, {60, 3, 0, 20}, {79, 3, 0, 200}, {96, 3, 0, 420}, {112, 3, 0, 150},
};
// colours 29-31: dusk - sunlit wisps; night - stars; dawn - pale wisps
const uint16_t g_pMissionSkyDotPal[MISSION_COUNT][3] = {
	{0xA45, 0xE86, 0xFCA}, {0x335, 0x99B, 0xFFF}, {0xDA9, 0xFDB, 0xFFE},
};

// Weather (logic.h): per mission its slide and wind per frame, 1/4 px.
// Dusk: motes sinking slowly on the breeze; night: rain, 4 px a frame, slanting
// left; dawn: spray rising off the sea, carried right.
static const int8_t s_pWxFallQ[MISSION_COUNT] = {1, 16, -1};
static const int8_t s_pWxDriftQ[MISSION_COUNT] = {2, -4, 3};
const int16_t g_pWxX[2][WX_PARTICLES] = {
	{17, 213, 96, 284, 141, 52, 250, 177, 8, 120, 299, 70, 232, 158, 35, 196},
	{262, 81, 189, 3, 135, 307, 44, 222, 108, 270, 160, 25, 205, 92, 245, 60},
};

uint8_t logicWeatherKind(uint8_t ubMission) {
	return ubMission;    // WX_DUST, WX_RAIN, WX_SPRAY: one a mission
}

static void weatherUpdate(tGame *g) {
	g->wxFall = (uint16_t)(g->wxFall + s_pWxFallQ[g->mission]);
	int16_t d = (int16_t)(g->wxDrift + s_pWxDriftQ[g->mission]);
	if(d >= 4 * SCREEN_W) d = (int16_t)(d - 4 * SCREEN_W);
	else if(d < 0) d = (int16_t)(d + 4 * SCREEN_W);
	g->wxDrift = d;
}

uint8_t logicWeather(const tGame *g, tWeatherFrame *pW) {
	if((g->state != GS_PLAY && g->state != GS_LOST) || g->world) return 0;   // (world 2's weather: the gameplay slice)
	uint16_t uwPos = (uint16_t)(g->wxFall >> 2);
	pW->off = (uint8_t)(uwPos & (WX_PITCH - 1));
	pW->wraps = (uint8_t)(uwPos >> 4);
	int16_t c = g->cam;
	while(c >= SCREEN_W) c = (int16_t)(c - SCREEN_W);
	while(c < 0) c = (int16_t)(c + SCREEN_W);
	int16_t s = (int16_t)((g->wxDrift >> 2) - c);
	if(s < 0) s = (int16_t)(s + SCREEN_W);
	pW->shift = s;
	return 1;
}

// ------------------------------------------------------------- helpers ---

static inline int16_t absw(int16_t v) { return v < 0 ? (int16_t)-v : v; }
static void rotorTick(tGame *g);

static int16_t skyX(int16_t wX, int16_t wCam, uint8_t ubShift, uint16_t uwDrift) {
	// (x - cam >> shift - drift) mod SKY_LOOP, then the left edge's overhang
	int16_t sx = (int16_t)((uint16_t)(wX - (wCam >> ubShift) - uwDrift) & (SKY_LOOP - 1));
	if(sx >= SKY_LOOP - 32) sx = (int16_t)(sx - SKY_LOOP);   // coming in from the left
	return sx >= SCREEN_W ? SKY_HIDDEN : sx;
}

int16_t logicSkyDotX(const tGame *g, uint8_t i) {
	return skyX(g_pSkyDots[i].x, g->cam, 4, 0);   // further away: 1/16
}

// World 4's wisps (SPEC 14.9; the same numbers as the converter's g_pW4WispPos, which tools/check_w4disk.py compares): game line, rows, block item, base x
const tSkyItem g_pW4Wisp[W4_WISP_COUNT] = {{100, 8, 0, 60}, {118, 8, 1, 215}, {140, 8, 2, 10}, {160, 8, 3, 150}};
__attribute__((noinline, optimize("Os"))) int16_t logicW4WispX(const tGame *g, uint8_t i) {
	int16_t x = (int16_t)(g_pW4Wisp[i].x - (g->cam >> 3) + 64);   // (x - cam / 8 + 64) mod 384 - 64
	while(x < 0) x = (int16_t)(x + 384);
	while(x >= 384) x = (int16_t)(x - 384);
	x = (int16_t)(x - 64);
	return x < -16 || x >= SCREEN_W ? SKY_HIDDEN : x;
}

uint8_t logicSkyDotsAreStars(uint8_t ubMission) {
	return ubMission == 1;
}

uint16_t logicStarTwinkle(const tGame *g) {
	// the brightest star colour dims for 4 frames in every 32
	return (g->frame & 31) < 4 ? 0xAAC : 0xFFF;
}
static inline int16_t clampw(int16_t v, int16_t lo, int16_t hi) {
	return v < lo ? lo : v > hi ? hi : v;
}

uint16_t logicRandom(tGame *g) {
	// 16-bit Galois LFSR, taps 0xB400
	uint16_t r = g->lfsr;
	uint16_t lsb = r & 1;
	r >>= 1;
	if(lsb) r ^= 0xB400;
	g->lfsr = r;
	return r;
}

// Move a value by v/16 px per frame, keeping the remainder in *pFrac.
static inline int16_t subStep(int16_t *pPos, int16_t v, uint8_t *pFrac) {
	int16_t t = (int16_t)(*pFrac + (v & 15));
	int16_t whole = (int16_t)((v >> 4) + (t >> 4));
	*pFrac = (uint8_t)(t & 15);
	*pPos = (int16_t)(*pPos + whole);
	return whole;
}

static uint8_t boxHit(int16_t ax, int16_t ay, int16_t aw, int16_t ah,
	int16_t bx, int16_t by, int16_t bw, int16_t bh) {
	// boxes as left, top, width, height
	return ax < bx + bw && bx < ax + aw && ay < by + bh && by < ay + ah;
}

static void addScore(tGame *g, uint16_t uwPts) {
	g->score += uwPts;
	// an invincible game or the demo doesn't count for the hi-score
	if(g->score > g->hiScore && g->difficulty != DIFFICULTY_INVINCIBLE && !g->demo) g->hiScore = g->score;
}

// A tank destroyed: it pays 50 for the first TANK_QUOTA of a mission, nothing
// after (tanks respawn on a timer: without the quota they were a score tap)
static void tankKilled(tGame *g) {
	if(g->tankKills < 255) ++g->tankKills;
	if(g->tankKills <= TANK_QUOTA) {
		addScore(g, 50);
		if(g->tankKills == TANK_QUOTA) { g->quotaMsg = QUOTA_MSG_FRAMES; g->quotaKind = 0; }
	}
}

static void boomAt(tGame *g, int16_t x, int16_t y) {
	tBoom *pFree = 0;
	for(uint8_t i = 0; i < BOOM_MAX; ++i) {
		if(!g->pBooms[i].active) { pFree = &g->pBooms[i]; break; }
	}
	if(!pFree) {
		// reuse the oldest-looking one (the furthest on)
		pFree = &g->pBooms[0];
		for(uint8_t i = 1; i < BOOM_MAX; ++i) {
			if(g->pBooms[i].frame > pFree->frame) pFree = &g->pBooms[i];
		}
	}
	pFree->active = 1;
	pFree->x = x;
	pFree->y = y;
	pFree->frame = 0;
	pFree->timer = 0;
	g->events |= EV_BOOM;
}

static void setState(tGame *g, uint8_t ubState, uint16_t uwTimer) {
	// (the title, the hall of fame and a new entry are world 1's: main.c loads its art back)
	if(ubState == GS_TITLE || ubState == GS_SCORES || ubState == GS_ENTRY) g->world = 0;
	g->state = ubState;
	g->stateTimer = uwTimer;
	g->events |= EV_STATE;
}

// ------------------------------------------------------------- setup ---

COLD void logicInit(tGame *g) {
	uint8_t *p = (uint8_t *)g;
	for(uint16_t i = 0; i < sizeof(*g); ++i) p[i] = 0;
	g->lfsr = 0xACE1;
	g->lives = LIVES_START;
	g->state = GS_TITLE;
	g->cam = START_X - SCREEN_W / 2;
	logicStartMission(g, 0);
	g->state = GS_TITLE;
	g->stateTimer = 0;
	g->difficulty = DIFFICULTY_NORMAL;
	g->newRank = HI_COUNT;
	logicScoresDefault(g);
}

// ------------------------------------------------------------ hall of fame ---

// The file keeps the table it always had: "RRH1", per entry the initials,
// mission, hostages saved (2), score (4), a 16-bit sum: an old disk's table
// reads as it is (tests/unit/test_logic.c has one)
const tHiConfig g_sHiConfig = {"RRH1", HI_VICTORY, "rrscores"};

COLD void logicScoresDefault(tGame *g) {
	static const tHiScore pDefaults[HI_COUNT] = {
		{"DPS", 3, 150, 5000}, {"PRS", 2, 120, 4000}, {"ACE", 2, 90, 3000},
		{"AGK", 1, 60, 2000}, {"RTR", 1, 30, 1000},
	};
	hiDefaults(&g->hi, pDefaults);
	g->hiScore = hiTop(&g->hi);
}

// The table line's word for an entry's `reached`: "MSN 1" to "MSN 12" (HI_REACHED_W, 6, holds it) or "ALL" (HI_VICTORY; SPEC 14.38)
COLD void logicReachedText(char *sz, uint8_t ubReached) {
	sz[0] = 'A'; sz[1] = 'L'; sz[2] = 'L'; sz[3] = 0;
	if(ubReached <= HI_MISSIONS) {
		sz[0] = 'M'; sz[1] = 'S'; sz[2] = 'N'; sz[3] = ' ';
		char *p = sz + 4;
		if(ubReached >= 10) { *p++ = '1'; ubReached -= 10; }
		*p++ = (char)('0' + ubReached);
		*p = 0;
	}
}

uint8_t logicIsMenu(const tGame *g) {
	return g->state == GS_TITLE || g->state == GS_SCORES;
}

// After a game: the hall of fame if the score made it (not invincible, not the demo)
COLD static void gameEnded(tGame *g) {
	uint8_t r = hiQualify(&g->hi, g->score, g->difficulty == DIFFICULTY_INVINCIBLE, g->demo);
	if(r >= HI_COUNT) {
		setState(g, GS_TITLE, 50);
		g->titleArmed = 0;
		return;
	}
	r = hiInsert(&g->hi, g->score, (uint8_t)(g->state == GS_VICTORY ? HI_VICTORY : g->world * MISSION_COUNT + g->mission + 1), g->savedTotal);
	g->hiScore = hiTop(&g->hi);
	g->newRank = r;
	hiEditBegin(&g->edit, r, ENTRY_FRAMES);   // (fire held from the end screen doesn't choose a letter)
	setState(g, GS_ENTRY, ENTRY_FRAMES);
}

// The initials: the stick (up/down a letter, fire the next, left back one) and
// the keyboard (A-Z, 0-9, Space, Backspace, Return), either or both
COLD static void entryUpdate(tGame *g, const tInput *pIn) {
	uint8_t isKeyDone = hiEditKey(&g->edit, &g->hi, pIn->key ? pIn->key : HI_KEY_NONE);
	uint8_t isStickDone = hiEditUpdate(&g->edit, &g->hi, pIn->dx, pIn->dy, pIn->fire);
	if(isKeyDone || isStickDone) {
		g->scoresChanged = 1;
		g->scoresNext = GS_TITLE;
		g->titleArmed = 0;
		setState(g, GS_SCORES, SCORES_FRAMES);
	}
}

// ------------------------------------------------------------ the demo ---
// A recorded trip (the inputs of tests/rescue.agk): from the base to the
// nearest barracks, shoot it open, take 16 aboard, fly them home. Runs of
// {frames, input bits}: 1 left, 2 right, 4 up, 8 down, 16 fire.
#define DI_L 1
#define DI_R 2
#define DI_U 4
#define DI_D 8
#define DI_F 16
static const uint8_t s_pDemo[][2] = {
	{126, 0}, {30, DI_U}, {170, DI_L}, {60, 0}, {70, DI_D}, {1, DI_F}, {25, 0}, {1, DI_F},
	{250, 0}, {70, 0}, {30, DI_U}, {180, DI_R}, {50, 0}, {70, DI_D}, {250, 0}, {70, 0},
};
#define DEMO_RUNS (sizeof(s_pDemo) / sizeof(s_pDemo[0]))

COLD void logicStartDemo(tGame *g) {
	g->demoDifficulty = g->difficulty;
	g->difficulty = DIFFICULTY_NORMAL;
	g->lfsr = 0xACE1;     // as at boot: the recording's game, frame for frame
	g->frame = 11;        // (its first frame's number: the same odd and even frames)
	logicStartGame(g);
	g->demo = 1;
	g->demoRun = 0;
	g->demoLeft = s_pDemo[0][0];
}

uint8_t logicDemoInput(tGame *g, tInput *pOut) {
	if(g->demoRun >= DEMO_RUNS) return 0;
	uint8_t b = s_pDemo[g->demoRun][1];
	pOut->dx = (int8_t)((b & DI_L) ? -1 : (b & DI_R) ? 1 : 0);
	pOut->dy = (int8_t)((b & DI_U) ? -1 : (b & DI_D) ? 1 : 0);
	pOut->fire = (uint8_t)((b & DI_F) != 0);
	pOut->fire2 = 0;
	if(!--g->demoLeft && ++g->demoRun < DEMO_RUNS) g->demoLeft = s_pDemo[g->demoRun][0];
	return 1;
}

COLD static void demoEnd(tGame *g) {
	g->demo = 0;
	g->difficulty = g->demoDifficulty;
	g->score = 0;
	logicStartMission(g, 0);   // a fresh battlefield behind the title
	setState(g, GS_TITLE, 25);
	g->titleArmed = 0;
}

COLD void logicChopperRespawn(tGame *g) {
	tChopper *c = &g->chop;
	uint8_t *p = (uint8_t *)c;
	for(uint16_t i = 0; i < sizeof(*c); ++i) p[i] = 0;
	c->x = logicIsW3(g) ? (g->world == W4_WORLD ? W4_M10_START_X : W3_START_X) : logicIsW2(g) ? W2_START_X : START_X;
	c->y = logicIsW3(g) ? logicW3FloorAt(c->x) : GROUND_Y;   // (world 3: on its pad bed)
	c->landed = 1;
	c->alive = 1;
	c->face = FACE_LEFT;
	c->faceTarget = FACE_LEFT;
	c->lastSide = FACE_LEFT;
	c->prevFire = 1;   // a held fire from the menu doesn't shoot
	c->prevFire2 = 1;
	g->unloadTimer = UNLOAD_FRAMES;
	g->winch = 0;
	g->winchSlip = 0;
}

// World 2's boats, placed by the map (docs/CONTENT-PLAN.md 4.2: a garrison is fixed and seen
// from afar): a stretch of sea each, the armed ones from the skill that meets them. A boat
// keeps its slot whether it is there or not (a lower skill leaves the slot empty).
COLD static void padsSet(tGame *g);
COLD static void w3Place(tGame *g);
COLD static void w4MapSet(uint8_t isW4, uint8_t isPlain);
COLD static void w3Respawn(tGame *g);
static void w3WorldUpdate(tGame *g);
COLD static uint8_t routeMap3(const tGame *g, tRouteMark *pOut);
COLD static void radarsPlace(tGame *g);
COLD static void destroyerPlace(tGame *g);
static uint16_t gustGap(tGame *g);
typedef struct { int16_t x0, x1; uint8_t kind, minSkill; } tBoatPlace;
static const tBoatPlace s_pBoatPlace[MISSION_COUNT][BOAT_MAX] = {
	{{560, 980, BOAT_PATROL, 0}, {1690, 1890, BOAT_GUN, 1}, {2450, 2900, BOAT_GUN, 2}, {3620, 3960, BOAT_PATROL, 0}},
	{{560, 1000, BOAT_GUN, 1}, {2450, 2680, BOAT_GUN, 1}, {0, 0, BOAT_GUN, 1}, {2680, 2900, BOAT_GUN, 3},
		{3620, 3960, BOAT_PATROL, 0}},
	{{540, 1020, BOAT_GUN, 1}, {0, 0, BOAT_GUN, 1}, {0, 0, BOAT_GUN, 1}, {0, 0, BOAT_GUN, 2},
		{560, 780, BOAT_GUN, 4}, {3620, 3960, BOAT_PATROL, 0}},   // (the strait's two slots are the destroyer's, slice E)
};

COLD static void boatsPlace(tGame *g) {
	g->atkWait = 0;
	g->atkLast = 0;
	g->wet = 0;
	g->splashTimer = 0;
	uint8_t ubSkill = g->difficulty ? g->difficulty : DIFFICULTY_NORMAL;   // (GODMODE plays as normal)
	for(uint8_t i = 0; i < BOAT_MAX; ++i) {
		tBoat *b = &g->pBoats[i];
		const tBoatPlace *p = &s_pBoatPlace[g->mission][i];
		b->active = logicIsW2(g) && p->x1 && ubSkill >= p->minSkill;
		if(!b->active) continue;
		b->kind = p->kind;
		b->x0 = p->x0;
		b->x1 = p->x1;
		b->x = (int16_t)((p->x0 + p->x1) >> 1);
		b->dir = -1;
		b->hp = p->kind == BOAT_GUN ? 3 : 2;
		b->tell = 0;
		b->fireAnim = 0;
		b->cool = (uint8_t)(60 + i * 30);   // (a quiet start)
		b->phase = 0;
	}
}

static const uint8_t *s_pW3HIn, *s_pW3FIn, *s_pW3C;   // (zero: the built-in map; bss, not data)
_Static_assert(W4_HOME_X0 == W4_M10_PAD_COL0 * 16 && W4_HOME_X1 == (W4_M10_PAD_COL1 + 1) * 16 - 1 && W4_HOME_CX == W4_M10_START_X, "logic.h's home pad is the map's");
static const tW4Site g_pW4M10Sites[BARRACKS_COUNT] = {{42}, {78}, {106}, {181}};   // (SPEC 14.15: the dock shed at x 672, then three towers' roofs)
// World 4 mission 10's AA nest (SPEC 14.17, 14.23): left edge and top of the box, world px: on the baked dock crane's counterweight deck (the crane's left edge + 22,
// the deck's lit top line 147 = the 76 px crane's top + 14, the nest's 24 rows above it)
static const int16_t g_pW4M10NestX[W3_NEST_MAX] = {W4_CRANE_X + 22};
static const int16_t g_pW4M10NestTop[W3_NEST_MAX] = {W4_NEST_DECK ? 209 - 76 + 14 - 24 : 209 - 24};   // (the crane stands 27 px up: its surface is y 209)
COLD uint8_t logicW4SiteCount(void) { return BARRACKS_COUNT; }
COLD const tW4Site *logicW4Site(uint8_t i) { return &g_pW4M10Sites[i]; }
static const uint8_t g_pW4M10FlagsP[W4_MAP_COLS] = {   // g_pW4M10Flags plus W4_F_PAD on the right three columns of each site (the test checks it against the sites; a loop over the map at the world load cost 10 points of that picture)
	2, 2, 2, 2, 32, 32, 32, 32, 32, 2, 2, 2, 2, 2, 2, 4,
	4, 4, 4, 4, 2, 2, 2, 2, 64, 64, 2, 2, 2, 2, 2, 2,
	2, 128, 0, 0, 0, 128, 0, 0, 128, 128, 0, 0, 0, 1, 1, 1,
	128, 0, 0, 0, 0, 128, 0, 0, 0, 0, 0, 128, 128, 0, 0, 0,
	128, 0, 0, 0, 0, 128, 0, 0, 0, 0, 128, 0, 0, 0, 0, 0,
	0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
	0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1,
	0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
	0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
	0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
	0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
	0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0,
	0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
	0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0,
};

// The plain level: no penthouse, pad bed or roof (jobs 2-3's levels stay the bare terrain they were: the barracks and people are as the engine always had them there)
COLD static void w4Strip(tGame *g) {
	g->w4People = 0;
	s_pW3FIn = g_pW4M10Flags;
}

COLD void logicStartMission(tGame *g, uint8_t ubMission) {
	g->mission = ubMission;
	g->beamTest = 0;
	g->w4People = g->world == W4_WORLD && !g->w4Plain;
	w4MapSet(g->world == W4_WORLD, g->w4Plain);   // (world 4's flat map in, or out again: before the chopper is placed on it)
	g->trip = 0;
	g->tankKills = 0;
	g->quotaMsg = 0;
	for(uint8_t i = 0; i < SMOKE_MAX; ++i) g->pSmoke[i].active = 0;
	g->aboard = 0;
	g->saved = 0;
	g->killed = 0;
	g->lit.age = g->lit.dwell = 0;
	g->spawnTimer = (uint16_t)(700 - ubMission * 150);   // a quiet start
	g->wxFall = 0x8000;
	g->wxDrift = 0;
	// (world 2's barracks stand on its four islands, the people wander about half way to the pad)
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		g->pBarracks[b].x = logicIsW3(g) ? (int16_t)(g_pW3LodgeX[b] + 26) : logicIsW2(g) ? g_pIslands[b].barracksX : s_pBarracksX[b];   // (world 3: the lodge's centre; its pad is 64 px right of it)
		g->pBarracks[b].wx = logicIsW3(g) ? (int16_t)(g->pBarracks[b].x + 32) : logicIsW2(g) ? (int16_t)((g_pIslands[b].barracksX + g_pIslands[b].padX) >> 1) : g->pBarracks[b].x;
		g->pBarracks[b].hp = 2;
		g->pBarracks[b].released = 0;
		g->pBarracks[b].timer = 0;
	}
	if(g->world == W4_WORLD && !g->w4Plain) {   // (SPEC 14.15: the penthouse's centre, and the roof's centre for the people to wander about)
		for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
			g->pBarracks[b].x = (int16_t)(g_pW4M10Sites[b].col * 16 + 24);
			g->pBarracks[b].wx = (int16_t)(g_pW4M10Sites[b].col * 16 + 48);
		}
	}
	else if(g->world != W4_WORLD) { g->w4Plain = g->w4Pad = 0; }
	g->hangarEnd = (int16_t)(logicHangarX(g) + (g->world == W4_WORLD ? W4_M10_DOOR_X - W4_M10_HANGAR_X : 12));
	g->deckOn = logicIsW2(g) && (ubMission == 1 || ubMission == 2);   // (mission 5: a moored ship, mission 6: a sinking freighter, in place of the third island's barracks)
	g->deckLeft = g->deckOn ? DECK_PEOPLE : 0;
	g->deckTimer = 0;
	g->winch = 0;
	g->winchSlip = 0;
	g->sinkTimer = 0;
	g->sinkStage = 0;
	g->sunk = 0;
	g->deckLost = 0;
	g->sinkTotal = (g->deckOn && ubMission == 2) ? (uint16_t)(logicSinkSeconds(g->difficulty) * 50) : 0;
	if(g->deckOn) {
		tBarracks *pD = &g->pBarracks[DECK_BARRACKS];
		pD->x = pD->wx = (int16_t)(ubMission == 2 ? FRTR_X + FRTR_BOX_DX + 12 : (DECK_BOX_X0 + DECK_BOX_X1) >> 1);   // (the HUD radar's dot; nothing to shoot open, nobody to release)
		pD->hp = 0;
		pD->released = HOSTAGES_PER_BARRACKS;
	}
	if(g->w4Plain) w4Strip(g);   // (the plain level: no roof or pad bed)
	for(uint8_t i = 0; i < HOSTAGE_COUNT; ++i) {
		tHostage *h = &g->pHostages[i];
		h->home = (int8_t)(i / HOSTAGES_PER_BARRACKS);
		h->state = HS_INSIDE;
		h->x = g->pBarracks[h->home].x;
		h->anim = 0;
		h->timer = 0;
		h->dir = 1;
	}
	g->outCount = 0;
	for(uint8_t i = 0; i < TANK_MAX; ++i) g->pTanks[i].active = 0;
	for(uint8_t i = 0; i < JET_MAX; ++i) { g->pJets[i].active = 0; g->pJets[i].cool = (uint16_t)((logicIsW2(g) ? W2_JET_FIRST : 100) + i * 120); }
	g->landFrames = 0; g->airGrace = 0; g->jetWait = 0; g->jetsTrip = 0;
	for(uint8_t i = 0; i < MINE_MAX; ++i) g->pMines[i].active = 0;
	for(uint8_t i = 0; i < SHOT_MAX; ++i) g->pShots[i].active = 0;
	for(uint8_t i = 0; i < ESHOT_MAX; ++i) g->pEShots[i].active = 0;
	for(uint8_t i = 0; i < BOOM_MAX; ++i) g->pBooms[i].active = 0;
	boatsPlace(g);
	radarsPlace(g);
	destroyerPlace(g);
	if(logicIsW3(g)) w3Place(g);
	if(g->world == W4_WORLD) logicBeamLevel(g);   // (SPEC 14.7: the stripped level: terrain, sky and chopper)
	g->storm = (tStorm){0};   // (the M12 storm: off until logicStormStart)
	g->gustTell = g->gustOn = g->gustFx = 0;   // (the wind: its first tell no sooner than GUST_FIRST frames into the mission)
	if(!g->gustSeed) g->gustSeed = 0xB5E1;
	g->gustTimer = (uint16_t)(GUST_FIRST + gustGap(g) - GUST_GAP_MIN);
	padsSet(g);
	logicChopperRespawn(g);
	logicCameraSnap(g);
	setState(g, GS_INTRO, INTRO_FRAMES);
}

COLD static void hintReset(tGame *g) {
	g->hint = g->hintT = g->hintShowsB = g->hintShowsS = g->hintShowsL = g->hintShowsH = g->hintShowsM = g->bombUses = 0;
	g->hintCoolB = g->hintCoolS = g->hintCoolL = g->hintCoolH = g->hintCoolM = 0;
}

COLD void logicStartGame(tGame *g) {
	hintReset(g);
	g->lives = LIVES_START;
	g->score = 0;
	g->savedTotal = 0;
	g->world = 0;
	logicStartMission(g, 0);
}

// The beam test level: world 3 mission 7 started, then stripped to what the beams are measured on (the terrain, the sky, the chopper): no
// pads, lodges or hangar drawn (w3Draw), no roofs to stop on (w3Roofs), no nests (no flak), no radar (main.c). The next mission start clears it.
COLD void logicW4Pad(tGame *g, uint8_t ubOn) { g->w4Pad = ubOn; }

COLD void logicW4Plain(tGame *g, uint8_t ubOn) {
	g->w4Plain = ubOn;
	if(g->world != W4_WORLD) return;
	if(ubOn) w4Strip(g);
	else { g->w4People = 1; s_pW3FIn = g_pW4M10FlagsP; }
	g->nestHp[0] = ubOn ? 0 : NEST_HP;   // (the crane's nest goes with the people)
}

COLD void logicBeamLevel(tGame *g) {
	g->beamTest = 1;
	for(uint8_t i = 0; i < W3_NEST_MAX; ++i) g->nestHp[i] = 0;
	if(g->world == W4_WORLD && !g->w4Plain) g->nestHp[0] = NEST_HP;   // (SPEC 14.17: the crane's nest; the plain level has none)
}

COLD void logicStartAt(tGame *g, uint8_t ubWorld, uint8_t ubMission) {
	if(g->demo || ubWorld >= WORLD_DEBUG_COUNT || ubMission >= MISSION_COUNT) return;
	if(logicIsMenu(g) || g->state == GS_ENTRY || g->state == GS_OVER || g->state == GS_VICTORY) {
		g->lives = LIVES_START;
		g->score = 0;
		g->savedTotal = 0;
		g->titleArmed = 0;
		hintReset(g);
	}
	g->world = ubWorld;
	logicStartMission(g, ubMission);
}

// ---------------------------------------------------------- difficulty ---
// Per difficulty 0..5 (0 invincible: plays like 3, normal). Tables, no maths.

static const int8_t s_pTankExtra[DIFFICULTY_MAX + 1] = {0, -2, -1, 0, 1, 2};     // tanks at once
static const int8_t s_pTankCool[DIFFICULTY_MAX + 1] = {0, 90, 30, 0, -15, -30};  // frames between shells
static const uint8_t s_pTankCoolMin[DIFFICULTY_MAX + 1] = {40, 75, 50, 40, 32, 26};
static const uint8_t s_pAimMask[DIFFICULTY_MAX + 1] = {31, 63, 63, 31, 15, 7};   // aim error: +-(mask+1)/2 px
static const uint8_t s_pJetsFrom[DIFFICULTY_MAX + 1] = {1, 3, 2, 1, 1, 0};       // trips + missions before jets
static const uint8_t s_pMinesFrom[DIFFICULTY_MAX + 1] = {2, 4, 3, 2, 1, 1};      // ... and mines
static const int16_t s_pSpawnExtra[DIFFICULTY_MAX + 1] = {0, 120, 60, 0, -40, -70};
static const int16_t s_pJetRest[DIFFICULTY_MAX + 1] = {0, 100, 60, 0, -30, -50};  // frames between jet passes (jet cool-down is 16 bits: it was 8, and skill 1's 240-303 wrapped)
// a tank's wind-up before each shell (it comes out of the time between shells:
// the rate of fire is the same, the shell is announced)
static const uint8_t s_pTankTell[DIFFICULTY_MAX + 1] = {16, 22, 18, 16, 14, 12};
static const uint8_t s_pBoatTell[DIFFICULTY_MAX + 1] = {16, 22, 18, 16, 14, 12};  // a gunboat's barrel rises and its lamp flashes this long (content plan 4.4: 22 / 18 / 16 / 14 / 12)
// World 2's pad: the widest the skill wants, px (SPEC 4.4: 96 / 80 / 64 / 56 / 48); the island's bed and the 16 px grid cut it down
static const uint8_t s_pPadWant[DIFFICULTY_MAX + 1] = {64, 96, 80, 64, 56, 48};
static const uint8_t s_pJetTell[DIFFICULTY_MAX + 1] = {16, 24, 20, 16, 14, 12};   // a jet's flash before a shot (its own table since the fairness pass: slower to react to on the low skills)
// Jets and the chopper on the ground (Paul's playtest, 2026-11-11; studio tuning): frames it must have
// sat landed, without a break, before a jet may bomb it (65535: never, the jets overfly it)
static const uint16_t s_pLandDwell[DIFFICULTY_MAX + 1] = {300, GROUND_NEVER, GROUND_NEVER, 300, 200, 150};
// How many jets may be out at once: missions 1-2, and mission 3
static const uint8_t s_pJetsMax[DIFFICULTY_MAX + 1] = {1, 1, 1, 1, 2, 2};
static const uint8_t s_pJetsMaxM3[DIFFICULTY_MAX + 1] = {2, 1, 1, 2, 2, 2};
// Jets that may appear in one trip, base pad to base pad (Paul's playtest, 2026-11-12: the far barracks)
static const uint8_t s_pJetsTrip[DIFFICULTY_MAX + 1] = {5, 2, 3, 5, 6, 6};
// World 2's jets (SPEC 6, "Jets in world 2"; Paul's playtest, 2026-11-14: mission 4 at skill 3 had no airplanes; decided
// 2026-11-17: mission 4 at skill 3-5 from the first trip, the first jet late in it, W2_JET_FIRST), by the
// mission within the world (4 / 5 / 6) and the skill. The trip they begin on (a trip is one delivery home: 255 = none
// at this skill, so skill 1-2 in mission 4 and skill 1 in mission 5 stay gentle) and the jets that may appear in a trip
static const uint8_t s_pW2JetsFrom[3][DIFFICULTY_MAX + 1] = {
	{0, 255, 255, 0, 0, 0},
	{0, 255, 2, 0, 0, 0},
	{0, 3, 1, 0, 0, 0},
};
static const uint8_t s_pW2JetsTrip[3][DIFFICULTY_MAX + 1] = {
	{3, 0, 0, 3, 4, 5},
	{4, 0, 2, 4, 5, 6},
	{5, 1, 3, 5, 6, 6},
};

// The strait destroyer (SPEC 11, slice E): a turret's wind-up before each shell (the plan's 28 / 24 / 20 / 18 / 16) and its rest between shells
// (tell included); an AA gun's wind-up to its burst (the plan's ranging puff 26 / 22 / 18 / 15 / 12) and its rest after a burst
// (the plan's gap 120 / 100 / 85 / 70 / 60); the flak shots that may be live at once
static const uint8_t s_pDestTell[DIFFICULTY_MAX + 1] = {20, 28, 24, 20, 18, 16};
static const uint8_t s_pDestGap[DIFFICULTY_MAX + 1] = {120, 170, 140, 120, 100, 85};
static const uint8_t s_pAaTell[DIFFICULTY_MAX + 1] = {18, 26, 22, 18, 15, 12};
static const uint8_t s_pAaGap[DIFFICULTY_MAX + 1] = {85, 120, 100, 85, 70, 60};
static const uint8_t s_pAaLive[DIFFICULTY_MAX + 1] = {1, 1, 1, 1, 2, 2};

// The winch window by skill (SPEC 11, "Winch and loading polish"; skill 5 is slice C's 24 x 20 box, 0.5 px/frame, no grace); GODMODE as normal
const uint8_t g_pWinchGrow[DIFFICULTY_MAX + 1] = {8, 16, 12, 8, 4, 0};      // px added to each side of the 24 px box: 56 / 48 / 40 / 32 / 24 wide
const uint8_t g_pWinchUp[DIFFICULTY_MAX + 1] = {28, 36, 32, 28, 24, 20};    // the box's height above its floor
const uint8_t g_pWinchTol[DIFFICULTY_MAX + 1] = {16, 24, 20, 16, 12, 8};    // the hover speed limit, 1/16 px a frame (1.5 / 1.25 / 1 / 0.75 / 0.5 px)
const uint8_t g_pWinchGrace[DIFFICULTY_MAX + 1] = {12, 24, 18, 12, 6, 0};   // frames the rope stays down out of the box
const uint8_t g_pWinchCatch[DIFFICULTY_MAX + 1] = {8, 12, 12, 8, 0, 0};     // the capture ring (px); 0: no pull and no settle (skill 4-5)

// Every per-difficulty table, for the unit test that index 0 (GODMODE) equals
// index 3 (normal) in each. A new table goes in this list.
static const tDiffTable s_pDiffTables[] = {
	{"tankExtra", s_pTankExtra, sizeof(s_pTankExtra[0])},
	{"tankCool", s_pTankCool, sizeof(s_pTankCool[0])},
	{"tankCoolMin", s_pTankCoolMin, sizeof(s_pTankCoolMin[0])},
	{"aimMask", s_pAimMask, sizeof(s_pAimMask[0])},
	{"jetsFrom", s_pJetsFrom, sizeof(s_pJetsFrom[0])},
	{"minesFrom", s_pMinesFrom, sizeof(s_pMinesFrom[0])},
	{"spawnExtra", s_pSpawnExtra, sizeof(s_pSpawnExtra[0])},
	{"jetRest", s_pJetRest, sizeof(s_pJetRest[0])},
	{"tankTell", s_pTankTell, sizeof(s_pTankTell[0])},
	{"jetTell", s_pJetTell, sizeof(s_pJetTell[0])},
	{"boatTell", s_pBoatTell, sizeof(s_pBoatTell[0])},
	{"padWant", s_pPadWant, sizeof(s_pPadWant[0])},
	{"landDwell", s_pLandDwell, sizeof(s_pLandDwell[0])},
	{"jetsMax", s_pJetsMax, sizeof(s_pJetsMax[0])},
	{"jetsMaxM3", s_pJetsMaxM3, sizeof(s_pJetsMaxM3[0])},
	{"jetsTrip", s_pJetsTrip, sizeof(s_pJetsTrip[0])},
	{"w2JetsFromM4", s_pW2JetsFrom[0], sizeof(s_pW2JetsFrom[0][0])},
	{"w2JetsFromM5", s_pW2JetsFrom[1], sizeof(s_pW2JetsFrom[0][0])},
	{"w2JetsFromM6", s_pW2JetsFrom[2], sizeof(s_pW2JetsFrom[0][0])},
	{"w2JetsTripM4", s_pW2JetsTrip[0], sizeof(s_pW2JetsTrip[0][0])},
	{"w2JetsTripM5", s_pW2JetsTrip[1], sizeof(s_pW2JetsTrip[0][0])},
	{"w2JetsTripM6", s_pW2JetsTrip[2], sizeof(s_pW2JetsTrip[0][0])},
	{"destTell", s_pDestTell, sizeof(s_pDestTell[0])},
	{"destGap", s_pDestGap, sizeof(s_pDestGap[0])},
	{"aaTell", s_pAaTell, sizeof(s_pAaTell[0])},
	{"aaGap", s_pAaGap, sizeof(s_pAaGap[0])},
	{"aaLive", s_pAaLive, sizeof(s_pAaLive[0])},
	{"winchGrow", g_pWinchGrow, sizeof(g_pWinchGrow[0])},
	{"winchUp", g_pWinchUp, sizeof(g_pWinchUp[0])},
	{"winchTol", g_pWinchTol, sizeof(g_pWinchTol[0])},
	{"winchGrace", g_pWinchGrace, sizeof(g_pWinchGrace[0])},
	{"winchCatch", g_pWinchCatch, sizeof(g_pWinchCatch[0])},
};

const tDiffTable *logicDiffTables(uint8_t *pCount) {
	*pCount = (uint8_t)(sizeof(s_pDiffTables) / sizeof(s_pDiffTables[0]));
	return s_pDiffTables;
}

void logicSetDifficulty(tGame *g, uint8_t ubLevel) {
	if(ubLevel > DIFFICULTY_MAX) return;
	g->difficulty = ubLevel;
	padsSet(g);
}

// (world 2: no enemies in its display slice; the gameplay slice gives it its own)
uint8_t logicTankLimit(const tGame *g) {
	if(g->world) return 0;
	int16_t n = (int16_t)(1 + g->trip + g->mission + s_pTankExtra[g->difficulty]);
	return (uint8_t)(n < 1 ? 1 : n > TANK_MAX ? TANK_MAX : n);
}

uint8_t logicJetsOn(const tGame *g) {
	if(g->world) {
		if(logicIsW3(g)) return 0;   // (the pilot has no jets)
		uint8_t ubFrom = s_pW2JetsFrom[g->mission][g->difficulty];
		return ubFrom != 255 && g->trip >= ubFrom;
	}
	return g->trip + g->mission >= s_pJetsFrom[g->difficulty];
}

uint8_t logicJetsPossible(const tGame *g) {
	return logicIsW2(g) && s_pW2JetsFrom[g->mission][g->difficulty] != 255;
}

uint8_t logicMinesOn(const tGame *g) {
	return !g->world && g->trip + g->mission >= s_pMinesFrom[g->difficulty];
}

uint8_t logicTankTell(const tGame *g) {
	return s_pTankTell[g->difficulty];
}

uint8_t logicJetTell(const tGame *g) {
	return s_pJetTell[g->difficulty];
}

uint8_t logicBoatTell(const tGame *g) {
	return s_pBoatTell[g->difficulty];
}
uint8_t logicPatrolArmed(const tGame *g) {
	return logicIsW2(g) && (g->mission >= 1 || g->difficulty >= 3);   // M5 on; M4 too from skill 3 (Paul, 2026-11-14: M4 was too easy)
}
// A boat's extra speed-up per skill (frames off the pause between shells, on top of the tank table)
static const int8_t s_pBoatCool[DIFFICULTY_MAX + 1] = {0, 0, 0, -15, -25, -30};
uint8_t logicBoatGap(const tGame *g) {
	int16_t wCool = (int16_t)(TANK_GAP_BASE - g->mission * 20 + s_pTankCool[g->difficulty] + s_pBoatCool[g->difficulty]);
	uint8_t ubMin = s_pTankCoolMin[g->difficulty];
	return (uint8_t)(wCool < ubMin ? ubMin : wCool);
}
uint8_t logicPatrolTell(const tGame *g) {
	return (uint8_t)(s_pBoatTell[g->difficulty] + PATROL_TELL_EXTRA);
}

// ---------------------------------------------------- world 2: the land ---

COLD uint8_t logicOnWater(int16_t x) {
	for(uint8_t i = 0; i < W2_ISLANDS; ++i) {
		if(x >= g_pIslands[i].x0 && x < g_pIslands[i].x1) return 0;
	}
	return 1;
}

// Each pad's width for the skill: the widest the skill wants that the bed takes, on the 16 px grid
COLD static void padsSet(tGame *g) {
	for(uint8_t i = 0; i < W2_ISLANDS; ++i) {
		uint8_t w = s_pPadWant[g->difficulty];
		if(w > g_pIslands[i].bedPx) w = g_pIslands[i].bedPx;
		g->padPx[i] = (uint8_t)(32 + ((w - 32) & ~15));
	}
}

uint8_t logicPadAt(const tGame *g, int16_t x) {
	for(uint8_t i = 0; i < W2_ISLANDS; ++i) {
		if(absw((int16_t)(x - g_pIslands[i].padX)) <= (g->padPx[i] >> 1) + PAD_TOLERANCE) return i;
	}
	return 0xFF;
}

COLD static uint8_t basePadW2(const tGame *g, int16_t x) {
	return logicPadAt(g, x) == W2_BASE_ISLAND;
}

// (world 1's base pad stays two compares: this runs every frame)
static inline uint8_t onBasePad(const tGame *g, int16_t x) {
	return g->world ? (logicIsW3(g) ? logicW3OnBasePad(x) : basePadW2(g, x)) : (x >= BASE_PAD_X0 && x <= BASE_PAD_X1);
}

uint8_t logicOnBasePad(const tGame *g, int16_t x) {
	return onBasePad(g, x);
}

uint16_t logicGroundDwell(const tGame *g) {
	return s_pLandDwell[g->difficulty];
}

uint8_t logicJetsTripMax(const tGame *g) {
	if(g->world) return logicIsW3(g) ? 0 : s_pW2JetsTrip[g->mission][g->difficulty];
	return s_pJetsTrip[g->difficulty];
}

uint8_t logicJetsMax(const tGame *g) {
	return g->mission >= MISSION_COUNT - 1 ? s_pJetsMaxM3[g->difficulty] : s_pJetsMax[g->difficulty];
}

const int16_t g_pTurretDx[DEST_TURRETS] = {-7, 122};
uint8_t logicDestTell(const tGame *g) { return s_pDestTell[g->difficulty]; }
uint8_t logicDestGap(const tGame *g) { return s_pDestGap[g->difficulty]; }
uint8_t logicAaTell(const tGame *g) { return s_pAaTell[g->difficulty]; }
uint8_t logicAaGap(const tGame *g) { return s_pAaGap[g->difficulty]; }
uint8_t logicAaLive(const tGame *g) { return s_pAaLive[g->difficulty]; }

const uint8_t g_pFrtrFloor[FRTR_STAGES] = {230, 230, 230, 229};
// The plan's timer table (CONTENT-PLAN 4.4): 120 / 105 / 90 / 75 / 60 s by skill 1-5, GODMODE as normal
static const uint8_t s_pSinkSecs[DIFFICULTY_MAX + 1] = {90, 120, 105, 90, 75, 60};
uint8_t logicSinkSeconds(uint8_t ubDifficulty) { return ubDifficulty <= DIFFICULTY_MAX ? s_pSinkSecs[ubDifficulty] : 0; }

// a / b for a < 65536 * b: one DIVU on the 68000 (the maths library has no 16-bit divide)
static inline uint16_t divu16(uint32_t a, uint16_t b) {
#if defined(__mc68000__)
	__asm__("divu.w %1,%0" : "+d"(a) : "dmi"(b));
	return (uint16_t)a;
#else
	return (uint16_t)(a / b);
#endif
}

uint8_t logicSinkBar(const tGame *g) {
	if(!g->deckOn || g->mission != 2 || g->sunk || !g->deckLeft || !g->sinkTotal) return 0;
	uint16_t uwUnit = (uint16_t)(g->sinkTotal >> 5);
	return (uint8_t)divu16((uint32_t)(uint16_t)((g->sinkTotal - g->sinkTimer) >> 5) * SINK_BAR_PX, uwUnit ? uwUnit : 1);
}

// Where the site is (mission 5 the ship, mission 6 the freighter) and where its floor is: the ship's deck edge, or the hold's coaming
// following the tilt
static inline int16_t siteLeft(const tGame *g) { return g->mission == 2 ? FRTR_X : DECK_X; }
static inline int16_t siteFloor(const tGame *g) { return g->mission == 2 ? (int16_t)g_pFrtrFloor[g->sinkStage] : DECK_Y; }
static inline int16_t siteBoxX0(const tGame *g) { return g->mission == 2 ? FRTR_X + FRTR_BOX_DX : DECK_BOX_X0; }

void logicWinchBox(const tGame *g, int16_t *pX0, int16_t *pX1, int16_t *pTopY) {
	*pX0 = (int16_t)(siteBoxX0(g) - g_pWinchGrow[g->difficulty]);
	*pX1 = (int16_t)(siteBoxX0(g) + 23 + g_pWinchGrow[g->difficulty]);
	*pTopY = (int16_t)(siteFloor(g) - g_pWinchUp[g->difficulty]);
}

// The people drawn waving on the deck: ceil(waiting * DECK_GROUP_MAX / DECK_PEOPLE), the one on the rope not counted (SPEC 11, "Winch and loading polish")
_Static_assert(DECK_PEOPLE == 16, "the group's count is a shift by 4");
uint8_t logicDeckGroup(const tGame *g) {
	uint8_t ubWaiting = (uint8_t)(g->deckLeft - (g->deckLeft && g->winch >= DECK_ROPE_SET ? 1 : 0));
	return (uint8_t)((ubWaiting * DECK_GROUP_MAX + DECK_PEOPLE - 1) >> 4);
}

uint8_t logicGustsOn(const tGame *g) {
	return logicIsW2(g) && g->mission >= 1 && g->difficulty != 1;
}

// World 2's wind (SPEC 11, slice B). The gust's own random: a 16-bit xorshift, so the game's LFSR (the jets, the aim) is not disturbed
// v % (GUST_GAP_MAX - GUST_GAP_MIN + 1) for v < 512: one DIVU on the 68000 (the maths library has no 16-bit modulo)
static inline uint16_t gustMod(uint16_t v) {
#if defined(__mc68000__)
	uint32_t r = v;
	__asm__("divu.w %1,%0" : "+d"(r) : "dmi"((uint16_t)(GUST_GAP_MAX - GUST_GAP_MIN + 1)));
	return (uint16_t)(r >> 16);
#else
	return (uint16_t)(v % (GUST_GAP_MAX - GUST_GAP_MIN + 1));
#endif
}

static uint16_t gustGap(tGame *g) {
	uint16_t s = g->gustSeed;
	s ^= (uint16_t)(s << 7);
	s ^= (uint16_t)(s >> 9);
	s ^= (uint16_t)(s << 8);
	g->gustSeed = s;
	return (uint16_t)(GUST_GAP_MIN + gustMod(s & 511));
}

// The winch hover (SPEC 11, slice C): the chopper alive in the 24 x 20 box above the ship deck, hardly moving, people left on the deck and
// room in the cabin. winch counts its frames (saturating); once the rope is set (DECK_ROPE_SET) a person climbs every DECK_PERSON_FRAMES.
// Out of the box the climb is paused: deckTimer is kept. (Defined before the wind: its tests ask for it.)
// Skill 4-5: the wind acts anywhere; skill 2-3: not within GUST_BARRACKS_CLEAR px of a barracks
static uint8_t gustClear(const tGame *g) {
	if(g->difficulty >= 4) return 1;
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		if(absw((int16_t)(g->chop.x - g->pBarracks[b].x)) < GUST_BARRACKS_CLEAR) return 0;
	}
	return 1;
}

// The freighter's timer, in play only (not on the card, not while the chopper is down): a stage a quarter of it; at the end it sinks and the
// people still aboard are lost (killed: the mission's count still reaches 64)
static void frtrTick(tGame *g) {
	if(g->sunk || !g->deckLeft || g->state != GS_PLAY) return;
	++g->sinkTimer;
	uint16_t uwStep = (uint16_t)(g->sinkTotal >> 2);
	uint8_t ubStage = g->sinkTimer >= 3 * uwStep ? 3 : g->sinkTimer >= 2 * uwStep ? 2 : g->sinkTimer >= uwStep ? 1 : 0;
	if(ubStage != g->sinkStage) {
		g->sinkStage = ubStage;
		g->events3 |= EV3_SINKSTAGE;
	}
	if(g->sinkTimer < g->sinkTotal) return;
	for(uint8_t k = 0; k < g->deckLeft; ++k) {
		tHostage *h = &g->pHostages[DECK_BARRACKS * HOSTAGES_PER_BARRACKS + (DECK_PEOPLE - g->deckLeft) + k];
		h->state = HS_DEAD;
		h->timer = 0;
		++g->killed;
	}
	g->deckLost = g->deckLeft;
	g->deckLeft = 0;
	g->sunk = 1;
	g->winch = 0;
	g->events |= EV_DIED;
	g->events3 |= EV3_SUNK;
	boomAt(g, (int16_t)(FRTR_X + 64), 232);
}

__attribute__((noinline)) static void winchUpdate(tGame *g) {
	tChopper *c = &g->chop;
	if(g->mission == 2) frtrTick(g);
	if(!(c->alive && !c->landed && g->deckLeft && !g->sunk && g->aboard < CABIN_MAX)) { g->winch = g->winchSlip = 0; return; }   // (nothing to winch: no grace)
	uint8_t ubSkill = g->difficulty;
	int16_t wX0, wX1, wTop, wFloor = siteFloor(g);
	logicWinchBox(g, &wX0, &wX1, &wTop);
	int16_t wTol = g_pWinchTol[ubSkill];
	uint8_t isLow = c->y >= wTop && c->y <= wFloor;
	uint8_t isIn = isLow && c->x >= wX0 && c->x <= wX1 && absw(c->vx) <= wTol && absw(c->vy) <= wTol;
	if(!isIn) {
		// skill 1-3: the capture ring pulls a slow chopper beside the box in, half a pixel a frame (the pad guide's nudge)
		if(g_pWinchCatch[ubSkill] && isLow && (g->frame & 1) && absw(c->vx) <= 2 * wTol) {
			if(c->x < wX0 && c->x >= wX0 - g_pWinchCatch[ubSkill]) ++c->x;
			else if(c->x > wX1 && c->x <= wX1 + g_pWinchCatch[ubSkill]) --c->x;
		}
		// the rope stays down for the skill's grace (the climb is paused), then it is drawn up
		if(g->winch && g->winchSlip < g_pWinchGrace[ubSkill]) ++g->winchSlip;
		else g->winch = g->winchSlip = 0;
		return;
	}
	g->winchSlip = 0;
	if(!g->winch) g->events3 |= EV3_WINCHSTART;
	if(g->winch < 255) ++g->winch;
	if(g_pWinchCatch[ubSkill] && g->winch >= DECK_ROPE_SET) {   // skill 1-3: settle, a released stick stops twice as fast (less than the stick's push: it never holds)
		if(c->vx > 0) --c->vx;
		else if(c->vx < 0) ++c->vx;
	}
	if(g->winch < DECK_ROPE_SET || ++g->deckTimer < DECK_PERSON_FRAMES) return;
	g->deckTimer = 0;
	g->pHostages[DECK_BARRACKS * HOSTAGES_PER_BARRACKS + (DECK_PEOPLE - g->deckLeft)].state = HS_ABOARD;
	--g->deckLeft;
	++g->aboard;
	g->events |= EV_BOARD;
	g->events3 |= EV3_WINCHBOARD;
}

__attribute__((noinline)) static void windUpdate(tGame *g) {
	if(!logicGustsOn(g)) { g->gustTell = g->gustOn = 0; return; }
	tChopper *c = &g->chop;
	if(g->gustTell || g->gustOn) {
		if(c->landed || g->winch || !c->alive) {   // (a landed or winching chopper is never pushed: what is left is dropped, then a calm)
			g->gustTell = g->gustOn = 0;
			g->gustTimer = gustGap(g);
			return;
		}
		if(g->gustTell) {
			if(!--g->gustTell) { g->gustOn = GUST_FRAMES; g->events3 |= EV3_GUST; }
			return;
		}
		if(gustClear(g)) {
			subStep(&c->x, GUST_PUSH, &g->gustFx);
			if(c->x > logicWorldW(g) - 24) c->x = (int16_t)(logicWorldW(g) - 24);
		}
		if(!--g->gustOn) g->gustTimer = gustGap(g);
		return;
	}
	if(g->gustTimer) { --g->gustTimer; return; }
	if(!c->landed && !g->winch && c->alive && !g->airGrace && gustClear(g)) {
		g->gustTell = GUST_TELL_FRAMES;
		g->events3 |= EV3_GUSTTELL;
	}
}

// A radar site's jet zone (SPEC 11, "World 2, slice 2"): 1200 px around it, cut at the left edge of the map and at the
// base island's approach (W2_JET_SAFE_X, where no jet starts anyway): what the HUD and the card show red is exactly
// where a jet can start
static int16_t zoneLo(int16_t x) { return (int16_t)(x < RADAR_ZONE_HALF ? 0 : x - RADAR_ZONE_HALF); }
static int16_t zoneHi(int16_t x) { return (int16_t)(x + RADAR_ZONE_HALF > W2_JET_SAFE_X ? W2_JET_SAFE_X : x + RADAR_ZONE_HALF); }

uint8_t logicJetZone(const tGame *g, int16_t x) {
	if(!logicIsW2(g) || !g->radarCount) return 1;   // (world 1 and mission 4 have no sites: a jet may start anywhere)
	for(uint8_t i = 0; i < g->radarCount; ++i) {
		const tRadar *r = &g->pRadars[i];
		if(r->alive && x >= zoneLo(r->x) && x <= zoneHi(r->x)) return 1;
	}
	return 0;
}

uint8_t logicRadarZones(const tGame *g, tZone *pOut, uint8_t ubAll) {
	uint8_t n = 0;
	for(uint8_t i = 0; i < g->radarCount; ++i) {
		const tRadar *r = &g->pRadars[i];
		if(!r->alive && !ubAll) continue;
		pOut[n].lo = zoneLo(r->x);
		pOut[n].hi = zoneHi(r->x);
		++n;
	}
	return n;
}

// World 2's radar sites, placed by the map: missions 5 and 6 only, on the islands' flat ground (art/world2/tilemap.txt:
// the second island's east end, the fourth's, and for mission 6 the first's), the same at every skill. Zones: 1008-2208,
// 2816-3800 and (mission 6) 0-1040: the sea between the second and fourth island, 2208-2816, is the strait, free of jets.
static const int16_t s_pRadarPlace[MISSION_COUNT][RADAR_MAX] = {{0, 0, 0}, {1608, 3416, 0}, {440, 1608, 3416}};

COLD uint8_t logicRadarSites(uint8_t ubMission, int16_t *pX) {
	uint8_t n = 0;
	for(uint8_t i = 0; ubMission < MISSION_COUNT && i < RADAR_MAX; ++i) {
		if(s_pRadarPlace[ubMission][i]) pX[n++] = s_pRadarPlace[ubMission][i];
	}
	return n;
}

COLD void logicRadarZoneOf(int16_t x, tZone *pZ) {
	pZ->lo = zoneLo(x);
	pZ->hi = zoneHi(x);
}

COLD static void radarsPlace(tGame *g) {
	int16_t pX[RADAR_MAX];
	g->radarCount = 0;
	g->evRadar = 0;
	for(uint8_t i = 0, n = logicIsW2(g) ? logicRadarSites(g->mission, pX) : 0; i < n; ++i) {
		tRadar *r = &g->pRadars[g->radarCount++];
		r->x = pX[i];
		r->alive = 1;
		r->hp = RADAR_HP;
	}
}

// --------------------------------------------------------------- hostages ---

void logicHostageOut(tGame *g, uint8_t i, uint8_t ubState, int16_t x) {
	tHostage *h = &g->pHostages[i];
	uint8_t isOut = h->state == HS_FREE || h->state == HS_TO_CHOPPER || h->state == HS_TO_HANGAR ||
		(h->state == HS_DEAD && h->timer);
	h->state = ubState;
	h->x = x;
	h->timer = 0;
	if(!isOut && g->outCount < HOSTAGE_COUNT) g->pOut[g->outCount++] = i;
}

static void hostageKill(tGame *g, tHostage *h) {
	h->state = HS_DEAD;
	h->timer = 100;
	h->anim = 0;
	++g->killed;
	g->events |= EV_DIED;
}

// Kill free hostages within r px of x (on the ground)
static void hostagesBlast(tGame *g, int16_t x, int16_t r) {
	for(uint8_t k = 0; k < g->outCount; ++k) {
		tHostage *h = &g->pHostages[g->pOut[k]];
		if((h->state == HS_FREE || h->state == HS_TO_CHOPPER) && absw((int16_t)(h->x - x)) <= r) {
			hostageKill(g, h);
		}
	}
}

__attribute__((noinline)) static void hostagesUpdate(tGame *g) {
	tChopper *c = &g->chop;
	uint8_t isCalling = c->alive && c->landed && g->aboard < CABIN_MAX;
	uint8_t isOdd = g->frame & 1;
	uint8_t ubKept = 0;
	for(uint8_t k = 0; k < g->outCount; ++k) {
		uint8_t i = g->pOut[k];
		tHostage *h = &g->pHostages[i];
		switch(h->state) {
			case HS_FREE: {
				int16_t dx = (int16_t)(c->x - h->x);
				if(isCalling && absw(dx) < (g->world ? W2_CALL_RANGE : HOSTAGE_CALL_RANGE)) {
					h->state = HS_TO_CHOPPER;
					break;
				}
				if(c->alive && !c->landed && absw(dx) < 120) {
					// waving at the chopper overhead
					h->anim = (uint8_t)((g->frame >> 3) & 1 ? MAN_WAVE1 : MAN_WAVE0);
					break;
				}
				// wander around the barracks
				if(h->timer) --h->timer;
				else {
					uint16_t r = logicRandom(g);
					h->timer = (uint8_t)(30 + (r & 63));
					h->dir = (r & 0x100) ? 1 : -1;
					if(r & 0x600) h->dir = 0;  // mostly standing
				}
				int16_t wHome = g->pBarracks[(uint8_t)h->home].wx;
				int16_t wRange = g->world == W4_WORLD ? 40 : 56;   // (world 4: a roof is 96 px wide)
				if(h->x < wHome - wRange) h->dir = 1;
				if(h->x > wHome + wRange) h->dir = -1;
				if(h->dir && isOdd) h->x = (int16_t)(h->x + h->dir);
				h->anim = h->dir == 0 ? MAN_STAND :
					(uint8_t)((h->dir > 0 ? MAN_RUN0 : MAN_RUNL0) + ((g->frame >> 3) & 1));
			} break;
			case HS_TO_CHOPPER: {
				if(!isCalling) { h->state = HS_FREE; h->timer = 0; break; }
				int16_t dx = (int16_t)(c->x - h->x);
				if(absw(dx) <= 3) {
					h->state = HS_ABOARD;
					++g->aboard;
					g->events |= EV_BOARD;
					isCalling = g->aboard < CABIN_MAX;
					break;
				}
				int8_t s = dx > 0 ? 1 : -1;
				h->x = (int16_t)(h->x + s);
				if(!(g->frame & 3)) h->x = (int16_t)(h->x + s);  // 1.25 px a frame
				h->anim = (uint8_t)((s > 0 ? MAN_RUN0 : MAN_RUNL0) + ((g->frame >> 2) & 1));
			} break;
			case HS_TO_HANGAR: {
				h->x = (int16_t)(h->x + (g->world ? 2 : 1));   // (worlds 2 and 3: a quicker run, fewer people on screen at once)
				h->anim = (uint8_t)(MAN_RUN0 + ((g->frame >> 2) & 1));
				if(h->x >= g->hangarEnd) {   // (world 4: the door of the baked hangar tile; set at the start)
					h->state = HS_SAVED;
					++g->saved;
					++g->savedTotal;
					addScore(g, 100);
					g->events |= EV_SAVED;
				}
			} break;
			case HS_DEAD:
				if(h->timer) --h->timer;
				break;
			default:
				break;
		}
		// still out in the open: keep it on the list
		if(h->state == HS_FREE || h->state == HS_TO_CHOPPER || h->state == HS_TO_HANGAR ||
			(h->state == HS_DEAD && h->timer)) {
			g->pOut[ubKept++] = i;
		}
	}
	// (anyone put out during the loop - none are - would be appended after it)
	g->outCount = ubKept;
}

// --------------------------------------------------------------- barracks ---

static void barracksDamage(tGame *g, uint8_t b, uint8_t ubDmg) {
	tBarracks *pB = &g->pBarracks[b];
	if(!pB->hp) return;
	pB->hp = ubDmg >= pB->hp ? 0 : (uint8_t)(pB->hp - ubDmg);
	if(!pB->hp) {
		g->events |= EV_OPEN;
		g->evBarracks = (uint8_t)(b + 1);
		boomAt(g, pB->x, g->world == W4_WORLD ? (int16_t)(logicW3SurfaceY(pB->x) - 20) : FEET_Y - 20);   // (world 4: on its roof)
		addScore(g, 25);
		pB->timer = 20;
	}
}

__attribute__((noinline)) static void barracksUpdate(tGame *g) {
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		tBarracks *pB = &g->pBarracks[b];
		if(pB->hp || pB->released >= HOSTAGES_PER_BARRACKS) continue;
		if(pB->timer) { --pB->timer; continue; }
		if(logicIsW2(g) && g->outCount >= W2_OUT_MAX) continue;   // (the next waits for room on the beach)
		pB->timer = 8;
		tHostage *h = &g->pHostages[b * HOSTAGES_PER_BARRACKS + pB->released];
		++pB->released;
		if(h->state != HS_INSIDE) continue;
		uint16_t r = logicRandom(g);
		logicHostageOut(g, (uint8_t)(b * HOSTAGES_PER_BARRACKS + pB->released - 1), HS_FREE,
			(int16_t)(pB->x - 8 + (int16_t)(r & 15)));
		h->dir = (r & 0x100) ? 1 : -1;
		h->timer = (uint8_t)(20 + (r >> 10));
	}
}

// ---------------------------------------------------------------- chopper ---

// Whether a shot, a mine or a ram can hurt the chopper now: not in the two
// seconds after its first hit (they pass through it)
// The strait destroyer (mission 6 only; SPEC 11, slice E): two turrets of DEST_HP, four AA guns, the barrage's clock; a quiet start. The zone
// bonus and the HUD line of a bonus are reset with it (every mission)
COLD static void destroyerPlace(tGame *g) {
	g->destOn = logicIsW2(g) && g->mission == 2;
	for(uint8_t t = 0; t < DEST_TURRETS; ++t) {
		g->turHp[t] = g->destOn ? DEST_HP : 0;
		g->turTell[t] = g->turFire[t] = 0;
		g->turCool[t] = (uint8_t)(60 + 60 * t);
	}
	g->destOpen = g->destDown = 0;
	g->destClock = 0;
	g->barNext = DEST_BARRAGE_AT;
	g->barTell = g->barN = 0;
	for(uint8_t i = 0; i < AA_COUNT; ++i) { g->aaTell[i] = g->aaFlash[i] = 0; g->aaCool[i] = (uint8_t)(60 + 40 * i); }
	g->aaWait = 0;
	for(uint8_t k = 0; k < FLAK_MAX; ++k) g->pFlak[k].active = 0;
	g->zoneDone = 0;
	g->bonusMsg = 0;
	g->bonusKind = BONUS_NONE;
	g->quotaKind = 0;
}

static inline uint8_t chopperHurtable(const tChopper *c) {
	return c->alive && !c->invuln;
}

// A hit on the chopper. The first one only damages it (smoke, slower, everyone
// kept) and gives INVULN_FRAMES of grace; a hit while damaged destroys it.
static void chopperDestroy(tGame *g) {
	tChopper *c = &g->chop;
	if(!c->alive) return;
	if(g->difficulty == DIFFICULTY_INVINCIBLE || g->ghost) {
		// it would have been: show the hit, carry on
		boomAt(g, c->x, (int16_t)(c->y - 8));
		g->events |= EV_SHRUG;
		return;
	}
	if(!c->damaged) {
		c->damaged = 1;
		c->invuln = INVULN_FRAMES;
		boomAt(g, c->x, (int16_t)(c->y - 8));
		g->events2 |= EV2_DAMAGE;
		return;
	}
	c->alive = 0;
	c->landed = 0;
	c->crashTimer = CRASH_FRAMES;
	c->vx = (int16_t)(c->vx >> 1);
	// everyone aboard is lost
	for(uint8_t i = 0, ubLeft = g->aboard; i < HOSTAGE_COUNT && ubLeft; ++i) {   // (it stops when the last one aboard is found)
		tHostage *h = &g->pHostages[i];
		if(h->state == HS_ABOARD) {
			h->state = HS_DEAD;
			h->timer = 0;
			++g->killed;
			--ubLeft;
		}
	}
	g->aboard = 0;
	boomAt(g, c->x, (int16_t)(c->y - 8));
	// its smoke goes up in the explosion (drawn on through the crash, inside the
	// boom, the puffs overran the A500's frame there)
	for(uint8_t i = 0; i < SMOKE_MAX; ++i) g->pSmoke[i].active = 0;
	g->events |= EV_CRASH;
	if(g->lives) --g->lives;
	setState(g, GS_LOST, LOST_FRAMES);
}

static void w3ChopperTerrain(tGame *g, int16_t wPrevX);
static uint8_t logicDrawW3(const tGame *g, tDraw *pOut);
// The highest the skids may go down to at x: the ground, or a roof
static int16_t w3Floor(const tGame *g, int16_t x, uint8_t *pIsGround);
static int16_t floorAt(const tGame *g, int16_t x, uint8_t *pIsGround) {
	if(g->world >= W3_WORLD) return w3Floor(g, x, pIsGround);   // (world 3: the height map, the lodges' and the hangar's roofs; a landing only on a pad bed)
	*pIsGround = 1;
	if(g->deckOn && x >= siteLeft(g) + 3 && x < siteLeft(g) + 122) {   // the ship's deck, the freighter's hold: a floor to stop on, not a landing (the sea once it has sunk)
		*pIsGround = 0;
		return g->sunk ? GROUND_Y : siteFloor(g);
	}
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		if(absw((int16_t)(x - g->pBarracks[b].x)) < 24 + 12) {
			*pIsGround = 0;
			return FEET_Y - 28;
		}
	}
	if(x + 14 > logicHangarX(g) && x - 14 < logicHangarX(g) + 64) {
		*pIsGround = 0;
		return FEET_Y - 40;
	}
	if(g->world) {
		// world 2: a pad is a landing; the beach, the palms and the sea are floors to stop on
		*pIsGround = logicPadAt(g, x) != 0xFF;
	}
	return GROUND_Y;
}

static void shotFire(tGame *g, uint8_t ubKind) {
	tChopper *c = &g->chop;
	for(uint8_t i = 0; i < SHOT_MAX; ++i) {
		tShot *s = &g->pShots[i];
		if(s->active) continue;
		s->active = 1;
		s->kind = ubKind;
		s->fx = s->fy = 0;
		if(ubKind == SHOT_CANNON) {
			int8_t dir = c->face == FACE_RIGHT ? 1 : -1;
			int16_t fwd = dir > 0 ? c->vx : (int16_t)-c->vx;
			s->x = (int16_t)(c->x + dir * 16);
			s->y = (int16_t)(c->y - 6);
			s->vx = (int16_t)(dir * CANNON_SPEED + c->vx);
			// tilted forward at speed: the gun points down a little
			s->vy = fwd >= 32 ? 14 : fwd >= 12 ? 7 : 0;
			s->life = CANNON_LIFE;
			g->events |= EV_CANNON;
		}
		else {
			s->x = c->x;
			s->y = (int16_t)(c->y + 1);
			s->vx = (int16_t)(c->vx >> 1);
			s->vy = 16;
			s->life = 120;
			g->events |= EV_BOMB;
			if(!g->demo && g->bombUses < 255) ++g->bombUses;   // (the prompts stop after HINT_USES)
		}
		return;
	}
}

static void turnTo(tChopper *c, uint8_t ubFace) {
	c->faceTarget = ubFace;
}

// One frame of the turn, eased: side -> the three-quarter view -> the front (a lean toward
// the way the nose swings, held) -> the three-quarter view -> the other side. Every pose is
// shown for several frames and none is skipped; the front also sways (logicChopperFrame).
static void turnStep(tChopper *c) {
	if(c->turnTimer) {
		if(--c->turnTimer) return;
		uint8_t ubFrom = c->face;   // one step: side <-> front
		if(c->faceTarget > c->face) ++c->face;
		else if(c->faceTarget < c->face) --c->face;
		if(c->face != FACE_FRONT) c->lastSide = c->face;
		else if(ubFrom != FACE_FRONT) {
			c->leanDir = ubFrom == FACE_LEFT ? FACE_RIGHT : FACE_LEFT;
			c->leanTimer = LEAN_FRAMES;
			c->swayTimer = 0;
		}
		return;
	}
	if(c->face == c->faceTarget) {
		if(c->leanTimer) --c->leanTimer;
		else if(c->face == FACE_FRONT && ++c->swayTimer >= SWAY_PHASE * 4) c->swayTimer = 0;
		return;
	}
	if(c->face != FACE_FRONT) { c->turnTimer = TURN_STEP_FRAMES; return; }
	// leaving the front: lean toward the way out first
	c->leanDir = c->faceTarget;
	if(c->leanTimer > 1) --c->leanTimer;
	else if(c->leanTimer) { c->leanTimer = 0; c->turnTimer = TURN_STEP_FRAMES; }
	else c->leanTimer = LEAN_FRAMES;
}

void logicChopperUpdate(tGame *g, const tInput *pIn) {
	tChopper *c = &g->chop;
	if(c->invuln) --c->invuln;
	// a damaged chopper is about 20 % slower
	int16_t wVxMax = c->damaged ? DMG_VX_MAX : VX_MAX;
	int16_t wHoMax = c->damaged ? DMG_HO_VX_MAX : HO_VX_MAX;
	int16_t wUpMax = c->damaged ? DMG_VY_UP_MAX : VY_UP_MAX;
	int16_t wDownMax = c->damaged ? DMG_VY_DOWN_MAX : VY_DOWN_MAX;
	uint8_t isFireEdge = pIn->fire && !c->prevFire;
	uint8_t isFire2Edge = pIn->fire2 && !c->prevFire2;
	c->prevFire = pIn->fire;
	c->prevFire2 = pIn->fire2;
	uint8_t isTurning = c->turnTimer || c->face != c->faceTarget;
	uint8_t isFireUsed = 0;

	// --- facing
	if(isFire2Edge) {
		// cycle: left -> front -> right -> front -> left
		uint8_t from = c->faceTarget;
		if(from == FACE_FRONT) turnTo(c, c->lastSide == FACE_LEFT ? FACE_RIGHT : FACE_LEFT);
		else turnTo(c, FACE_FRONT);
	}
	// The stick's way to the bombs is deliberate: held down BOMB_ARM_FRAMES with no fire in
	// them, then a press. Firing restarts the count, so a volley (taps or held, diving or not)
	// is always the cannon. Up + fire from the front goes back to the cannon.
	if(isFireEdge && !c->landed) {
		if(c->faceTarget != FACE_FRONT && c->dyHold >= BOMB_ARM_FRAMES) {
			turnTo(c, FACE_FRONT);
			c->stance = BOMB_STANCE_FRAMES;
			isFireUsed = 1;
		}
		else if(c->faceTarget == FACE_FRONT && pIn->dy < 0) {
			turnTo(c, c->lastSide);
			isFireUsed = 1;
		}
	}
	if(pIn->fire || pIn->dy == 0) c->dyHold = 0;
	else if(pIn->dy > 0) c->dyHold = c->dyHold < 0 ? 1 : c->dyHold < 100 ? c->dyHold + 1 : 100;
	else c->dyHold = 0;
	if(pIn->dx != c->holdDx) { c->holdDx = pIn->dx; c->turnHold = 0; }   // (a reversal starts the push again)
	if(pIn->dx) {
		uint8_t want = pIn->dx < 0 ? FACE_LEFT : FACE_RIGHT;
		if(c->faceTarget != want && !isTurning) {
			++c->turnHold;
			// from the front it takes a longer push: you can strafe while bombing
			uint8_t hold = c->face == FACE_FRONT ? TURN_HOLD_FRAMES * 4 : TURN_HOLD_FRAMES;
			if(c->turnHold >= hold) {
				turnTo(c, want);
				c->turnHold = 0;
			}
		}
		else c->turnHold = 0;
	}
	else c->turnHold = 0;

	turnStep(c);
	if(c->faceTarget != FACE_FRONT) c->stance = 0;
	else if(c->stance && c->face == FACE_FRONT && !--c->stance) turnTo(c, c->lastSide);
	isTurning = c->turnTimer || c->face != c->faceTarget;

	// --- flying
	if(c->landed) {
		c->vx = 0;
		c->vy = 0;
		if(pIn->dy < 0) {
			c->landed = 0;
			c->vy = -VY_ACCEL * 2;
			g->events |= EV_TAKEOFF;
		}
	}
	else {
		if(c->face == FACE_FRONT && !isTurning) {
			// head-on: a sidestep - quick to go, quicker to turn round, quick to stop
			if(pIn->dx) {
				int16_t wWant = (int16_t)(pIn->dx * wHoMax);
				uint8_t isAgainst = (c->vx > 0 && pIn->dx < 0) || (c->vx < 0 && pIn->dx > 0);
				int16_t wStep = isAgainst ? HO_REVERSE : HO_ACCEL;
				if(c->vx < wWant) c->vx = (int16_t)(c->vx + wStep > wWant ? wWant : c->vx + wStep);
				else if(c->vx > wWant) c->vx = (int16_t)(c->vx - wStep < wWant ? wWant : c->vx - wStep);
			}
			else if(c->vx > 0) c->vx = (int16_t)(c->vx > HO_DRAG ? c->vx - HO_DRAG : 0);
			else if(c->vx < 0) c->vx = (int16_t)(c->vx < -HO_DRAG ? c->vx + HO_DRAG : 0);
		}
		else if(pIn->dx > 0) c->vx = (int16_t)(c->vx + VX_ACCEL);
		else if(pIn->dx < 0) c->vx = (int16_t)(c->vx - VX_ACCEL);
		else if(c->vx > 0) c->vx = (int16_t)(c->vx - VX_DRAG);
		else if(c->vx < 0) c->vx = (int16_t)(c->vx + VX_DRAG);
		c->vx = clampw(c->vx, -wVxMax, wVxMax);
		if(pIn->dy < 0) c->vy = (int16_t)(c->vy - VY_ACCEL);
		else if(pIn->dy > 0) c->vy = (int16_t)(c->vy + VY_ACCEL);
		else if(c->vy > 1) c->vy = (int16_t)(c->vy - 2);
		else if(c->vy < -1) c->vy = (int16_t)(c->vy + 2);
		else c->vy = 0;
		c->vy = clampw(c->vy, -wUpMax, wDownMax);
	}
	int16_t wPrevX = c->x;
	subStep(&c->x, c->vx, &c->fx);
	subStep(&c->y, c->vy, &c->fy);
	if(c->x < 24) { c->x = 24; c->vx = 0; }
	if(c->x > logicWorldW(g) - 24) { c->x = (int16_t)(logicWorldW(g) - 24); c->vx = 0; }
	if(c->y < CEIL_Y) { c->y = CEIL_Y; c->vy = 0; }
	if(g->world >= W3_WORLD) w3ChopperTerrain(g, wPrevX);   // (world 3: walls and a deck; one test for the other worlds' frames)
	// the pad guide (skill 1-3): the last PAD_ASSIST_PX of a descent nudge the chopper toward
	// the pad's centre, half a pixel a frame
	if(logicIsW2(g) && c->vy > 0 && c->y >= GROUND_Y - PAD_ASSIST_PX && (g->frame & 1) && g->difficulty <= DIFFICULTY_NORMAL) {
		for(uint8_t i = 0; i < W2_ISLANDS; ++i) {
			int16_t dxp = (int16_t)(g_pIslands[i].padX - c->x), ad = absw(dxp);
			if(ad > 2 && ad <= logicPadPx(g, i) / 2 + PAD_TOLERANCE + PAD_ASSIST_REACH) c->x = (int16_t)(c->x + (dxp > 0 ? 1 : -1));
		}
	}
	uint8_t isGround;
	int16_t wFloor = floorAt(g, c->x, &isGround);
	if(c->y >= wFloor && !c->landed) {
		c->y = wFloor;
		c->fy = 0;
		if(c->vy > 0) c->vy = 0;
		if(logicIsW2(g) && !g->wet && logicOnWater(c->x)) {
			// the sea: a soft stop and a splash (no damage), one a touch
			g->wet = 1;
			g->splashX = c->x;
			g->splashTimer = SPLASH_FRAMES;
			g->events2 |= EV2_SPLASH;
		}
		if(isGround) {
			c->landed = 1;
			c->vx = 0;
			g->events |= EV_LAND;
			g->unloadTimer = UNLOAD_FRAMES;
			hostagesBlast(g, c->x, 13);   // landed on someone
		}
	}

	if(g->wet && (c->y < GROUND_Y - 6 || !(g->world == W4_WORLD ? logicW4OnWater(c->x) : logicOnWater(c->x)))) g->wet = 0;

	// the head-on strafe's lean follows the speed (slight from 0.75 px/frame, full from 1.75), a pose
	// every LEAN_STEP_FRAMES: eased in and out, no pose skipped, never a snap from one side to the other
	{
		int8_t bTo = 0;
		if(c->face == FACE_FRONT && c->faceTarget == FACE_FRONT && !c->turnTimer && !c->leanTimer) {
			int16_t wV = c->vx;
			bTo = wV >= 28 ? 2 : wV >= 12 ? 1 : wV <= -28 ? -2 : wV <= -12 ? -1 : 0;
		}
		if(c->leanStep) --c->leanStep;
		else if(c->lean != bTo) { c->lean += c->lean < bTo ? 1 : -1; c->leanStep = LEAN_STEP_FRAMES; }
		if(c->lean) c->swayTimer = 0;
	}

	// --- firing
	if(pIn->fire && !isFireUsed && !isTurning) {
		if(isFireEdge || c->fireTimer <= 1) {
			if(c->face == FACE_FRONT) {
				if(!c->landed) {
					shotFire(g, SHOT_BOMB);
					if(c->stance) c->stance = BOMB_STANCE_FRAMES;
				}
			}
			else shotFire(g, SHOT_CANNON);
			c->fireTimer = FIRE_REPEAT;
		}
		else --c->fireTimer;
	}
	else c->fireTimer = 0;
}

static void chopperWreckUpdate(tGame *g) {
	tChopper *c = &g->chop;
	if(c->crashTimer) --c->crashTimer;
	int16_t wGround = g->world >= W3_WORLD ? logicW3FloorAt(c->x) : GROUND_Y;   // (world 3: the mountain it falls on)
	if(c->y < wGround) {
		c->vy = (int16_t)(c->vy + 2);
		if(c->vy > 48) c->vy = 48;
		subStep(&c->y, c->vy, &c->fy);
		subStep(&c->x, c->vx, &c->fx);
		if(c->y >= wGround) {
			c->y = wGround;
			boomAt(g, c->x, wGround - 10);
			hostagesBlast(g, c->x, 18);
		}
	}
	if((c->crashTimer & 15) == 8 && c->crashTimer > 20) {
		boomAt(g, (int16_t)(c->x - 8 + (int16_t)(logicRandom(g) & 15)), (int16_t)(c->y - 10));
	}
}

static void unloadUpdate(tGame *g) {
	tChopper *c = &g->chop;
	// landing on the home pad mends a damaged chopper
	if(c->alive && c->landed && c->damaged && onBasePad(g, c->x)) {
		c->damaged = 0;
		g->events2 |= EV2_REPAIR;
	}
	if(!c->alive || !c->landed || !g->aboard || !onBasePad(g, c->x)) return;
	if(--g->unloadTimer > 0) return;
	g->unloadTimer = UNLOAD_FRAMES;
	for(uint8_t i = 0; i < HOSTAGE_COUNT; ++i) {
		tHostage *h = &g->pHostages[i];
		if(h->state != HS_ABOARD) continue;
		logicHostageOut(g, i, HS_TO_HANGAR, c->x);
		--g->aboard;
		g->events |= EV_UNLOAD;
		if(!g->aboard) ++g->trip;   // a trip home completed
		break;
	}
}

// ------------------------------------------------------------- shots ---

// A boat's hull (cannon 1 a hit, a bomb 3): its box, 56 px wide and 26 tall, standing in the water
#define BOAT_BOX_Y 222
COLD static void boatHit(tGame *g, tBoat *b, uint8_t ubDmg) {
	if(!b->active) return;
	b->hp = ubDmg >= b->hp ? 0 : (uint8_t)(b->hp - ubDmg);
	if(b->hp) return;
	b->active = 0;
	boomAt(g, b->x, BOAT_BOX_Y + 8);
	addScore(g, b->kind == BOAT_GUN ? 100 : 50);
}

// A radar site takes ubDmg (a cannon hit 1, a bomb kills); at 0 it is gone with its zone (pays RADAR_SCORE)
COLD static void radarHit(tGame *g, uint8_t i, uint8_t ubDmg) {
	tRadar *r = &g->pRadars[i];
	if(!r->alive) return;
	r->hp = ubDmg >= r->hp ? 0 : (uint8_t)(r->hp - ubDmg);
	if(r->hp) return;
	r->alive = 0;
	boomAt(g, r->x, FEET_Y - RADAR_H_PX / 2);
	addScore(g, RADAR_SCORE);
	g->evRadar = (uint8_t)(i + 1);
	uint8_t ubLeft = 0;
	for(uint8_t j = 0; j < g->radarCount; ++j) ubLeft += g->pRadars[j].alive;
	if(!ubLeft && !g->zoneDone) {   // the last standing site: a zone clear (SPEC 11, slice E)
		g->zoneDone = 1;
		addScore(g, ZONE_CLEAR_SCORE);
		g->bonusKind = BONUS_ZONE;
		g->bonusMsg = BONUS_MSG_FRAMES + BONUS_DELAY;
		g->events3 |= EV4_ZONE;
	}
}

// (test hook, Ctrl+L then R) every standing site down at once
COLD void logicKillRadars(tGame *g) {
	for(uint8_t i = 0; i < g->radarCount; ++i) radarHit(g, i, RADAR_HP);
}

static uint8_t shotHitsTargets(tGame *g, tShot *s) {
	// The player's cannon: jets, mines, tanks, barracks, people. 1 = used up.
	int16_t sx = (int16_t)(s->x - 3), sy = (int16_t)(s->y - 1);
	for(uint8_t i = 0; i < JET_MAX; ++i) {
		tJet *j = &g->pJets[i];
		if(j->active && boxHit(sx, sy, 6, 3, (int16_t)(j->x - 16), (int16_t)(j->y - 6), 32, 12)) {
			j->active = 0;
			j->cool = 200;
			boomAt(g, j->x, j->y);
			addScore(g, 100);
			return 1;
		}
	}
	for(uint8_t i = 0; i < MINE_MAX; ++i) {
		tMine *m = &g->pMines[i];
		if(m->active && boxHit(sx, sy, 6, 3, (int16_t)(m->x - 7), (int16_t)(m->y - 6), 14, 12)) {
			m->active = 0;
			boomAt(g, m->x, m->y);
			addScore(g, 75);
			return 1;
		}
	}
	for(uint8_t i = 0; i < g->radarCount; ++i) {
		const tRadar *r = &g->pRadars[i];
		if(r->alive && boxHit(sx, sy, 6, 3, (int16_t)(r->x - RADAR_W_PX / 2), FEET_Y - RADAR_H_PX, RADAR_W_PX, RADAR_H_PX)) {
			radarHit(g, i, 1);
			return 1;
		}
	}
	if(sy < FEET_Y - 30) return 0;
	for(uint8_t i = 0; logicIsW2(g) && i < BOAT_MAX; ++i) {
		tBoat *b = &g->pBoats[i];
		if(b->active && boxHit(sx, sy, 6, 3, (int16_t)(b->x - 28), BOAT_BOX_Y, 56, 26)) {
			boatHit(g, b, 1);
			return 1;
		}
	}
	for(uint8_t i = 0; i < TANK_MAX; ++i) {
		tTank *t = &g->pTanks[i];
		if(t->active && boxHit(sx, sy, 6, 3, (int16_t)(t->x - 12), FEET_Y - 14, 24, 14)) {
			if(t->hp) --t->hp;
			if(!t->hp) {
				t->active = 0;
				boomAt(g, t->x, FEET_Y - 10);
				tankKilled(g);
			}
			return 1;
		}
	}
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		tBarracks *pB = &g->pBarracks[b];
		if(pB->hp && boxHit(sx, sy, 6, 3, (int16_t)(pB->x - 24), FEET_Y - 28, 48, 28)) {
			barracksDamage(g, b, 1);
			return 1;
		}
	}
	if(sy >= FEET_Y - 12) {
		for(uint8_t k = 0; k < g->outCount; ++k) {
			tHostage *h = &g->pHostages[g->pOut[k]];
			if((h->state == HS_FREE || h->state == HS_TO_CHOPPER) &&
				boxHit(sx, sy, 6, 3, (int16_t)(h->x - 3), FEET_Y - 12, 6, 12)) {
				hostageKill(g, h);
				return 1;
			}
		}
	}
	return 0;
}

static void destBomb(tGame *g, int16_t x);
static void bombExplode(tGame *g, int16_t x) {
	boomAt(g, x, FEET_Y - 12);
	for(uint8_t i = 0; i < TANK_MAX; ++i) {
		tTank *t = &g->pTanks[i];
		if(t->active && absw((int16_t)(t->x - x)) < 22) {
			t->active = 0;
			boomAt(g, t->x, FEET_Y - 10);
			tankKilled(g);
		}
	}
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		if(absw((int16_t)(g->pBarracks[b].x - x)) < 30) barracksDamage(g, b, 2);
	}
	for(uint8_t i = 0; logicIsW2(g) && i < BOAT_MAX; ++i) {
		if(g->pBoats[i].active && absw((int16_t)(g->pBoats[i].x - x)) < 30) boatHit(g, &g->pBoats[i], 3);
	}
	for(uint8_t i = 0; i < g->radarCount; ++i) {
		if(g->pRadars[i].alive && absw((int16_t)(g->pRadars[i].x - x)) < 30) radarHit(g, i, RADAR_HP);
	}
	if(g->destOn) destBomb(g, x);
	hostagesBlast(g, x, 14);
}

__attribute__((noinline)) static void shotsUpdate(tGame *g) {
	for(uint8_t i = 0; i < SHOT_MAX; ++i) {
		tShot *s = &g->pShots[i];
		if(!s->active) continue;
		if(s->kind == SHOT_BOMB) s->vy = (int16_t)(s->vy + BOMB_GRAVITY);
		subStep(&s->x, s->vx, &s->fx);
		subStep(&s->y, s->vy, &s->fy);
		if(s->kind == SHOT_BOMB) {
			// barracks roofs stop a bomb too
			uint8_t isGround;
			int16_t wFloor = floorAt(g, s->x, &isGround);
			if(!isGround && wFloor < GROUND_Y && s->y >= wFloor) {
				s->active = 0;
				bombExplode(g, s->x);
				continue;
			}
			if(s->y >= FEET_Y - 2) {
				s->active = 0;
				bombExplode(g, s->x);
				continue;
			}
			// a bomb can hit a jet or a mine on the way down
		}
		else {
			if(shotHitsTargets(g, s)) { s->active = 0; continue; }
			if(s->y >= FEET_Y - 1) {
				s->active = 0;
				boomAt(g, s->x, FEET_Y - 8);
				continue;
			}
		}
		if(!--s->life || s->x < 0 || s->x >= logicWorldW(g)) s->active = 0;
	}
}

static tShot *eshotNew(tGame *g) {
	for(uint8_t i = 0; i < ESHOT_MAX; ++i) {
		if(!g->pEShots[i].active) return &g->pEShots[i];
	}
	return 0;
}

__attribute__((noinline)) static void eshotsUpdate(tGame *g) {
	tChopper *c = &g->chop;
	for(uint8_t i = 0; i < ESHOT_MAX; ++i) {
		tShot *s = &g->pEShots[i];
		if(!s->active) continue;
		if(s->kind == ESHOT_BOMB) s->vy = (int16_t)(s->vy + 2);
		subStep(&s->x, s->vx, &s->fx);
		subStep(&s->y, s->vy, &s->fy);
		if(chopperHurtable(c) && boxHit((int16_t)(s->x - 2), (int16_t)(s->y - 2), 4, 4,
			(int16_t)(c->x - 13), (int16_t)(c->y - 13), 26, 13)) {
			s->active = 0;
			chopperDestroy(g);
			continue;
		}
		if(s->y >= FEET_Y - 1) {
			s->active = 0;
			boomAt(g, s->x, FEET_Y - 8);
			hostagesBlast(g, s->x, 8);   // shells landing among people
			continue;
		}
		if(!--s->life || s->y < PLAY_TOP || s->x < 0 || s->x >= logicWorldW(g)) s->active = 0;
	}
}

// ------------------------------------------------------------- enemies ---

// 24 * 256 / (32 + i): the shell's speed over the aim vector's length
static const int16_t s_pAimRecip[32] = {
	192, 186, 181, 176, 171, 166, 162, 158,
	154, 150, 146, 143, 140, 137, 134, 131,
	128, 125, 123, 120, 118, 116, 114, 112,
	110, 108, 106, 104, 102, 101, 99, 98,
};

// Aim from (x, y) at (tx, ty): a speed of TANK_SHELL_SPEED (1.5 px a frame)
// along the larger axis, a little more on a slant (the length is estimated as
// max + 3/8 min, within 7%), no division
static void aim(int16_t dx, int16_t dy, int16_t *pVx, int16_t *pVy) {
	int16_t ax = absw(dx), ay = absw(dy);
	int16_t l = ax > ay ? (int16_t)(ax + (ay >> 1) - (ay >> 3)) : (int16_t)(ay + (ax >> 1) - (ax >> 3));
	if(!l) { *pVx = 0; *pVy = -TANK_SHELL_SPEED; return; }
	while(l >= 64) { dx = (int16_t)(dx >> 1); dy = (int16_t)(dy >> 1); l = (int16_t)(l >> 1); }
	while(l < 32) { dx = (int16_t)(dx * 2); dy = (int16_t)(dy * 2); l = (int16_t)(l * 2); }
	int16_t r = s_pAimRecip[l - 32];
	*pVx = (int16_t)(((int32_t)dx * r) >> 8);
	*pVy = (int16_t)(((int32_t)dy * r) >> 8);
}

__attribute__((noinline)) static void tanksUpdate(tGame *g) {
	tChopper *c = &g->chop;
	for(uint8_t i = 0; i < TANK_MAX; ++i) {
		tTank *t = &g->pTanks[i];
		if(!t->active) continue;
		int16_t dx = (int16_t)(c->x - t->x);
		if(t->fireAnim) --t->fireAnim;
		uint8_t isInRange = c->alive && c->y > 150 && absw(dx) < 200;
		if(t->tell) {
			// the wind-up: braced (it doesn't drive), barrel up, flashing
			if(--t->tell) continue;
			// the shell - unless the chopper got away meanwhile
			tShot *s = isInRange ? eshotNew(g) : 0;
			if(s) {
				// lead the target, give or take 16 px
				uint8_t ubMask = s_pAimMask[g->difficulty];
				int16_t tx = (int16_t)(c->x + (c->vx >> 1) - t->x + (int16_t)(logicRandom(g) & ubMask) - (ubMask >> 1) - 1);
				int16_t ty = (int16_t)(c->y - 8 - (FEET_Y - 12));
				s->active = 1;
				s->kind = ESHOT_SHELL;
				s->x = (int16_t)(t->x + (tx > 0 ? 10 : -10));
				s->y = FEET_Y - 13;
				s->fx = s->fy = 0;
				aim(tx, ty, &s->vx, &s->vy);
				s->life = SHELL_LIFE;
				t->fireAnim = 8;
				g->events |= EV_TANKFIRE;
			}
			// the time to the next shell, less the next tell (the same rate of fire)
			int16_t wCool = (int16_t)(TANK_GAP_BASE - g->mission * 20 - g->trip * 8 + s_pTankCool[g->difficulty]);
			uint8_t ubMin = s_pTankCoolMin[g->difficulty];
			t->cool = (uint8_t)((wCool < ubMin ? ubMin : wCool) - logicTankTell(g));
			t->cool = (uint8_t)(t->cool + (logicRandom(g) & 31));
			continue;
		}
		// drive at the chopper (half a pixel a frame), stay out of friendly ground
		if(absw(dx) > 20 && (g->frame & 1)) {
			t->dir = dx > 0 ? 1 : -1;
			int16_t nx = (int16_t)(t->x + t->dir);
			if(nx <= BORDER_X - 24 && nx >= 16) { t->x = nx; ++t->anim; }
		}
		if(t->cool) { --t->cool; continue; }
		// a landed or low chopper in range: the tell, then (tell frames on) the shell
		if(isInRange) {
			t->dir = dx > 0 ? 1 : -1;
			t->tell = logicTankTell(g);
			g->events |= EV_TANKTELL;
			continue;
		}
		int16_t wCool = (int16_t)(TANK_GAP_BASE - g->mission * 20 - g->trip * 8 + s_pTankCool[g->difficulty]);
		uint8_t ubMin = s_pTankCoolMin[g->difficulty];
		t->cool = (uint8_t)(wCool < ubMin ? ubMin : wCool);
		t->cool = (uint8_t)(t->cool + (logicRandom(g) & 31));
	}
}

// The whole jet (32 px) is inside the screen: no jet fires from, or into, the margin
static inline uint8_t jetFullyOnScreen(const tGame *g, const tJet *j) {
	return j->x - 16 >= g->cam && j->x + 16 <= g->cam + SCREEN_W;
}

// The flash may begin up to three quarters of its length before the whole jet is on screen (it is
// still whole on screen to shoot at its end): a tell-independent window, else the
// long tells of the low skills leave a jet no time to start one
static inline uint8_t jetNearlyOnScreen(const tGame *g, const tJet *j, uint8_t ubTell) {
	int16_t wSlack = (int16_t)(ubTell * 3);
	return j->x - 16 >= g->cam - wSlack && j->x + 16 <= g->cam + SCREEN_W + wSlack;
}

// An earlier jet is still out (alive): where only one may attack, the later one waits
static uint8_t jetEarlierOut(const tGame *g, uint8_t ubSelf) {
	for(uint8_t k = 0; k < ubSelf; ++k) if(g->pJets[k].active) return 1;
	return 0;
}

__attribute__((noinline)) static void jetsUpdate(tGame *g) {
	tChopper *c = &g->chop;
	// the chopper on the ground, and just off it: jets wait (SPEC 6, jet fairness)
	if(c->landed) {
		if(g->landFrames < 65535) ++g->landFrames;
		g->airGrace = 0;
	}
	else if(g->landFrames) {
		g->landFrames = 0;
		g->airGrace = JET_TAKEOFF_GRACE;
	}
	else if(g->airGrace) --g->airGrace;
	if(g->jetWait) --g->jetWait;
	// the jet budget starts afresh on the home pad
	if(c->landed && onBasePad(g, c->x)) g->jetsTrip = 0;
	uint8_t ubMax = 0xFF;   // (asked when a jet needs it: not every picture)
#define JETS_MAX() (ubMax != 0xFF ? ubMax : (ubMax = logicJetsMax(g)))
	uint8_t isBombOk = 0;   // (only a chopper on the ground can be bombed: the dwell table is asked then, not every picture)
	if(c->landed) {
		uint16_t uwDwell = logicGroundDwell(g);
		isBombOk = uwDwell != GROUND_NEVER && g->landFrames >= uwDwell;
	}
	uint8_t isMissileOk = !c->landed && !g->airGrace;
	for(uint8_t i = 0; i < JET_MAX; ++i) {
		tJet *j = &g->pJets[i];
		if(!j->active) {
			if(!logicJetsOn(g) || !c->alive || c->x > (logicIsW2(g) ? W2_JET_SAFE_X : BORDER_X + 120) || i >= JETS_MAX()) continue;
			if(g->radarCount && !logicJetZone(g, c->x)) continue;   // (world 2 missions 5-6: only inside a live radar site's zone; the delay counts there too)
			if(g->jetsTrip >= logicJetsTripMax(g)) continue;   // this trip's jets are all out
			if(j->cool) { --j->cool; continue; }
			// mostly from ahead (where the chopper is heading: you see it coming),
			// 1 in 4 from behind; well off screen, so its sound and its radar dot
			// come first
			j->active = 1;
			uint16_t r = logicRandom(g);
			int8_t ahead = c->vx > 0 ? -1 : c->vx < 0 ? 1 : (c->face == FACE_RIGHT ? -1 : 1);
			uint8_t isBehind = !(r & 3);
			j->dir = isBehind ? (int8_t)-ahead : ahead;
			// (from behind: further off and a longer warning, time to turn and face it)
			int16_t wLead = isBehind ? JET_LEAD_BEHIND : JET_LEAD;
			j->x = (int16_t)(j->dir > 0 ? g->cam - wLead : g->cam + SCREEN_W + wLead);
			j->seen = 0;
			j->tell = 0;
			j->warn = isBehind ? JET_WARN_BEHIND : JET_WARN_FRAMES;
			++g->jetsTrip;
			j->y = clampw((int16_t)(c->y - 20), PLAY_TOP + 16, 180);
			j->hp = 1;
			j->pass = 0;
			j->cool = 20;
			g->events |= EV_JET;
			g->events2 |= EV2_JETWARN;
			continue;
		}
		j->x = (int16_t)(j->x + j->dir * 4);
		// follow the chopper's height slowly
		int16_t wTargetY = clampw((int16_t)(c->y - 8), PLAY_TOP + 16, 200);
		if((g->frame & 1) && j->y < wTargetY) ++j->y;
		if((g->frame & 1) && j->y > wTargetY) --j->y;
		if(j->cool) --j->cool;
		if(j->warn) --j->warn;
		if(j->x > g->cam - 16 && j->x < g->cam + SCREEN_W + 16) {
			if(j->seen < 255) ++j->seen;
		}
		int16_t dx = (int16_t)(c->x - j->x);
		int16_t ahead = j->dir > 0 ? dx : (int16_t)-dx;
		uint8_t isFull = jetFullyOnScreen(g, j);
		uint8_t ubTell = logicJetTell(g);
		if(j->tell) {
			// the flash: the jet flies on; at the end it shoots if it's still a good shot
			if(!--j->tell) {
				uint8_t isFired = 0;
				tShot *s = c->alive && isFull ? eshotNew(g) : 0;
				if(s && !c->landed && ahead > JET_AHEAD_MIN && absw((int16_t)(c->y - 8 - j->y)) < 14) {
					s->active = 1;
					s->kind = ESHOT_MISSILE;
					s->x = (int16_t)(j->x + j->dir * 16);
					s->y = (int16_t)(j->y + 2);
					s->vx = (int16_t)(j->dir * JET_MISSILE_SPEED);
					s->vy = 0;
					s->fx = s->fy = 0;
					s->life = JET_MISSILE_LIFE;
					isFired = 1;
				}
				else if(s && c->landed && isBombOk && absw(dx) < 32) {
					s->active = 1;
					s->kind = ESHOT_BOMB;
					s->x = j->x;
					s->y = (int16_t)(j->y + 6);
					s->vx = (int16_t)(j->dir * 40);
					s->vy = 8;
					s->fx = s->fy = 0;
					s->life = 120;
					isFired = 1;
				}
				if(isFired) g->events2 |= EV2_JETFIRE;
				// the next shot's time, less its own flash (the rate of fire is JET_GAP)
				j->cool = isFired ? (uint8_t)(JET_GAP - ubTell) : 20;
			}
		}
		else if(c->alive && !j->cool && !j->warn && jetNearlyOnScreen(g, j, ubTell) && (c->landed ? isBombOk : isMissileOk) &&
			(!g->jetWait || g->jetLast == i) && (JETS_MAX() > 1 || !jetEarlierOut(g, i)) &&
			(!logicIsW2(g) || !g->atkWait || g->atkLast == ATK_JET)) {
			// start the flash if a shot is on, allowing for how far the jet flies meanwhile
			// (4 px a frame): a missile needs JET_AHEAD_MIN left at the end, a bomb the chopper under it
			int16_t wRun = (int16_t)(ubTell * 4);
			uint8_t isShot = !c->landed ? (ahead > JET_AHEAD_MIN + wRun && ahead < 200 + wRun &&
					absw((int16_t)(c->y - 8 - j->y)) < 14) :
				(ahead >= wRun && ahead < wRun + 24);
			if(isShot && eshotNew(g)) {
				j->tell = ubTell;
				++g->jetAttacks;
				g->jetLast = i;
				g->jetWait = JET_PAIR_GAP;
				if(logicIsW2(g)) { g->atkWait = BOAT_ATTACK_GAP; g->atkLast = ATK_JET; }   // (R3: one attack at a time, jets and boats)
				g->events2 |= EV2_JETTELL;
			}
		}
		if(chopperHurtable(c) && boxHit((int16_t)(j->x - 14), (int16_t)(j->y - 5), 28, 10,
			(int16_t)(c->x - 13), (int16_t)(c->y - 13), 26, 13)) {
			j->active = 0;
			boomAt(g, j->x, j->y);
			chopperDestroy(g);
			continue;
		}
		if((j->dir > 0 && j->x > g->cam + SCREEN_W + 64 && j->seen) || (j->dir < 0 && j->x < g->cam - 64 && j->seen)) {
			j->active = 0;
			// (one jet at a time: 140 frames shorter, the warning flight is time the jet is no threat)
			int16_t wRest = (int16_t)((ubMax > 1 ? 160 : 20) - g->mission * 30 + s_pJetRest[g->difficulty]);
			j->cool = (uint16_t)((wRest < 40 ? 40 : wRest) + (logicRandom(g) & 63));
		}
	}
#undef JETS_MAX
}

// --------------------------------------------------------------- boats ---

// Whether a boat may take the chopper as its target now: the shared ground-threat rules
// (docs/CONTENT-PLAN.md 4.1). It is low (skids below y 150, as a tank's target is), in the boat's
// sight and not point-blank (R7, R8), the whole boat is on screen (R7); landed it has sat
// there the ground dwell (R1: never on skill 1-2), and just off the ground the take-off grace
// is over (R2)
COLD static uint8_t boatTarget(const tGame *g, const tBoat *b) {
	const tChopper *c = &g->chop;
	if(!c->alive || c->y <= 150) return 0;
	int16_t ad = absw((int16_t)(c->x - b->x));
	if(ad >= BOAT_RANGE || ad < BOAT_MIN_RANGE) return 0;
	if(b->x - 30 < g->cam || b->x + 30 > g->cam + SCREEN_W) return 0;
	if(c->landed) {
		uint16_t uwDwell = logicGroundDwell(g);
		return uwDwell != GROUND_NEVER && g->landFrames >= uwDwell;
	}
	return !g->airGrace;
}

COLD static void boatsUpdate(tGame *g) {
	tChopper *c = &g->chop;
	if(g->splashTimer) --g->splashTimer;
	if(g->atkWait) --g->atkWait;
	for(uint8_t i = 0; i < BOAT_MAX; ++i) {
		tBoat *b = &g->pBoats[i];
		if(!b->active) continue;
		if(b->fireAnim) --b->fireAnim;
		if(b->tell) {
			// the wind-up: braced (it doesn't sail), barrel up, lamp flashing; then the shell,
			// unless the chopper got away meanwhile
			if(--b->tell) continue;
			uint8_t ubGun = b->kind == BOAT_GUN;
			tShot *s = boatTarget(g, b) ? eshotNew(g) : 0;
			if(s) {
				uint8_t ubMask = s_pAimMask[g->difficulty];
				int16_t tx = (int16_t)(c->x + (c->vx >> 1) - b->x + (int16_t)(logicRandom(g) & ubMask) - (ubMask >> 1) - 1);
				int16_t wMuzzleY = ubGun ? BOAT_MUZZLE_Y : PATROL_MUZZLE_Y;
				int16_t ty = (int16_t)(c->y - 8 - wMuzzleY);
				int16_t wMuzzleDx = ubGun ? 26 : PATROL_MUZZLE_DX;
				s->active = 1;
				s->kind = ESHOT_SHELL;
				s->x = (int16_t)(b->x + (tx > 0 ? wMuzzleDx : -wMuzzleDx));
				s->y = wMuzzleY;
				s->fx = s->fy = 0;
				aim(tx, ty, &s->vx, &s->vy);
				s->life = SHELL_LIFE;
				b->fireAnim = 8;
				g->events2 |= EV2_BOATFIRE;
			}
			b->cool = (uint8_t)(logicBoatGap(g) - (ubGun ? logicBoatTell(g) : logicPatrolTell(g)));
			if(!ubGun) b->cool = (uint8_t)(b->cool + PATROL_COOL_EXTRA);
			b->cool = (uint8_t)(b->cool + (logicRandom(g) & 31));
			continue;
		}
		if(b->cool) --b->cool;
		else if((b->kind == BOAT_GUN || logicPatrolArmed(g)) && boatTarget(g, b) && (!g->atkWait || g->atkLast == i)) {
			// the tell: it turns to the chopper, stops, raises its barrel
			b->dir = c->x > b->x ? 1 : -1;
			b->tell = b->kind == BOAT_GUN ? logicBoatTell(g) : logicPatrolTell(g);
			g->atkWait = BOAT_ATTACK_GAP;
			g->atkLast = i;
			g->events2 |= EV2_BOATTELL;
			continue;
		}
		// patrol its stretch of sea, 0.6 px a frame (a patrol boat 0.8)
		if(++b->phase >= 5) b->phase = 0;
		if(b->phase < (b->kind == BOAT_GUN ? 3 : 4)) {
			b->x = (int16_t)(b->x + b->dir);
			if(b->x <= b->x0) { b->x = b->x0; b->dir = 1; }
			else if(b->x >= b->x1) { b->x = b->x1; b->dir = -1; }
		}
	}
}

// ----------------------------------------------------- the strait destroyer ---
// (SPEC 11, slice E.) Two turrets (shells under the shared ground-threat rules), four AA guns (flak at the air, a ranging puff first), the barrage and
// the 90 s opening; both turrets down disables the ship: every attack stops. The BOBs are in logicDraw (destDraw).

static const int8_t s_pAaMount[AA_COUNT][2] = {{27, 12}, {42, 17}, {75, 6}, {99, 4}};   // art/world2/E-ENTRIES.md: the BOBs' top-left on the hull

// A gun's ranging puff: where the chopper is now, for its last ubLife frames; the gun's muzzle flash
static void aaPuff(tGame *g, uint8_t i, uint8_t ubLife) {
	for(uint8_t k = 0; k < FLAK_MAX; ++k) {
		tFlak *f = &g->pFlak[k];
		if(f->active) continue;
		f->active = 1;
		f->x = g->chop.x;
		f->y = (int16_t)(g->chop.y - 7);
		f->life = ubLife;
		break;
	}
	g->aaFlash[i] = AA_FLASH;
}

// A turret takes ubDmg: smoking at DEST_OPEN_HP, dead at 0 (it pays); both dead: the ship is disabled (+100, 400 in all), nothing attacks any more
COLD static void destDisable(tGame *g) {
	g->destDown = 1;
	addScore(g, DEST_DISABLED_SCORE);
	g->bonusKind = BONUS_DEST;
	g->bonusMsg = BONUS_MSG_FRAMES + BONUS_DELAY;
	g->events3 |= EV4_DESTDOWN;
	g->barTell = g->barN = 0;
	for(uint8_t i = 0; i < AA_COUNT; ++i) g->aaTell[i] = g->aaFlash[i] = 0;
	for(uint8_t k = 0; k < FLAK_MAX; ++k) g->pFlak[k].active = 0;
}   // (the last turret's own boom is the ship's: no second one on the same picture)

COLD static void turretHit(tGame *g, uint8_t t, uint8_t ubDmg) {
	if(!g->turHp[t]) return;
	g->turHp[t] = ubDmg >= g->turHp[t] ? 0 : (uint8_t)(g->turHp[t] - ubDmg);
	if(g->turHp[t]) return;
	g->turTell[t] = g->turFire[t] = 0;
	boomAt(g, (int16_t)(DEST_X + g_pTurretDx[t] + 16), DEST_TOP + 20);
	addScore(g, DEST_TURRET_SCORE);
	g->events3 |= EV4_TURDOWN;
	if(!g->turHp[0] && !g->turHp[1]) destDisable(g);
}

// A bomb exploding within 30 px of a turret's housing takes 3 of its HP
static void destBomb(tGame *g, int16_t x) {
	if(g->destDown) return;
	for(uint8_t t = 0; t < DEST_TURRETS; ++t) {
		if(g->turHp[t] && absw((int16_t)(x - logicTurretX(t))) < 30) turretHit(g, t, 3);
	}
}

// Whether a turret may take the chopper as its target now: the gunboat's rules (boatTarget) from the turret's housing
COLD static uint8_t turretTarget(const tGame *g, uint8_t t) {
	const tChopper *c = &g->chop;
	if(!c->alive || c->y <= 150) return 0;
	int16_t wX = logicTurretX(t);
	int16_t ad = absw((int16_t)(c->x - wX));
	if(ad >= BOAT_RANGE || ad < BOAT_MIN_RANGE) return 0;
	if(wX - 30 < g->cam || wX + 30 > g->cam + SCREEN_W) return 0;
	if(c->landed) {
		uint16_t uwDwell = logicGroundDwell(g);
		return uwDwell != GROUND_NEVER && g->landFrames >= uwDwell;
	}
	return !g->airGrace;
}

// An AA gun's target: the chopper in the air (the skids above AA_FLOOR_Y, not landed, not just off the ground), within AA_RANGE and not
// closer than AA_MIN_DIST (a chopper right over a gun is safe from it), the gun on screen
COLD static uint8_t aaTarget(const tGame *g, uint8_t i) {
	const tChopper *c = &g->chop;
	if(!c->alive || c->landed || g->airGrace || c->y >= AA_FLOOR_Y) return 0;
	int16_t wGx = (int16_t)(DEST_X + s_pAaMount[i][0] + 6), wGy = (int16_t)(DEST_TOP + s_pAaMount[i][1] + 6);
	int16_t adx = absw((int16_t)(c->x - wGx)), ady = absw((int16_t)(c->y - 7 - wGy));
	if(adx >= AA_RANGE || ady >= AA_RANGE || (adx < AA_MIN_DIST && ady < AA_MIN_DIST)) return 0;
	return wGx - 6 >= g->cam && wGx + 6 <= g->cam + SCREEN_W;
}

COLD static void destroyerUpdate(tGame *g) {
	tChopper *c = &g->chop;
	// the chopper's cannon against the turrets (the AA guns and the hull are not targets: shots pass)
	for(uint8_t i = 0; i < SHOT_MAX; ++i) {
		tShot *s = &g->pShots[i];
		if(!s->active || s->kind != SHOT_CANNON || g->destDown) continue;
		for(uint8_t t = 0; t < DEST_TURRETS; ++t) {
			if(g->turHp[t] && boxHit((int16_t)(s->x - 3), (int16_t)(s->y - 1), 6, 3, (int16_t)(DEST_X + g_pTurretDx[t] + 6), DEST_TOP + 15, 26, 16)) {
				s->active = 0;
				turretHit(g, t, 1);
				break;
			}
		}
	}
	if(g->destDown) return;
	// the clock: frames spent alive near the ship, in play (not on the card, not while the chopper is down)
	uint8_t isNear = c->alive && absw((int16_t)(c->x - (DEST_X + DEST_W / 2))) < DEST_ENGAGE;
	if(isNear && g->state == GS_PLAY && g->destClock < 65535) ++g->destClock;
	if(!g->destOpen && g->destClock >= DEST_OPEN_AT) {   // 90 s: the turrets overheat and stay open
		g->destOpen = 1;
		for(uint8_t t = 0; t < DEST_TURRETS; ++t) if(g->turHp[t] > DEST_OPEN_HP) g->turHp[t] = DEST_OPEN_HP;
		g->events3 |= EV4_DESTOPEN;
	}
	// the barrage: a tell with three ranging markers on the water around the chopper, then they burst
	if(g->barTell) {
		// the tell, then the salvo: marker k bursts BARRAGE_STAGGER * k frames after the first (barTell is BARRAGE_SALVO - STAGGER * k)
		--g->barTell;
		for(uint8_t k = 0; k < g->barN; ++k) {
			if(g->barTell != BARRAGE_SALVO - BARRAGE_STAGGER * k) continue;
			g->events3 |= EV4_BARFIRE;
			boomAt(g, g->barX[k], FEET_Y - 4);
			if(chopperHurtable(c) && !c->landed && c->y > BARRAGE_LOW_Y &&
				boxHit((int16_t)(c->x - 13), (int16_t)(c->y - 13), 26, 13, (int16_t)(g->barX[k] - BARRAGE_HALF), BARRAGE_LOW_Y, 2 * BARRAGE_HALF, (int16_t)(BOAT_BOTTOM_Y - BARRAGE_LOW_Y))) {
				chopperDestroy(g);
			}
		}
		if(!g->barTell) g->barN = 0;
		goto turrets;
	}
	else if(g->destClock >= g->barNext && isNear && !c->landed && !g->airGrace) {
		uint8_t n = 0;
		for(int8_t k = -1; k <= 1; ++k) {
			int16_t wX = (int16_t)(c->x + k * BARRAGE_SPREAD);
			if(logicOnWater(wX)) g->barX[n++] = wX;
		}
		if(n) {
			g->barN = n;
			g->barTell = BARRAGE_TELL_FRAMES + BARRAGE_SALVO;
			g->barNext = (uint16_t)(g->destClock + DEST_BARRAGE_EVERY);
			g->atkWait = BOAT_ATTACK_GAP;   // (it takes the attack token: a turret does not start a tell in the same moment)
			g->atkLast = ATK_BARRAGE;
			g->events3 |= EV4_BARTELL;
		}
	}
turrets:
	// the turrets
	for(uint8_t t = 0; t < DEST_TURRETS; ++t) {
		if(!g->turHp[t]) continue;
		if(g->turFire[t]) --g->turFire[t];
		if(g->turTell[t]) {
			// the wind-up: braced, barrel up, flashing; then the shell, unless the chopper got away meanwhile
			if(--g->turTell[t]) continue;
			tShot *s = turretTarget(g, t) ? eshotNew(g) : 0;
			if(s) {
				uint8_t ubMask = s_pAimMask[g->difficulty];
				int16_t wMx = (int16_t)(DEST_X + g_pTurretDx[t]), wMy = DEST_TOP + 23;
				int16_t tx = (int16_t)(c->x + (c->vx >> 1) - wMx + (int16_t)(logicRandom(g) & ubMask) - (ubMask >> 1) - 1);
				int16_t ty = (int16_t)(c->y - 8 - wMy);
				s->active = 1;
				s->kind = ESHOT_SHELL;
				s->x = wMx;
				s->y = wMy;
				s->fx = s->fy = 0;
				aim(tx, ty, &s->vx, &s->vy);
				s->life = SHELL_LIFE;
				g->turFire[t] = 8;
				g->events2 |= EV2_BOATFIRE;
				g->events3 |= EV4_TURFIRE;
			}
			g->turCool[t] = (uint8_t)(logicDestGap(g) - logicDestTell(g) + (logicRandom(g) & 31));
			continue;
		}
		if(g->turCool[t]) { --g->turCool[t]; continue; }
		if(turretTarget(g, t) && (!g->atkWait || g->atkLast == ATK_TURRET + t)) {
			g->turTell[t] = logicDestTell(g);
			g->atkWait = BOAT_ATTACK_GAP;
			g->atkLast = (uint8_t)(ATK_TURRET + t);
			g->events3 |= EV4_TURTELL;
		}
	}
	// flak: a ranging puff on the aim point, then the burst
	for(uint8_t k = 0; k < FLAK_MAX; ++k) {
		tFlak *f = &g->pFlak[k];
		if(!f->active || --f->life) continue;
		f->active = 0;
		boomAt(g, f->x, f->y);
		g->events3 |= EV4_AABURST;
		if(chopperHurtable(c) && boxHit((int16_t)(c->x - 13), (int16_t)(c->y - 13), 26, 13, (int16_t)(f->x - FLAK_RADIUS), (int16_t)(f->y - FLAK_RADIUS), 2 * FLAK_RADIUS, 2 * FLAK_RADIUS)) chopperDestroy(g);
	}
	if(g->aaWait) --g->aaWait;
	uint8_t ubTell = logicAaTell(g), ubPuff = ubTell < AA_PUFF_MAX ? ubTell : AA_PUFF_MAX;
	uint8_t ubLive = 0;
	for(uint8_t i = 0; i < AA_COUNT; ++i) ubLive += g->aaTell[i] != 0;
	for(uint8_t i = 0; i < AA_COUNT; ++i) {
		if(g->aaFlash[i]) --g->aaFlash[i];
		if(g->aaTell[i]) {
			if(--g->aaTell[i] == ubPuff) aaPuff(g, i, ubPuff);
			if(!g->aaTell[i]) g->aaCool[i] = (uint8_t)(logicAaGap(g) + (logicRandom(g) & 15));
			continue;
		}
		if(g->aaCool[i]) { --g->aaCool[i]; continue; }
		if(g->aaWait || ubLive >= logicAaLive(g) || !aaTarget(g, i)) continue;
		g->aaTell[i] = ubTell;
		g->aaWait = AA_PAIR_GAP;
		++ubLive;
		g->events3 |= EV4_AATELL;
		if(ubTell <= ubPuff) aaPuff(g, i, ubPuff);
	}
}

__attribute__((noinline)) static void minesUpdate(tGame *g) {
	tChopper *c = &g->chop;
	for(uint8_t i = 0; i < MINE_MAX; ++i) {
		tMine *m = &g->pMines[i];
		if(!m->active) continue;
		++m->anim;
		if(c->alive && (g->frame & 1)) {
			int16_t dx = (int16_t)(c->x - m->x), dy = (int16_t)(c->y - 8 - m->y);
			if(absw(dx) < 300) {
				m->x = (int16_t)(m->x + (dx > 0 ? 1 : dx < 0 ? -1 : 0));
				if(!(g->frame & 2)) m->y = (int16_t)(m->y + (dy > 0 ? 1 : dy < 0 ? -1 : 0));
			}
		}
		if(m->y > FEET_Y - 40) m->y = FEET_Y - 40;
		if(chopperHurtable(c) && boxHit((int16_t)(m->x - 6), (int16_t)(m->y - 6), 12, 12,
			(int16_t)(c->x - 13), (int16_t)(c->y - 13), 26, 13)) {
			m->active = 0;
			boomAt(g, m->x, m->y);
			chopperDestroy(g);
		}
	}
}

static void enemiesSpawn(tGame *g) {
	if(g->spawnTimer) { --g->spawnTimer; return; }
	uint16_t r = logicRandom(g);
	int16_t wSpawn = (int16_t)(220 - g->mission * 40 + s_pSpawnExtra[g->difficulty]);
	g->spawnTimer = (uint16_t)((wSpawn < 60 ? 60 : wSpawn) + (r & 127));
	// tanks: from off screen, in enemy ground
	uint8_t n = 0;
	for(uint8_t i = 0; i < TANK_MAX; ++i) n = (uint8_t)(n + g->pTanks[i].active);
	if(n < logicTankLimit(g) && g->chop.x < BORDER_X + 200) {
		for(uint8_t i = 0; i < TANK_MAX; ++i) {
			tTank *t = &g->pTanks[i];
			if(t->active) continue;
			int16_t x = (int16_t)(g->cam - 40);
			if(x < 24 || (r & 2)) x = (int16_t)(g->cam + SCREEN_W + 40);
			if(x > BORDER_X - 30) x = (int16_t)(g->cam - 40);
			if(x < 24) break;
			t->active = 1;
			t->x = x;
			t->hp = 2;
			t->dir = x < g->chop.x ? 1 : -1;
			t->cool = 150;
			t->anim = 0;
			t->fireAnim = 0;
			t->tell = 0;
			break;
		}
	}
	if(logicMinesOn(g) && (r & 4) && g->chop.x < BORDER_X) {
		for(uint8_t i = 0; i < MINE_MAX; ++i) {
			tMine *m = &g->pMines[i];
			if(m->active) continue;
			m->active = 1;
			m->x = (int16_t)((r & 8) ? g->cam - 24 : g->cam + SCREEN_W + 24);
			m->y = (int16_t)(PLAY_TOP + 30 + (int16_t)((r >> 8) & 63));
			m->anim = 0;
			break;
		}
	}
}

__attribute__((noinline)) static void boomsUpdate(tGame *g) {
	for(uint8_t i = 0; i < BOOM_MAX; ++i) {
		tBoom *b = &g->pBooms[i];
		if(!b->active) continue;
		if(++b->timer >= 4) {
			b->timer = 0;
			if(++b->frame >= 5) b->active = 0;
		}
	}
}

// -------------------------------------------------------------- camera ---

static int16_t leadTarget(const tGame *g) {
	uint8_t f = g->chop.faceTarget;
	return (int16_t)(f == FACE_LEFT ? -CAM_LEAD * 16 : f == FACE_RIGHT ? CAM_LEAD * 16 : 0);
}

static int16_t cameraWanted(const tGame *g) {
	// whole pixels on both sides: the chopper's screen x is exactly
	// SCREEN_W / 2 - lead, whatever its own sub-pixel is doing
	return clampw((int16_t)(g->chop.x - SCREEN_W / 2 + (g->camLead >> 4)), 0, (int16_t)(logicWorldW(g) - SCREEN_W));
}

static void cameraPlace(tGame *g) {
	// The scroll speed may change by 1 px a frame at most (2 -> 0 at the world's
	// edge was a visible bump every trip home: the base is beside it). Near an
	// edge it slows in time: 1 + 2 + ... + s px are needed to stop from s.
	int16_t want = (int16_t)(cameraWanted(g) - g->cam);
	int16_t prev = g->camStep;
	int16_t s = clampw(want, (int16_t)(prev - 1), (int16_t)(prev + 1));
	// A long way to go (the new chopper at the base after a crash): a pan that
	// speeds up 1 px a frame but never faster than it can stop from in the
	// distance left (v + (v-1) + ... + 1 <= d), so it arrives without
	// overshooting. Flying never gets this far from the camera.
	int16_t aw = want < 0 ? (int16_t)-want : want;
	if(aw > CAM_PAN_FROM) g->camPan = 1;
	if(g->camPan) {
		int16_t v = prev < 0 ? (int16_t)-prev : prev;
		if((prev < 0) != (want < 0)) v = 0;            // (a pan never reverses)
		++v;
		while(v > 1 && (int16_t)((uint16_t)((uint16_t)v * (uint16_t)(v + 1)) >> 1) > aw) --v;
		if(v > CAM_PAN_VMAX) v = CAM_PAN_VMAX;
		if(v > aw) v = aw;
		s = want < 0 ? (int16_t)-v : v;
		if(aw <= 1) g->camPan = 0;                     // arrived: follow again
	}
	int16_t as = s < 0 ? (int16_t)-s : s;
	int16_t room = s > 0 ? (int16_t)(logicWorldW(g) - SCREEN_W - g->cam) : (int16_t)g->cam;
	if(as > 1 && room < (int16_t)((uint16_t)((uint16_t)as * (uint16_t)(as + 1)) >> 1)) {
		s = (int16_t)(s > 0 ? s - 1 : s + 1);   // brake for the edge
	}
	g->cam = clampw((int16_t)(g->cam + s), 0, (int16_t)(logicWorldW(g) - SCREEN_W));
	g->camStep = s;
}

void logicCameraSnap(tGame *g) {
	g->camLead = leadTarget(g);
	g->camLeadV = 0;
	g->cam = cameraWanted(g);
	g->camStep = 0;
	g->camPan = 0;
}

void logicCameraUpdate(tGame *g) {
	// The look-ahead moves like a body: it speeds up by CAM_LEAD_ACCEL a frame
	// up to CAM_LEAD_VMAX, and starts slowing when the distance left is what it
	// needs to stop (v^2 / 2a), so it arrives without a bump.
	int16_t d = (int16_t)(leadTarget(g) - g->camLead);
	int16_t v = g->camLeadV;
	int16_t s = d > 0 ? 1 : d < 0 ? -1 : 0;
	int16_t av = v < 0 ? (int16_t)-v : v;
	// v^2 / 2a with a = 2: a 16x16 multiply (MULU.W) and a shift, av <= 32
	int16_t stopDist = (int16_t)((uint16_t)((uint16_t)av * (uint16_t)(av + CAM_LEAD_ACCEL)) >> 2);
	uint8_t isToward = (v > 0 && s > 0) || (v < 0 && s < 0);
	if(s == 0 || (isToward && absw(d) <= stopDist)) {
		// arriving (or there): slow down, but never past the target
		if(v > 0) v = (int16_t)(v > CAM_LEAD_ACCEL ? v - CAM_LEAD_ACCEL : 0);
		else if(v < 0) v = (int16_t)(v < -CAM_LEAD_ACCEL ? v + CAM_LEAD_ACCEL : 0);
	}
	else {
		v = clampw((int16_t)(s > 0 ? v + CAM_LEAD_ACCEL : v - CAM_LEAD_ACCEL), -CAM_LEAD_VMAX, CAM_LEAD_VMAX);
	}
	if(absw(d) <= absw(v) && absw(v) <= CAM_LEAD_ACCEL) {
		g->camLead = (int16_t)(g->camLead + d);   // the last step lands exactly
		v = 0;
	}
	else {
		g->camLead = (int16_t)(g->camLead + v);
	}
	g->camLeadV = v;
	cameraPlace(g);
}

// -------------------------------------------------------------- update ---

// The damaged chopper's trail: a puff every 3 frames in the air (6 on the
// ground, and hovering: under half a pixel a frame they'd pile up on one spot)
// from its tail; each rises a pixel every other frame and fades
static void smokeUpdate(tGame *g) {
	const tChopper *c = &g->chop;
	if(c->alive && c->damaged) {
		if(g->smokeTimer) --g->smokeTimer;
		else {
			g->smokeTimer = c->landed || absw(c->vx) < 8 ? 6 : 3;
			tSmoke *pFree = 0;
			for(uint8_t i = 0; i < SMOKE_MAX; ++i) {
				if(!g->pSmoke[i].active) { pFree = &g->pSmoke[i]; break; }
			}
			if(pFree) {
				pFree->active = 1;
				pFree->age = 0;
				pFree->x = (int16_t)(c->x + (c->face == FACE_LEFT ? 12 : c->face == FACE_RIGHT ? -12 : 0));
				pFree->y = (int16_t)(c->y - 12);
			}
		}
	}
	for(uint8_t i = 0; i < SMOKE_MAX; ++i) {
		tSmoke *p = &g->pSmoke[i];
		if(!p->active) continue;
		++p->age;
		if(p->age & 1) --p->y;
		if(p->age >= SMOKE_LIFE) p->active = 0;
	}
}

// Slice E's per-frame work in one call (world 2 only): the destroyer (mission 6), and the HUD's ZONE CLR / DEST DWN line running down
__attribute__((noinline)) static void destTick(tGame *g) {
	if(g->destOn) destroyerUpdate(g);
	if(g->bonusMsg) {   // a bonus: its HUD line (the quota line's slot) starts BONUS_DELAY frames after the event, and runs BONUS_MSG_FRAMES
		if(--g->bonusMsg == BONUS_MSG_FRAMES) { g->quotaMsg = BONUS_MSG_FRAMES; g->quotaKind = g->bonusKind; }
		else if(!g->bonusMsg) g->bonusKind = BONUS_NONE;
	}
}

static void worldUpdate(tGame *g) {
	smokeUpdate(g);
	if(g->quotaMsg) --g->quotaMsg;
	if(logicIsW3(g)) { w3WorldUpdate(g); return; }   // (world 3: SPEC 13.8)
	barracksUpdate(g);
	hostagesUpdate(g);
	shotsUpdate(g);
	eshotsUpdate(g);
	tanksUpdate(g);
	if(logicIsW2(g)) {
		// A winch hover is a landed-class state (SPEC 11, slice C): the jets and the boats see a landed chopper for this picture
		// (the ground grace and its dwell count it, a bomb is the weapon), then it is airborne again. World 1 pays nothing.
		uint8_t ubWinch = g->winch && !g->chop.landed;
		g->chop.landed |= ubWinch;
		jetsUpdate(g);
		boatsUpdate(g);
		destTick(g);
		g->chop.landed ^= ubWinch;
		if(g->deckOn) winchUpdate(g);
		windUpdate(g);
	}
	else jetsUpdate(g);
	minesUpdate(g);
	boomsUpdate(g);
}

static uint8_t missionDone(const tGame *g) {
	if(g->saved + g->killed < HOSTAGE_COUNT) return 0;
	return 1;
}

// The title and the hall of fame
COLD static void menuUpdate(tGame *g, const tInput *pIn) {
	if(!pIn->fire) g->titleArmed = 1;
	else if(g->titleArmed && !g->stateTimer && g->state == GS_TITLE) {
		g->titleArmed = 0;
		logicStartGame(g);
		return;
	}
	else if(g->titleArmed && g->state == GS_SCORES) {
		// (fire on the hall of fame: the title, ready to start)
		setState(g, GS_TITLE, 0);
		g->titleArmed = 0;
		return;
	}
	// the camera drifts over the land
	if(g->frame & 1) {
		g->cam = (int16_t)(g->cam - 1);
		if(g->cam <= 0) g->cam = WORLD_W - SCREEN_W;
	}
	if(g->state == GS_TITLE && ++g->attract >= ATTRACT_FRAMES) {
		g->newRank = HI_COUNT;
		g->scoresNext = GS_INTRO;
		g->titleArmed = 0;
		setState(g, GS_SCORES, SCORES_FRAMES);
	}
	else if(g->state == GS_SCORES && !g->stateTimer) {
		if(g->scoresNext == GS_INTRO) {
			logicStartDemo(g);
			g->titleArmed = 0;
		}
		else setState(g, GS_TITLE, 0);
	}
}

// The demo's input instead of the player's; 1: it's over (back on the title)
COLD static uint8_t demoStep(tGame *g, const tInput *pIn, tInput *pDemoIn) {
	// fire (pressed after it began) or its end: the title
	if(!pIn->fire) g->titleArmed = 1;
	else if(g->titleArmed) { demoEnd(g); return 1; }
	if(!logicDemoInput(g, pDemoIn) || g->state == GS_CLEAR || g->state == GS_OVER ||
		(g->state == GS_LOST && g->stateTimer == 1)) {
		demoEnd(g);
		return 1;
	}
	return 0;
}

// ------------------------------------------------------ the bomb prompt ---
// A thing the bombs are for (a tank, a closed barracks) on screen, ahead of the chopper's
// cannon (or right under it) within HINT_RANGE: where a bomb dropped now would land soon enough
static uint8_t hintTarget(const tGame *g, int16_t x) {
	const tChopper *c = &g->chop;
	if(x < g->cam || x >= g->cam + SCREEN_W) return 0;
	int16_t d = (int16_t)(c->faceTarget == FACE_RIGHT ? x - c->x : c->x - x);   // + ahead
	return d >= -HINT_BEHIND && d <= HINT_RANGE;
}

static uint8_t hintTargetAhead(const tGame *g) {
	for(uint8_t i = 0; i < TANK_MAX; ++i) {
		if(g->pTanks[i].active && hintTarget(g, g->pTanks[i].x)) return 1;
	}
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		if(g->pBarracks[b].hp && hintTarget(g, g->pBarracks[b].x)) return 1;
	}
	return 0;   // (boats: the cannon sinks them too, so they don't ask for a bomb)
}

// World 4 (SPEC 14.19): the landing prompts. A penthouse that is open with people still to board, the chopper within HINT_LAND_RANGE of its bed (the penthouse's x + 48), the cabin not full
static uint8_t hintLandWants(const tGame *g) {
	if(g->aboard >= CABIN_MAX) return 0;
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		const tBarracks *pB = &g->pBarracks[b];
		int16_t d = (int16_t)(g->chop.x - (pB->x + 48));
		if(!pB->hp && d >= -HINT_LAND_RANGE && d <= HINT_LAND_RANGE && (pB->released < HOSTAGES_PER_BARRACKS || g->outCount)) return 1;
	}
	return 0;
}

// Somebody aboard, in the air: the home pad's centre is the start's x
static uint8_t hintHomeWants(const tGame *g) {
	return g->aboard != 0;
}

// Once a frame, after the chopper has moved. Never changes the game: it only says what to print
static void hintUpdate(tGame *g) {
	const tChopper *c = &g->chop;
	if(g->state != GS_PLAY || g->demo) g->hintHold = HINT_HOLD;
	else {
		if(g->hintHold) --g->hintHold;
		if(g->hintCoolB) --g->hintCoolB;
		if(g->hintCoolS) --g->hintCoolS;
		if(g->hintCoolL) --g->hintCoolL;
		if(g->hintCoolH) --g->hintCoolH;
		if(g->hintCoolM) --g->hintCoolM;
	}
	uint8_t isW4 = g->world == W4_WORLD && g->w4People;   // (the landing prompts: mission 10 with its people only)
	if(g->state != GS_PLAY || g->demo || !c->alive || c->landed || (g->bombUses >= HINT_USES && !isW4)) {
		g->hint = HINT_NONE;
		return;
	}
	uint8_t isFront = c->faceTarget == FACE_FRONT;
	// it ends with its time, or once the player is where it points (in the stance, or back out of it)
	if(g->hint && (--g->hintT == 0 || ((g->hint == HINT_BOMB || g->hint == HINT_STANCE) ? (g->hint == HINT_BOMB) == isFront :
		g->hint == HINT_LAND ? !hintLandWants(g) : g->hint == HINT_BEAM ? !(g->lit.dwell || g->lit.age) : !hintHomeWants(g)))) g->hint = HINT_NONE;
	if(g->hint || g->hintHold) return;
	uint8_t isBombs = g->bombUses < HINT_USES;
	if(isFront) {
		if(isBombs && !g->hintCoolS && g->hintShowsS < HINT_SHOWS) {
			g->hint = HINT_STANCE;
			++g->hintShowsS;
			g->hintCoolS = HINT_COOL;
		}
	}
	else if(isBombs && !g->hintCoolB && g->hintShowsB < HINT_SHOWS && hintTargetAhead(g)) {
		g->hint = HINT_BOMB;
		++g->hintShowsB;
		g->hintCoolB = HINT_COOL;
	}
	if(!g->hint && isW4) {
		if(!g->hintCoolM && g->hintShowsM < HINT_BEAM_SHOWS && g->lit.dwell >= HINT_BEAM_DWELL && !g->lit.age) {   // (SPEC 14.27: the beam has rested on the chopper: say what it is counting to)
			g->hint = HINT_BEAM;
			++g->hintShowsM;
			g->hintCoolM = HINT_COOL;
		}
		else if(!g->hintCoolL && g->hintShowsL < HINT_LAND_SHOWS && hintLandWants(g)) {
			g->hint = HINT_LAND;
			++g->hintShowsL;
			g->hintCoolL = HINT_COOL;
		}
		else if(!g->hintCoolH && g->hintShowsH < HINT_HOME_SHOWS && hintHomeWants(g)) {
			g->hint = HINT_HOME;
			++g->hintShowsH;
			g->hintCoolH = HINT_COOL;
		}
	}
	g->hintT = HINT_FRAMES;
}

uint8_t logicHint(const tGame *g) {
	return g->hint;
}

uint8_t logicHintKey(const tGame *g) {
	if(!g->hint) return HINT_KEY_NONE;
	if(g->hint == HINT_STANCE) return HINT_KEY_STANCE;
	if(g->hint == HINT_LAND) return HINT_KEY_LAND;
	if(g->hint == HINT_BEAM) return HINT_KEY_BEAM;
	if(g->hint == HINT_HOME) {   // (home is the start's x: more than HINT_LAND_RANGE to the right, the arrows; nearer, just where)
		int16_t d = (int16_t)(W4_M10_START_X - g->chop.x);
		return d > HINT_LAND_RANGE ? HINT_KEY_HOME_FAR : HINT_KEY_HOME_HERE;
	}
	// the wording by age: the second HINT_ALT_FRAMES is the button's (no division: it is the 68000's library)
	uint8_t ubAge = (uint8_t)(HINT_FRAMES - g->hintT);
	return ubAge >= HINT_ALT_FRAMES && ubAge < 2 * HINT_ALT_FRAMES ? HINT_KEY_BUTTON : HINT_KEY_DOWN;
}

const char *logicHintText(uint8_t ubKey) {
	static const char *const pText[8] = {
		"", "HOLD DOWN, THEN FIRE: BOMB", "BTN 2, THEN FIRE: BOMB", "FIRE: BOMB   UP AND FIRE: GUNS",
		"LAND ON THE BED, THEN HOLD", "FLY HOME >>> LAND ON THE HOME PAD", "LAND ON THE HOME PAD", "BEAM HAS YOU: MOVE"};
	return pText[ubKey & 7];
}

void logicUpdate(tGame *g, const tInput *pIn) {
	++g->frame;
	weatherUpdate(g);
	rotorTick(g);   // (before the events are cleared: it sees last frame's lift-off)
	g->events = 0;
	g->events2 = 0;
	g->evBarracks = 0;
	g->evRadar = 0;
	g->events3 = 0;
	g->events5 = 0;
	if(g->stateTimer) --g->stateTimer;
	if(g->state != GS_TITLE) g->attract = 0;
	tInput sDemoIn;
	if(g->demo) {
		if(demoStep(g, pIn, &sDemoIn)) return;
		pIn = &sDemoIn;   // the demo plays itself
	}
	switch(g->state) {
		case GS_TITLE:
		case GS_SCORES:
			menuUpdate(g, pIn);
			break;
		case GS_ENTRY:
			entryUpdate(g, pIn);
			break;
		case GS_INTRO: {
			// the preview card: a fresh press of fire skips it
			uint8_t isSkip = pIn->fire && !g->chop.prevFire;
			g->chop.prevFire = pIn->fire;
			g->chop.prevFire2 = pIn->fire2;
			logicCameraUpdate(g);
			if(!g->stateTimer || isSkip) setState(g, GS_PLAY, 0);
		} break;
		case GS_PLAY:
			logicChopperUpdate(g, pIn);
			unloadUpdate(g);
			enemiesSpawn(g);
			worldUpdate(g);
			logicCameraUpdate(g);
			if(g->state == GS_PLAY && missionDone(g) && !g->aboard) {
				// wait for the last ones to reach the hangar
				uint8_t isWalking = 0;
				for(uint8_t k = 0; k < g->outCount; ++k) {
					if(g->pHostages[g->pOut[k]].state == HS_TO_HANGAR) { isWalking = 1; break; }
				}
				if(!isWalking) {
					addScore(g, (uint16_t)(g->saved * 10));
					setState(g, GS_CLEAR, CLEAR_FRAMES);
				}
			}
			break;
		case GS_LOST:
			chopperWreckUpdate(g);
			worldUpdate(g);
			if(!g->stateTimer) {
				if(!g->lives) setState(g, GS_OVER, OVER_FRAMES);
				else if(missionDone(g)) setState(g, GS_CLEAR, CLEAR_FRAMES);
				else {
					logicChopperRespawn(g);
					// clear the air near the base
					for(uint8_t i = 0; i < ESHOT_MAX; ++i) g->pEShots[i].active = 0;
					for(uint8_t i = 0; i < JET_MAX; ++i) { g->pJets[i].active = 0; g->pJets[i].cool = 150; }
					for(uint8_t i = 0; i < MINE_MAX; ++i) g->pMines[i].active = 0;
					if(logicIsW3(g)) w3Respawn(g);
					setState(g, GS_PLAY, 0);
				}
			}
			else logicCameraUpdate(g);
			break;
		case GS_CLEAR:
			boomsUpdate(g);
			if(!g->stateTimer) {
				if(g->mission + 1 < MISSION_COUNT) logicStartMission(g, (uint8_t)(g->mission + 1));
				else if(g->world + 1 < WORLD_COUNT) {
					// the next world's first mission: lives refill (decided by Paul), the score is kept
					++g->world;
					g->lives = LIVES_START;
					logicStartMission(g, 0);
				}
				else setState(g, GS_VICTORY, OVER_FRAMES);
			}
			break;
		case GS_OVER:
		case GS_VICTORY:
			boomsUpdate(g);
			if(!g->stateTimer || (pIn->fire && g->stateTimer < OVER_FRAMES - 100)) gameEnded(g);
			break;
	}
	if(g->storm.on) logicStormUpdate(g);   // (the M12 storm: every other game pays this one test)
	hintUpdate(g);
}

// --------------------------------------------------------------- drawing ---

uint8_t logicChopperVisible(const tGame *g) {
	// (after a first hit it blinks: BLINK_FRAMES (4) shown, 4 hidden)
	return !logicIsMenu(g) && g->state != GS_ENTRY &&
		!(g->state == GS_LOST && !g->chop.alive && g->chop.crashTimer == 0) &&
		!(g->chop.invuln & BLINK_FRAMES);
}

uint8_t logicChopperFrame(const tGame *g) {
	const tChopper *c = &g->chop;
	if(!c->alive) return CHOP_WRECK | (c->lastSide == FACE_LEFT ? CHOP_LEFT : 0);
	if(c->turnTimer) {
		// between a side and the front: the three-quarter view of that side
		uint8_t side = c->face != FACE_FRONT ? c->face :
			(c->faceTarget == FACE_FRONT ? c->lastSide : c->faceTarget);
		return CHOP_TURN | (side == FACE_LEFT ? CHOP_LEFT : 0);
	}
	if(c->face == FACE_FRONT) {
		uint8_t ubLeft = c->leanDir == FACE_LEFT ? CHOP_LEFT : 0;
		if(c->leanTimer) return CHOP_LEAN2 | ubLeft;   // the turn's lean
		if(c->faceTarget != FACE_FRONT) return CHOP_FRONT;
		// a sidestep leans into the move, one pose at a time (c->lean, eased in chopperUpdate)
		if(c->lean) return (c->lean == 2 || c->lean == -2 ? CHOP_LEAN2 : CHOP_LEAN1) | (c->lean < 0 ? CHOP_LEFT : 0);
		// the hover's sway: front, slight lean one way, front, the other way
		uint8_t ubPhase = c->swayTimer / SWAY_PHASE;
		if(ubPhase & 1) return CHOP_LEAN1 | (ubPhase == 3 ? CHOP_LEFT : 0);
		return CHOP_FRONT;
	}
	int16_t fwd = c->face == FACE_RIGHT ? c->vx : (int16_t)-c->vx;
	uint8_t pose = fwd >= 32 ? CHOP_SIDE2 : fwd >= 12 ? CHOP_SIDE1 : CHOP_SIDE0;
	return pose | (c->face == FACE_LEFT ? CHOP_LEFT : 0);
}

// ---- the rotor's sound. Periods: 845 idle (3.5 thumps/s), 591 hover (5), 45/16 less
// per 1/16 px of speed (523 at 24: 5.6, 500 at 32: 5.9, 455 at 48: 6.5/s; Paul's
// playtest, 2026-11-12: 8.4 at top speed was irritating), 4 less per climb unit; the
// spin-up takes 3 per boosted frame off (up to 380, 7.8/s). Never below 455 (6.5/s)
// outside the spin-up. v4 adds half the descent speed to the period (settling down).
#define ROTOR_PER_IDLE 845
#define ROTOR_PER_HOVER 591
#define ROTOR_PER_MIN 455
#define ROTOR_PER_MIN_BOOST 380    // v4: the empty spin-up peaks at 7.8 thumps/s (was 300: 9.8/s with a climb, a buzz)
#define ROTOR_BOOST_FRAMES 100
#define ROTOR_HEAVY_PER_HEAD 2   // v3: period units a person aboard adds (16 aboard: 32, 6 %: lower, never higher)
#define ROTOR_HURT_BASE 32       // v3: a damaged chopper's rotor is this much lower, plus the wobble

// v3: the hurt engine labours: a slow, small wobble in the pitch (0-15 period units, two
// triangles of 64 and 21 frames), so it is not a steady tone and not a siren
static int16_t rotorWobble(uint16_t uwFrame) {
	int16_t a = (int16_t)(uwFrame & 63);
	if(a > 31) a = (int16_t)(63 - a);
	int16_t b = (int16_t)((uwFrame * 3) & 63);
	if(b > 31) b = (int16_t)(63 - b);
	return (int16_t)((a + b) >> 2);
}

static void rotorTick(tGame *g) {
	const tChopper *c = &g->chop;
	uint8_t ubLoad = g->aboard > CABIN_MAX ? CABIN_MAX : g->aboard;
	if(g->events & EV_TAKEOFF) g->rotorBoost = ROTOR_BOOST_FRAMES;
	else if(g->rotorBoost) --g->rotorBoost;
	int16_t wPer = ROTOR_PER_IDLE;
	int16_t wVol = 0;
	if(c->alive && (g->state == GS_PLAY || g->state == GS_INTRO)) {
		if(c->landed) {
			g->rotorBoost = 0;
			wVol = g->state == GS_INTRO ? 16 : 26;
		}
		else {
			int16_t wSpeed = absw(c->vx);
			int16_t wClimb = c->vy < 0 ? (int16_t)-c->vy : 0;
			wPer = (int16_t)(ROTOR_PER_HOVER - ((wSpeed * 45) >> 4) - wClimb * 4);
			if(c->vy > 0) wPer = (int16_t)(wPer + (c->vy >> 1));   // v4: settling down, a little lower and slower (2 px/frame: +16, 2.7 %)
			wVol = (int16_t)(40 + ((wSpeed * 11) >> 7) + (wClimb ? 3 : 0));   // (speed/3 rose to 56 flat out)
			// v3: a load or a hurt engine only ever sounds lower and heavier, never faster
			int16_t wHeavy = (int16_t)(ubLoad * ROTOR_HEAVY_PER_HEAD);
			if(c->damaged) wHeavy = (int16_t)(wHeavy + ROTOR_HURT_BASE + rotorWobble(g->frame));
			wPer = (int16_t)(wPer + wHeavy);
			wVol = (int16_t)(wVol + (ubLoad >> 2));
			if(g->rotorBoost) {
				// the spin-up: the empty chopper's is the lively one; a heavy one lifts off calmly
				wPer = (int16_t)(wPer - g->rotorBoost * (wHeavy ? 1 : 3));
				wVol = (int16_t)(wVol + (wHeavy ? g->rotorBoost / 20 : g->rotorBoost / 10));
			}
			int16_t wMin = g->rotorBoost && !wHeavy ? ROTOR_PER_MIN_BOOST : ROTOR_PER_MIN;
			if(wPer < wMin) wPer = wMin;
			if(wVol > 62) wVol = 62;
		}
	}
	else if(g->rotorPer) wPer = (int16_t)g->rotorPer;   // (paused on a menu: hold the pitch)
	if(!g->rotorPer) g->rotorPer = (uint16_t)wPer;
	// slew: the pitch rises fast (the blades spin up), falls slowly; the volume likewise
	int16_t wCur = (int16_t)g->rotorPer;
	if(wPer < wCur) wCur = (int16_t)(wCur - wPer > 16 ? wCur - 16 : wPer);
	else if(wPer > wCur) wCur = (int16_t)(wPer - wCur > 3 ? wCur + 3 : wPer);
	g->rotorPer = (uint16_t)wCur;
	int16_t wV = g->rotorVol;
	if(wVol > wV) wV = (int16_t)(wVol - wV > 2 ? wV + 2 : wVol);
	else if(wVol < wV) wV = (int16_t)(wV - wVol > 1 ? wV - 1 : wVol);
	if(!wVol && !c->alive) wV = 0;
	g->rotorVol = (uint8_t)wV;
}

uint16_t logicRotorPeriod(const tGame *g) { return g->rotorPer; }
uint16_t logicRotorHwPeriod(uint16_t uwLogical) { return (uint16_t)((uwLogical + ROTOR_OS / 2) / ROTOR_OS); }

// The loop (v4: made at ROTOR_OS times the rate the logic's periods are for, so Paula's sample-rate images
// sit at 12 kHz, not 6): a deep blade thump on every pass. Three damped resonators kicked together (the
// weight, 55 Hz, and the body, 130 and 230 Hz), a soft band-passed noise slap (two poles, ~120-450 Hz), a
// quiet rumble. A warm-up pass first (the last pass again, so the resonators' tails are in the first one and
// the loop closes seamlessly), then the loop. Peak ~124. sound/tools/make_rotor.py mirrors this with the
// same integer arithmetic: keep the two in step.
static int32_t rotorSynthRun(int8_t *pOut, int16_t wScale) {
	static const int16_t pA1[3] = {32722, 32614, 32396};     // 2 r cos w, Q14, for 12003 Hz
	static const int16_t pA2[3] = {16352, 16306, 16248};     // r^2, Q14
	static const int16_t pKick[3] = {750, 1150, 600};
	static const uint8_t pStrength[ROTOR_PASSES] = {70, 60};
	uint16_t uwLfsr = 0x1D2B;
	int32_t pY1[3] = {0, 0, 0}, pY2[3] = {0, 0, 0};
	int32_t lLp1 = 0, lLp1b = 0, lLp2 = 0, lRum = 0, lMax = 0;
	for(uint8_t ubRun = 0; ubRun < ROTOR_PASSES + 1; ++ubRun) {
		uint8_t k = ubRun ? (uint8_t)(ubRun - 1) : ROTOR_PASSES - 1;   // (run 0 is the warm-up: the last pass)
		for(uint16_t t = 0; t < ROTOR_LOOP_PASS; ++t) {
			uint16_t uwLsb = uwLfsr & 1;
			uwLfsr >>= 1;
			if(uwLsb) uwLfsr ^= 0xB400;
			int32_t lNoise = (int32_t)(uwLfsr & 0xFF) - 128;
			int32_t lThump = 0;
			for(uint8_t j = 0; j < 3; ++j) {
				int32_t lY = ((((int32_t)pA1[j] * (int16_t)pY1[j]) - ((int32_t)pA2[j] * (int16_t)pY2[j])) >> 14) + (t == 0 ? pKick[j] : 0);
				pY2[j] = pY1[j];
				pY1[j] = lY;
				lThump += lY;
			}
			lThump >>= 4;
			// the slap: noise through two low-pass poles minus a slow one, enveloped
			lLp1 += ((int32_t)(int16_t)(lNoise * 16 - lLp1) * 40) >> 8;
			lLp1b += ((int32_t)(int16_t)(lLp1 - lLp1b) * 40) >> 8;
			lLp2 += ((int32_t)(int16_t)(lLp1b - lLp2) * 12) >> 8;
			int32_t lBand = (lLp1b - lLp2) >> 2;
			int16_t wTs = (int16_t)t - 20;
			int32_t lEnv = wTs < 0 || wTs >= 300 ? 0 : wTs < 16 ? (int32_t)wTs * 16 : 256 - (((int32_t)(int16_t)(wTs - 16) * (int16_t)230) >> 8);
			int32_t lSlap = (((int32_t)(int16_t)lBand * (int16_t)lEnv >> 7) * (int16_t)pStrength[k]) >> 7;
			lRum += (lNoise * 16 - lRum) >> 7;
			int32_t v = lThump + lSlap + (lRum >> 4);
			if(!ubRun) continue;
			if(!wScale) {
				int32_t lAbs = v < 0 ? -v : v;
				if(lAbs > lMax) lMax = lAbs;
				continue;
			}
			int32_t s = ((int32_t)(int16_t)v * wScale) >> 8;
			pOut[(uint16_t)(k * ROTOR_LOOP_PASS + t)] = (int8_t)(s > 127 ? 127 : s < -128 ? -128 : s);
		}
	}
	return lMax;
}

void logicRotorSynth(int8_t *pOut) {
	int32_t lPeak = rotorSynthRun(pOut, 0);
	rotorSynthRun(pOut, (int16_t)((126L << 8) / (lPeak ? lPeak : 1)));   // peak at ~124
}

uint8_t logicRotorVolume(const tGame *g) { return g->rotorVol; }
int logicRotorThumpsX10(uint16_t uwPeriod) {
	return (int)((ROTOR_CLOCK * 10) / ((int32_t)uwPeriod * ROTOR_PASS));
}

// The least frames between two plays of one effect. Explosions and landings can come in
// clusters, a tank or a jet twice at once; none should machine-gun the two effect channels.
uint8_t logicSfxGap(uint8_t ubKind) {
	static const uint8_t pGap[SFXK_COUNT] = {
		8,    // boom
		50,   // jetwarn
		50,   // jet
		12,   // tankfire
		6,    // saved
		6,    // board
		12    // land
	};
	return ubKind < SFXK_COUNT ? pGap[ubKind] : 0;
}

uint8_t logicSfxAllow(uint16_t *pLast, uint16_t uwNow, uint8_t ubKind) {
	if(ubKind >= SFXK_COUNT) return 1;
	if(pLast[ubKind] && uwNow >= pLast[ubKind] && (uint16_t)(uwNow - pLast[ubKind]) < logicSfxGap(ubKind)) return 0;
	pLast[ubKind] = uwNow ? uwNow : 1;
	return 1;
}

uint8_t logicRotorPhase(const tGame *g) {
	if(!g->chop.alive) return 0;
	return (uint8_t)((g->frame >> 1) & 1);
}

static inline uint8_t onScreen(int16_t sx, uint8_t w) {
	return sx > -(int16_t)w && sx < SCREEN_W;
}

// (always_inline: with a plain `static` GCC inlines this at its ~35 hot calls only while the unit's call count stays under its growth limit; the shadow's one
// more call in d92ddc0 tipped it, drawAdd became a real function and every world 1-2 frame paid about 5 raster lines of call overhead: 1.5 points of load)
static inline __attribute__((always_inline)) uint8_t drawAdd(tDraw *pOut, uint8_t n, int16_t sx, int16_t sy, uint8_t bob, uint8_t frame) {
	if(n >= DRAW_MAX || !onScreen(sx, g_pBobW[bob])) return n;
	pOut[n].x = sx;
	pOut[n].y = sy;
	pOut[n].bob = bob;
	pOut[n].frame = frame;
	return (uint8_t)(n + 1);
}
// (world 2's drawing, in small code: not inlined at each of its dozens of calls)
COLD static uint8_t drawAddS(tDraw *pOut, uint8_t n, int16_t sx, int16_t sy, uint8_t bob, uint8_t frame) {
	return drawAdd(pOut, n, sx, sy, bob, frame);
}

// The ship deck (mission 5): the winch's hook and rope (drawn first: the hull covers what passes below the deck; the top is the belly's, at most 17 px above the deck), the hull, the lamps of the
// hover box (yellow in it, red out of it), up to three people waving on the deck, and the person climbing the rope
COLD static uint8_t deckDraw(const tGame *g, tDraw *pOut, uint8_t n) {
	int16_t cam = g->cam;
	int16_t wLeft = siteLeft(g), wFloor = siteFloor(g), wX0 = siteBoxX0(g);
	uint8_t isFrtr = g->mission == 2;
	if(g->sunk || wLeft + 128 < cam || wLeft > cam + SCREEN_W) return n;
	const tChopper *c = &g->chop;
	int16_t wBelly = (int16_t)(c->y - 8);
	if(g->winch && g->winch < DECK_ROPE_SET) {   // the hook falls 2 px a frame from the belly
		n = drawAddS(pOut, n, (int16_t)(c->x - 4 - cam), (int16_t)(wBelly + 2 * g->winch), BOB_HOOK, 0);
	}
	else if(g->winch) {   // the rope hangs from above the belly (behind the chopper) to below the deck (behind the hull); the ladder sways
		uint8_t ubF = g->winch < DECK_ROPE_SET + 8 ? ROPE_HANG : (uint8_t)(ROPE_LADDER_L + ((g->winch >> 4) & 1));
		int16_t wTop = wBelly < wFloor - 17 ? wBelly : (int16_t)(wFloor - 17);   // (its 40 rows end behind the hull, not below the keel)
		n = drawAddS(pOut, n, (int16_t)(c->x - 4 - cam), wTop, BOB_ROPE, ubF);
	}
	if(isFrtr) {
		n = drawAddS(pOut, n, (int16_t)(FRTR_X - cam), FRTR_TOP, BOB_FRTR, g->sinkStage);
		if(g->sinkStage) n = drawAddS(pOut, n, (int16_t)(FRTR_X + 3 - cam), FRTR_TOP + 23, BOB_SPRAY, (uint8_t)(g->sinkStage - 1));
	}
	else n = drawAddS(pOut, n, (int16_t)(DECK_X - cam), DECK_TOP, BOB_DECK, (uint8_t)((g->frame / 14) & 1));
	// the lamps at the ends of the box (the skill's box: wider on skill 1-4) say what the winch does: red blinking outside it, yellow blinking
	// fast (4 on, 4 off) over it but too fast or too high, yellow steady while the winch holds (red again while the rope is slipping)
	int16_t wBx0, wBx1, wBtop;
	logicWinchBox(g, &wBx0, &wBx1, &wBtop);
	int16_t wMid = (int16_t)(wX0 + 12);
	if(c->alive && absw((int16_t)(c->x - wMid)) < 150) {
		uint8_t isCol = c->x >= wBx0 && c->x <= wBx1;
		uint8_t isHold = g->winch && !g->winchSlip;
		uint8_t isShown = isHold ? 1 : isCol ? (uint8_t)((g->frame >> 2) & 1) : (uint8_t)(((g->frame >> 3) & 3) != 3);
		if(isShown) {
			uint8_t ubLamp = isHold || isCol ? PAD_LAMP_YELLOW : PAD_LAMP_RED;
			n = drawAddS(pOut, n, (int16_t)(wBx0 - 5 - cam), (int16_t)(wFloor - 5), BOB_PAD_LAMP, ubLamp);
			n = drawAddS(pOut, n, (int16_t)(wBx1 + 1 - cam), (int16_t)(wFloor - 5), BOB_PAD_LAMP, ubLamp);
		}
	}
	// the group on deck waves, thinning as the count falls; the person on the rope runs out of it for DECK_WALK_FRAMES, then climbs
	static const uint8_t s_pMusterX[2][DECK_GROUP_MAX] = {{96, 88, 80}, {98, 92, 86}};   // (aft, slot 0 the far end)
	uint8_t ubGroup = logicDeckGroup(g);
	for(uint8_t i = 0; i < ubGroup; ++i) {
		n = drawAddS(pOut, n, (int16_t)(wLeft + s_pMusterX[isFrtr][i] - cam), (int16_t)(wFloor - 12), BOB_HOSTAGE, (uint8_t)(((g->frame >> 3) + i) & 1 ? MAN_WAVE1 : MAN_WAVE0));
	}
	if(g->winch >= DECK_ROPE_SET) {
		if(g->deckTimer < DECK_WALK_FRAMES) {   // the run: from the slot the group lost to the rope's foot (the chopper's x as it is)
			int16_t wFrom = (int16_t)(wLeft + s_pMusterX[isFrtr][ubGroup < DECK_GROUP_MAX - 1 ? ubGroup : DECK_GROUP_MAX - 1]);
			int16_t wDist = (int16_t)(c->x - 8 - wFrom);
			int16_t wMove = (int16_t)divu16((uint32_t)(uint16_t)(absw(wDist) * g->deckTimer), DECK_WALK_FRAMES);
			n = drawAddS(pOut, n, (int16_t)(wFrom + (wDist < 0 ? -wMove : wMove) - cam), (int16_t)(wFloor - 12), BOB_HOSTAGE,
				(uint8_t)((wDist < 0 ? MAN_RUNL0 : MAN_RUN0) + ((g->frame >> 2) & 1)));
		}
		else {   // the climb: from the deck up to the belly in the rest of the person's frames
			int16_t wRise = (int16_t)(wFloor + 8 - c->y);   // (the rungs to climb: 8 px with the skids on the floor, 8 + the box's height at the top of it)
			if(wRise < 0) wRise = 0;
			int16_t wY = (int16_t)(wFloor - 12 - (int16_t)divu16((uint32_t)(uint16_t)(wRise * (g->deckTimer - DECK_WALK_FRAMES)), DECK_PERSON_FRAMES - DECK_WALK_FRAMES));
			n = drawAddS(pOut, n, (int16_t)(c->x - 7 - cam), wY, BOB_CLIMB, (uint8_t)((g->frame / 6) & 1));
		}
	}
	return n;
}

// World 2's pads, one BOB each (an end cap, n 8 px units, the H, n units, a cap: n 1-4, the pad's
// width by skill; main.c puts each width together at the card). Two lamps blink over its ends once the
// chopper is within PAD_LAMP_REACH px: yellow while its skids are over the pad, red while not; the
// blink hides them a quarter of the time.
#define PAD_LAMP_REACH 150
COLD static uint8_t padsDraw(const tGame *g, tDraw *pOut, uint8_t n) {
	int16_t cam = g->cam;
	for(uint8_t i = 0; i < W2_ISLANDS; ++i) {
		uint8_t ubPx = logicPadPx(g, i);
		int16_t x0 = (int16_t)(g_pIslands[i].padX - ubPx / 2 - cam);
		if(x0 > SCREEN_W || x0 + ubPx < 0) continue;
		n = drawAddS(pOut, n, x0, PAD_Y - PAD_SLAB_ROW, (uint8_t)(BOB_PAD48 + ((ubPx - 48) >> 4)), 0);
		if(g->chop.alive && absw((int16_t)(g->chop.x - g_pIslands[i].padX)) < PAD_LAMP_REACH && ((g->frame >> 3) & 3) != 3) {
			uint8_t ubLamp = logicPadAt(g, g->chop.x) == i ? PAD_LAMP_YELLOW : PAD_LAMP_RED;
			n = drawAddS(pOut, n, (int16_t)(x0 + 10), PAD_Y - 8, BOB_PAD_LAMP, ubLamp);
			n = drawAddS(pOut, n, (int16_t)(x0 + ubPx - 15), PAD_Y - 8, BOB_PAD_LAMP, ubLamp);
		}
	}
	return n;
}

// The storm's whitecaps (mission 6): foam on open water at fixed x, two at most on screen, behind the boats
static const int16_t s_pCapX[] = {640, 840, 1010, 3680, 3860};   // centres, all over water, 180 px or more apart in each gap; none in the destroyer's strait (the hull, the turrets and the guns are all the blitter has the time for there)
#define CAP_Y 236
COLD static uint8_t capsDraw(const tGame *g, tDraw *pOut, uint8_t n) {
	int16_t cam = g->cam;
	uint8_t k = 0;
	for(uint8_t i = 0; i < sizeof(s_pCapX) / sizeof(s_pCapX[0]) && k < 2; ++i) {
		int16_t sx = (int16_t)(s_pCapX[i] - 17 - cam);
		if(sx <= -34 || sx >= SCREEN_W) continue;
		static const uint8_t s_pCapAnim[4] = {0, 1, 2, 1};   // (a swell: 16 frames a step, each cap a step apart; no division)
		n = drawAddS(pOut, n, sx, CAP_Y, BOB_CAP, s_pCapAnim[((g->frame >> 4) + i) & 3]);
		++k;
	}
	return n;
}

// The destroyer's hull, whole or in four pieces (the list frame once it is disabled), drawn before anything that could be under it: plain copies (no mask) onto the empty buffer
COLD static uint8_t destHullDraw(const tGame *g, tDraw *pOut, uint8_t n) {
	static const uint8_t s_pPieceX[4] = {0, 48, 96, 144};
	int16_t cam = g->cam;
	int16_t sx = (int16_t)(DEST_X - cam);
	uint8_t f = g->destDown ? HULL_LIST : HULL_OK;
	if(sx >= DEST_WHOLE_MIN && sx <= DEST_WHOLE_MAX) return drawAddS(pOut, n, sx, DEST_TOP, BOB_DHULL, f);
	for(int8_t k = 3; k >= 0; --k) n = drawAddS(pOut, n, (int16_t)(sx + s_pPieceX[k]), DEST_TOP, (uint8_t)(BOB_DHULL0 + k), f);   // (right to left: each piece's extra shift word is the next piece's first, complete)
	return n;
}

// The destroyer: its turrets (idle, the tell's blink, the shot, smoking, dead), the
// four AA guns (idle, tell, muzzle flash), the barrage's markers and the flak's ranging puffs. Drawn after the boats and before the chopper
static const int8_t s_pListTur[DEST_TURRETS] = {3, -1};
static const int8_t s_pListAa[AA_COUNT] = {3, 2, 1, 0};
COLD static uint8_t destDraw(const tGame *g, tDraw *pOut, uint8_t n) {
	int16_t cam = g->cam;
	if(DEST_X + DEST_W + 8 > cam && DEST_X - 8 < cam + SCREEN_W) {
		uint8_t ubList = g->destDown;
		for(uint8_t t = 0; t < DEST_TURRETS; ++t) {
			int16_t sx = (int16_t)(DEST_X + g_pTurretDx[t] - cam), sy = (int16_t)(DEST_TOP + 11 + (ubList ? s_pListTur[t] : 0));
			if(!g->turHp[t]) n = drawAddS(pOut, n, sx, sy, BOB_THIT, THIT_DEAD);
			else if(g->turFire[t]) n = drawAddS(pOut, n, sx, sy, BOB_TURRET, TURRET_FIRE);
			else if(g->turTell[t]) n = drawAddS(pOut, n, sx, sy, BOB_TURRET, (g->turTell[t] & 4) ? TURRET_TELL2 : TURRET_TELL1);
			else if(g->turHp[t] <= DEST_OPEN_HP) n = drawAddS(pOut, n, sx, sy, BOB_THIT, THIT_SMOKING);
			else n = drawAddS(pOut, n, sx, sy, BOB_TURRET, TURRET_IDLE);
		}
		for(uint8_t i = 0; i < AA_COUNT; ++i) {
			uint8_t f = g->aaFlash[i] ? AA_PUFF : g->aaTell[i] ? AA_TELL : AA_IDLE;
			n = drawAddS(pOut, n, (int16_t)(DEST_X + s_pAaMount[i][0] - cam), (int16_t)(DEST_TOP + s_pAaMount[i][1] + (ubList ? s_pListAa[i] : 0)), BOB_AAGUN, f);
		}
	}
	if(g->barTell) {
		uint8_t ubF = g->barTell > BARRAGE_SALVO + 20 ? 0 : g->barTell > BARRAGE_SALVO + 10 ? 1 : 2;   // tell frames 0-9, 10-19, 20-29
		for(uint8_t k = 0; k < g->barN; ++k) {
			if(g->barTell > BARRAGE_SALVO - BARRAGE_STAGGER * k) n = drawAddS(pOut, n, (int16_t)(g->barX[k] - 12 - cam), BARRAGE_TOP, BOB_BARRAGE, ubF);   // (a marker is gone once it has burst)
		}
	}
	for(uint8_t k = 0; k < FLAK_MAX; ++k) {
		if(g->pFlak[k].active) n = drawAddS(pOut, n, (int16_t)(g->pFlak[k].x - 8 - cam), (int16_t)(g->pFlak[k].y - 4), BOB_SMOKE, SMOKE_BIG);
	}
	return n;
}

// World 2's sea: the boats and the splash
COLD static uint8_t seaDraw(const tGame *g, tDraw *pOut, uint8_t n) {
	int16_t cam = g->cam;
	for(uint8_t i = 0; i < BOAT_MAX; ++i) {
		const tBoat *b = &g->pBoats[i];
		if(!b->active || b->x + 34 < cam || b->x - 34 > cam + SCREEN_W) continue;   // (off screen: nothing to add)
		if(b->kind == BOAT_PATROL) {
			n = drawAddS(pOut, n, (int16_t)(b->x - 21 - cam), BOAT_BOTTOM_Y - 17, BOB_PATROL, (uint8_t)((b->dir > 0 ? PATROL_R : PATROL_L) + (b->tell ? PATROL_TELL_L : 0)));
		}
		else {
			uint8_t f = b->tell ? ((b->tell & 4) ? GUNBOAT_FIRE_L : GUNBOAT_TELL_L) : b->fireAnim ? GUNBOAT_FIRE_L : GUNBOAT_L;
			n = drawAddS(pOut, n, (int16_t)(b->x - 30 - cam), BOAT_BOTTOM_Y - 30, BOB_GUNBOAT, (uint8_t)(f + (b->dir > 0 ? GUNBOAT_R : 0)));
		}
	}
	if(g->splashTimer) {
		n = drawAddS(pOut, n, (int16_t)(g->splashX - 12 - cam), FEET_Y - 18, BOB_SPLASH, (uint8_t)((SPLASH_FRAMES - g->splashTimer) / 4));
	}
	return n;
}

uint8_t g_ubDrawPeople0, g_ubDrawPeople1;   // the run of people in the list logicDraw made: [first, end)

// World 2's drawing in two calls, so world 1's path through logicDraw stays what it was: the destroyer's hull (plain copies, before anything that
// could be under them), the pads and the ship; and later the whitecaps, the boats and the rest of the destroyer
COLD static uint8_t drawW2Land(const tGame *g, tDraw *pOut, uint8_t n) {
	if(g->destOn) n = destHullDraw(g, pOut, n);
	n = padsDraw(g, pOut, n);
	if(g->deckOn) n = deckDraw(g, pOut, n);
	return n;
}
COLD static uint8_t drawW2Sea(const tGame *g, tDraw *pOut, uint8_t n) {
	if(g->destOn) n = capsDraw(g, pOut, n);
	n = seaDraw(g, pOut, n);
	if(g->destOn) n = destDraw(g, pOut, n);
	return n;
}

uint8_t logicDraw(const tGame *g, tDraw *pOut) {
	if(g->world >= W3_WORLD) {
		g_ubDrawPeople0 = g_ubDrawPeople1 = 0;   // (no people run to merge: main.c)
		return logicDrawW3(g, pOut);
	}
	uint8_t n = 0;
	int16_t cam = g->cam;
	// structures (world 1's base and fence, world 2's hangar)
	n = drawAdd(pOut, n, (int16_t)(logicHangarX(g) - cam), FEET_Y - 40, BOB_HANGAR, 0);
	if(!g->world) {
		n = drawAdd(pOut, n, (int16_t)(BASE_PAD_X0 - 20 - cam), FEET_Y - 24, BOB_FLAG, (uint8_t)((g->frame >> 4) & 1));
		n = drawAdd(pOut, n, (int16_t)(BORDER_X - 8 - cam), FEET_Y - 32, BOB_FENCE, 0);
	}
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		const tBarracks *pB = &g->pBarracks[b];
		uint8_t f = pB->hp == 2 ? BARRACKS_OK : pB->hp == 1 ? BARRACKS_HIT :
			(uint8_t)(BARRACKS_OPEN0 + ((g->frame >> 3) & 1));
		if(g->world) {
			if(g->deckOn && b == DECK_BARRACKS) continue;   // (the ship stands there)
			n = drawAdd(pOut, n, (int16_t)(pB->x - 25 - cam), FEET_Y - 30, BOB_W2_BARRACKS, f);
		}
		else n = drawAdd(pOut, n, (int16_t)(pB->x - 24 - cam), FEET_Y - 28, BOB_BARRACKS, f);
	}
	if(g->world) n = drawW2Land(g, pOut, n);
	if(g->world && g->mission && g->state != GS_INTRO) {   // (missions 5-6: a windsock beside each pad, limp, whipping in a tell, full in a gust; not on the card: its first picture is the heaviest of the game)
		uint8_t ubSock = g->gustOn ? SOCK_FULL : g->gustTell ? (uint8_t)((g->frame >> 2) & 1) : SOCK_LIMP;
		for(uint8_t i = 0; i < W2_ISLANDS; ++i) n = drawAddS(pOut, n, (int16_t)(g_pIslands[i].padX + SOCK_DX - 5 - cam), FEET_Y - 19, BOB_SOCK, ubSock);
	}
	for(uint8_t i = 0; i < g->radarCount; ++i) {   // (world 2 missions 5-6: a standing site, its dish turning)
		const tRadar *r = &g->pRadars[i];
		if(r->alive) n = drawAddS(pOut, n, (int16_t)(r->x - 16 - cam), FEET_Y - 38, BOB_RADAR, (uint8_t)((g->frame >> 3) & 3));
	}
	// the chopper's shadow, on the track under it (and under the people)
	if(logicChopperVisible(g) && !(logicIsW2(g) && logicOnWater(g->chop.x))) {
		static const uint8_t pSize[13] = {0, 0, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3};   // by altitude / 16
		int16_t wAlt = (int16_t)(GROUND_Y - g->chop.y);   // (logicAltitude's value in worlds 1 and 2, kept inline: these frames are at their limits)
		if(wAlt < 0) wAlt = 0;
		if(wAlt > 12 * 16) wAlt = 12 * 16;
		int16_t sx = (int16_t)(g->chop.x - cam - 16 + (wAlt >> 4));   // the low sun pushes it right
		n = drawAdd(pOut, n, sx, SHADOW_Y, BOB_SHADOW, (uint8_t)((pSize[wAlt >> 4] << 1) | (sx & 1)));
	}
	// ground units
	for(uint8_t i = 0; i < TANK_MAX; ++i) {
		const tTank *t = &g->pTanks[i];
		if(!t->active) continue;
		uint8_t f = t->tell ? (uint8_t)(((t->tell & 4) ? TANK_FLASH_L : TANK_AIM_L) + (t->dir > 0)) :
			t->fireAnim ? (t->dir < 0 ? TANK_FIRE_L : TANK_FIRE_R) :
			(uint8_t)((t->dir < 0 ? TANK_L0 : TANK_R0) + ((t->anim >> 2) & 1));
		n = drawAdd(pOut, n, (int16_t)(t->x - 16 - cam), FEET_Y - 14, BOB_TANK, f);
	}
	g_ubDrawPeople0 = n;
	for(uint8_t k = 0; k < g->outCount; ++k) {
		const tHostage *h = &g->pHostages[g->pOut[k]];
		uint8_t f;
		if(h->state == HS_FREE || h->state == HS_TO_CHOPPER || h->state == HS_TO_HANGAR) f = h->anim;
		else if(h->state == HS_DEAD && h->timer) f = MAN_DEAD;
		else continue;
		n = drawAdd(pOut, n, (int16_t)(h->x - 8 - cam), FEET_Y - 12, BOB_HOSTAGE, f);
	}
	g_ubDrawPeople1 = n;
	if(g->world) n = drawW2Sea(g, pOut, n);
	// air
	for(uint8_t i = 0; i < JET_MAX; ++i) {
		const tJet *j = &g->pJets[i];
		if(j->active) {
			// the tell: the nose and engine glow, blinking every 4 frames
			uint8_t f = (uint8_t)((j->dir < 0 ? JET_L : JET_R) + ((j->tell & 4) ? 2 : 0));
			n = drawAdd(pOut, n, (int16_t)(j->x - 16 - cam), (int16_t)(j->y - 6), logicIsW2(g) ? BOB_W2_JET : BOB_JET, f);
		}
	}
	for(uint8_t i = 0; i < MINE_MAX; ++i) {
		const tMine *m = &g->pMines[i];
		if(m->active) n = drawAdd(pOut, n, (int16_t)(m->x - 8 - cam), (int16_t)(m->y - 6), BOB_MINE, (uint8_t)((m->anim >> 3) & 1));
	}
	for(uint8_t i = 0; i < SMOKE_MAX; ++i) {
		const tSmoke *p = &g->pSmoke[i];
		if(p->active) n = drawAdd(pOut, n, (int16_t)(p->x - 8 - cam), (int16_t)(p->y - 4), BOB_SMOKE,
			p->age >= 16 ? SMOKE_THIN : p->age >= 8 ? SMOKE_BIG : SMOKE_SMALL);
	}
	for(uint8_t i = 0; i < SHOT_MAX; ++i) {
		const tShot *s = &g->pShots[i];
		if(!s->active) continue;
		if(s->kind == SHOT_CANNON) n = drawAdd(pOut, n, (int16_t)(s->x - 4 - cam), (int16_t)(s->y - 1), BOB_SHOT, 0);
		else n = drawAdd(pOut, n, (int16_t)(s->x - 2 - cam), (int16_t)(s->y - 3), BOB_BOMB, 0);
	}
	for(uint8_t i = 0; i < ESHOT_MAX; ++i) {
		const tShot *s = &g->pEShots[i];
		if(!s->active) continue;
		if(s->kind == ESHOT_MISSILE) n = drawAdd(pOut, n, (int16_t)(s->x - 4 - cam), (int16_t)(s->y - 1), BOB_SHOT, 0);
		else n = drawAdd(pOut, n, (int16_t)(s->x - 2 - cam), (int16_t)(s->y - 2), BOB_SHELL, 0);
	}
	for(uint8_t i = 0; i < BOOM_MAX; ++i) {
		const tBoom *b = &g->pBooms[i];
		if(b->active) n = drawAdd(pOut, n, (int16_t)(b->x - 16 - cam), (int16_t)(b->y - 16), BOB_BOOM, b->frame);
	}
	return n;
}

// ------------------------------------------------------------ scrolling ---

// T3: the bands per world (logic.h). World 0: clouds 72 (40 rows), mountains + far strip 120 (60), the floor 180 (19), the
// hills from 199 (their row 2; rows 0-1 are empty), the ground 224 (32). World 1: the sea 180 (28), the strip 208 (48, 1:1).
// World 2: the ceiling strip 44 (41, 1:1; M8 and M9), the far range 88 (42, /4), the strip 130 (126, 1:1), no floor or hills.
static const tBandLayout s_pBandLayout[4] = {
	{180, {{72, 40, 3, 0}, {120, 60, 2, 1}, {180, 19, 0, 2}, {199, 25, 1, 2}, {224, 32, 0, 2}}},
	{180, {{72, 40, 3, 0}, {120, 60, 2, 1}, {180, 28, 0, 2}, {0, 0, 0, 0}, {208, 48, 0, 3}}},
	{130, {{44, 41, 0, 0}, {88, 42, 2, 1}, {0, 0, 0, 0}, {0, 0, 0, 0}, {130, 126, 0, 2}}},
	{130, {{0, 0, 0, 0}, {88, 42, 2, 1}, {0, 0, 0, 0}, {0, 0, 0, 0}, {130, 126, 0, 2}}},   // world 4 (SPEC 14.7): world 3's lines, no ceiling strip
};
const tBandLayout *logicBands(uint8_t ubWorld) { return &s_pBandLayout[ubWorld > 3 ? 3 : ubWorld]; }

_Static_assert(W4_W == W4_MAP_W, "world 4's width (logic.h) is the converter's");

__attribute__((optimize("Os"))) uint8_t logicStripCol4(int16_t j, const uint8_t *pPlan, const uint8_t *pTileTab, const uint8_t *pFillTab, tW4Col *pOut) {
	pOut->clear = W4_RING_ROWS;
	pOut->tileRows = 0;
	pOut->tileOffs = 0;
	pOut->fillFrom = W4_RING_ROWS;
	pOut->fillBias = 0;
	if(j < 0 || j >= W4_MAP_COLS) return 1;
	const uint8_t *pP = pPlan + (uint16_t)j + (uint16_t)j + (uint16_t)j;   // (3 B a column: no multiply)
	const uint8_t *pT = pTileTab + ((uint16_t)pP[0] << 2), *pF = pFillTab + ((uint16_t)pP[1] << 2);
	uint16_t uwTop = pP[2], uwRows = pT[2];
	if(uwTop >= W4_RING_ROWS) return 0;
	if(uwTop + uwRows > W4_RING_ROWS) uwRows = (uint16_t)(W4_RING_ROWS - uwTop);
	uint16_t uwFrom = (uint16_t)(uwTop + uwRows);
	if(uwFrom < W4_RING_ROWS && uwFrom < pF[2]) return 0;   // (the fill's rows above its first stored row are not on the disk)
	pOut->clear = uwTop;
	pOut->tileRows = uwRows;
	pOut->tileOffs = (uint16_t)((pT[0] << 8) | pT[1]);
	pOut->fillFrom = uwFrom;
	uint16_t uwFirst = pF[2];
	pOut->fillBias = (int32_t)(uint16_t)((pF[0] << 8) | pF[1]) - (int32_t)(uint16_t)((uwFirst << 2) + (uwFirst << 1));   // (6 B a row)
	return 1;
}

void logicStripNew(int16_t wLo, int16_t wOldLo, uint8_t ubSpan, int16_t *pFrom, int16_t *pTo) {
	int16_t wFrom = wLo, wTo = (int16_t)(wLo + ubSpan);
	if(wLo > wOldLo && wLo < wOldLo + ubSpan) wFrom = (int16_t)(wOldLo + ubSpan);          // moved right: the new right end
	else if(wLo < wOldLo && wLo + ubSpan > wOldLo) wTo = wOldLo;                              // moved left: the new left end
	else if(wLo == wOldLo) wTo = wFrom;                                                       // not moved
	*pFrom = wFrom;
	*pTo = wTo;
}

uint16_t logicBandOffset(int16_t wCam, uint8_t ubShift, uint16_t uwLoopW) {
	uint16_t x = (uint16_t)wCam >> ubShift;
	while(x >= uwLoopW) x = (uint16_t)(x - uwLoopW);
	return x;
}

uint16_t logicScrollDelay(uint16_t uwX) {
	// The fetch starts one word early (DDFSTRT 0x30), shifted right by the
	// delay: pixel x is at the left edge with a delay of 16 - x % 16.
	return (uint16_t)((16 - (uwX & 15)) & 15);
}

int16_t logicScrollByteOffset(uint16_t uwX) {
	return (int16_t)((((int16_t)uwX - 1) >> 4) * 2);
}

uint16_t logicBandOffset4(int16_t wCam, uint8_t ubShift, uint16_t uwLoopW) {
	// (the camera is whole pixels: cam * 4 >> shift is exact for shifts 0-2,
	// and halves for 3: 1/8 speed in 1/2 px)
	uint16_t x = (uint16_t)((uint16_t)wCam << 2) >> ubShift;
	uint16_t uwLoop4 = (uint16_t)(uwLoopW << 2);
	while(x >= uwLoop4) x = (uint16_t)(x - uwLoop4);
	return x;
}

uint16_t logicScrollCon1Pf2Aga(uint16_t uwX4) {
	// a delay of 64 - x4 % 64 quarters (the early fetch word, as above)
	uint16_t d = (uint16_t)((64 - (uwX4 & 63)) & 63);
	return (uint16_t)(((d >> 2) << 4) | ((d & 3) << 12));
}

int16_t logicScrollByteOffset4(uint16_t uwX4) {
	return (int16_t)((((int16_t)uwX4 - 1) >> 6) * 2);
}

// The plain's perspective floor (logic.h). Row j at camera c: (c mod 576) *
// (18 + j) / 18 quarters = c + c j / 18, its loop 32 (18 + j) quarters.
_Static_assert(FLOOR_PERIOD == 32 * (FLOOR_LINES - 1), "every floor row's loop is whole pixels");

#ifndef __m68k__   // (the host tests' reference: not in the Amiga build, whose slow RAM is full)
uint16_t logicFloorRowW(uint8_t j) {
	return (uint16_t)(8 * (FLOOR_LINES - 1 + j));
}

uint16_t logicFloorX4(int16_t wCam, uint8_t j) {
	uint16_t c = (uint16_t)wCam % FLOOR_PERIOD;
	return (uint16_t)(c + (uint16_t)(c * j) / (FLOOR_LINES - 1));
}
#endif

// BPLCON1 (PF2) for a left edge at x4 % 64 quarters: logicScrollCon1Pf2Aga()
#define CON1Q(i) ((uint16_t)((((((64 - (i)) & 63) >> 2) << 4)) | ((((64 - (i)) & 63) & 3) << 12)))
#define CON1Q8(i) CON1Q(i), CON1Q(i + 1), CON1Q(i + 2), CON1Q(i + 3), CON1Q(i + 4), CON1Q(i + 5), CON1Q(i + 6), CON1Q(i + 7)
static const uint16_t s_pFloorCon1[64] = {
	CON1Q8(0), CON1Q8(8), CON1Q8(16), CON1Q8(24), CON1Q8(32), CON1Q8(40), CON1Q8(48), CON1Q8(56),
};
// 65536 / 18 rounded up: (c << 16) + j c K, >> 16, is exactly c + floor(c j / 18)
// for every c < 576 and j <= 18 (the error, under 2 c j / 2^20, never reaches the
// next whole: unit-tested against logicFloorX4)
#define FLOOR_STEP_K 3641u

#if defined(__GNUC__) && !defined(__clang__)
__attribute__((optimize("Os")))   // (a short loop either way: small, for the A500's full slow RAM)
#endif
int16_t logicFloorScroll(int16_t wCam, uint16_t uwX4Mask, uint16_t uwModBase, uint16_t *pOut, uint8_t ubStride) {
	uint16_t c = (uint16_t)wCam;
	while(c >= FLOOR_PERIOD) c = (uint16_t)(c - FLOOR_PERIOD);
	uint32_t ulAcc = (uint32_t)c << 16;
	uint32_t ulStep = (uint32_t)c * (uint16_t)FLOOR_STEP_K;   // (16 x 16: mulu.w)
	// row 0: its offset goes to its bitplane pointers, row j's into line j - 1's modulo
	uint16_t x4 = (uint16_t)(ulAcc >> 16) & uwX4Mask;
	int16_t wOff0 = (int16_t)((((int16_t)x4 - 1) >> 5) & ~1), wPrev = wOff0;   // ((x4 - 1) >> 6) * 2
	pOut[0] = s_pFloorCon1[x4 & 63];
	uint16_t *pMod = pOut + 2;
	for(uint8_t j = 1; j < FLOOR_LINES; ++j) {
		pOut += ubStride;
		ulAcc += ulStep;
		x4 = (uint16_t)(ulAcc >> 16) & uwX4Mask;
		int16_t wOff = (int16_t)((((int16_t)x4 - 1) >> 5) & ~1);
		pOut[0] = s_pFloorCon1[x4 & 63];
		*pMod = (uint16_t)(uwModBase + wOff - wPrev);
		pMod = pOut + 2;
		wPrev = wOff;
	}
	return wOff0;
}

// World 2's sea (logic.h). Row j at camera c (mod 448): c (28 + 3 j) / 28
// quarters = c + 3 c j / 28; with 3 c = 28 q + b that is c + q j + (b j) / 28,
// so each line adds q and b (a carry when the 28ths pass a whole). Its loop
// is 16 (28 + 3 j) quarters, the same 448 px of camera for every row.
_Static_assert(SEA_PERIOD == 4 * 112, "every sea row's loop is whole pixels");
#ifndef __m68k__
uint16_t logicSeaX4(int16_t wCam, uint8_t j) {
	uint16_t c = (uint16_t)wCam % SEA_PERIOD;
	return (uint16_t)((uint32_t)c * (28u + 3u * j) / 28u);
}
#endif

// The swell (logic.h, SPEC 11 "Sea animation"): tables, no sine and no multiply per frame.
// Generated by art/tools/make_sea_drift.py (testSeaDrift holds it to the formula).
static const int8_t s_pSeaDrift[SEA_PHASES][SEA_LINES] = {
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -2, -2, -1, 0, 2, 4, 7, 9, 11, 12, 14, 14, 14, 14, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -2, -3, -3, -2, 0, 2, 5, 7, 9, 11, 13, 14, 15, 15, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -3, -4, -4, -3, -2, 0, 2, 5, 7, 9, 12, 13, 14, 15, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -3, -4, -5, -5, -4, -2, 0, 2, 5, 7, 10, 12, 14, 15, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -2, -3, -5, -6, -6, -6, -4, -2, 0, 3, 5, 8, 10, 12, 14, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -3, -5, -6, -8, -8, -7, -5, -2, 0, 3, 5, 8, 10, 13, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -3, -5, -7, -8, -9, -8, -7, -5, -3, 0, 3, 5, 8, 11, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -3, -5, -7, -9, -10, -10, -9, -7, -5, -3, 0, 3, 6, 8, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -3, -5, -7, -9, -11, -11, -10, -9, -7, -5, -3, 0, 3, 6, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -2, -4, -6, -9, -11, -11, -11, -10, -9, -7, -5, -3, 0, 3, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -2, -4, -6, -8, -11, -12, -12, -12, -11, -9, -8, -5, -3, 0, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -3, -5, -8, -10, -11, -12, -12, -12, -11, -10, -8, -6, -3, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -2, -4, -6, -9, -11, -12, -13, -13, -12, -12, -10, -8, -6, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -3, -5, -8, -10, -11, -12, -13, -13, -13, -12, -10, -8, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, -1, -3, -6, -8, -10, -12, -13, -13, -14, -13, -12, -11, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, -2, -4, -7, -9, -10, -12, -13, -14, -14, -14, -13, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 2, 1, 0, -2, -4, -7, -9, -11, -12, -14, -14, -14, -14, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3, 3, 2, 0, -2, -5, -7, -9, -11, -13, -14, -15, -15, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 4, 4, 3, 2, 0, -2, -5, -7, -9, -12, -13, -14, -15, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 4, 5, 5, 4, 2, 0, -2, -5, -7, -10, -12, -14, -15, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 3, 5, 6, 6, 6, 4, 2, 0, -3, -5, -8, -10, -12, -14, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 5, 6, 8, 8, 7, 5, 2, 0, -3, -5, -8, -10, -13, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 5, 7, 8, 9, 8, 7, 5, 3, 0, -3, -5, -8, -11, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 5, 7, 9, 10, 10, 9, 7, 5, 3, 0, -3, -6, -8, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 5, 7, 9, 11, 11, 10, 9, 7, 5, 3, 0, -3, -6, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 4, 6, 9, 11, 11, 11, 10, 9, 7, 5, 3, 0, -3, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 4, 6, 8, 11, 12, 12, 12, 11, 9, 8, 5, 3, 0, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 5, 8, 10, 11, 12, 12, 12, 11, 10, 8, 6, 3, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 4, 6, 9, 11, 12, 13, 13, 12, 12, 10, 8, 6, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 5, 8, 10, 11, 12, 13, 13, 13, 12, 10, 8, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -1, 0, 1, 3, 6, 8, 10, 12, 13, 13, 14, 13, 12, 11, 0},
	{0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -1, -1, 0, 2, 4, 7, 9, 10, 12, 13, 14, 14, 14, 13, 0},
};

uint8_t logicSeaPhase(uint16_t uwFrame) {
	return (uint8_t)((uwFrame >> SEA_PHASE_SHIFT) & (SEA_PHASES - 1));
}

int8_t logicSeaDrift(uint8_t ubPhase, uint8_t ubLine) {
	return s_pSeaDrift[ubPhase & (SEA_PHASES - 1)][ubLine];
}

// Pens 4-7 of the sea palette lighten by 0-2 steps a channel on a triangle of 32 steps
// (a step every 8 frames: a cycle of 256, which divides the 16-bit counter's 65536),
// pen k a quarter of a cycle after pen k - 1
uint8_t logicSeaPenLevel(uint8_t ubPen, uint16_t uwFrame) {
	if(ubPen < 4) return 0;
	uint8_t t = (uint8_t)(((uwFrame >> SEA_PEN_SHIFT) - 8 * (ubPen - 4)) & 31);
	uint8_t tri = t < 16 ? t : (uint8_t)(31 - t);                 // 0-15
	return (uint8_t)((tri * 3) >> 4);                              // 0-2
}

uint16_t logicSeaLighten(uint16_t uwBase, uint8_t ubLevel) {
	uint16_t out = 0;
	for(uint8_t s = 0; s < 12; s = (uint8_t)(s + 4)) {
		uint8_t c = (uint8_t)(((uwBase >> s) & 15) + ubLevel);
		out |= (uint16_t)((c > 15 ? 15 : c) << s);
	}
	return out;
}

uint16_t logicSeaPen(uint16_t uwBase, uint8_t ubPen, uint16_t uwFrame) {
	return logicSeaLighten(uwBase, logicSeaPenLevel(ubPen, uwFrame));
}

uint8_t logicBaseStep(uint16_t uwFrame) {
	return (uint8_t)((uwFrame >> BASE_STEP_SHIFT) & (BASE_STEPS - 1));
}

// 0-16 cosine, 0 at index 0 and 16 at 16; the weights a level 0-16 puts on light (from the dark) and on white (from the light)
static const uint8_t s_pBaseCos[32] = {0, 0, 1, 1, 2, 4, 5, 6, 8, 10, 11, 12, 14, 15, 15, 16, 16, 16, 15, 15, 14, 12, 11, 10, 8, 6, 5, 4, 2, 1, 1, 0};
static const uint8_t s_pBaseToLight[17] = {0, 2, 3, 5, 7, 8, 10, 12, 13, 15, 16, 16, 16, 16, 16, 16, 16};
static const uint8_t s_pBaseToWhite[17] = {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 5, 7, 9, 11, 13};

static uint16_t baseLerp(uint16_t a, uint16_t b, uint8_t t) {   // t 0-16 of the way from a to b, a channel at a time
	uint16_t out = 0;
	for(uint8_t s = 0; s < 12; s = (uint8_t)(s + 4)) {
		int16_t ca = (int16_t)((a >> s) & 15), d = (int16_t)(((b >> s) & 15) - ca), tt = t;
		d = (int16_t)(d * tt);   // (16-bit operands and result: one muls.w)
		out |= (uint16_t)((ca + (d >> 4)) << s);
	}
	return out;
}

// One colour of the wave: the dark's depth ubDw (0-3: 3 to 6 sixteenths of the way from pen 1 to pen 6) and the level ubS (0-16);
// the game builds the 4 x 17 table of them once per mission (startup), the wave only looks it up
uint16_t logicBaseColor(uint16_t uwDark, uint16_t uwLight, uint16_t uwWhite, uint8_t ubDw, uint8_t ubS) {
	uint16_t uwDk = baseLerp(uwDark, uwLight, (uint8_t)(3 + ubDw));
	return baseLerp(baseLerp(uwDk, uwLight, s_pBaseToLight[ubS]), uwWhite, s_pBaseToWhite[ubS]);
}

// A class's table index at a frame: ubDw * 17 + the level
static uint8_t baseIndex(uint16_t uwFrame, uint8_t ubClass) {
	static const uint8_t pOff[3] = {0, 11, 21}, pOff2[3] = {0, 17, 9};
	uint8_t m = (uint8_t)((pOff[ubClass] - (uwFrame >> 1)) & 31);          // the swell, toward the player
	uint8_t n = (uint8_t)((pOff2[ubClass] + (uwFrame >> 3)) & 31);         // the counter-wave, the other way, slower
	uint8_t s = (uint8_t)((3 * s_pBaseCos[m] + s_pBaseCos[n]) >> 2);        // 0-16
	uint8_t b = (uint8_t)((uwFrame >> 4) & 31);                             // the breathing: the dark's depth
	uint8_t dw = (uint8_t)((b < 16 ? b : 31 - b) >> 2);                     // 0-3
	return (uint8_t)((dw << 4) + dw + s);
}

uint8_t logicBaseIndex(uint16_t uwFrame, uint8_t ubClass) {
	return baseIndex(uwFrame, ubClass);
}

// ...and the colour a table index stands for (no divide: the index is ubDw * 17 + ubS)
uint16_t logicBaseColorAt(uint16_t uwDark, uint16_t uwLight, uint16_t uwWhite, uint8_t ubIdx) {
	uint8_t dw = (uint8_t)((ubIdx >= 17) + (ubIdx >= 34) + (ubIdx >= 51));
	return logicBaseColor(uwDark, uwLight, uwWhite, dw, (uint8_t)(ubIdx - (dw << 4) - dw));
}

uint8_t logicBasePenWrite(uint8_t ubHold, uint16_t uwBlits) {
	return (uint8_t)(!ubHold && uwBlits <= BASE_BLIT_MAX);
}

// a - b as a signed distance on the 15-bit step counter (a frame / 2 wraps at 32768)
static int16_t baseKeyDiff(uint16_t a, uint16_t b) {
	return (int16_t)((uint16_t)((a - b) << 1)) >> 1;
}

uint16_t logicBasePenKey(uint16_t uwTarget, uint16_t uwMine, uint16_t uwOther) {
	if(uwOther == BASE_KEY_NONE) return uwTarget;                   // neither list has shown the wave yet: the frame's own step
	if(uwMine == BASE_KEY_NONE || baseKeyDiff(uwMine, uwOther) < 0) return uwOther;   // a list behind (or new) goes to the other's step
	uint16_t uwNext = (uint16_t)((uwOther + 1) & 0x7FFF);                      // level with the other: one step on, no further, and not past the frame
	if(baseKeyDiff(uwTarget, uwNext) < 0) uwNext = uwTarget;
	return baseKeyDiff(uwNext, uwMine) > 0 ? uwNext : uwMine;
}

uint16_t logicBaseWaveTab(const uint16_t *pTab, uint16_t uwFrame, uint8_t ubClass) {
	return pTab[baseIndex(uwFrame, ubClass)];
}

uint16_t logicBaseWave(uint16_t uwDark, uint16_t uwLight, uint16_t uwWhite, uint16_t uwFrame, uint8_t ubClass) {
	uint8_t i = baseIndex(uwFrame, ubClass);
	return logicBaseColor(uwDark, uwLight, uwWhite, (uint8_t)(i / 17), (uint8_t)(i % 17));   // (host reference)
}

#if defined(__GNUC__) && !defined(__clang__)
__attribute__((optimize("Os")))
#endif
int16_t logicSeaScrollSwell(int16_t wCam, uint8_t ubPhase, uint16_t uwX4Mask, uint16_t uwModBase, uint16_t *pOut, uint8_t ubStride, uint16_t *pBase) {
	const int8_t *pDrift = s_pSeaDrift[ubPhase & (SEA_PHASES - 1)];
	uint16_t c = (uint16_t)wCam;
	while(c >= SEA_PERIOD) c = (uint16_t)(c - SEA_PERIOD);
	uint16_t uw3c = (uint16_t)(3 * c);
	// q = 3c / 28: 2341 = 65536 / 28 rounded up is exact for 3c < 1344 (the error stays
	// under 1/28); a 16 x 16 multiply (mulu.w), no divide
	uint16_t q = (uint16_t)(((uint32_t)uw3c * (uint16_t)2341u) >> 16);
	uint16_t b = (uint16_t)(uw3c - 28 * q), r = 0;
	uint16_t x4 = c;
	uint16_t x4m = x4 & uwX4Mask;
	int16_t wOff0 = (int16_t)((((int16_t)x4m - 1) >> 5) & ~1), wPrev = wOff0;
	pOut[0] = s_pFloorCon1[x4m & 63];
	uint16_t *pMod = pOut + 2;
	uint16_t uwLoop = 16 * 28;   // row j loops after 16 (28 + 3 j) quarters
	// the far water (lines 1 to SEA_SWELL_FROM - 1): the camera's scroll alone
	for(uint8_t j = 1; j < SEA_SWELL_FROM; ++j) {
		pOut += ubStride;
		x4 = (uint16_t)(x4 + q);
		r = (uint16_t)(r + b);
		if(r >= 28) { r = (uint16_t)(r - 28); ++x4; }
		x4m = x4 & uwX4Mask;
		int16_t wOff = (int16_t)((((int16_t)x4m - 1) >> 5) & ~1);
		pOut[0] = s_pFloorCon1[x4m & 63];
		*pMod = (uint16_t)(uwModBase + wOff - wPrev);
		pMod = pOut + 2;
		wPrev = wOff;
	}
	pBase[SEA_SWELL_FROM - 1] = x4;   // (all logicSeaSwell reads of the far water: the line before the swell's)
	uwLoop = (uint16_t)(uwLoop + 48 * (SEA_SWELL_FROM - 1));
	// the near water: the camera's scroll plus the swell's drift, wrapped into the row's loop
	// (x4 itself runs on undrifted)
	for(uint8_t j = SEA_SWELL_FROM; j < SEA_LINES; ++j) {
		pOut += ubStride;
		x4 = (uint16_t)(x4 + q);
		r = (uint16_t)(r + b);
		if(r >= 28) { r = (uint16_t)(r - 28); ++x4; }
		pBase[j] = x4;
		uwLoop = (uint16_t)(uwLoop + 48);
		int16_t wX = (int16_t)(x4 + pDrift[j]);
		if(wX < 0) wX = (int16_t)(wX + uwLoop);
		else if((uint16_t)wX >= uwLoop) wX = (int16_t)(wX - uwLoop);
		x4m = (uint16_t)wX & uwX4Mask;
		int16_t wOff = (int16_t)((((int16_t)x4m - 1) >> 5) & ~1);
		pOut[0] = s_pFloorCon1[x4m & 63];
		*pMod = (uint16_t)(uwModBase + wOff - wPrev);
		pMod = pOut + 2;
		wPrev = wOff;
	}
	return wOff0;
}

#if defined(__GNUC__) && !defined(__clang__)
__attribute__((optimize("Os")))
#endif
int16_t logicSeaScroll(int16_t wCam, uint16_t uwX4Mask, uint16_t uwModBase, uint16_t *pOut, uint8_t ubStride) {
	uint16_t c = (uint16_t)wCam;
	while(c >= SEA_PERIOD) c = (uint16_t)(c - SEA_PERIOD);
	uint16_t uw3c = (uint16_t)(3 * c);
	// q = 3c / 28: 2341 = 65536 / 28 rounded up is exact for 3c < 1344 (the error stays
	// under 1/28); a 16 x 16 multiply (mulu.w), no divide
	uint16_t q = (uint16_t)(((uint32_t)uw3c * (uint16_t)2341u) >> 16);
	uint16_t b = (uint16_t)(uw3c - 28 * q), r = 0;
	uint16_t x4 = c;
	uint16_t x4m = x4 & uwX4Mask;
	int16_t wOff0 = (int16_t)((((int16_t)x4m - 1) >> 5) & ~1), wPrev = wOff0;
	pOut[0] = s_pFloorCon1[x4m & 63];
	uint16_t *pMod = pOut + 2;
	for(uint8_t j = 1; j < SEA_LINES; ++j) {
		pOut += ubStride;
		x4 = (uint16_t)(x4 + q);
		r = (uint16_t)(r + b);
		if(r >= 28) { r = (uint16_t)(r - 28); ++x4; }
		x4m = x4 & uwX4Mask;
		int16_t wOff = (int16_t)((((int16_t)x4m - 1) >> 5) & ~1);
		pOut[0] = s_pFloorCon1[x4m & 63];
		*pMod = (uint16_t)(uwModBase + wOff - wPrev);
		pMod = pOut + 2;
		wPrev = wOff;
	}
	return wOff0;
}

// The swell alone, with the camera unchanged since logicSeaScroll wrote the list (pBase is
// what it stored): lines SEA_SWELL_FROM and nearer get their new BPLCON1, and the modulos
// from the line before them down. The same values logicSeaScroll would write, for a
// hovering chopper's every fourth picture.
#if defined(__GNUC__) && !defined(__clang__)
__attribute__((optimize("Os")))
#endif
void logicSeaSwell(uint8_t ubPhase, uint16_t uwX4Mask, uint16_t uwModBase, const uint16_t *pBase, uint16_t *pOut, uint8_t ubStride) {
	const int8_t *pDrift = s_pSeaDrift[ubPhase & (SEA_PHASES - 1)];
	uint16_t x4m = pBase[SEA_SWELL_FROM - 1] & uwX4Mask;
	int16_t wPrev = (int16_t)((((int16_t)x4m - 1) >> 5) & ~1);
	uint16_t uwLoop = (uint16_t)(16 * (28 + 3 * (SEA_SWELL_FROM - 1)));
	pOut += (uint16_t)(ubStride * (SEA_SWELL_FROM - 1));
	uint16_t *pMod = pOut + 2;
	for(uint8_t j = SEA_SWELL_FROM; j < SEA_LINES; ++j) {
		pOut += ubStride;
		uwLoop = (uint16_t)(uwLoop + 48);
		int16_t wX = (int16_t)(pBase[j] + pDrift[j]);
		if(wX < 0) wX = (int16_t)(wX + uwLoop);
		else if((uint16_t)wX >= uwLoop) wX = (int16_t)(wX - uwLoop);
		x4m = (uint16_t)wX & uwX4Mask;
		int16_t wOff = (int16_t)((((int16_t)x4m - 1) >> 5) & ~1);
		if(j < SEA_LINES - 1) pOut[0] = s_pFloorCon1[x4m & 63];   // (the bare last row keeps its own)
		*pMod = (uint16_t)(uwModBase + wOff - wPrev);
		pMod = pOut + 2;
		wPrev = wOff;
	}
}

// World 2's terrain: tile classes of art/world2/tilemap.txt (0-7 water, 32-33 reef)
uint8_t logicTerrainFloorY(const uint8_t *pMap, int16_t x) {
	if(x < 0 || x >= W2_W) return TERRAIN_WATER;
	uint8_t t = pMap[(uint16_t)x >> 4];
	return (t < 8 || t == 32 || t == 33) ? TERRAIN_WATER : GROUND_Y;
}

// ----------------------------------------------------------------- colours ---

static uint16_t mix(uint16_t a, uint16_t b, uint16_t t, uint16_t n) {
	// a + (b - a) * t / n per channel (startup only)
	uint16_t out = 0;
	for(uint8_t s = 0; s < 12; s = (uint8_t)(s + 4)) {
		int16_t ca = (int16_t)((a >> s) & 15), cb = (int16_t)((b >> s) & 15);
		int16_t c = (int16_t)(ca + ((cb - ca) * (int16_t)t + (int16_t)(n / 2)) / (int16_t)n);
		out |= (uint16_t)(c << s);
	}
	return out;
}

uint16_t logicSkyColor(uint8_t ubMission, uint8_t ubLine) {
	if(ubLine >= SKY_LINES) ubLine = SKY_LINES - 1;
	return mix(s_pSkyTop[ubMission], s_pSkyLow[ubMission], ubLine, SKY_LINES - 1);
}

#if defined(__GNUC__) && !defined(__clang__)
__attribute__((optimize("Os")))   // (startup only: small beats fast on the A500's full slow RAM)
#endif
uint16_t logicSkyColorDither(uint8_t ubMission, uint8_t ubLine) {
	if(ubLine >= SKY_LINES) ubLine = SKY_LINES - 1;
	const int16_t n = SKY_LINES - 1;
	uint16_t out = 0;
	for(uint8_t s = 0; s < 12; s = (uint8_t)(s + 4)) {
		int16_t a = (int16_t)((s_pSkyTop[ubMission] >> s) & 15);
		int16_t b = (int16_t)((s_pSkyLow[ubMission] >> s) & 15);
		// the channel in half steps, rounded to nearest: odd = between two values
		int16_t num = (int16_t)(2 * (b - a) * (int16_t)ubLine);
		int16_t h = (int16_t)(2 * a + (num >= 0 ? (num + n / 2) / n : -((-num + n / 2) / n)));
		int16_t c = (int16_t)((h >> 1) + ((h & 1) & (ubLine & 1)));
		out |= (uint16_t)(c << s);
	}
	return out;
}

// A line-dithered gradient from colour uwA (line 0) to uwB (line ubLines - 1):
// per channel the half steps 2a + round(2 (b - a) line / n), kept as a quotient
// and a remainder; an odd half step shows the upper value on odd lines
COLD static void ditherFill(uint16_t uwA, uint16_t uwB, uint8_t ubLines, uint16_t *pOut) {
	const int16_t n = (int16_t)(ubLines - 1);
	for(uint8_t y = 0; y < ubLines; ++y) pOut[y] = 0;
	for(uint8_t s = 0; s < 12; s = (uint8_t)(s + 4)) {
		int16_t a = (int16_t)((uwA >> s) & 15);
		int16_t b = (int16_t)((uwB >> s) & 15);
		int16_t d = (int16_t)(2 * (b - a)), sgn = 1;
		if(d < 0) { d = (int16_t)-d; sgn = -1; }
		int16_t q = 0, r = n / 2;      // (|num| + n/2) = q n + r
		for(uint8_t y = 0; y < ubLines; ++y) {
			int16_t h = (int16_t)(2 * a + sgn * q);
			pOut[y] |= (uint16_t)(((h >> 1) + ((h & 1) & (y & 1))) << s);
			r = (int16_t)(r + d);
			while(r >= n) { r = (int16_t)(r - n); ++q; }
		}
	}
}

COLD void logicSkyFillDither(uint8_t ubMission, uint16_t *pOut) {
	// logicSkyColorDither line by line
	ditherFill(s_pSkyTop[ubMission], s_pSkyLow[ubMission], SKY_LINES, pOut);
}

COLD void logicGradFill(uint16_t uwA, uint16_t uwB, uint8_t ubLines, uint16_t *pOut) {
	ditherFill(uwA, uwB, ubLines, pOut);
}

#if defined(__GNUC__) && !defined(__clang__)
__attribute__((optimize("Os")))   // (A1200 startup only)
#endif
COLD uint32_t logicGrad24(uint32_t ulA, uint32_t ulB, uint8_t ubLine, uint8_t ubLines) {
	// per 8-bit channel a + (b - a) line / (lines - 1), rounded to nearest (32-bit maths: startup)
	const int32_t n = (int32_t)ubLines - 1;
	uint32_t ulOut = 0;
	for(uint8_t s = 0; s < 24; s = (uint8_t)(s + 8)) {
		int32_t a = (int32_t)((ulA >> s) & 0xFF), b = (int32_t)((ulB >> s) & 0xFF);
		int32_t num = (b - a) * (int32_t)ubLine;
		int32_t c = a + (num >= 0 ? (num + n / 2) / n : -((-num + n / 2) / n));
		ulOut |= (uint32_t)c << s;
	}
	return ulOut;
}

// The plain's ground: the haze (the sky's own colour on the floor's first line,
// so it continues the sky above) to C. (FLOOR_Y - PLAY_TOP is even: the dither's
// odd lines are the screen's, as the sky's.)
_Static_assert(((FLOOR_Y - PLAY_TOP) & 1) == 0, "the floor's dither in step with the sky's");
COLD void logicFloorFillGround(uint8_t ubMission, uint16_t *pOut) {
	ditherFill(logicSkyColor(ubMission, FLOOR_Y - PLAY_TOP), g_pMissionLandPal[ubMission][6], FLOOR_LINES, pOut);
}

COLD uint32_t logicFloorGround24(uint8_t ubMission, uint8_t j) {
	// (A1200 startup only: 32-bit maths) the 24-bit sky at FLOOR_Y to C x 17
	uint32_t ulA = logicSkyColor24(ubMission, FLOOR_Y - PLAY_TOP), ulOut = 0;
	const int32_t n = FLOOR_LINES - 1;
	for(uint8_t s = 0; s < 24; s = (uint8_t)(s + 8)) {
		int32_t a = (int32_t)((ulA >> s) & 0xFF);
		int32_t b = (int32_t)((g_pMissionLandPal[ubMission][6] >> (s / 2)) & 15) * 17;
		int32_t num = (b - a) * (int32_t)j;
		int32_t c = a + (num >= 0 ? (num + n / 2) / n : -((-num + n / 2) / n));
		ulOut |= (uint32_t)c << s;
	}
	return ulOut;
}

#if defined(__GNUC__) && !defined(__clang__)
__attribute__((optimize("Os")))   // (A1200 startup only: small beats fast on the A500's full slow RAM)
#endif
uint32_t logicSkyColor24(uint8_t ubMission, uint8_t ubLine) {
	// the same gradient between the same two colours (x17 per channel), in
	// 8 bits a channel, rounded to nearest (A1200 startup only: 32-bit maths)
	if(ubLine >= SKY_LINES) ubLine = SKY_LINES - 1;
	const int32_t n = SKY_LINES - 1;
	uint32_t ulOut = 0;
	for(uint8_t s = 0; s < 12; s = (uint8_t)(s + 4)) {
		int32_t a = (int32_t)((s_pSkyTop[ubMission] >> s) & 15) * 17;
		int32_t b = (int32_t)((s_pSkyLow[ubMission] >> s) & 15) * 17;
		int32_t num = (b - a) * (int32_t)ubLine;
		int32_t c = a + (num >= 0 ? (num + n / 2) / n : -((-num + n / 2) / n));
		ulOut |= (uint32_t)c << (2 * s);
	}
	return ulOut;
}

// World 2's brief (mission 5 and 6 differ in how many boats; the winds, the radar and the
// destroyer are the next slice)
static const char *const s_pW2Brief[MISSION_COUNT] = {
	"PATROL BOATS AND GUNBOATS", "GUNBOATS GUARD THE SEA LANES", "GUNBOATS HOLD THE STRAIT",
};
// ... and where jets can appear at the skill in force (decided 2026-11-17: the card must be honest; 24-33 characters, one line)
static const char *const s_pW2BriefJets[MISSION_COUNT] = {
	"PATROL BOATS, GUNBOATS AND JETS", "GUNBOATS AND JETS GUARD THE LANES", "GUNBOATS AND JETS HOLD THE STRAIT",
};

COLD const char *logicW4CardName(void) { return "NIGHT DOCKS"; }
COLD const char *logicW4CardHeld(void) { return "64 HELD IN 4 PENTHOUSES"; }

COLD const char *logicBrief(const tGame *g) {
	if(g->world == W4_WORLD) return "THREE SEARCHLIGHTS AND AN AA NEST";   // (SPEC 14.27)
	if(logicIsW3(g)) return g->mission ? "NOT BUILT: PILOT PALETTE" : "A NEST WATCHES EACH LODGE";
	if(g->world) return logicJetsPossible(g) ? s_pW2BriefJets[g->mission] : s_pW2Brief[g->mission];
	// the threats this mission starts with (trip 0, this difficulty)
	if(logicMinesOn(g)) return "TANKS, JETS AND AIR MINES";
	if(logicJetsOn(g)) return "TANKS AND JETS ON PATROL";
	return "TANKS ON PATROL";
}

static uint8_t routeX(int16_t x) {
	return (uint8_t)((uint16_t)x / ROUTE_SCALE);
}

// World 2's map: 4608 px at an 18th, the sea dark, the islands on it, the barracks, pads
// and hangar, the base island ours (the boats are in the brief: the map is made once, at the load)
uint8_t logicRouteX2(int16_t x) {
	return (uint8_t)(((uint32_t)(uint16_t)x * 3641u) >> 16);
}

COLD static uint8_t routeMap2(const tGame *g, uint8_t ubMission, tRouteMark *pOut) {
	uint8_t n = 0;
	const tIsland *pB = &g_pIslands[W2_BASE_ISLAND];
	pOut[n++] = (tRouteMark){ROUTE_HOME, logicRouteX2(pB->x0), (uint8_t)(logicRouteX2(pB->x1) - logicRouteX2(pB->x0))};
	for(uint8_t i = 0; i < W2_ISLANDS; ++i) {
		pOut[n++] = (tRouteMark){ROUTE_ISLAND, logicRouteX2(g_pIslands[i].x0), (uint8_t)(logicRouteX2(g_pIslands[i].x1) - logicRouteX2(g_pIslands[i].x0))};
	}
	int16_t pX[RADAR_MAX];
	uint8_t nr = logicRadarSites(ubMission, pX);
	for(uint8_t i = 0; i < nr; ++i) {   // the radar sites' zones: a red line over the islands (all of them: the card is shown before a shot)
		tZone sZone;
		logicRadarZoneOf(pX[i], &sZone);
		pOut[n++] = (tRouteMark){ROUTE_ZONE, logicRouteX2(sZone.lo), (uint8_t)(logicRouteX2(sZone.hi) - logicRouteX2(sZone.lo))};
	}
	uint8_t isDeck = ubMission == 1 || ubMission == 2;   // (the ship deck, the freighter, in place of the third barracks)
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		if(!(isDeck && b == DECK_BARRACKS)) pOut[n++] = (tRouteMark){ROUTE_BARRACKS, logicRouteX2(g_pIslands[b].barracksX), 7};
	}
	if(isDeck) pOut[n++] = (tRouteMark){ROUTE_DECK, logicRouteX2(ubMission == 2 ? FRTR_X : DECK_X), 7};
	for(uint8_t i = 0; i < nr; ++i) pOut[n++] = (tRouteMark){ROUTE_RADAR, logicRouteX2(pX[i]), 3};
	for(uint8_t i = 0; i < W2_ISLANDS; ++i) {
		pOut[n++] = (tRouteMark){ROUTE_PAD, logicRouteX2((int16_t)(g_pIslands[i].padX - logicPadPx(g, i) / 2)), (uint8_t)(logicPadPx(g, i) / 18 + 1)};
	}
	pOut[n++] = (tRouteMark){ROUTE_HANGAR, logicRouteX2(W2_HANGAR_X), 64 / 18};
	pOut[n++] = (tRouteMark){ROUTE_HERE, logicRouteX2(g->chop.x), 1};
	return n;
}

COLD uint8_t logicRouteMapFor(const tGame *g, uint8_t ubMission, tRouteMark *pOut) {
	return routeMap2(g, ubMission, pOut);
}

COLD uint8_t logicRouteMap(const tGame *g, tRouteMark *pOut) {
	if(logicIsW3(g)) return routeMap3(g, pOut);
	if(logicIsW2(g)) return routeMap2(g, g->mission, pOut);
	uint8_t n = 0, ubFence = routeX(BORDER_X);
	pOut[n++] = (tRouteMark){ROUTE_ENEMY, 0, ubFence};
	pOut[n++] = (tRouteMark){ROUTE_HOME, (uint8_t)(ubFence + 1), (uint8_t)(ROUTE_W - 1 - ubFence)};
	pOut[n++] = (tRouteMark){ROUTE_FENCE, ubFence, 1};
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		pOut[n++] = (tRouteMark){ROUTE_BARRACKS, routeX(g->pBarracks[b].x), 7};
	}
	pOut[n++] = (tRouteMark){ROUTE_PAD, routeX(BASE_PAD_X0), (uint8_t)(routeX(BASE_PAD_X1) - routeX(BASE_PAD_X0))};
	pOut[n++] = (tRouteMark){ROUTE_HANGAR, routeX(HANGAR_X), 64 / ROUTE_SCALE};
	pOut[n++] = (tRouteMark){ROUTE_HERE, routeX(g->chop.x), 1};
	return n;
}

const char *logicRank(uint16_t uwSaved) {
	if(uwSaved >= 180) return "LEGEND";
	if(uwSaved >= 140) return "HERO";
	if(uwSaved >= 90) return "CAPTAIN";
	if(uwSaved >= 40) return "PILOT";
	return "ROOKIE";
}

// ------------------------------------------------------ world 3's terrain ---
// SPEC 13.5. The map: the surface height (px above GROUND_Y) at each 16 px joint, a flag a column, the deck's base line a
// joint (0: none). Between joints the surface is the straight line (the tile's own ragged profile is its art).
static uint8_t s_ubFlat;   // world 4's map is in: a column's height is flat across its 16 px (SPEC 14.4, 14.7), not a line between joints
#define s_pW3H (s_pW3HIn ? s_pW3HIn : g_pW3Height)
#define s_pW3F (s_pW3FIn ? s_pW3FIn : g_pW3Flags)

void logicW3UseMap(const uint8_t *pHeight, const uint8_t *pFlags, const uint8_t *pCeil) {
	s_ubFlat = 0;
	s_pW3HIn = pHeight;
	s_pW3FIn = pHeight ? pFlags : 0;
	s_pW3C = pHeight ? pCeil : 0;
}

uint8_t logicW3Joint(uint16_t uwJoint) {
	if(s_ubFlat) return uwJoint >= W4_MAP_COLS ? 0 : s_pW3HIn[uwJoint];   // (world 4: a column)
	return uwJoint > W3_COLS ? 0 : s_pW3H[uwJoint];
}

// World 4's mission 10 map in (every world 4 mission start) or out (any other start: world 3's built-in map again; a map a test installed is not kept)
COLD static void w4MapSet(uint8_t isW4, uint8_t isPlain) {
	if(isW4) {
		s_pW3HIn = g_pW4M10Height;
		s_pW3FIn = isPlain ? g_pW4M10Flags : g_pW4M10FlagsP;
		s_pW3C = 0;
		s_ubFlat = 1;
	}
	else if(s_ubFlat) logicW3UseMap(0, 0, 0);
}

// World 4's open water (the crossing, SPEC 14.17): the column's flag, the map's own (the plain level's flag table has the same bits)
COLD uint8_t logicW4OnWater(int16_t x) {
	if(x < 0 || x >= W4_W) return 0;
	return (uint8_t)((s_pW3FIn ? s_pW3FIn : g_pW4M10Flags)[(uint16_t)x >> 4] & W4_F_WATER);
}

// World 4's reading, out of line and behind one byte: the world 3 functions below keep their text, and their inlining, as they were (SPEC 14.7)
__attribute__((noinline, optimize("Os"))) static int16_t w4HeightAt(int16_t x) {
	if(x < 0) x = 0;
	if(x >= W4_W) x = W4_W - 1;
	return s_pW3HIn[(uint16_t)x >> 4];
}

__attribute__((noinline, optimize("Os"))) static int16_t w4FloorAt(int16_t x) {   // the highest column under the skids, as a y
	int16_t c0 = (int16_t)((x - W3_SKID_HALF) >> 4), c1 = (int16_t)((x + W3_SKID_HALF) >> 4), hMax = 0;
	if(c0 < 0) c0 = 0;
	if(c1 >= W4_MAP_COLS) c1 = W4_MAP_COLS - 1;
	for(; c0 <= c1; ++c0) if(s_pW3HIn[c0] > hMax) hMax = s_pW3HIn[c0];
	return (int16_t)(GROUND_Y - hMax);
}

static int16_t w3HeightAt(int16_t x) {
	if(x < 0) x = 0;
	if(x >= W3_W) x = W3_W - 1;
	uint16_t j = (uint16_t)x >> 4;
	int16_t a = s_pW3H[j], b = s_pW3H[j + 1];
	return (int16_t)(a + (((int16_t)((int16_t)(b - a) * (int16_t)(x & 15))) >> 4));   // (16-bit operands: MULS.W)
}

__attribute__((noinline)) int16_t logicW3SurfaceY(int16_t x) { return (int16_t)(GROUND_Y - (s_ubFlat ? w4HeightAt(x) : w3HeightAt(x))); }

__attribute__((noinline)) int16_t logicW3FloorAt(int16_t x) {
	if(s_ubFlat) return w4FloorAt(x);
	int16_t hMax = w3HeightAt((int16_t)(x - W3_SKID_HALF)), hB = w3HeightAt((int16_t)(x + W3_SKID_HALF));
	if(hB > hMax) hMax = hB;
	// (a joint between the skids can be higher than both)
	for(int16_t jx = (int16_t)(((x - W3_SKID_HALF) >> 4) + 1); (jx << 4) <= x + W3_SKID_HALF; ++jx) {
		if(jx >= 0 && jx <= W3_COLS && s_pW3H[jx] > hMax) hMax = s_pW3H[jx];
	}
	return (int16_t)(GROUND_Y - hMax);
}

static uint8_t w3PadCol(int16_t x) {
	if(x < 0 || x >= (s_ubFlat ? W4_W : W3_W)) return 0;
	return (uint8_t)(s_pW3F[(uint16_t)x >> 4] & W3_FLAG_PAD);
}

// a landing needs both skids on the bed
uint8_t logicW3IsPad(int16_t x) {
	return (uint8_t)(w3PadCol(x) && w3PadCol((int16_t)(x - W3_SKID_HALF)) && w3PadCol((int16_t)(x + W3_SKID_HALF)));
}

int16_t logicW3CeilAt(int16_t x) {
	if(!s_pW3C) return CEIL_Y;
	if(x < 0) x = 0;
	if(x >= W3_W) x = W3_W - 1;
	uint16_t j = (uint16_t)x >> 4;
	int16_t a = s_pW3C[j], b = s_pW3C[j + 1], base;
	if(a && b) base = (int16_t)(a + (((int16_t)((int16_t)(b - a) * (int16_t)(x & 15))) >> 4));
	else base = a ? a : b;
	if(!base) return CEIL_Y;
	return (int16_t)(base + W3_DECK_CLEAR > CEIL_Y ? base + W3_DECK_CLEAR : CEIL_Y);
}

// The body's leading edge xEdge, skids at y, heading bDir (+1 right, -1 left): inside rock whose flank here is a wall
// (60 degrees or steeper facing the heading)? Gentler flanks carry the chopper up (floorAt lifts the skids), they don't stop it.
__attribute__((noinline, optimize("Os"))) static uint8_t w4WallAt(int16_t xEdge, int16_t y) {   // a flank is vertical: rock at the leading edge is a wall
	return (uint8_t)(xEdge >= 0 && xEdge < W4_W && logicW3SurfaceY(xEdge) < y - 1);
}

uint8_t logicW3WallAt(int16_t xEdge, int16_t y, int8_t bDir) {
	if(s_ubFlat) return w4WallAt(xEdge, y);
	if(xEdge < 0 || xEdge >= W3_W) return 0;
	if(logicW3SurfaceY(xEdge) >= y - 1) return 0;
	uint16_t j = (uint16_t)xEdge >> 4;
	int16_t wRise = (int16_t)(bDir > 0 ? s_pW3H[j + 1] - s_pW3H[j] : s_pW3H[j] - s_pW3H[j + 1]);
	return wRise >= W3_WALL_RISE;
}

// SPEC 13.2: under a deck the route keeps at least W3_MIN_GAP px of air between the deck's base and the crest
uint8_t logicW3GapOk(const uint8_t *pHeight, const uint8_t *pFlags, const uint8_t *pCeil) {
	if(!pHeight) { pHeight = g_pW3Height; pFlags = g_pW3Flags; pCeil = 0; }
	if(!pCeil) return 1;
	for(uint16_t j = 0; j < W3_COLS; ++j) {
		if(!pCeil[j] && !pCeil[j + 1]) continue;
		if(pFlags[j] & W3_FLAG_MASSIF) continue;
		int16_t h = pHeight[j] > pHeight[j + 1] ? pHeight[j] : pHeight[j + 1];
		int16_t base = pCeil[j] > pCeil[j + 1] ? pCeil[j] : pCeil[j + 1];
		if(GROUND_Y - h - base < W3_MIN_GAP) return 0;
	}
	return 1;
}

// ------------------------------------------------------------------------------------------------------ world 3, mission 7
// (SPEC 13.8.) The sites (a lodge and its pad bed on one level bench, 64 px apart), the nests, the hangar and the base pad stand where the
// converter put them (world3_map.h). Everything here is called from world 3 only; the other worlds' frames pay nothing for it.
_Static_assert(W3_NESTS == W3_NEST_MAX && W3_SITES == BARRACKS_COUNT, "world 3: one lodge a barracks, one nest a site and the home nest");

static inline int16_t w3NestX(uint8_t i) { return s_ubFlat ? g_pW4M10NestX[i] : g_pW3NestX[i]; }   // (world 4's map in: its own nest table)
static inline int16_t w3NestCx(uint8_t i) { return (int16_t)(w3NestX(i) + NEST_W_PX / 2); }
int16_t logicW3NestCx(uint8_t i) { return i < W3_NEST_MAX ? w3NestCx(i) : 0; }
int16_t logicW3NestTop(uint8_t i) { return i >= W3_NEST_MAX ? 0 : s_ubFlat ? g_pW4M10NestTop[i] : (int16_t)(logicW3SurfaceY(w3NestCx(i)) - NEST_H_PX); }
uint8_t logicW3OnBasePad(int16_t x) {
	if(s_ubFlat) return (uint8_t)(x >= W4_M10_PAD_COL0 * 16 && x < (W4_M10_PAD_COL1 + 1) * 16 && logicW3IsPad(x));   // (world 4: the map's pad bed)
	return (uint8_t)(x >= W3_PAD_X && x < W3_PAD_X + W3_PAD_W && logicW3IsPad(x)); }

// The chopper's height over the floor under it: the shadow's size, and the world 3 rules (worlds 1 and 2: the ground line)
int16_t logicAltitude(const tGame *g) {
	int16_t wFloor = g->world >= W3_WORLD ? logicW3FloorAt(g->chop.x) : GROUND_Y;
	int16_t wAlt = (int16_t)(wFloor - g->chop.y);
	return wAlt < 0 ? 0 : wAlt;
}

// The nest's wind-up before a burst (SPEC 13.6: 26 / 22 / 18 / 16 / 14 on skill 1-5; GODMODE as normal)
static const uint8_t s_pNestTell[DIFFICULTY_MAX + 1] = {18, 26, 22, 18, 16, 14};
uint8_t logicNestTell(const tGame *g) { return s_pNestTell[g->difficulty]; }

// The skids' floor in world 3: the terrain's, or a lodge's or the hangar's roof when it is higher (a roof is a floor to stop on, not a landing)
static int16_t w3Roofs(const tGame *g, int16_t x, int16_t wF, uint8_t *pIsGround) {
	if(g->beamTest) {   // (the beam level has no buildings; world 4's penthouses are floors to stop on, 32 px either way of their centre: the pad bed starts at 24)
		if(!g->w4People) return wF;
		for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
			if(absw((int16_t)(x - g->pBarracks[b].x)) < 32) {
				int16_t wY = (int16_t)(logicW3SurfaceY(g->pBarracks[b].x) - W3_LODGE_ROOF);
				if(wY < wF) { wF = wY; *pIsGround = 0; }
			}
		}
		return wF;
	}
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		if(absw((int16_t)(x - g->pBarracks[b].x)) < 24 + 12) {
			int16_t wY = (int16_t)(logicW3SurfaceY(g->pBarracks[b].x) - W3_LODGE_ROOF);
			if(wY < wF) { wF = wY; *pIsGround = 0; }
		}
	}
	if(x + 14 > W3_HANGAR_X && x - 14 < W3_HANGAR_X + 64) {
		int16_t wY = (int16_t)(logicW3SurfaceY(W3_HANGAR_X + 32) - W3_HANGAR_ROOF);
		if(wY < wF) { wF = wY; *pIsGround = 0; }
	}
	return wF;
}
static int16_t w3Floor(const tGame *g, int16_t x, uint8_t *pIsGround) {
	*pIsGround = logicW3IsPad(x);
	return w3Roofs(g, x, logicW3FloorAt(x), pIsGround);
}

COLD static void w3Place(tGame *g) {
	for(uint8_t i = 0; i < W3_NEST_MAX; ++i) {
		g->nestHp[i] = NEST_HP;
		g->nestTell[i] = g->nestFlash[i] = 0;
		g->nestCool[i] = (uint8_t)(60 + 30 * i);   // (a quiet start)
	}
	g->siteClear = 0;
}

// After a lost chopper's respawn: no tell running, no puff in the air, no attack token held
COLD static void w3Respawn(tGame *g) {
	for(uint8_t i = 0; i < W3_NEST_MAX; ++i) g->nestTell[i] = g->nestFlash[i] = 0;
	for(uint8_t k = 0; k < FLAK_MAX; ++k) g->pFlak[k].active = 0;
	g->atkWait = g->aaWait = 0;
	g->lit.age = g->lit.dwell = 0;
}

// A nest takes ubDmg (a cannon hit 1, a bomb kills): at 0 it is gone and pays; its site's zone is cleared (+100, the HUD says ZONE CLR)
COLD static void nestHit(tGame *g, uint8_t i, uint8_t ubDmg) {
	if(!g->nestHp[i]) return;
	g->nestHp[i] = ubDmg >= g->nestHp[i] ? 0 : (uint8_t)(g->nestHp[i] - ubDmg);
	if(g->nestHp[i]) return;
	g->nestTell[i] = g->nestFlash[i] = 0;
	boomAt(g, w3NestCx(i), (int16_t)(logicW3NestTop(i) + NEST_H_PX / 2));
	addScore(g, NEST_SCORE);
	int8_t bSite = s_ubFlat ? -1 : g_pW3NestSite[i];   // (world 4's nest guards no site)
	if(bSite >= 0 && !(g->siteClear & (1 << bSite))) {
		g->siteClear = (uint8_t)(g->siteClear | (1 << bSite));
		addScore(g, ZONE_CLEAR_SCORE);
		g->bonusKind = BONUS_ZONE;
		g->bonusMsg = BONUS_MSG_FRAMES + BONUS_DELAY;
		g->events3 |= EV4_ZONE;
	}
}

// The chopper's cannon shot against world 3's targets: nests, lodges (their bench is their height), people. 1 = used up
static uint8_t w3CannonHit(tGame *g, tShot *s) {
	int16_t sx = (int16_t)(s->x - 3), sy = (int16_t)(s->y - 1);
	for(uint8_t i = 0; i < W3_NEST_MAX; ++i) {
		if(g->nestHp[i] && boxHit(sx, sy, 6, 3, w3NestX(i), logicW3NestTop(i), NEST_W_PX, NEST_H_PX)) {
			nestHit(g, i, 1);
			return 1;
		}
	}
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		tBarracks *pB = &g->pBarracks[b];
		if(pB->hp && boxHit(sx, sy, 6, 3, (int16_t)(pB->x - 26), (int16_t)(logicW3SurfaceY(pB->x) - 32), 52, 32)) {
			barracksDamage(g, b, 1);
			return 1;
		}
	}
	for(uint8_t k = 0; k < g->outCount; ++k) {
		tHostage *h = &g->pHostages[g->pOut[k]];
		if((h->state == HS_FREE || h->state == HS_TO_CHOPPER) &&
			boxHit(sx, sy, 6, 3, (int16_t)(h->x - 3), (int16_t)(logicW3SurfaceY(h->x) - 12), 6, 12)) {
			hostageKill(g, h);
			return 1;
		}
	}
	return 0;
}

// A bomb blows at (x, y) on the terrain or a roof: the nests and lodges near it, the people near it
COLD static void w3Bomb(tGame *g, int16_t x, int16_t y) {
	boomAt(g, x, (int16_t)(y - 8));
	for(uint8_t i = 0; i < W3_NEST_MAX; ++i) {
		if(g->nestHp[i] && absw((int16_t)(w3NestCx(i) - x)) < NEST_BOMB_R && absw((int16_t)(logicW3NestTop(i) + NEST_H_PX / 2 - y)) < 30) nestHit(g, i, NEST_HP);
	}
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		if(absw((int16_t)(g->pBarracks[b].x - x)) < 30) barracksDamage(g, b, 2);
	}
	hostagesBlast(g, x, 14);
}

__attribute__((noinline)) static void w3ShotsUpdate(tGame *g) {
	for(uint8_t i = 0; i < SHOT_MAX; ++i) {
		tShot *s = &g->pShots[i];
		if(!s->active) continue;
		if(s->kind == SHOT_BOMB) s->vy = (int16_t)(s->vy + BOMB_GRAVITY);
		subStep(&s->x, s->vx, &s->fx);
		subStep(&s->y, s->vy, &s->fy);
		if(s->x < 0 || s->x >= W3_W) { s->active = 0; continue; }
		uint8_t isGround;
		int16_t wFloor = w3Roofs(g, s->x, logicW3SurfaceY(s->x), &isGround);
		if(s->kind == SHOT_BOMB) {
			if(s->y >= wFloor) { s->active = 0; w3Bomb(g, s->x, s->y); continue; }
		}
		else {
			if(w3CannonHit(g, s)) { s->active = 0; continue; }
			if(s->y >= logicW3SurfaceY(s->x)) { s->active = 0; boomAt(g, s->x, s->y); continue; }
		}
		if(!--s->life) s->active = 0;
	}
}

// Whether nest i may take the chopper as its target now (SPEC 13.8): alive, the nest on screen, its distance on x between AA_MIN_DIST and NEST_RANGE;
// a landed chopper only after the ground grace's dwell and never on the base pad; a flying one not in the take-off grace
COLD static uint8_t nestTarget(const tGame *g, uint8_t i) {
	const tChopper *c = &g->chop;
	if(!c->alive) return 0;
	int16_t wX = w3NestCx(i);
	int16_t ad = absw((int16_t)(c->x - wX));
	if(ad >= NEST_RANGE || ad < AA_MIN_DIST) return 0;
	if(wX - NEST_W_PX / 2 < g->cam || wX + NEST_W_PX / 2 > g->cam + SCREEN_W) return 0;
	if(c->landed) {
		if(logicW3OnBasePad(c->x)) return 0;
		uint16_t uwDwell = logicGroundDwell(g);
		return uwDwell != GROUND_NEVER && g->landFrames >= uwDwell;
	}
	return !g->airGrace;
}

// A nest's ranging puff: where the chopper is now, for its last ubLife frames; the muzzle flash
static void nestPuff(tGame *g, uint8_t i, uint8_t ubLife) {
	for(uint8_t k = 0; k < FLAK_MAX; ++k) {
		tFlak *f = &g->pFlak[k];
		if(f->active) continue;
		f->active = 1;
		f->x = g->chop.x;
		f->y = (int16_t)(g->chop.y - 7);
		f->life = ubLife;
		break;
	}
	g->nestFlash[i] = AA_FLASH;
}

// The nests: flak at the chopper (a tell, a ranging puff on the aim point, the burst), under the shared ground-threat rules (SPEC 13.8)
__attribute__((noinline)) static void nestsUpdate(tGame *g) {
	tChopper *c = &g->chop;
	if(g->atkWait) --g->atkWait;
	if(g->aaWait) --g->aaWait;
	for(uint8_t k = 0; k < FLAK_MAX; ++k) {
		tFlak *f = &g->pFlak[k];
		if(!f->active || --f->life) continue;
		f->active = 0;
		boomAt(g, f->x, f->y);
		g->events3 |= EV4_AABURST;
		if(chopperHurtable(c) && boxHit((int16_t)(c->x - 13), (int16_t)(c->y - 13), 26, 13, (int16_t)(f->x - FLAK_RADIUS), (int16_t)(f->y - FLAK_RADIUS), 2 * FLAK_RADIUS, 2 * FLAK_RADIUS)) chopperDestroy(g);
	}
	uint8_t ubTell = logicNestTell(g), ubPuff = ubTell < AA_PUFF_MAX ? ubTell : AA_PUFF_MAX;
	uint8_t ubLive = 0;
	for(uint8_t i = 0; i < W3_NEST_MAX; ++i) ubLive += g->nestTell[i] != 0;
	for(uint8_t i = 0; i < W3_NEST_MAX; ++i) {
		if(!g->nestHp[i]) continue;
		if(g->nestFlash[i]) --g->nestFlash[i];
		if(g->nestTell[i]) {
			if(--g->nestTell[i] == ubPuff) nestPuff(g, i, ubPuff);
			if(!g->nestTell[i]) g->nestCool[i] = (uint8_t)(logicAaGap(g) + (logicRandom(g) & 15));
			continue;
		}
		if(g->nestCool[i]) { --g->nestCool[i]; continue; }
		if(g->aaWait || ubLive >= logicAaLive(g) || !nestTarget(g, i)) continue;
		if(c->landed && g->atkWait && g->atkLast != ATK_NEST + i) continue;   // (R3: one attack at a landed chopper at a time)
		g->nestTell[i] = ubTell;
		g->aaWait = AA_PAIR_GAP;
		if(c->landed) { g->atkWait = BOAT_ATTACK_GAP; g->atkLast = (uint8_t)(ATK_NEST + i); }
		++ubLive;
		g->events3 |= EV4_AATELL;
		if(ubTell <= ubPuff) nestPuff(g, i, ubPuff);
	}
}

// ---- World 4 mission 10: the lit gauntlet (SPEC 14.17). A beam that has the chopper in its core rests and counts (logicLitDwell, main.c's beamLogic); at the skill's dwell
// it locks (logicLitStart): the beams go warm for LIT_FRAMES pictures, 12 pictures later a flare pops at the lit position, and while an AA nest lives it fires a volley of
// ranging puffs there, one every LIT_VOLLEY_GAP pictures. The puffs are the nest's flak (nestsUpdate bursts them): a chopper that has left the box by then is not hurt.
static const uint8_t s_pBeamDwell[DIFFICULTY_MAX + 1] = {40, 60, 50, 40, 34, 28};
uint8_t logicBeamDwell(uint8_t ubSkill) { return s_pBeamDwell[ubSkill]; }
uint8_t logicLitShots(uint8_t ubSkill) { return ubSkill >= 4 ? 3 : 2; }

// SPEC 14.31: a LANDED chopper is not caught (the home pad is under both beams; a lock would block the unloading). The hit as the lock sees it, and the sweep rests on
uint8_t logicLitHit(const tGame *g, uint8_t isHit) { return (uint8_t)(isHit && !g->chop.landed); }

uint8_t logicLitDwell(tGame *g, uint8_t isHit) {
	tLit *l = &g->lit;
	if(l->age || g->chop.landed) { l->dwell = 0; return 0; }   // (lit, or on the ground: nothing counts; a take-off under a beam starts the dwell fresh, SPEC 14.31)
	if(!isHit) { l->dwell = l->dwell > 2 ? (uint8_t)(l->dwell - 2) : 0; return 0; }
	if(++l->dwell < logicBeamDwell(g->difficulty)) return 0;
	l->dwell = 0;
	return 1;
}

void logicLitStart(tGame *g) {
	g->lit.age = 1;
	g->lit.dwell = g->lit.k = g->lit.wait = 0;
}

uint8_t logicLitFlare(const tGame *g, int16_t *pX, int16_t *pY) {
	if(g->lit.age < LIT_FLARE_AGE || g->lit.age >= LIT_FLARE_AGE + LIT_FLARE_LIFE) return 0;
	if(pX) *pX = g->lit.x;
	if(pY) *pY = g->lit.y;
	return 1;
}

void logicLitUpdate(tGame *g) {
	tLit *l = &g->lit;
	if(!l->age) return;
	if(!g->chop.alive) { l->age = l->dwell = 0; return; }
	if(++l->age > LIT_FRAMES) { l->age = 0; return; }
	if(l->age == LIT_FLARE_AGE) {   // the flare: where the chopper is now, the aim point (7 above its skids' y, as the nest's ranging puff)
		l->x = g->chop.x;
		l->y = (int16_t)(g->chop.y - 7);
		l->k = l->wait = 0;
	}
	if(l->age < LIT_FLARE_AGE) return;
	uint8_t ubN = logicLitShots(g->difficulty);
	if(l->k >= ubN) return;
	if(l->wait) { --l->wait; return; }
	uint8_t iNest = 0xFF;
	for(uint8_t i = 0; i < W3_NEST_MAX && iNest == 0xFF; ++i) if(g->nestHp[i]) iNest = i;
	if(iNest == 0xFF) { l->k = ubN; return; }   // (no nest alive: nobody fires, and the rest of the volley does not come)
	for(uint8_t k = 0; k < FLAK_MAX; ++k) {
		tFlak *f = &g->pFlak[k];
		if(f->active) continue;
		f->active = 1;
		f->x = (int16_t)(l->x + (int16_t)(l->k - 1) * LIT_VOLLEY_DX);
		f->y = l->y;
		f->life = logicNestTell(g);
		g->nestFlash[iNest] = AA_FLASH;
		++l->k;
		l->wait = LIT_VOLLEY_GAP - 1;
		break;
	}
}

// The lodges let their people out, W3_OUT_MAX at a time (barracksUpdate's loop, for world 3: world 1 and 2's frames keep theirs as it was)
__attribute__((noinline)) static void w3BarracksUpdate(tGame *g) {
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
		tBarracks *pB = &g->pBarracks[b];
		if(pB->hp || pB->released >= HOSTAGES_PER_BARRACKS) continue;
		if(pB->timer) { --pB->timer; continue; }
		if(g->outCount >= W3_OUT_MAX) continue;
		pB->timer = 8;
		tHostage *h = &g->pHostages[b * HOSTAGES_PER_BARRACKS + pB->released];
		++pB->released;
		if(h->state != HS_INSIDE) continue;
		uint16_t r = logicRandom(g);
		logicHostageOut(g, (uint8_t)(b * HOSTAGES_PER_BARRACKS + pB->released - 1), HS_FREE, (int16_t)(pB->x - 8 + (int16_t)(r & 15)));
		h->dir = (r & 0x100) ? 1 : -1;
		h->timer = (uint8_t)(20 + (r >> 10));
	}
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
		chopperDestroy(g);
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

COLD void logicStormUpdate(tGame *g) {
	tStorm *s = &g->storm;
	const tChopper *c = &g->chop;
	if(g->state != GS_PLAY || c->landed || g->winch || !c->alive) stormDropTell(g);
	if(g->state != GS_PLAY) return;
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

__attribute__((noinline)) static void w3WorldUpdate(tGame *g) {
	tChopper *c = &g->chop;
	// the chopper on the ground, and just off it: the nests wait (the same bookkeeping as the jets')
	if(c->landed) {
		if(g->landFrames < 65535) ++g->landFrames;
		g->airGrace = 0;
	}
	else if(g->landFrames) {
		g->landFrames = 0;
		g->airGrace = JET_TAKEOFF_GRACE;
	}
	else if(g->airGrace) --g->airGrace;
	w3BarracksUpdate(g);
	hostagesUpdate(g);
	w3ShotsUpdate(g);
	nestsUpdate(g);
	if(g->world == W4_WORLD) logicLitUpdate(g);   // (the lit gauntlet, SPEC 14.17)
	boomsUpdate(g);
}

// The card's map (x / 16: the whole 256 px): the land, the base, the lodges, the pads, the hangar, the chopper
COLD static uint8_t routeMap3(const tGame *g, tRouteMark *pOut) {
	uint8_t n = 0;
	if(g->world == W4_WORLD) {   // (world 4 mission 10's card, SPEC 14.27: x / 16, the 224 columns centred in the 256 px panel; back to front)
		for(uint8_t c = 0; c < W4_MAP_COLS;) {   // the land in runs: the sea's columns stay open
			while(c < W4_MAP_COLS && (g_pW4M10Flags[c] & W4_F_WATER)) ++c;
			uint8_t c0 = c;
			while(c < W4_MAP_COLS && !(g_pW4M10Flags[c] & W4_F_WATER)) ++c;
			if(c > c0) pOut[n++] = (tRouteMark){ROUTE_ISLAND, (uint8_t)(W4_CARD_X0 + c0), (uint8_t)(c - c0)};
		}
		pOut[n++] = (tRouteMark){ROUTE_HOME, (uint8_t)(W4_CARD_X0 + W4_M10_PAD_COL0 - 4), (uint8_t)(W4_MAP_COLS - W4_M10_PAD_COL0 + 4)};   // (the base roof: ours)
		pOut[n++] = (tRouteMark){ROUTE_ENEMY, (uint8_t)(W4_CARD_X0 + ((W4_CRANE_X + 22) >> 4) - 2), 5};   // (the AA nest at the dock)
		for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) pOut[n++] = (tRouteMark){ROUTE_BARRACKS, (uint8_t)(W4_CARD_X0 + g_pW4M10Sites[b].col + 1), 7};   // (a penthouse: its three columns' middle)
		for(uint8_t i = 0; i < 3; ++i) pOut[n++] = (tRouteMark){ROUTE_RADAR, (uint8_t)(W4_CARD_X0 + (logicW4Tower(i)->x >> 4)), 3};   // (a tower's tick)
		for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) pOut[n++] = (tRouteMark){ROUTE_PAD, (uint8_t)(W4_CARD_X0 + g_pW4M10Sites[b].col + 3), 3};   // (the 48 px beds)
		pOut[n++] = (tRouteMark){ROUTE_PAD, (uint8_t)(W4_CARD_X0 + W4_M10_PAD_COL0), W4_M10_PAD_COL1 - W4_M10_PAD_COL0 + 1};
		pOut[n++] = (tRouteMark){ROUTE_HANGAR, (uint8_t)(W4_CARD_X0 + (W4_M10_HANGAR_X >> 4)), 2};
		pOut[n++] = (tRouteMark){ROUTE_HERE, (uint8_t)(W4_CARD_X0 + (g->chop.x >> 4)), 1};
		return n;
	}
	pOut[n++] = (tRouteMark){ROUTE_ISLAND, 0, ROUTE_W - 1};
	pOut[n++] = (tRouteMark){ROUTE_HOME, (uint8_t)(W3_PAD_X >> 4), (uint8_t)((W3_HANGAR_X + 64 - W3_PAD_X) >> 4)};
	for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) pOut[n++] = (tRouteMark){ROUTE_BARRACKS, (uint8_t)((g->pBarracks[b].x >> 4) - 3), 7};
	pOut[n++] = (tRouteMark){ROUTE_PAD, (uint8_t)(W3_PAD_X >> 4), (uint8_t)(W3_PAD_W >> 4)};
	for(uint8_t b = 0; b < W3_SITES; ++b) pOut[n++] = (tRouteMark){ROUTE_PAD, (uint8_t)(g_pW3SitePadX[b] >> 4), (uint8_t)(W3_PAD_W >> 4)};
	pOut[n++] = (tRouteMark){ROUTE_HANGAR, (uint8_t)(W3_HANGAR_X >> 4), 64 >> 4};
	pOut[n++] = (tRouteMark){ROUTE_HERE, (uint8_t)(g->chop.x >> 4), 1};
	return n;
}

// World 3's scenery (SPEC 13.8), the plain copies first (a building is drawn onto an empty buffer): the pads (the slab top is the bed's
// floor, the skids rest on its second row), the lodges (intact, shot, burning), the hangar; then the nests
COLD static uint8_t w3Draw(const tGame *g, tDraw *pOut, uint8_t n) {
	int16_t cam = g->cam;
	if(g->beamTest) {   // (the beam level: nothing but the terrain, and in world 4 the penthouses and their pads that are in the window, SPEC 14.15)
		if(!g->w4People) return n;
		for(uint8_t b = 0; b < BARRACKS_COUNT; ++b) {
			int16_t sx = (int16_t)(g_pW4M10Sites[b].col * 16 - cam);
			if(sx > SCREEN_W - 8 || sx < 8 - 104) continue;   // (less than 8 px of the roof and its pad on screen: not drawn)
			const tBarracks *pB = &g->pBarracks[b];
			int16_t wS = logicW3SurfaceY(pB->x);
			n = drawAddS(pOut, n, (int16_t)(sx + 48 - 8), (int16_t)(wS - 2 - PAD_SLAB_ROW), BOB_PAD64, 0);
			n = drawAddS(pOut, n, sx, (int16_t)(wS - 30), BOB_W3_LODGE, (uint8_t)(pB->hp == 2 ? 0 : pB->hp == 1 ? 1 : logicW4Flame(g->frame)));   // (burning: the flames' two drawings, SPEC 14.23)
		}
		int16_t sxh = (int16_t)(W4_M10_START_X - 32 - cam);   // (the home pad's marker while somebody is aboard: the block's pad, centred on the bed; SPEC 14.19)
		if(g->w4Pad && g->aboard && sxh <= SCREEN_W - 8 && sxh >= 8 - 64) n = drawAddS(pOut, n, sxh, (int16_t)(logicW3SurfaceY(W4_M10_START_X) - 2 - PAD_SLAB_ROW), BOB_PAD64, 0);
		if(g->wet) n = drawAddS(pOut, n, (int16_t)(g->chop.x - 8 - cam), W4_SPLASH_Y, BOB_W4_SPLASH, logicW4SplashFrame(g->splashTimer, g->frame));   // (SPEC 14.23: only while the skids are wet, centred on the chopper)
		return n;
	}
	n = drawAddS(pOut, n, (int16_t)(W3_PAD_X - cam), (int16_t)(logicW3SurfaceY(W3_PAD_X + W3_PAD_W / 2) - 2 - PAD_SLAB_ROW), BOB_PAD64, 0);
	for(uint8_t b = 0; b < W3_SITES; ++b) {
		const tBarracks *pB = &g->pBarracks[b];
		n = drawAddS(pOut, n, (int16_t)(g_pW3SitePadX[b] - cam), (int16_t)(logicW3SurfaceY(g_pW3SitePadX[b] + W3_PAD_W / 2) - 2 - PAD_SLAB_ROW), BOB_PAD64, 0);
		n = drawAddS(pOut, n, (int16_t)(g_pW3LodgeX[b] - cam), (int16_t)(logicW3SurfaceY(pB->x) - 32), BOB_W3_LODGE, (uint8_t)(pB->hp == 2 ? 0 : pB->hp == 1 ? 1 : 2));
	}
	if(g->state != GS_INTRO || g->stateTimer <= INTRO_FRAMES - W3_CARD_HANGAR) n = drawAddS(pOut, n, (int16_t)(W3_HANGAR_X - cam), (int16_t)(logicW3SurfaceY(W3_HANGAR_X + 32) - W3_HANGAR_ROOF), BOB_HANGAR, 0);   // (not in the card's first pictures)
	return n;
}

// World 3's picture: its scenery, the chopper's shadow on the terrain, the nests, the people, what the chopper shoots, the ranging puffs, what burns
COLD static uint8_t logicDrawW3(const tGame *g, tDraw *pOut) {
	uint8_t n = w3Draw(g, pOut, 0);
	int16_t cam = g->cam;
	if(g->w3Shadow && logicChopperVisible(g) && g->state != GS_INTRO) {   // (off by default: a BOB costs about 7 points of an A500 frame here; not on the card either: its first picture is the heaviest of the game)
		static const uint8_t pSize[13] = {0, 0, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3};   // by altitude / 16, as world 1's
		int16_t wAlt = logicAltitude(g);
		if(wAlt > 12 * 16) wAlt = 12 * 16;
		int16_t sx = (int16_t)(g->chop.x - cam - 16 + (wAlt >> 4));
		n = drawAdd(pOut, n, sx, (int16_t)(logicW3SurfaceY(g->chop.x) + 1), BOB_SHADOW, (uint8_t)((pSize[wAlt >> 4] << 1) | (sx & 1)));
	}
	for(uint8_t i = 0; i < W3_NEST_MAX; ++i) {
		if(!g->nestHp[i] || (g->state == GS_INTRO && g->stateTimer > INTRO_FRAMES - W3_CARD_NESTS)) continue;   // (the card's first pictures: the pad and the HUD only; see logic.h)
		int16_t sx = (int16_t)(w3NestX(i) - cam);
		if(sx > SCREEN_W - 8 || sx < 8 - NEST_W_PX) continue;   // (less than 8 px of it on screen: not drawn, a BOB costs about 5 points of a frame)
		uint8_t f = g->nestFlash[i] ? 2 : g->nestTell[i] ? 1 : 0;
		n = drawAddS(pOut, n, sx, logicW3NestTop(i), BOB_W3_NEST, f);
	}
	if(g->lit.age) {   // (world 4: the flare over the lit position, centred; not drawn off the window)
		int16_t fx, fy;
		if(logicLitFlare(g, &fx, &fy) && fx - 8 - cam > -16 && fx - 8 - cam < SCREEN_W) n = drawAddS(pOut, n, (int16_t)(fx - 8 - cam), (int16_t)(fy - 8), BOB_W4_FLARE, 0);
	}
	for(uint8_t k = 0; k < g->outCount; ++k) {
		const tHostage *h = &g->pHostages[g->pOut[k]];
		uint8_t f;
		if(h->state == HS_FREE || h->state == HS_TO_CHOPPER || h->state == HS_TO_HANGAR) f = h->anim;
		else if(h->state == HS_DEAD && h->timer) f = MAN_DEAD;
		else continue;
		n = drawAdd(pOut, n, (int16_t)(h->x - 8 - cam), (int16_t)(logicW3SurfaceY(h->x) - 12), BOB_HOSTAGE, f);
	}
	for(uint8_t i = 0; i < SMOKE_MAX; ++i) {
		const tSmoke *p = &g->pSmoke[i];
		if(p->active) n = drawAdd(pOut, n, (int16_t)(p->x - 8 - cam), (int16_t)(p->y - 4), BOB_SMOKE,
			p->age >= 16 ? SMOKE_THIN : p->age >= 8 ? SMOKE_BIG : SMOKE_SMALL);
	}
	for(uint8_t i = 0; i < SHOT_MAX; ++i) {
		const tShot *s = &g->pShots[i];
		if(!s->active) continue;
		if(s->kind == SHOT_CANNON) n = drawAdd(pOut, n, (int16_t)(s->x - 4 - cam), (int16_t)(s->y - 1), BOB_SHOT, 0);
		else n = drawAdd(pOut, n, (int16_t)(s->x - 2 - cam), (int16_t)(s->y - 3), BOB_BOMB, 0);
	}
	for(uint8_t k = 0; k < FLAK_MAX; ++k) {
		if(g->pFlak[k].active) n = drawAddS(pOut, n, (int16_t)(g->pFlak[k].x - 8 - cam), (int16_t)(g->pFlak[k].y - 4), BOB_SMOKE, SMOKE_BIG);
	}
	for(uint8_t i = 0; i < BOOM_MAX; ++i) {
		const tBoom *b = &g->pBooms[i];
		if(b->active) n = drawAdd(pOut, n, (int16_t)(b->x - 16 - cam), (int16_t)(b->y - 16), BOB_BOOM, b->frame);
	}
	return n;
}

// World 3's chopper against the terrain, after its moves (SPEC 13.5): a wall is solid from the side (the body stops, its speed goes,
// nothing is damaged), a cloud deck or a tunnel roof stops the skids under it (eased down, never a pop). Out of line: the other
// worlds' frames pay one test for it (jets runs at its own 97 % limit in world 1).
__attribute__((noinline)) static void w3ChopperTerrain(tGame *g, int16_t wPrevX) {
	tChopper *c = &g->chop;
	if(c->vx) {
		int8_t bDir = c->vx > 0 ? 1 : -1;
		if(logicW3WallAt((int16_t)(c->x + (bDir > 0 ? W3_BODY_HALF : -W3_BODY_HALF)), c->y, bDir)) {
			c->x = wPrevX;
			c->fx = 0;
			c->vx = 0;
			g->events5 |= EV5_BUMP;
		}
	}
	int16_t wCeil = logicW3CeilAt(c->x);
	if(c->y < wCeil) {
		c->y = (int16_t)(c->y + 3 > wCeil ? wCeil : c->y + 3);
		c->fy = 0;
		if(c->vy < 0) c->vy = 0;
	}
	if(g->world == W4_WORLD) {
		if(g->splashTimer) --g->splashTimer;                                                 // (the splash's age: SPEC 14.23; world 2's boatsUpdate counts its own)
		if(!g->wet && c->y >= GROUND_Y && logicW4OnWater(c->x)) {   // (the crossing's water: a soft stop and one splash a touch, as World 2's sea; the floor clamp follows, SPEC 14.17)
			g->wet = 1;
			g->splashX = c->x;
			g->splashTimer = SPLASH_FRAMES;
			g->events2 |= EV2_SPLASH;
		}
	}
}

// ---- World 4 searchlight beam spike (docs/W4-BEAM-SPIKE.md) ----
static inline int16_t beamCx(const tBeam *b, uint8_t dy) { return (int16_t)(b->x0 + (int16_t)(((int16_t)dy * b->slope) >> 6)); }
static inline int16_t beamHc(uint8_t dy) { return (int16_t)(2 + (dy >> 4)); }                       // the core's half width: 2 px at the base, 10 at 136 lines
static inline int16_t beamHh(uint8_t dy) { return (int16_t)(beamHc(dy) + 6 + (dy >> 5)); }          // the halo's: 6-10 px beyond it

void logicBeamEdges(const tBeam *pBeam, uint8_t ubDy, int16_t *pEdge) {
	int16_t cx = beamCx(pBeam, ubDy), hc = beamHc(ubDy), hh = beamHh(ubDy);
	pEdge[0] = (int16_t)(cx - hh);
	pEdge[1] = (int16_t)(cx - hc);
	pEdge[2] = (int16_t)(cx + hc);
	pEdge[3] = (int16_t)(cx + hh);
}

uint8_t logicBeamHit(const tBeam *pBeam, int16_t wX, int16_t wY) {
	int16_t dy = (int16_t)(pBeam->yBase - wY);
	if(dy < 0 || dy >= pBeam->lines) return 0;
	int16_t d = (int16_t)(wX - beamCx(pBeam, (uint8_t)dy));
	if(d < 0) d = (int16_t)-d;
	return d <= beamHc((uint8_t)dy) + 2;
}

// Each beam sweeps like a triangle wave: a phase that runs 0..511 and folds, between the two ends of its fan (20-70 degrees from vertical,
// STYLE-world4 section 13; beam 0 leans right, beam 1 left, so the two cross). Beam 0 starts the sweep at the steep end (tests/beamlock.agk).
int16_t logicBeamSlope(uint16_t uwFrame, uint8_t ubBeam) {
	static const int16_t pLo[2] = {BEAM_SLOPE_MIN, -BEAM_SLOPE_MAX}, pHi[2] = {BEAM_SLOPE_MAX, -BEAM_SLOPE_MIN};
	static const uint8_t pStep[2] = {1, 2};
	static const uint16_t pOff[2] = {256, 128};
	if(ubBeam > 1) return 32767;
	uint16_t ph = (uint16_t)((uint16_t)(uwFrame * pStep[ubBeam]) + pOff[ubBeam]) & 511;
	uint16_t tri = ph < 256 ? ph : (uint16_t)(511 - ph);
	return (int16_t)(pLo[ubBeam] + (int16_t)(((uint16_t)tri * (uint16_t)(pHi[ubBeam] - pLo[ubBeam])) >> 8));   // (16-bit operands: MULU)
}

// The writer's table (see logic.h)
COLD void logicBeamStartTab(uint8_t ubHalf, uint8_t ubMax, uint8_t *pTab) {
	for(int16_t i = 0; i < BEAM_TAB_CELLS; ++i) {
		int16_t c = (int16_t)(BEAM_HP0 + 2 * (i + BEAM_CELL_MIN));
		pTab[i] = (uint8_t)(logicBeamChainStart(c, ubHalf, ubMax) | 1);
	}
}

// World 4's table (SPEC 14.25): a chain the clamps would move is parked in the blank instead
COLD void logicBeamStartTabW4(uint8_t ubHalf, uint8_t ubMax, uint8_t *pTab) {
	for(int16_t i = 0; i < BEAM_TAB_CELLS; ++i) {
		int16_t c = (int16_t)(BEAM_HP0 + 2 * (i + BEAM_CELL_MIN)), w = (int16_t)(c - ubHalf);
		pTab[i] = (uint8_t)((w < BEAM_HP_MIN || w > ubMax - 2 * ubHalf) ? BEAM_HIDE_HP : (w | 1));
	}
}

// SPEC 14.29: the unrolled writer's tables and kinds (see logic.h)
COLD uint8_t logicBeamTabUnparked(const uint8_t *pTab, int16_t *pLo, int16_t *pHi) {
	int16_t lo = -1, hi = -1;
	for(int16_t i = 0; i < BEAM_TAB_CELLS; ++i) {
		if(pTab[i] == BEAM_HIDE_HP) continue;
		if(lo < 0) lo = i;
		else if(hi != i - 1 || pTab[i] < pTab[hi]) return 0;   // (a parked cell inside, or a byte that falls)
		hi = i;
	}
	if(lo < 0) return 0;
	*pLo = (int16_t)(lo + BEAM_CELL_MIN);
	*pHi = (int16_t)(hi + BEAM_CELL_MIN);
	return 1;
}

uint8_t logicBeamUnrKind(int32_t lA0, int32_t lA1, int32_t lB0, int32_t lB1, const int16_t *pB) {
	const int16_t a0 = (int16_t)(lA0 >> 16), a1 = (int16_t)(lA1 >> 16), b0 = (int16_t)(lB0 >> 16), b1 = (int16_t)(lB1 >> 16);
	const int16_t wLo = pB[0], wHi = pB[1], wOutLo = pB[2], wOutHi = pB[3];
	// (a cell is monotone in the line: both ends on one side of every table's unparked cells (the hull) means parked on every line, in every table; both
	// ends inside every table's (the intersection), inside on every line. A cell between the two is parked in one table and not in another: SORT)
	if((a0 < wOutLo && a1 < wOutLo) || (a0 > wOutHi && a1 > wOutHi)) return BEAM_UNR_AB;   // (A's byte is the smallest there is: first, or equal)
	if((b0 < wOutLo && b1 < wOutLo) || (b0 > wOutHi && b1 > wOutHi)) return BEAM_UNR_BA;
	if(a0 < wLo || a0 > wHi || a1 < wLo || a1 > wHi || b0 < wLo || b0 > wHi || b1 < wLo || b1 > wHi) return BEAM_UNR_SORT;
	// (both unparked: the bytes follow the cells, and the cells the walks, whose difference is linear: the same sign at both ends is the same on every line)
	if(lA0 <= lB0 && lA1 <= lB1) return BEAM_UNR_AB;
	if(lA0 >= lB0 && lA1 >= lB1) return BEAM_UNR_BA;
	return BEAM_UNR_SORT;
}

COLD uint8_t logicBeamFade(uint8_t ubI, uint8_t ubFade) {
	if(ubI >= ubFade) return 255;
	return (uint8_t)logicBeamDivu((uint32_t)ubI * 255u, ubFade);   // (one DIVU: lint keeps the maths library out)
}

COLD void logicBeamTintsFade(const uint16_t *pBg, uint16_t uwCore, uint16_t uwHalo, uint8_t ubLines, uint8_t ubFade, uint16_t *pHalo, uint16_t *pCore) {
	for(uint16_t i = 0; i < ubLines; ++i) {
		uint8_t t = logicBeamFade((uint8_t)i, ubFade);
		pHalo[i] = logicBeamBlend12(pBg[i], uwHalo, t);
		pCore[i] = logicBeamBlend12(pBg[i], uwCore, t);
		pHalo[BEAM_LINES_MAX + i] = logicBeamBlend12(pBg[i], BEAM_HALO_LOCK, t);
		pCore[BEAM_LINES_MAX + i] = logicBeamBlend12(pBg[i], BEAM_CORE_LOCK, t);
	}
}

// SPEC 14.32: in a 6-plane line world 4's chain is one 16 px MOVE (WAIT, core, restore), so it carries the mean colour of the 24 px chain it stands for
// (halo, core, halo: per nibble, rounded): the line adds the light a pixel the wide chain would, and the beam does not turn into a paler, brighter bar from the
// skyline down. Plain colours in pCore[0..], the lock's in pCore[BEAM_LINES_MAX..] (logicBeamTintsFade's layout). Made at the world load: no per-picture cost.
// (x / 3 for x 0..47 by table: a multiply or a division is a library call on the 68000, and this runs in the world load's last picture: measured, the
// first version with x * 171 >> 9 put the a500-ks31 picture after the load from 77 to 90 %)
static const uint8_t s_pDiv3[48] = {0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 7, 7, 7, 8, 8, 8, 9, 9, 9, 10, 10, 10, 11, 11, 11, 12, 12, 12, 13, 13, 13, 14, 14, 14, 15, 15, 15};
COLD void logicBeamNarrowLight(const uint16_t *pHalo, uint16_t *pCore, uint8_t ubFrom, uint8_t ubTo) {
	for(uint16_t k = 0; k < 2 * BEAM_LINES_MAX; k += BEAM_LINES_MAX) {
		for(uint16_t i = (uint16_t)(k + ubFrom); i < k + ubTo; ++i) {
			const uint16_t h = pHalo[i], c = pCore[i];
			pCore[i] = (uint16_t)(s_pDiv3[2 * (h & 15) + (c & 15) + 1] | (s_pDiv3[2 * ((h >> 4) & 15) + ((c >> 4) & 15) + 1] << 4)
				| (s_pDiv3[2 * ((h >> 8) & 15) + ((c >> 8) & 15) + 1] << 8));
		}
	}
}

// World 4 M10's towers (SPEC 14.13): world x of the beam's base, the map's building it stands on (g_pW4M10Buildings), the beam slot. The start's pair
// (T0 on the 88 px tower beside the pad, T1 at the east end of the pad's building: A leans right, B leans left, crossing over the start), then T2 mid-map.
// The lens line (SPEC 14.19): the head art's lens row (W4_HEAD_LENS_ROW) on a head on the 30 px base on the roof for T0 (roof 148: lens 107); T2's roof is at 152 and
// its tower is 4 px taller, so slot A's two towers share one lens line (the copper list has one base line a slot); T1 stands on the base roof (200) and is a 93 px mast
// (lens 110): a lens lower than 110 makes the 68000 writer run beam B's extra lines in the 6-plane lines, measured +7 points a picture (SPEC 14.19). The art job's
// (the baked heads' lens lines are the separate field bakedLens, below.)
// Baked art (SPEC 14.23): T2 stands at its column's centre, 2160 + 8; `lens` is the beam's END line (job 6f, 107 / 110 / 107, kept: moving it to the baked lens costs +4..+7 points),
// `bakedLens` is the lens line of the head baked into the strip (138 / 160 / 142, the strip starts at line 130): logicW4TowerLens. A later amiga-hw job reconciles the two.
static const tW4Tower g_pW4M10Towers[3] = {{3336, 22, 0, 107, 138}, {3560, 23, 1, 110, 160}, {2168, 10, 0, 107, 142}};
COLD int16_t logicW4TowerLens(uint8_t i) { return i < 3 ? g_pW4M10Towers[i].bakedLens : 0; }
COLD uint8_t logicW4TellCount(void) { return W4_M10_TELLS; }
COLD const tW4Tell *logicW4Tell(uint8_t i) { return (const tW4Tell *)g_pW4M10Tells[i]; }
COLD uint8_t logicW4TellTile(int16_t col, uint8_t isLit) {
	for(uint8_t i = 0; i < W4_M10_TELLS; ++i) if(g_pW4M10Tells[i][0] == col) return isLit ? g_pW4M10Tells[i][2] : g_pW4M10Tells[i][1];
	return 0xFF;
}
COLD uint8_t logicW4BlinkCount(void) { return W4_M10_BLINKS; }
COLD uint8_t logicW4BlinkWindows(void) { return W4_M10_BLINK_WINDOWS; }
COLD const tW4Blink *logicW4Blink(uint8_t i) { return (const tW4Blink *)g_pW4M10Blinks[i]; }
COLD uint8_t logicW4BlinkVisible(uint8_t i, int16_t wCam) {
	int16_t c0 = (int16_t)(wCam >> 4), c = g_pW4M10Blinks[i][0];
	return (uint8_t)(c >= c0 + 2 && c <= c0 + 17);
}
COLD uint8_t logicW4BlinkPick(uint8_t isBeacon, uint8_t ubAfter, int16_t wCam) {
	uint8_t nW = W4_M10_BLINK_WINDOWS, n = W4_M10_BLINKS, first = isBeacon ? nW : 0, cnt = isBeacon ? (uint8_t)(n - nW) : nW;
	uint8_t rel = (ubAfter >= first && ubAfter < first + cnt) ? (uint8_t)(ubAfter - first + 1) : 0;   // (where the last one was in this kind's list)
	for(uint8_t k = 0; k < cnt; ++k) {
		uint8_t j = (uint8_t)(rel + k);
		uint8_t i = (uint8_t)(first + (j >= cnt ? j - cnt : j));   // (no modulo: libgcc maths in a per-frame path, lint)
		if(logicW4BlinkVisible(i, wCam)) return i;
	}
	return 0xFF;
}
COLD uint8_t logicW4BlinkDark(uint8_t isBeacon, uint8_t i) { return isBeacon ? 20 : (uint8_t)(12 + ((i * 7) & 15)); }
COLD uint8_t logicW4BlinkGap(uint8_t isBeacon) { return isBeacon ? 40 : 24; }
COLD uint8_t logicW4Flame(uint16_t uwFrame) { return (uint8_t)(((uwFrame / 7) & 1) ? 3 : 2); }
COLD uint8_t logicW4SplashFrame(uint8_t ubTimer, uint16_t uwFrame) {
	if(!ubTimer) return (uint8_t)(1 + ((uwFrame >> 3) & 1));
	uint8_t age = (uint8_t)(SPLASH_FRAMES - ubTimer);
	return age < 18 ? (uint8_t)(age / 6) : 2;
}

COLD uint8_t logicW4TowerCount(void) { return 3; }
COLD const tW4Tower *logicW4Tower(uint8_t i) { return &g_pW4M10Towers[i]; }
COLD uint8_t logicW4BeamBase(uint8_t ubSlot) { return W4_BEAM_LENS ? g_pW4M10Towers[ubSlot].bakedLens : g_pW4M10Towers[ubSlot].lens; }   // (W4_BEAM_LENS: the baked lens, slot A on T0's)   // (towers 0 and 1 are slots 0 and 1: testW4TowersTable)

// Each picture in world 4: which tower each beam stands on, and which beams are hidden. 16-bit maths only (the sweep's slope is already in pBeam).
__attribute__((noinline)) uint8_t logicW4BeamPlace(int16_t wCam, tBeam *pBeam) {
	uint8_t ubHidden = 0;
	for(uint8_t s = 0; s < BEAM_SLOTS; ++s) {
		tBeam *b = &pBeam[s];
		int16_t wBest = 0x7FFF;
		int16_t wX0 = 0;
		for(uint8_t i = 0; i < 3; ++i) {
			if(g_pW4M10Towers[i].slot != s) continue;
			// (SPEC 14.25: the beam's axis runs through the baked lens below its last line: x0 is where it crosses that line)
			int16_t x0 = (int16_t)(g_pW4M10Towers[i].x - wCam + (int16_t)(((int16_t)(g_pW4M10Towers[i].bakedLens - (int16_t)b->yBase) * b->slope) >> 6));
			int16_t wMid = (int16_t)(x0 + (int16_t)(((int16_t)(b->lines >> 1) * b->slope) >> 6));   // (the centre: the axis at half its length)
			if(wMid < -BEAM_HIDE_MARGIN || wMid >= SCREEN_W + BEAM_HIDE_MARGIN) continue;
			int16_t wD = (int16_t)(wMid - SCREEN_W / 2);
			if(wD < 0) wD = (int16_t)-wD;
			if(wD < wBest) { wBest = wD; wX0 = x0; }
		}
		if(wBest == 0x7FFF) ubHidden |= (uint8_t)(1 << s);
		else b->x0 = wX0;
	}
	return ubHidden;
}

COLD uint16_t logicBeamBlend12(uint16_t uwA, uint16_t uwB, uint8_t ubT) {
	uint16_t uwOut = 0;
	for(uint8_t s = 0; s < 12; s = (uint8_t)(s + 4)) {
		int16_t a = (int16_t)((uwA >> s) & 15), b = (int16_t)((uwB >> s) & 15);
		int16_t c = (int16_t)(a + (((b - a) * (int16_t)ubT + 128) >> 8));   // (no divide: the nibbles are 0-15, ubT 0-255; 255 gives b - a)
		uwOut |= (uint16_t)(c << s);
	}
	return uwOut;
}

COLD void logicBeamTints(const uint16_t *pBg, uint16_t uwCore, uint16_t uwHalo, uint8_t ubLines, uint8_t ubFall, uint16_t *pHalo, uint16_t *pCore) {
	for(uint16_t i = 0; i < ubLines; ++i) {
		uint8_t t = logicBeamFalloff((uint8_t)(i < ubFall ? ubFall - 1 - i : 0), ubFall);
		pHalo[i] = logicBeamBlend12(pBg[i], uwHalo, t);
		pCore[i] = logicBeamBlend12(pBg[i], uwCore, t);
		pHalo[BEAM_LINES_MAX + i] = logicBeamBlend12(pBg[i], BEAM_HALO_LOCK, t);
		pCore[BEAM_LINES_MAX + i] = logicBeamBlend12(pBg[i], BEAM_CORE_LOCK, t);
	}
}

COLD void logicBeamSmoothBg(const uint16_t *pBg, uint8_t ubLines, uint16_t *pOut) {
	for(int16_t i = 0; i < ubLines; ++i) {
		uint16_t uwOut = 0;
		for(uint8_t s = 0; s < 12; s = (uint8_t)(s + 4)) {
			uint8_t ubSum = 0;
			for(int16_t k = (int16_t)(i - 4); k <= i + 3; ++k) ubSum = (uint8_t)(ubSum + ((pBg[k < 0 ? 0 : k >= ubLines ? ubLines - 1 : k] >> s) & 15));
			uwOut |= (uint16_t)(((ubSum + 4) >> 3) << s);
		}
		pOut[i] = uwOut;
	}
}

COLD uint16_t logicBeamCopEntries(uint8_t ubLinesA, uint8_t ubLinesB, uint8_t isNarrow) {
	uint8_t ubPair = ubLinesA < ubLinesB ? ubLinesA : ubLinesB, ubAll = ubLinesA < ubLinesB ? ubLinesB : ubLinesA;
	uint16_t uwN = 0;
	for(uint8_t i = 0; i < ubAll; ++i) uwN = (uint16_t)(uwN + (i < ubPair ? 2 : 1) * (isNarrow && i >= BEAM_SIX_AT ? 3 : 5));
	return uwN;
}

// (SPEC 14.40: logicBeamBlend12(c, 0xFFF, 140) a nibble at a time, from a table: n + ((15 - n) * 140 + 128 >> 8). The blend took about 52 A500 raster
// lines for the 11 colours of the lock's first picture; bit for bit the same colours: testW4FlashColorsBitIdentical)
static const uint8_t s_pFlashNib[16] = {8, 9, 9, 10, 10, 10, 11, 11, 12, 12, 13, 13, 14, 14, 15, 15};
uint16_t logicFlashColor(uint16_t uwColor) {
	return (uint16_t)((s_pFlashNib[(uwColor >> 8) & 15] << 8) | (s_pFlashNib[(uwColor >> 4) & 15] << 4) | s_pFlashNib[uwColor & 15]);
}

COLD uint8_t logicBeamFalloff(uint8_t ubDy, uint8_t ubLines) {
	if(!ubLines) return 255;
	return (uint8_t)(255 - (uint16_t)((uint16_t)ubDy * 159u / ubLines));
}
