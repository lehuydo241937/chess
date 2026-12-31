#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <map>
#include <memory>
#include <mutex>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
#include <immintrin.h>
#ifdef _WIN32
extern "C" __declspec(dllimport) int __stdcall SetPriorityClass(void *, unsigned long);
extern "C" __declspec(dllimport) void *__stdcall GetCurrentProcess();
#endif

enum { IRON, ELD, DRG, AET };
enum { NOROLE, SUP, ARC, FIG, TAN };
enum { PAWN, KNIGHT, BISHOP, ROOK, QUEEN, KING, HELLING };
enum { NORMAL, HERO, THRALL, FLOCK, HUSK, EGG, DRAGON, DRAGONEYE, MECH };
enum { P_NONE, P_PAWN, P_PAWNSHOT, P_ROOK, P_BISHOP, P_QUEEN, P_QUEEN2, P_KNIGHT, P_STEP, P_KING, P_DRAGON, P_HELLING };
enum { SPELL, ITEM, RUNE, TRAP, RITE, LAND };
enum { HOME, LEFT, RIGHT, BACK };
enum Card { mend_, haste, aegis, insight, war_cry, recall_, rune_might, rune_ward, iron_sword, plate_armor, winged_boots, longscope,
	war_banner, vampire_fang, thorn_mail, spike_trap, counter_sigil, royal_switch, rite_supporter, rite_archer, rite_fighter,
	rite_tanker, dimension, blueprints, overdrive, conscription, jump_jets, minefield, infest, brood_surge, dark_rebirth,
	parasite_crown, spore_sac, egg_wings, egg_eye, incubate, wyrmfire, dragonscale, backdraft, scrap_drop, rebuild, overclock,
	scrap_magnet, emp, CARDS };
enum Skill { triage, railgun, stim, fortify, research, synthesize, spawn_helling_, spawn_husk, spore_burst, devour, join_, blessing,
	flame_line, claw_sweep, roar, fire_breath, dragon_fist, salvage, missiles, rocket_dash, magnet, assemble, reconnect, SKILLS };

typedef std::vector<std::string> Names;
static const Names FACTION = {"Iron Sovereignty", "Eldritch Pact", "Dragon Soul", "Aether-Mech"};
static const Names ROLE = {"", "Supporter", "Archer", "Fighter", "Tanker"};
static const Names BASE = {"Pawn", "Knight", "Bishop", "Rook", "Queen", "King", "Helling"};
static const Names FORM = {"normal", "hero", "thrall", "helling", "husk", "egg", "dragon", "dragoneye", "megamech"};
static const Names PATTERN = {"none", "pawn", "pawn_shot", "rook", "bishop", "queen", "queen_2", "knight", "step_1", "king", "dragon", "helling"};
static const Names TYPE = {"Spell", "Item", "Rune", "Trap", "Transformation", "Dimension"};
static const Names SECTION = {"home", "left", "right", "back"};
static const Names CARD = {"mend", "haste", "aegis", "insight", "war_cry", "recall", "rune_might", "rune_ward", "iron_sword", "plate_armor",
	"winged_boots", "longscope", "war_banner", "vampire_fang", "thorn_mail", "spike_trap", "counter_sigil", "royal_switch", "rite_supporter",
	"rite_archer", "rite_fighter", "rite_tanker", "dimension", "blueprints", "overdrive", "conscription", "jump_jets", "minefield", "infest",
	"brood_surge", "dark_rebirth", "parasite_crown", "spore_sac", "egg_wings", "egg_eye", "incubate", "wyrmfire", "dragonscale", "backdraft",
	"scrap_drop", "rebuild", "overclock", "scrap_magnet", "emp"};
static const Names SKILL = {"triage", "railgun", "stim", "fortify", "research", "synthesize", "spawn_helling", "spawn_husk", "spore_burst",
	"devour", "join", "blessing", "flame_line", "claw_sweep", "roar", "fire_breath", "dragon_fist", "salvage", "missiles", "rocket_dash",
	"magnet", "assemble", "reconnect"};
enum { T_NONE, T_HURT, T_ACTED, T_BODY, T_RECALL, T_RUNE, T_ITEM, T_ITEMBODY, T_ITEMSLIDER, T_TRAP, T_RITE, T_SECTION, T_HEROBODY,
	T_HOME, T_ENEMY, T_DEADHOST, T_EGG, T_SCRAP, T_REBUILD, T_COOLING, T_ITEMHERO };
static const Names TARGET = {"none", "ally_hurt", "ally_acted", "ally_body", "ally_recall", "ally_rune", "ally_item", "ally_item_body",
	"ally_item_slider", "ally_trap", "ally_rite", "section", "ally_hero_body", "home_empty", "enemy_body", "dead_host", "king_egg",
	"ally_scrap", "rebuild", "ally_cooling", "ally_item_hero"};
enum { S_SELF, S_NEARENEMY, S_NEARSCRAP, S_EMPTY, S_ENEMY, S_ALLY, S_HURT, S_PART, S_LINE, S_CLEAR };
static const Names AIM = {"self", "self_near_enemy", "self_near_scrap", "empty", "enemy", "ally", "ally_hurt", "ally_part", "enemy_line", "enemy_line_clear"};

static int find(const Names &names, const std::string &s) {
	for (size_t i = 0; i < names.size(); i++)
		if (names[i] == s) return (int)i;
	fprintf(stderr, "unknown name: %s\n", s.c_str());
	exit(2);
}

static inline int cell(int x, int y) { return ((y + 12) << 5) | (x + 12); }
static inline int X(int c) { return (c & 31) - 12; }
static inline int Y(int c) { return (c >> 5) - 12; }
static inline int D(int x, int y) { return y * 32 + x; }
static inline int dist(int a, int b) { return std::max(std::abs((a & 31) - (b & 31)), std::abs((a >> 5) - (b >> 5))); }
static const int ALL8[8] = {1, -1, 32, -32, 33, 31, -31, -33};
static const int JUMPS[8] = {65, 34, 63, 30, -63, -30, -65, -34};
static const int ASIDE[24][2] = {{0, 1}, {-1, 1}, {1, 1}, {-1, 0}, {1, 0}, {0, -1}, {-1, -1}, {1, -1}, {0, 2}, {-1, 2}, {1, 2}, {-2, 2}, {2, 2},
	{-2, 1}, {2, 1}, {-2, 0}, {2, 0}, {0, -2}, {-1, -2}, {1, -2}, {-2, -1}, {2, -1}, {-2, -2}, {2, -2}};

struct List {
	int16_t v[640];
	int n = 0;
	bool has(int c) const {
		for (int i = 0; i < n; i++)
			if (v[i] == c) return true;
		return false;
	}
	void add(int c) {
		if (n < 640) v[n++] = (int16_t)c;
	}
};

template <class T, class Less> struct GodotSort {
	T *a;
	Less less;
	static const int SMALL = 16;
	const T &median(const T &x, const T &y, const T &z) {
		if (less(x, y)) return less(y, z) ? y : less(x, z) ? z : x;
		return less(x, z) ? x : less(y, z) ? z : y;
	}
	void push_heap(int first, int hole, int top, T value) {
		int parent = (hole - 1) / 2;
		while (hole > top && less(a[first + parent], value)) {
			a[first + hole] = a[first + parent];
			hole = parent;
			parent = (hole - 1) / 2;
		}
		a[first + hole] = value;
	}
	void adjust_heap(int first, int hole, int len, T value) {
		int top = hole, child = 2 * hole + 2;
		while (child < len) {
			if (less(a[first + child], a[first + child - 1])) child--;
			a[first + hole] = a[first + child];
			hole = child;
			child = 2 * (child + 1);
		}
		if (child == len) {
			a[first + hole] = a[first + child - 1];
			hole = child - 1;
		}
		push_heap(first, hole, top, value);
	}
	void heap_sort(int first, int last) {
		int len = last - first;
		for (int parent = (len - 2) / 2; parent >= 0; parent--) adjust_heap(first, parent, len, a[first + parent]);
		for (; last - first > 1; last--) {
			T value = a[last - 1];
			a[last - 1] = a[first];
			adjust_heap(first, 0, last - 1 - first, value);
		}
	}
	void intro(int first, int last, int depth) {
		while (last - first > SMALL) {
			if (depth-- == 0) {
				heap_sort(first, last);
				return;
			}
			T pivot = median(a[first], a[first + (last - first) / 2], a[last - 1]);
			int lo = first, hi = last;
			while (true) {
				while (less(a[lo], pivot)) lo++;
				hi--;
				while (less(pivot, a[hi])) hi--;
				if (lo >= hi) break;
				std::swap(a[lo], a[hi]);
				lo++;
			}
			intro(lo, last, depth);
			last = lo;
		}
	}
	void insert(int at) {
		T value = a[at];
		for (; at > 0 && less(value, a[at - 1]); at--) a[at] = a[at - 1];
		a[at] = value;
	}
	void run(int n) {
		if (n < 2) return;
		int log = 0;
		for (int k = n; k != 1; k >>= 1) log++;
		intro(0, n, log * 2);
		for (int i = 1; i < n; i++) insert(i);
	}
};
template <class T, class Less> static void godot_sort(std::vector<T> &v, Less less) { GodotSort<T, Less>{v.data(), less}.run((int)v.size()); }

struct Shape {
	int n = 1;
	int16_t o[2][4] = {};
};
struct HeroCfg {
	int hp = 1, damage = 1, move = 0, attack = 0, skill = 0;
	bool same = true, ranged = false;
	Shape shape;
};
struct CardCfg {
	int type = 0, cost = 0, target = 0, faction = -1, role = 0;
	int reach = 0;
	bool from_hero = false, from_king = false, from_helling = false;
};
struct SkillCfg {
	int ap = 1, cooldown = 1, target = 0, range = 0, power = 0;
};
struct Deck {
	std::string name;
	int faction = 0;
	double easy_noise = 2.5;
	std::vector<uint8_t> cards;
};
static HeroCfg HEROES[4][6][5];
static CardCfg CARDCFG[CARDS];
static SkillCfg SKILLCFG[SKILLS];
static int RITE_COST[7] = {2, 3, 3, 4, 5, 8, 0};
static std::vector<Deck> DECKS;
static std::vector<int> POOL[4];
static Shape DRAGON_SHAPE;

#define NUMBERS(N) \
	N(ap, 3) N(first_ap, 2) N(mana_growth_cap, 10) N(mana_cap, 12) N(hand_limit, 8) N(draw_turn, 150) N(respawn_turns, 2) \
	N(land_wakes_every, 2) N(flock_limit, 6) N(part_hp, 3) N(tier1, 3) N(tier2, 7) N(tier3, 12) N(egg_wings_turns, 6) N(egg_eye_turns, 4) \
	N(egg_armor, 2) N(dragon_armor, 4) N(dragoneye_armor, 2) N(limit_plain, 3) N(limit_hero, 5) N(evolve_at, 3) \
	N(killer_infection, 2) N(helper_infection, 1) N(host_lives, 1) N(mend_n, 3) N(aegis_n, 2) N(blueprints_n, 3) N(overdrive_n, 2) \
	N(brood_n, 2) N(infest_n, 1) N(wyrmfire_n, 2) N(spike_n, 2) N(minefield_n, 2) N(backdraft_n, 1) N(spore_sac_n, 2) \
	N(scrap_drop_n, 2) N(insight_n, 2) N(incubate_n, 1) N(dragon_damage, 2) N(dragoneye_damage, 2) N(mech_damage, 2) N(eye_hp, 1) N(eye_damage, 1) N(eye_power, 1) \
	N(evolved_hp, 1) N(evolved_damage, 1) N(evolved_power, 1) N(tier_hp, 1) N(tier_power, 1) N(tier_damage, 1) N(helling_base, 1) \
	N(research_good, 3) N(research_plain, 2) N(synth_good, 2) N(synth_plain, 1) N(hand_start, 4) N(hero_scrap, 2)
struct Numbers {
#define N(name, value) int name = value;
	NUMBERS(N)
#undef N
};
static Numbers K;

struct Part {
	uint8_t role;
	int8_t hp, max;
	uint8_t trap;
};

struct Unit {
	int16_t pos;
	int16_t ofs[6];
	uint8_t side, base, form, faction, role, n;
	bool alive;
	uint8_t nitems, items[2];
	int32_t id;
	int16_t next_bonus, scrap;
	int8_t hp, max_hp, armor, shield, infection, stunned, lives, timer;
	uint8_t egg_kind;
	bool has_moved, acted, fresh, guard_ready, charge_used, evolved;
	uint8_t extra;
	uint8_t free_moves;
	uint8_t nslots, nparts, nhitters;
	uint8_t lost;
	uint8_t kept_items, kept_slots;
	uint8_t slots[2];
	Part parts[4];
	uint8_t cd[SKILLS];
	int32_t hitters[12];

	bool token() const { return form == FLOCK || form == HUSK; }
	bool heroic() const { return form == HERO || form == DRAGON || form == DRAGONEYE; }
	bool bare_king() const { return base == KING && armor <= 0 && nparts == 0; }
	const HeroCfg &cfg() const { return HEROES[faction][base][role]; }
	bool infectable() const { return armor > 0 || !(base == KING || token() || form == THRALL); }
	int item(int c) const { return (nitems > 0 && items[0] == c) + (nitems > 1 && items[1] == c); }
	int slot(int c) const { return (nslots > 0 && slots[0] == c) + (nslots > 1 && slots[1] == c); }
	bool cooling() const {
		for (int i = 0; i < SKILLS; i++)
			if (cd[i]) return true;
		return false;
	}
	bool covers(int o) const {
		for (int i = 0; i < n; i++)
			if (ofs[i] == o) return true;
		return false;
	}
};

static_assert(offsetof(Unit, id) == 24, "the first 24 bytes are compared as a whole");

struct Respawn {
	uint8_t base, role;
	int8_t lives, turns;
};
struct Player {
	int16_t ap, mana, max_mana, momentum, research;
	uint8_t faction, tier;
	bool dragon_eye, war_cry;
	uint8_t style;
	uint8_t nhand, nresp, nsect;
	uint8_t hand[8];
	uint8_t sect[4], level[4];
	Respawn resp[24];
	int16_t ndeck, ndiscard;
	uint8_t deck[320], discard[320];
	int section(int key) const {
		for (int i = 0; i < nsect; i++)
			if (sect[i] == key) return level[i];
		return 0;
	}
};

struct Action {
	uint8_t t = 0;
	uint8_t what = 0, section = 0;
	int16_t slot = 0, to = 0;
};

static const int UNITS = 220;
static std::atomic<int> overflow{0};
static std::atomic<const char *> full{""};
static void warn_full(const char *what) {
	overflow++;
	full = what;
}

struct State {
	uint64_t *seen;
	int32_t next_id, turn_number;
	int64_t rng;
	int8_t turn, winner;
	bool draw_game;
	uint8_t nep, nadded;
	int16_t ep_cell[12];
	int32_t ep_id[12];
	uint8_t added[4][2];
	Player pl[2];
	int16_t nscrap;
	int16_t scrap_cell[256], scrap_n[256];
	uint8_t grid[1024];
	uint8_t tile[1024];
	int32_t nunits;
	Unit units[UNITS];

	void copy(const State &o) {
		memcpy((void *)this, (const void *)&o, offsetof(State, units) + o.nunits * sizeof(Unit));
		seen = nullptr;
	}
	void see(int c) const {
		if (seen) seen[c >> 6] |= 1ull << (c & 63);
	}
	Unit *at(int c) { return grid[c] ? &units[grid[c] - 1] : nullptr; }
	const Unit *at(int c) const { return grid[c] ? &units[grid[c] - 1] : nullptr; }
	int slot_of(const Unit *u) const { return (int)(u - units); }
	bool free(int c) const { return tile[c] && !grid[c]; }
};

struct Near {
	Unit *v[UNITS];
	int n = 0;
};

static inline int forward(int side) { return side == 0 ? 1 : -1; }

static inline int unit_dist(const Unit &u, int c) {
	int best = 99;
	for (int i = 0; i < u.n; i++) best = std::min(best, dist(u.pos + u.ofs[i], c));
	return best;
}
static inline int units_dist(const Unit &a, const Unit &b) {
	int best = 99;
	for (int i = 0; i < b.n; i++) best = std::min(best, unit_dist(a, b.pos + b.ofs[i]));
	return best;
}
static void near(State &s, const Unit &u, int side, int reach, Near &out) {
	out.n = 0;
	uint8_t d[UNITS];
	bool ordered = true;
	for (int i = 0; i < s.nunits; i++) {
		Unit &t = s.units[i];
		if (!t.alive || t.side != side || &t == &u) continue;
		int x = units_dist(u, t);
		if (x > reach) continue;
		if (out.n && d[out.n - 1] > x) ordered = false;
		d[out.n] = (uint8_t)x;
		out.v[out.n++] = &t;
	}
	if (ordered) return;
	Unit *v[UNITS];
	int n = 0;
	for (int x = 0; x <= reach; x++)
		for (int i = 0; i < out.n; i++)
			if (d[i] == x) v[n++] = out.v[i];
	memcpy(out.v, v, n * sizeof(Unit *));
}

static Unit *king_of(State &s, int side) {
	for (int i = 0; i < s.nunits; i++)
		if (s.units[i].alive && s.units[i].base == KING && s.units[i].side == side) return &s.units[i];
	return nullptr;
}

static inline int move_pattern(const Unit &u) {
	switch (u.form) {
		case HERO: return u.cfg().move;
		case EGG: return P_NONE;
		case DRAGON: return P_DRAGON;
		case DRAGONEYE: return P_QUEEN2;
		case HUSK: return P_STEP;
	}
	static const int OF[7] = {P_PAWN, P_KNIGHT, P_BISHOP, P_ROOK, P_QUEEN, P_KING, P_HELLING};
	return OF[u.base];
}
static inline bool is_ranged(const Unit &u) { return u.form == HERO && u.cfg().ranged; }
static inline bool is_rooted(const Unit &u) { return move_pattern(u) == P_NONE; }
static inline int attack_pattern(const Unit &u) { return u.form == HERO && !u.cfg().same ? u.cfg().attack : move_pattern(u); }
static inline bool all_around(int p) { return p == P_KING || p == P_STEP || p == P_QUEEN || p == P_QUEEN2 || p == P_DRAGON; }
static inline bool reaches(const Unit &u, bool jumps) {
	int go = move_pattern(u), strike = attack_pattern(u);
	return jumps ? go == P_KNIGHT && strike == P_KNIGHT : all_around(go) && all_around(strike);
}
static inline bool with_body(const Unit &u) { return u.n > 1 && !is_ranged(u) && !is_rooted(u); }

enum { OFF, FREE, FOE, FRIEND };
static inline int look(const State &s, const Unit &u, int c, bool one) {
	const int me = s.slot_of(&u) + 1;
	if (s.seen)
		for (int i = 0; i < (one ? 1 : u.n); i++) s.see(one ? c : c + u.ofs[i]);
	if (one || u.n == 1) {
		if (!s.tile[c]) return OFF;
		int id = s.grid[c];
		if (!id) return FREE;
		if (id == me) return OFF;
		return s.units[id - 1].side == u.side ? FRIEND : FOE;
	}
	int found = FREE;
	for (int i = 0; i < u.n; i++) {
		int p = c + u.ofs[i];
		if (!s.tile[p]) return OFF;
		int id = s.grid[p];
		if (id && id != me) {
			if (s.units[id - 1].side == u.side) found = FRIEND;
			else if (found == FREE) found = FOE;
		}
	}
	return found;
}
static inline void land_on(const State &s, const Unit &u, int c, List *moves, List *attacks, bool one) {
	int there = look(s, u, c, one);
	if (there == FREE) {
		if (moves && !moves->has(c) && !(attacks && attacks->has(c))) moves->add(c);
	} else if (there == FOE && attacks && !attacks->has(c))
		attacks->add(c);
}
static void jump(const State &s, const Unit &u, const int *steps, List *moves, List *attacks, int from = -1) {
	bool one = from >= 0;
	for (int i = 0; i < 8; i++) land_on(s, u, (one ? from : u.pos) + steps[i], moves, attacks, one);
}
static void slide(const State &s, const Unit &u, const int *dirs, int nd, int reach, List *moves, List *attacks, int from = -1) {
	bool one = from >= 0, scoped = u.item(longscope) > 0;
	for (int k = 0; k < nd; k++) {
		int c = one ? from : u.pos;
		bool passed = false;
		for (int i = 0; i < reach; i++) {
			c += dirs[k];
			int there = look(s, u, c, one);
			if (there == OFF) break;
			if (there == FREE) {
				if (!passed && moves) moves->add(c);
				continue;
			}
			if (there == FOE && attacks && !attacks->has(c)) attacks->add(c);
			if (passed || !scoped) break;
			passed = true;
		}
	}
}
static int ep_unit(const State &s, int c) {
	for (int i = 0; i < s.nep; i++)
		if (s.ep_cell[i] == c) return s.ep_id[i];
	return 0;
}
static Unit *by_id(State &s, int id) {
	for (int i = 0; i < s.nunits; i++)
		if (s.units[i].id == id) return s.units[i].alive ? &s.units[i] : nullptr;
	return nullptr;
}
static void pattern(State &s, const Unit &u, int p, List *moves, List *attacks, int from = -1) {
	int reach = u.form == THRALL ? 2 : 32;
	switch (p) {
		case P_PAWN: {
			int f = forward(u.side) * 32, one = u.pos + f;
			if (moves && s.tile[one] && !s.grid[one]) {
				moves->add(one);
				int two = one + f;
				if (!u.has_moved && Y(u.pos) == (u.side == 0 ? 1 : 6) && s.tile[two] && !s.grid[two]) moves->add(two);
			}
			if (!attacks) break;
			for (int dx = -1; dx <= 1; dx += 2) {
				int c = one + dx;
				s.see(c), s.see(u.pos + dx);
				if (s.grid[c]) {
					if (s.units[s.grid[c] - 1].side != u.side) attacks->add(c);
				} else if (s.nep) {
					int id = ep_unit(s, c);
					Unit *t = id ? by_id(s, id) : nullptr;
					if (t && t->side != u.side && t->pos == c - f) attacks->add(c);
				}
			}
			break;
		}
		case P_PAWNSHOT: {
			int f = forward(u.side) * 32;
			int dirs[3] = {f, f + 1, f - 1};
			slide(s, u, dirs, 3, 2, moves, attacks, from);
			break;
		}
		case P_ROOK: slide(s, u, ALL8, 4, reach, moves, attacks, from); break;
		case P_BISHOP: slide(s, u, ALL8 + 4, 4, reach, moves, attacks, from); break;
		case P_QUEEN: slide(s, u, ALL8, 8, reach, moves, attacks, from); break;
		case P_QUEEN2: slide(s, u, ALL8, 8, 2, moves, attacks, from); break;
		case P_KNIGHT: jump(s, u, JUMPS, moves, attacks, from); break;
		case P_STEP: jump(s, u, ALL8, moves, attacks, from); break;
		case P_KING: {
			jump(s, u, ALL8, moves, attacks);
			if (!moves || u.has_moved) break;
			int x0 = X(u.pos), y = Y(u.pos);
			for (int corner = 0; corner <= 7; corner += 7) {
				const Unit *r = s.at(cell(corner, y));
				if (!r || r->base != ROOK || r->side != u.side || r->has_moved || r->form == THRALL || r->n > 1 || std::abs(corner - x0) < 3) continue;
				int step = corner > x0 ? 1 : -1;
				bool clear = true;
				for (int x = x0 + step; x != corner; x += step)
					if (s.grid[cell(x, y)]) {
						clear = false;
						break;
					}
				if (clear) moves->add(u.pos + step * 2);
			}
			break;
		}
		case P_DRAGON:
			for (int i = 1; i <= 3; i++)
				for (int d : ALL8) land_on(s, u, u.pos + d * i, moves, attacks, false);
			break;
	}
}
static void options(State &s, const Unit &u, List *moves, List *attacks) {
	if (u.form == EGG) return;
	if (u.form == FLOCK || u.form == MECH) {
		const int me = s.slot_of(&u) + 1;
		for (int d : ALL8) {
			bool ok = true, enemy = false;
			for (int i = 0; i < u.n && ok; i++) {
				int c = u.pos + u.ofs[i] + d;
				s.see(c);
				if (!s.tile[c]) ok = false;
				else if (int id = s.grid[c]; id && id != me) {
					if (s.units[id - 1].side == u.side) ok = false;
					enemy = true;
				}
			}
			if (!ok) continue;
			if (enemy) {
				if (attacks) attacks->add(u.pos + d);
			} else if (moves)
				moves->add(u.pos + d);
		}
		return;
	}
	int mp = move_pattern(u), ap = mp;
	bool same = true;
	if (u.form == HERO) {
		ap = u.cfg().attack;
		same = u.cfg().same;
	}
	bool single = u.n > 1 && !with_body(u);
	if (single) {
		if (moves) pattern(s, u, mp, moves, nullptr);
		if (attacks)
			for (int i = 0; i < u.n; i++) pattern(s, u, ap, nullptr, attacks, u.pos + u.ofs[i]);
	} else if (same)
		pattern(s, u, mp, moves, attacks);
	else {
		if (moves) pattern(s, u, mp, moves, nullptr);
		if (attacks) pattern(s, u, ap, nullptr, attacks);
	}
	if (!u.nitems) return;
	for (int k = 0; k < 2; k++) {
		if (!u.item(k ? jump_jets : winged_boots)) continue;
		const int *steps = k ? JUMPS : ALL8;
		jump(s, u, steps, moves, single ? nullptr : attacks);
		if (single && attacks)
			for (int i = 0; i < u.n; i++) jump(s, u, steps, nullptr, attacks, u.pos + u.ofs[i]);
	}
}
static int victims(State &s, const Unit &u, int to, Unit **out) {
	if (!with_body(u) && u.form != FLOCK) {
		Unit *t = s.at(to);
		if (!t && s.nep)
			if (int id = ep_unit(s, to)) t = by_id(s, id);
		if (!t) return 0;
		out[0] = t;
		return 1;
	}
	int n = 0;
	for (int i = 0; i < u.n; i++) {
		Unit *t = s.at(to + u.ofs[i]);
		if (!t || t->side == u.side) continue;
		bool seen = false;
		for (int k = 0; k < n; k++) seen = seen || out[k] == t;
		if (!seen) out[n++] = t;
	}
	return n;
}

static int roll(State &s, int n) {
	s.rng = (s.rng * 1103515245LL + 12345) & 0x7fffffff;
	return (int)((s.rng >> 8) % n);
}
static void shuffle(State &s, uint8_t *v, int n) {
	for (int i = n - 1; i > 0; i--) std::swap(v[i], v[roll(s, i + 1)]);
}
static bool is_host(const Unit &u) { return u.form == HERO && u.faction == ELD && u.base != KING && (u.role == ARC || u.role == FIG); }
static bool has_aether(const State &s) { return s.pl[0].faction == AET || s.pl[1].faction == AET; }
static bool stands_free(const State &s, const Unit &u, int c) {
	int me = s.slot_of(&u) + 1;
	for (int i = 0; i < u.n; i++) {
		int dx = ((u.ofs[i] + 16 + 32 * 16) & 31) - 16, dy = ((u.ofs[i] + 16 + 32 * 16) >> 5) - 16;
		int x = X(c) + dx, y = Y(c) + dy;
		if (x < -8 || x > 15 || y < -8 || y > 15) return false;
		int p = cell(x, y);
		if (!s.tile[p] || (s.grid[p] && s.grid[p] != me)) return false;
	}
	return true;
}
static int max_hp_of(const State &s, const Unit &u) {
	if (u.base == KING || u.form == THRALL) return 1;
	if (u.form == FLOCK) return u.n;
	if (u.form == HUSK) return u.max_hp;
	int n = 1;
	const Player &p = s.pl[u.side];
	if (u.form == HERO) n = u.cfg().hp + (u.base == ROOK) + (p.tier >= 1 ? K.tier_hp : 0) + (p.dragon_eye ? K.eye_hp : 0) + (u.evolved ? K.evolved_hp : 0);
	return n + u.item(plate_armor);
}
struct Side {
	bool fighter_king = false;
	Unit *banner[4];
	int nbanner = 0;
};
static void look_at_side(State &s, int side, Side &out) {
	for (int i = 0; i < s.nunits; i++) {
		Unit &u = s.units[i];
		if (!u.alive || u.side != side) continue;
		if (u.base == KING && u.form == HERO && u.role == FIG) out.fighter_king = true;
		if (u.nitems && u.item(war_banner) && out.nbanner < 4) out.banner[out.nbanner++] = &u;
	}
}
static int damage_of(const State &s, const Unit &u, const Side &side) {
	const Player &p = s.pl[u.side];
	int d = 1;
	switch (u.form) {
		case HERO:
			d = u.cfg().damage + (p.tier >= 3 ? K.tier_damage : 0) + (p.dragon_eye ? K.eye_damage : 0) + (u.evolved ? K.evolved_damage : 0);
			if (u.base != KING && side.fighter_king) d++;
			break;
		case FLOCK: d = K.helling_base + u.n / 2; break;
		case DRAGON: d = K.dragon_damage; break;
		case DRAGONEYE: d = K.dragoneye_damage; break;
		case MECH: d = K.mech_damage; break;
	}
	d += u.next_bonus + u.item(iron_sword) + u.slot(rune_might) + p.war_cry;
	for (int i = 0; i < side.nbanner; i++)
		if (side.banner[i] != &u && units_dist(*side.banner[i], u) == 1) {
			d++;
			break;
		}
	return d;
}
static int infection_limit(const Unit &t) { return t.form == HERO ? K.limit_hero : K.limit_plain; }

static void clear_cells(State &s, Unit &u) {
	int me = s.slot_of(&u) + 1;
	for (int i = 0; i < u.n; i++)
		if (s.grid[u.pos + u.ofs[i]] == me) s.grid[u.pos + u.ofs[i]] = 0;
}
static void place(State &s, Unit &u, int to) {
	clear_cells(s, u);
	u.pos = (int16_t)to;
	for (int i = 0; i < u.n; i++) s.grid[to + u.ofs[i]] = (uint8_t)(s.slot_of(&u) + 1);
}
static void refresh_hp(const State &s, Unit &u) {
	int n = max_hp_of(s, u);
	u.hp = (int8_t)std::min(std::max(u.hp + std::max(0, n - u.max_hp), 1), n);
	u.max_hp = (int8_t)n;
}
static void refresh_heroes(State &s, int side) {
	for (int i = 0; i < s.nunits; i++)
		if (s.units[i].alive && s.units[i].side == side && s.units[i].form == HERO) refresh_hp(s, s.units[i]);
}
static void mend(Unit &u, int n) {
	if (!u.alive) return;
	if (u.form == MECH) {
		for (int i = 0; i < u.nparts; i++) {
			int fix = std::min(n, u.parts[i].max - u.parts[i].hp);
			u.parts[i].hp += (int8_t)fix;
			n -= fix;
		}
		return;
	}
	int healed = std::min(n, u.max_hp - u.hp);
	if (healed > 0) u.hp += (int8_t)healed;
}
static const int SHIELD_LIMIT = 4;
static void add_shield(Unit &u, int n) {
	if (!u.bare_king()) u.shield = (int8_t)std::min(SHIELD_LIMIT, u.shield + n);
}
static void gain_mana(State &s, int side, int n) {
	Player &p = s.pl[side];
	if (side == s.turn) p.mana = (int16_t)std::min(K.mana_cap, p.mana + n);
	else p.momentum += (int16_t)n;
}
static int scrap_at(const State &s, int c) {
	for (int i = 0; i < s.nscrap; i++)
		if (s.scrap_cell[i] == c) return i;
	return -1;
}
static void add_scrap(State &s, int c, int n) {
	int i = scrap_at(s, c);
	if (i >= 0) s.scrap_n[i] += (int16_t)n;
	else if (s.nscrap < 256) {
		s.scrap_cell[s.nscrap] = (int16_t)c;
		s.scrap_n[s.nscrap++] = (int16_t)n;
	} else warn_full("scrap");
}
static int take_scrap(State &s, int c) {
	int i = scrap_at(s, c);
	if (i < 0) return 0;
	int n = s.scrap_n[i];
	s.nscrap--;
	memmove(s.scrap_cell + i, s.scrap_cell + i + 1, (s.nscrap - i) * 2);
	memmove(s.scrap_n + i, s.scrap_n + i + 1, (s.nscrap - i) * 2);
	return n;
}
static void evolve(State &s, Unit &u) {
	u.evolved = true;
	refresh_hp(s, u);
}
static void collect_scrap(State &s, Unit &u) {
	int reach = u.item(scrap_magnet) ? 1 : 0, got = 0;
	for (int i = 0; i < s.nscrap;) {
		if (unit_dist(u, s.scrap_cell[i]) <= reach) got += take_scrap(s, s.scrap_cell[i]);
		else i++;
	}
	if (!got) return;
	if (u.form == MECH) {
		mend(u, got);
		return;
	}
	u.scrap += (int16_t)got;
	mend(u, 1);
	if (u.scrap >= K.evolve_at && !u.evolved) evolve(s, u);
}
static bool grow(State &s, Unit &u, const Shape &shape, int side);
static void arrive(State &s, Unit &u) {
	if (s.nscrap && u.faction == AET && (u.form == HERO || u.form == MECH)) collect_scrap(s, u);
	if (u.base == PAWN && u.form != THRALL && Y(u.pos) == (u.side == 0 ? 7 : 0)) {
		u.base = QUEEN;
		if (u.form == HERO) grow(s, u, HEROES[u.faction][QUEEN][u.role].shape, u.side);
		refresh_hp(s, u);
	}
}
static void step_to(State &s, Unit &u, int to, bool forced = false) {
	place(s, u, to);
	u.has_moved = true;
	if (!forced) arrive(s, u);
}

struct Room {
	bool ok = false;
	int at = 0, n = 0;
	Unit *who[4];
	int to[4];
};
static bool make_way(State &s, const Unit &u, const int *body, int nb, Room &out) {
	out.n = 0;
	int taken[8], nt = 0;
	for (int i = 0; i < nb; i++) taken[nt++] = body[i];
	for (int i = 0; i < nb; i++) {
		if (!s.tile[body[i]]) return false;
		Unit *t = s.at(body[i]);
		if (!t || t == &u) continue;
		if (t->side != u.side || t->base == KING || t->n > 1 || is_rooted(*t)) return false;
		int f = forward(t->side), to = -1;
		for (auto &d : ASIDE) {
			int there = t->pos + D(d[0], d[1] * f);
			if (!s.free(there)) continue;
			bool used = false;
			for (int k = 0; k < nt; k++) used = used || taken[k] == there;
			if (used || (t->base == PAWN && Y(there) == (t->side == 0 ? 7 : 0))) continue;
			to = there;
			break;
		}
		if (to < 0) return false;
		taken[nt++] = to;
		out.who[out.n] = t;
		out.to[out.n++] = to;
	}
	return true;
}
static Room room_for(State &s, const Unit &u, const Shape &shape, int side) {
	Room best;
	if (shape.n == 1) {
		best.ok = true;
		best.at = u.pos;
		return best;
	}
	for (int k = 0; k < shape.n; k++) {
		int body[4];
		for (int i = 0; i < shape.n; i++) body[i] = u.pos - shape.o[side][k] + shape.o[side][i];
		Room r;
		if (make_way(s, u, body, shape.n, r) && (!best.ok || r.n < best.n)) {
			best = r;
			best.ok = true;
			best.at = u.pos - shape.o[side][k];
		}
	}
	return best;
}
static bool grow(State &s, Unit &u, const Shape &shape, int side) {
	if (shape.n == u.n) return true;
	Room room = room_for(s, u, shape, side);
	if (!room.ok) return false;
	for (int i = 0; i < room.n; i++) step_to(s, *room.who[i], room.to[i]);
	clear_cells(s, u);
	u.n = (uint8_t)shape.n;
	for (int i = 0; i < shape.n; i++) u.ofs[i] = shape.o[side][i];
	place(s, u, room.at);
	return true;
}
static void shrink(State &s, Unit &u) {
	if (u.n == 1) return;
	clear_cells(s, u);
	u.n = 1;
	u.ofs[0] = 0;
	place(s, u, u.pos);
}
static Unit &add_piece(State &s, int side, int base, int pos) {
	if (s.nunits >= UNITS) {
		warn_full("units");
		s.nunits--;
	}
	Unit &u = s.units[s.nunits++];
	memset((void *)&u, 0, sizeof(Unit));
	u.id = s.next_id++;
	u.side = (uint8_t)side;
	u.base = (uint8_t)base;
	u.faction = s.pl[side].faction;
	u.pos = (int16_t)pos;
	u.n = 1;
	u.hp = u.max_hp = 1;
	u.alive = u.guard_ready = true;
	s.grid[pos] = (uint8_t)s.nunits;
	return u;
}
static void make_hero(State &s, Unit &u, int role) {
	u.form = HERO;
	u.role = (uint8_t)role;
	grow(s, u, HEROES[u.faction][u.base][role].shape, u.side);
	u.lives = is_host(u) ? (int8_t)K.host_lives : 0;
	refresh_hp(s, u);
}
static Unit &spawn_helling(State &s, int side, int c) {
	Unit &u = add_piece(s, side, HELLING, c);
	u.form = FLOCK;
	u.acted = u.fresh = true;
	return u;
}
static void free_around(const State &s, const Unit &u, List &out, bool append = false) {
	int start = append ? out.n : 0;
	if (!append) out.n = 0;
	for (int i = 0; i < u.n; i++)
		for (int d : ALL8) {
			int c = u.pos + u.ofs[i] + d;
			if (!s.free(c)) continue;
			bool seen = false;
			for (int k = start; k < out.n; k++) seen = seen || out.v[k] == c;
			if (!seen) out.add(c);
		}
}
static void section_rect(int side, int key, int &x, int &y, int &h) {
	x = 0, y = side == 0 ? 0 : 4, h = 4;
	if (key == LEFT) x = -8, y = 0, h = 8;
	if (key == RIGHT) x = 8, y = 0, h = 8;
	if (key == BACK) x = 0, y = side == 0 ? -8 : 8, h = 8;
}
template <class F> static void each_cell(int side, int key, F f) {
	int x0, y0, h;
	section_rect(side, key, x0, y0, h);
	for (int y = 0; y < h; y++)
		for (int x = 0; x < 8; x++) f(cell(x0 + x, y0 + y));
}

static void give_card(State &s, int side, int card) {
	Player &p = s.pl[side];
	if (p.nhand >= K.hand_limit) {
		if (p.ndiscard < 320) p.discard[p.ndiscard++] = (uint8_t)card;
		else warn_full("discard");
		return;
	}
	p.hand[p.nhand++] = (uint8_t)card;
}
static void draw(State &s, int side) {
	Player &p = s.pl[side];
	if (!p.ndeck) {
		if (!p.ndiscard) return;
		memcpy(p.deck, p.discard, p.ndiscard);
		p.ndeck = p.ndiscard;
		p.ndiscard = 0;
		shuffle(s, p.deck, p.ndeck);
	}
	give_card(s, side, p.deck[--p.ndeck]);
}
static void add_research(State &s, int side, int n) {
	Player &p = s.pl[side];
	const int at[3] = {K.tier1, K.tier2, K.tier3};
	p.research += (int16_t)n;
	while (p.tier < 3 && p.research >= at[p.tier]) {
		p.tier++;
		refresh_heroes(s, side);
	}
}
static void advance_egg(State &s, Unit *k) {
	if (!k || k->form != EGG || --k->timer > 0) return;
	k->timer = 0;
	k->role = NOROLE;
	if (k->egg_kind == 1) {
		k->form = DRAGON;
		k->armor = (int8_t)K.dragon_armor;
		grow(s, *k, DRAGON_SHAPE, k->side);
	} else {
		k->form = DRAGONEYE;
		k->armor = (int8_t)K.dragoneye_armor;
		s.pl[k->side].dragon_eye = true;
		refresh_heroes(s, k->side);
	}
}

static void infect(State &s, Unit &t, int n, int by_side) {
	if (t.armor > 0 && t.side != by_side) {
		t.armor -= (int8_t)std::min(n, (int)t.armor);
		return;
	}
	if (t.side == by_side || !t.infectable() || !t.alive) return;
	t.infection += (int8_t)n;
	if (t.infection < infection_limit(t)) return;
	gain_mana(s, t.side, 2);
	shrink(s, t);
	t.side = (uint8_t)by_side;
	t.form = THRALL;
	t.role = NOROLE;
	t.nitems = t.nslots = t.nhitters = 0;
	memset(t.cd, 0, sizeof t.cd);
	t.infection = t.lives = t.shield = 0;
	t.next_bonus = 0;
	t.evolved = false;
	t.hp = t.max_hp = 1;
	t.acted = t.fresh = true;
	t.extra = t.free_moves = 0;
}
static void die(State &s, Unit &t, Unit *by) {
	clear_cells(s, t);
	t.alive = false;
	if (t.base == KING) {
		s.winner = (int8_t)(1 - t.side);
		return;
	}
	int killer = by ? by->side : 1 - t.side;
	bool returns = false;
	if (is_host(t)) {
		if (by) infect(s, *by, K.killer_infection, t.side);
		for (int i = 0; i < t.nhitters; i++) {
			if (by && t.hitters[i] == by->id) continue;
			if (Unit *h = by_id(s, t.hitters[i])) infect(s, *h, K.helper_infection, t.side);
		}
		if (t.lives > 0) {
			returns = true;
			Player &p = s.pl[t.side];
			if (p.nresp < 24) p.resp[p.nresp++] = {t.base, t.role, (int8_t)(t.lives - 1), (int8_t)K.respawn_turns};
			else warn_full("respawns");
		}
	}
	if (t.token() || t.form == THRALL) return;
	if (killer != t.side) gain_mana(s, killer, 1);
	if (!returns) gain_mana(s, t.side, 2);
	if (has_aether(s)) add_scrap(s, t.pos, t.form == HERO ? K.hero_scrap : 1);
}
static bool connected(const int16_t *v, int n) {
	int open[8], no = 0, seen = 1;
	bool in[8] = {true};
	open[no++] = 0;
	while (no) {
		int c = open[--no];
		for (int d : ALL8)
			for (int i = 0; i < n; i++)
				if (!in[i] && v[i] == v[c] + d) {
					in[i] = true;
					seen++;
					open[no++] = i;
				}
	}
	return seen == n;
}
static void shrink_flock(State &s, Unit &t, int hit_cell) {
	while (t.n > t.hp) {
		int order[8], n = 0;
		order[n++] = hit_cell - t.pos;
		for (int i = t.n - 1; i >= 0; i--) order[n++] = t.ofs[i];
		bool done = false;
		for (int k = 0; k < n && !done; k++) {
			int16_t rest[6];
			int nr = 0;
			for (int i = 0; i < t.n; i++)
				if (t.ofs[i] != order[k]) rest[nr++] = t.ofs[i];
			if (nr == t.n || !connected(rest, nr)) continue;
			s.grid[t.pos + order[k]] = 0;
			bool zero = false;
			for (int i = 0; i < nr; i++) zero = zero || rest[i] == 0;
			int anchor = zero ? 0 : rest[0];
			t.pos += (int16_t)anchor;
			t.n = 0;
			t.ofs[t.n++] = 0;
			for (int i = 0; i < nr; i++)
				if (rest[i] != anchor) t.ofs[t.n++] = (int16_t)(rest[i] - anchor);
			for (int i = 0; i < t.n; i++) s.grid[t.pos + t.ofs[i]] = (uint8_t)(s.slot_of(&t) + 1);
			done = true;
		}
		if (!done) break;
	}
	t.max_hp = (int8_t)t.n;
}
static const int PART_ORDER[4] = {TAN, FIG, ARC, SUP};
static void hit_part(State &s, Unit &t, int amount, int c) {
	int at = -1, index = 0;
	for (int i = 0; i < t.n; i++)
		if (t.ofs[i] == c - t.pos) {
			at = i;
			break;
		}
	for (int i = 0; i < t.nparts; i++)
		if (at >= 0 && t.parts[i].role == PART_ORDER[at]) index = i;
	Part &part = t.parts[index];
	part.hp -= (int8_t)std::min(amount, (int)part.hp);
	if (part.hp > 0) return;
	t.lost |= (uint8_t)(1 << part.role);
	for (int i = index; i + 1 < t.nparts; i++) t.parts[i] = t.parts[i + 1];
	if (--t.nparts) return;
	for (int i = 0; i < t.n; i++) s.grid[t.pos + t.ofs[i]] = 0;
	if (at >= 0) t.pos = (int16_t)c;
	t.n = 1;
	t.ofs[0] = 0;
	s.grid[t.pos] = (uint8_t)(s.slot_of(&t) + 1);
	t.form = t.role != NOROLE ? HERO : NORMAL;
	t.lost = 0;
	t.nitems = t.kept_items, t.nslots = t.kept_slots;
	t.kept_items = t.kept_slots = 0;
}
static bool hit(State &s, Unit &t, int amount, bool attack, Unit *by, int c) {
	if (s.winner != -1 || !t.alive || amount <= 0) return false;
	if (t.bare_king() && !attack) return false;
	if (t.shield > 0) {
		int soaked = std::min((int)t.shield, amount);
		t.shield -= (int8_t)soaked;
		amount -= soaked;
		if (!amount) return false;
	}
	if (by && by->side != t.side) {
		bool known = false;
		for (int i = 0; i < t.nhitters; i++) known = known || t.hitters[i] == by->id;
		if (!known) {
			if (t.nhitters < 12) t.hitters[t.nhitters++] = by->id;
			else if (is_host(t) || t.form == NORMAL) warn_full("hitters");
		}
	}
	if (t.form == MECH) {
		hit_part(s, t, amount, c);
		return false;
	}
	if (t.armor > 0) {
		t.armor -= (int8_t)std::min(amount, (int)t.armor);
		return false;
	}
	t.hp -= (int8_t)std::min(amount, (int)t.hp);
	if (!t.hp) {
		die(s, t, by);
		return true;
	}
	if (t.form == FLOCK) shrink_flock(s, t, c);
	return false;
}
static bool stops(int trap) { return trap == counter_sigil || trap == emp; }
static int next_trap(const Unit &t) {
	for (int i = 0; i < t.nparts; i++)
		if (int trap = t.parts[i].trap) return trap - 1;
	for (int i = 0; i < t.nslots; i++)
		if (int c = t.slots[i]; c != royal_switch && CARDCFG[c].type == TRAP) return c;
	return -1;
}
static int take_trap(Unit &t) {
	for (int i = 0; i < t.nparts; i++)
		if (int trap = t.parts[i].trap) {
			t.parts[i].trap = 0;
			return trap - 1;
		}
	for (int i = 0; i < t.nslots; i++)
		if (int c = t.slots[i]; c != royal_switch && CARDCFG[c].type == TRAP) {
			if (i == 0) t.slots[0] = t.slots[1];
			t.nslots--;
			return c;
		}
	return -1;
}
static int flock_loss(const Unit &u, int body) { return u.form == FLOCK ? body / 2 - u.n / 2 : 0; }
enum Blow { SURVIVED, KILLED, GUARD_KILLED, STOPPED };
struct Struck {
	Unit *v[10];
	int n = 0;
};
static Blow strike(State &s, Unit &u, Unit *t, int damage, int c, Struck &struck) {
	Near list;
	if (t->base == KING && t->n == 1) {
		near(s, *t, t->side, 2, list);
		for (int i = 0; i < list.n; i++) {
			Unit &h = *list.v[i];
			if (!h.slot(royal_switch) || h.n != 1 || h.base == KING) continue;
			if (h.slots[0] == royal_switch) h.slots[0] = h.slots[1];
			h.nslots--;
			std::swap(h.pos, t->pos);
			s.grid[h.pos] = (uint8_t)(s.slot_of(&h) + 1);
			s.grid[t->pos] = (uint8_t)(s.slot_of(t) + 1);
			t = &h;
			break;
		}
	}
	for (int i = 0; i < struck.n; i++)
		if (struck.v[i] == t) return SURVIVED;
	struck.v[struck.n++] = t;
	int body = u.n;
	int trap = take_trap(*t);
	if (trap >= 0) {
		int side = u.side;
		switch (trap) {
			case spike_trap: hit(s, u, K.spike_n, false, t, u.pos); break;
			case minefield:
				near(s, u, u.side, 1, list);
				hit(s, u, K.minefield_n, false, t, u.pos);
				for (int i = 0; i < list.n; i++) hit(s, *list.v[i], K.minefield_n, false, t, list.v[i]->pos);
				break;
			case backdraft:
				near(s, *t, 1 - t->side, 1, list);
				for (int i = 0; i < list.n; i++) hit(s, *list.v[i], K.backdraft_n, false, t, list.v[i]->pos);
				break;
			case spore_sac: infect(s, u, K.spore_sac_n, t->side); break;
			case counter_sigil: return STOPPED;
			case emp: u.stunned = 2; return STOPPED;
		}
		if (!u.alive || u.side != side) return SURVIVED;
		damage -= flock_loss(u, body);
	}
	if (!(t->form == HERO && t->role == TAN)) {
		near(s, *t, t->side, 1, list);
		for (int i = 0; i < list.n; i++) {
			Unit &g = *list.v[i];
			if (g.form != HERO || g.role != TAN || g.base == KING || !g.guard_ready || g.stunned) continue;
			g.guard_ready = false;
			if (hit(s, g, damage, true, &u, g.pos)) return GUARD_KILLED;
			if (u.item(parasite_crown)) infect(s, g, 1, u.side);
			return SURVIVED;
		}
	}
	bool thorns = t->item(thorn_mail) > 0;
	bool dead = hit(s, *t, damage, true, &u, c);
	if (!dead && u.item(parasite_crown)) infect(s, *t, 1, u.side);
	if (thorns) hit(s, u, 1, false, t, u.pos);
	return dead ? KILLED : SURVIVED;
}
static void attack(State &s, Unit &u, int to) {
	bool ranged = is_ranged(u), body = with_body(u);
	Unit *list[8];
	int n = victims(s, u, to, list);
	if (n > 1) std::stable_partition(list, list + n, [](Unit *t) { return stops(next_trap(*t)); });
	int way = to - u.pos, members = u.n;
	Struck struck;
	Side mine;
	look_at_side(s, u.side, mine);
	int damage = damage_of(s, u, mine), side = u.side;
	u.next_bonus = 0;
	u.has_moved = true;
	bool killed = false, open = false, stopped = false;
	for (int i = 0; i < n && !stopped; i++) {
		Unit &t = *list[i];
		int c = t.pos;
		for (int k = 0; k < t.n; k++) {
			int p = t.pos + t.ofs[k];
			if (p == to || (body && u.covers(p - u.pos - way))) {
				c = p;
				break;
			}
		}
		Blow blow = strike(s, u, &t, damage - flock_loss(u, members), c, struck);
		killed = killed || blow == KILLED || blow == GUARD_KILLED;
		open = open || blow == KILLED;
		stopped = blow == STOPPED;
		if (s.winner != -1 || stopped) break;
		if (!u.alive || u.side != side) return;
	}
	if (u.item(vampire_fang) && !stopped) mend(u, 1);
	if (!killed) return;
	if (u.base == KNIGHT && u.form == HERO && !u.charge_used) {
		u.charge_used = true;
		s.pl[side].ap++;
	}
	if (ranged || is_rooted(u) || !open) return;
	to = u.pos + way;
	int me = s.slot_of(&u) + 1;
	for (int i = 0; i < u.n; i++) {
		int id = s.grid[to + u.ofs[i]];
		if (id && id != me) return;
	}
	step_to(s, u, to);
}
static void walk(State &s, Unit &u, int to) {
	int from = u.pos, dx = X(to) - X(from), dy = Y(to) - Y(from);
	if (u.base == KING && u.n == 1 && !u.has_moved && (u.form == NORMAL || u.form == HERO) && std::abs(dx) == 2 && dy == 0) {
		int step = dx > 0 ? 1 : -1;
		if (Unit *r = s.at(cell(step > 0 ? 7 : 0, Y(from)))) {
			place(s, *r, from + step);
			r->has_moved = true;
		}
	}
	if (u.base == PAWN && std::abs(dy) == 2 && move_pattern(u) == P_PAWN) {
		if (s.nep < 12) {
			s.ep_cell[s.nep] = (int16_t)(from + D(0, dy / 2));
			s.ep_id[s.nep++] = u.id;
		} else warn_full("en passant");
	}
	step_to(s, u, to);
}

struct SkillIds {
	uint8_t v[6];
	int n = 0;
	void add(int x) { v[n++] = (uint8_t)x; }
};
static void skill_ids(const Unit &u, SkillIds &out) {
	static const int OF[5] = {0, salvage, missiles, rocket_dash, magnet};
	switch (u.form) {
		case HERO:
			out.add(u.cfg().skill);
			if (u.faction == IRON && u.base == BISHOP) out.add(research), out.add(synthesize);
			if (u.faction == AET && u.base == KING) out.add(assemble);
			break;
		case NORMAL:
			if (u.base == KING && u.faction == AET) out.add(assemble);
			break;
		case FLOCK: out.add(join_); break;
		case DRAGON: out.add(fire_breath); break;
		case DRAGONEYE: out.add(dragon_fist); break;
		case MECH:
			for (int i = 0; i < u.nparts; i++) out.add(OF[u.parts[i].role]);
			if (u.nparts < 4) out.add(reconnect);
			break;
	}
}
static int power(const State &s, const Unit &u, int id) {
	int n = SKILLCFG[id].power;
	if (id == research) return u.role == SUP || u.role == TAN ? K.research_good : K.research_plain;
	if (id == synthesize) return u.role == ARC || u.role == FIG ? K.synth_good : K.synth_plain;
	if (u.form != HERO) return n;
	const Player &p = s.pl[u.side];
	return n + (p.tier >= 2 ? K.tier_power : 0) + (u.base == QUEEN) + (p.dragon_eye ? K.eye_power : 0) + (u.evolved ? K.evolved_power : 0);
}
static int every(const Unit &u, int id) { return std::max(1, SKILLCFG[id].cooldown - (u.form == HERO && u.base == BISHOP)); }
static bool uses_move(int id) { return id == research || id == synthesize || id == join_; }
static bool ready(const State &s, const Unit &u, int id) {
	if (u.side != s.turn || u.stunned > 0 || u.cd[id] || s.pl[u.side].ap < SKILLCFG[id].ap) return false;
	if (uses_move(id) && u.acted) return false;
	if (id == stim && (u.fresh || (u.hp < 2 && u.base != KING))) return false;
	return !(id == salvage && s.pl[u.side].mana >= K.mana_cap);
}
static int flock_neighbours(State &s, Unit &u, Unit **out) {
	int body = u.n, n = 0;
	if (body >= K.flock_limit) return 0;
	Near list;
	near(s, u, u.side, 1, list);
	for (int i = 0; i < list.n; i++)
		if (list.v[i]->form == FLOCK && body + list.v[i]->n <= K.flock_limit) {
			body += list.v[i]->n;
			out[n++] = list.v[i];
		}
	return n;
}
static int crew_of(State &s, const Unit &k, Unit **out) {
	int n = 0;
	for (int i = 0; i < s.nunits; i++) {
		Unit &t = s.units[i];
		if (!t.alive || t.side != k.side || t.form != HERO || t.base == KING || t.faction != AET) continue;
		int at = -1;
		for (int j = 0; j < n; j++)
			if (out[j]->role == t.role) at = j;
		if (at < 0) out[n++] = &t;
		else if (RITE_COST[t.base] < RITE_COST[out[at]->base]) out[at] = &t;
	}
	return n;
}
static int mech_spot(State &s, const Unit &k, Unit **crew, int n) {
	for (int shift : {0, -1, -32, -33}) {
		bool ok = true;
		for (int o : {0, 1, 32, 33}) {
			int c = k.pos + shift + o;
			Unit *t = s.at(c);
			bool mine = !t || t == &k;
			for (int i = 0; i < n; i++) mine = mine || t == crew[i];
			if (!s.tile[c] || !mine) {
				ok = false;
				break;
			}
		}
		if (ok) return k.pos + shift;
	}
	return -1;
}
static int closest_cell(const Unit &u, const Unit &t) {
	int best = t.pos;
	for (int i = 0; i < t.n; i++)
		if (unit_dist(u, t.pos + t.ofs[i]) < unit_dist(u, best)) best = t.pos + t.ofs[i];
	return best;
}
struct Line {
	int16_t v[8];
	int n = 0;
};
template <class F> static void each_line(const State &s, const Unit &u, int reach, F f) {
	for (int i = 0; i < u.n; i++)
		for (int d : ALL8) {
			if (u.covers(u.ofs[i] + d)) continue;
			Line line;
			for (int k = 1; k <= reach; k++) {
				int c = u.pos + u.ofs[i] + d * k;
				if (!s.tile[c]) break;
				line.v[line.n++] = (int16_t)c;
			}
			if (line.n && f(line)) return;
		}
}
static Line line_through(const State &s, const Unit &u, int reach, int to) {
	Line found;
	each_line(s, u, reach, [&](const Line &line) {
		for (int i = 0; i < line.n; i++)
			if (line.v[i] == to) {
				found = line;
				return true;
			}
		return false;
	});
	return found;
}
static void skill_targets(State &s, Unit &u, int id, List &out) {
	const SkillCfg &d = SKILLCFG[id];
	int foe = 1 - u.side;
	Near list;
	switch (d.target) {
		case S_SELF:
			if (id == join_) {
				Unit *others[8];
				if (!flock_neighbours(s, u, others)) return;
			}
			if (id == assemble) {
				Unit *crew[5];
				int n = crew_of(s, u, crew);
				if (n < 3 || mech_spot(s, u, crew, n) < 0) return;
			}
			out.add(u.pos);
			break;
		case S_NEARENEMY:
			for (int i = 0; i < s.nunits; i++) {
				Unit &t = s.units[i];
				if (t.alive && t.side == foe && !t.bare_king() && units_dist(u, t) <= d.range) {
					out.add(u.pos);
					return;
				}
			}
			break;
		case S_NEARSCRAP:
			for (int i = 0; i < s.nscrap; i++)
				if (unit_dist(u, s.scrap_cell[i]) <= d.range) {
					out.add(u.pos);
					return;
				}
			break;
		case S_EMPTY: free_around(s, u, out); break;
		case S_ENEMY:
			near(s, u, foe, d.range, list);
			for (int i = 0; i < list.n; i++) {
				Unit &t = *list.v[i];
				if (t.bare_king() || (id == spore_burst && !t.infectable())) continue;
				out.add(closest_cell(u, t));
			}
			break;
		case S_ALLY:
			near(s, u, u.side, d.range, list);
			for (int i = 0; i < list.n; i++)
				if (!list.v[i]->bare_king() || list.v[i]->form == EGG) out.add(list.v[i]->pos);
			break;
		case S_HURT:
			near(s, u, u.side, d.range, list);
			for (int i = 0; i < list.n; i++)
				if (list.v[i]->hp < list.v[i]->max_hp) out.add(list.v[i]->pos);
			if (u.hp < u.max_hp) out.add(u.pos);
			break;
		case S_PART:
			near(s, u, u.side, d.range, list);
			for (int i = 0; i < list.n; i++) {
				Unit &t = *list.v[i];
				bool have = false;
				for (int k = 0; k < u.nparts; k++) have = have || u.parts[k].role == t.role;
				if (t.form == HERO && t.base != KING && !have) out.add(t.pos);
			}
			break;
		case S_LINE:
			each_line(s, u, d.range, [&](const Line &line) {
				for (int i = 0; i < line.n; i++) {
					const Unit *t = s.at(line.v[i]);
					if (t && t->side == foe && !t->bare_king()) {
						if (!out.has(line.v[i])) out.add(line.v[i]);
						break;
					}
				}
				return false;
			});
			break;
		case S_CLEAR:
			each_line(s, u, d.range, [&](const Line &line) {
				for (int i = 0; i < line.n; i++) {
					const Unit *t = s.at(line.v[i]);
					if (!t) continue;
					bool movable = t->base != KING && t->n == 1 && !is_rooted(*t);
					if (t->side == foe && !t->bare_king() && (id != magnet || movable) && !out.has(line.v[i])) out.add(line.v[i]);
					break;
				}
				return false;
			});
			break;
	}
}
struct Hits {
	Unit *u[8];
	int c[8], n = 0;
};
static Hits in_line(State &s, const Unit &u, int reach, int to) {
	Hits out;
	Line line = line_through(s, u, reach, to);
	for (int i = 0; i < line.n; i++) {
		Unit *t = s.at(line.v[i]);
		if (!t || t->side == u.side) continue;
		bool seen = false;
		for (int k = 0; k < out.n; k++) seen = seen || out.u[k] == t;
		if (!seen) {
			out.u[out.n] = t;
			out.c[out.n++] = line.v[i];
		}
	}
	return out;
}
static void push(State &s, const Unit &u, Unit &x) {
	if (x.base == KING || x.n > 1 || is_rooted(x)) return;
	int from = u.pos;
	auto far = [&](int c) { return (X(x.pos) - X(c)) * (X(x.pos) - X(c)) + (Y(x.pos) - Y(c)) * (Y(x.pos) - Y(c)); };
	for (int i = 0; i < u.n; i++)
		if (far(u.pos + u.ofs[i]) < far(from)) from = u.pos + u.ofs[i];
	auto sign = [](int v) { return (v > 0) - (v < 0); };
	int away = x.pos + D(sign(X(x.pos) - X(from)), sign(Y(x.pos) - Y(from)));
	if (s.free(away)) step_to(s, x, away, true);
}
static int random_card(State &s, int side) {
	auto &pool = POOL[s.pl[side].faction];
	return pool[roll(s, (int)pool.size())];
}
static Part part_from(const Unit &t) {
	Part p{t.role, (int8_t)(K.part_hp + t.evolved), (int8_t)(K.part_hp + t.evolved), 0};
	for (int i = 0; i < t.nslots; i++)
		if (CARDCFG[t.slots[i]].type == TRAP && t.slots[i] != royal_switch) {
			p.trap = (uint8_t)(t.slots[i] + 1);
			break;
		}
	return p;
}
static void remove(State &s, Unit &u) {
	clear_cells(s, u);
	u.alive = false;
}
static void spend_move(Unit &u) {
	if (u.extra) u.extra--;
	else u.acted = true;
	u.free_moves = std::min<uint8_t>(u.free_moves, u.extra + !u.acted);
}
static void grant_free_move(Unit &u) {
	if (u.acted) u.acted = false;
	else u.extra++;
	u.free_moves++;
}
static void use_skill(State &s, Unit &u, int id, int to) {
	const SkillCfg &d = SKILLCFG[id];
	int n = power(s, u, id), reach = d.range, foe = 1 - u.side, side = u.side;
	s.pl[u.side].ap -= (int16_t)d.ap;
	u.cd[id] = (uint8_t)every(u, id);
	if (uses_move(id)) spend_move(u);
	Unit *t = s.at(to);
	Near list;
	switch (id) {
		case triage: mend(*t, n); break;
		case railgun: {
			Hits h = in_line(s, u, reach, to);
			for (int i = 0, k = 0; i < h.n && k < 2 && u.side == side; i++) {
				if (h.u[i]->bare_king()) continue;
				k++;
				hit(s, *h.u[i], n, false, &u, h.c[i]);
			}
			break;
		}
		case stim:
			if (u.base != KING) u.hp--;
			u.next_bonus += (int16_t)n;
			grant_free_move(u);
			break;
		case fortify:
			add_shield(u, n);
			near(s, u, u.side, 1, list);
			for (int i = 0; i < list.n; i++) add_shield(*list.v[i], 1);
			break;
		case research: add_research(s, u.side, n); break;
		case synthesize:
			for (int i = 0; i < n; i++) give_card(s, u.side, random_card(s, u.side));
			break;
		case spawn_helling_: {
			spawn_helling(s, u.side, to);
			for (int i = 0; i < n - 1; i++) {
				List around;
				free_around(s, u, around);
				if (around.n) spawn_helling(s, u.side, around.v[roll(s, around.n)]);
			}
			break;
		}
		case spawn_husk: {
			Unit &h = add_piece(s, u.side, HELLING, to);
			h.form = HUSK;
			h.hp = h.max_hp = (int8_t)n;
			h.acted = h.fresh = true;
			break;
		}
		case spore_burst:
			near(s, *t, foe, 1, list);
			infect(s, *t, n, u.side);
			for (int i = 0; i < list.n; i++) infect(s, *list.v[i], n, u.side);
			break;
		case devour:
			if (!hit(s, *t, n, false, &u, to)) infect(s, *t, 1, u.side);
			mend(u, 1);
			break;
		case join_: {
			Unit *others[8];
			int k = flock_neighbours(s, u, others), cells[8], nc = 0;
			bool acted = false, fresh = false;
			for (int i = 0; i < k; i++) u.stunned = std::max(u.stunned, others[i]->stunned);
			for (int i = 0; i < u.n; i++) cells[nc++] = u.pos + u.ofs[i];
			for (int i = 0; i < k; i++) {
				for (int j = 0; j < others[i]->n; j++) cells[nc++] = others[i]->pos + others[i]->ofs[j];
				acted = acted || others[i]->acted;
				fresh = fresh || others[i]->fresh;
				u.free_moves = std::max(u.free_moves, others[i]->free_moves);
				remove(s, *others[i]);
			}
			u.infection = 0;
			u.n = (uint8_t)nc;
			for (int i = 0; i < nc; i++) {
				u.ofs[i] = (int16_t)(cells[i] - u.pos);
				s.grid[cells[i]] = (uint8_t)(s.slot_of(&u) + 1);
			}
			u.hp = u.max_hp = (int8_t)nc;
			u.acted = acted;
			u.fresh = fresh;
			if (acted) u.free_moves = 0;
			break;
		}
		case blessing:
			if (t->form == EGG) advance_egg(s, t);
			else {
				add_shield(*t, 1);
				t->next_bonus += (int16_t)n;
			}
			break;
		case flame_line:
		case fire_breath: {
			Hits h = in_line(s, u, reach, to);
			for (int i = 0; i < h.n && u.side == side; i++) hit(s, *h.u[i], n, false, &u, h.c[i]);
			break;
		}
		case claw_sweep:
			near(s, u, foe, 1, list);
			for (int i = 0; i < list.n && u.side == side; i++) hit(s, *list.v[i], n, false, &u, closest_cell(u, *list.v[i]));
			break;
		case roar:
			add_shield(u, n);
			near(s, u, foe, 1, list);
			for (int i = 0; i < list.n; i++) push(s, u, *list.v[i]);
			break;
		case dragon_fist:
			if (!hit(s, *t, n, false, &u, to)) push(s, u, *t);
			break;
		case salvage: {
			int want = std::min(n, K.mana_cap - s.pl[u.side].mana), got = 0;
			std::vector<std::pair<int, int>> piles;
			for (int i = 0; i < s.nscrap; i++)
				if (int x = unit_dist(u, s.scrap_cell[i]); x <= reach) piles.push_back({x, s.scrap_cell[i]});
			godot_sort(piles, [](const std::pair<int, int> &a, const std::pair<int, int> &b) { return a.first < b.first; });
			for (auto &p : piles)
				if (got < want) {
					int pile = take_scrap(s, p.second);
					if (got + pile > want) {
						add_scrap(s, p.second, got + pile - want);
						pile = want - got;
					}
					got += pile;
				}
			gain_mana(s, u.side, got);
			break;
		}
		case missiles: {
			int left = n;
			near(s, u, foe, reach, list);
			for (int i = 0; i < list.n; i++)
				if (left > 0 && u.side == side && !list.v[i]->bare_king()) {
					left--;
					hit(s, *list.v[i], 1, false, &u, closest_cell(u, *list.v[i]));
				}
			break;
		}
		case rocket_dash:
			if (u.form != MECH) {
				Line line = line_through(s, u, reach, to);
				if (line.v[0] != to) {
					int way = line.v[1] - line.v[0], stop = u.pos;
					for (int i = 0; i < reach; i++) {
						bool touches = false;
						for (int k = 0; k < u.n; k++) touches = touches || unit_dist(*t, stop + u.ofs[k]) <= 1;
						if (!stands_free(s, u, stop + way) || touches) break;
						stop += way;
					}
					if (stop != u.pos) step_to(s, u, stop);
				}
			}
			hit(s, *t, n, false, &u, to);
			break;
		case magnet: {
			Line line = line_through(s, u, reach, to);
			if (line.v[0] != to) step_to(s, *t, line.v[0], true);
			add_shield(u, n);
			break;
		}
		case assemble: {
			Unit *crew[5];
			int k = crew_of(s, u, crew), spot = mech_spot(s, u, crew, k);
			u.nparts = (uint8_t)k;
			for (int i = 0; i < k; i++) u.parts[i] = part_from(*crew[i]);
			for (int i = 0; i < k; i++) remove(s, *crew[i]);
			s.grid[u.pos] = 0;
			u.pos = (int16_t)spot;
			u.n = 4;
			u.ofs[0] = 0, u.ofs[1] = 1, u.ofs[2] = 32, u.ofs[3] = 33;
			u.form = MECH;
			u.kept_items = u.nitems, u.kept_slots = u.nslots;
			u.nitems = u.nslots = u.lost = 0;
			for (int i = 0; i < 4; i++) s.grid[u.pos + u.ofs[i]] = (uint8_t)(s.slot_of(&u) + 1);
			break;
		}
		case reconnect:
			u.parts[u.nparts++] = part_from(*t);
			u.lost &= (uint8_t)~(1 << t->role);
			remove(s, *t);
			break;
	}
}

static bool item_free(const Unit &u) {
	if (u.heroic()) return u.nitems < 2;
	return u.form == NORMAL && !u.nitems && !u.nslots;
}
static bool slot_free(const Unit &u) {
	if (u.heroic()) return u.nslots < 2;
	return u.form == NORMAL && !u.nitems && !u.nslots;
}
template <class F> static void each_tile(const State &s, F f) {
	for (int x = 0; x < 8; x++)
		for (int y = 0; y < 8; y++) f(cell(x, y));
	for (int i = 0; i < s.nadded; i++) each_cell(s.added[i][0], s.added[i][1], f);
}
static int recall_cell(State &s, const Unit &u) {
	Unit *k = king_of(s, u.side);
	int best = -1, least = 999;
	each_tile(s, [&](int c) {
		if (c == u.pos) return;
		int d = unit_dist(*k, c);
		if (u.n == 1 && d >= least) return;
		if (!stands_free(s, u, c)) return;
		for (int i = 1; i < u.n; i++) d = std::min(d, unit_dist(*k, c + u.ofs[i]));
		if (d < least) least = d, best = c;
	});
	return best;
}
static bool can_recall(State &s, const Unit &u) {
	bool found = false;
	each_tile(s, [&](int c) { found = found || (c != u.pos && stands_free(s, u, c)); });
	return found;
}
static bool in_reach(const State &s, const Unit &u, const CardCfg &d, int side) {
	if (!d.reach) return true;
	for (int i = 0; i < s.nunits; i++) {
		const Unit &t = s.units[i];
		if (!t.alive || t.side != side) continue;
		if (!((d.from_hero && t.form == HERO) || (d.from_king && t.base == KING) || (d.from_helling && t.form == FLOCK))) continue;
		if (units_dist(t, u) <= d.reach) return true;
	}
	return false;
}
static bool can_suffer(const Unit &u, int card) { return card == infest ? u.infectable() : u.base != KING; }
static bool useless(const Unit &u, int card) {
	switch (card) {
		case haste: return u.stunned || u.fresh || (is_rooted(u) && attack_pattern(u) == P_NONE);
		case overdrive: return u.stunned || u.fresh;
		case aegis: return u.shield >= SHIELD_LIMIT;
		case rune_ward: return u.bare_king();
		case recall_:
		case royal_switch: return is_rooted(u);
		case winged_boots: return is_rooted(u) || reaches(u, false);
		case jump_jets: return reaches(u, true);
		case iron_sword:
		case rune_might:
		case parasite_crown: return attack_pattern(u) == P_NONE;
		case vampire_fang: return attack_pattern(u) == P_NONE || u.max_hp < 2;
	}
	return false;
}
static bool fits(State &s, Unit &u, int target, int card, int side) {
	if (target == T_ENEMY) return u.side != side && can_suffer(u, card) && in_reach(s, u, CARDCFG[card], side);
	if (u.side != side || useless(u, card)) return false;
	bool king = u.base == KING;
	switch (target) {
		case T_HURT:
			for (int i = 0; i < u.nparts; i++)
				if (u.parts[i].hp < u.parts[i].max) return true;
			return u.hp < u.max_hp;
		case T_ACTED: return u.acted && u.form != EGG;
		case T_BODY: return !king;
		case T_HEROBODY: return u.form == HERO && !king && u.hp > 1;
		case T_RECALL: return !king && can_recall(s, u);
		case T_RUNE: return slot_free(u);
		case T_ITEM: return item_free(u);
		case T_ITEMBODY: return item_free(u) && !king;
		case T_ITEMSLIDER: return item_free(u) && (u.base == ROOK || u.base == BISHOP || u.base == QUEEN) && !u.item(longscope) && !is_rooted(u);
		case T_ITEMHERO: return item_free(u) && u.form == HERO;
		case T_TRAP:
			if (u.form == MECH) {
				if (card == royal_switch) return false;
				for (int i = 0; i < u.nparts; i++)
					if (!u.parts[i].trap) return true;
				return false;
			}
			return u.heroic() && u.nslots < 2 && !(card == royal_switch && (king || u.n > 1 || king_of(s, side)->form == DRAGON));
		case T_RITE: return u.form == NORMAL && room_for(s, u, HEROES[u.faction][u.base][CARDCFG[card].role].shape, side).ok;
		case T_EGG: return king && (u.form == NORMAL || u.form == HERO);
		case T_SCRAP: {
			for (int i = 0; i < u.n; i++)
				for (int d : ALL8)
					if (s.free(u.pos + u.ofs[i] + d)) return true;
			return false;
		}
		case T_REBUILD: return (u.form == MECH && u.lost) || (u.form == HERO && !king && !u.evolved);
		case T_COOLING: return u.cooling();
	}
	return false;
}
static int card_cost(int card, const Unit *u) {
	int c = CARDCFG[card].cost;
	return c >= 0 ? c : u ? RITE_COST[u->base] : 2;
}
template <class F> static void card_options(State &s, int card, F f) {
	int side = s.turn;
	Player &p = s.pl[side];
	const CardCfg &d = CARDCFG[card];
	if (p.ap < 1 || p.mana < card_cost(card, nullptr)) return;
	Action a;
	a.t = 2;
	a.what = (uint8_t)card;
	a.to = (int16_t)cell(0, 0);
	switch (d.target) {
		case T_NONE: f(a); break;
		case T_DEADHOST:
			if (p.nresp) f(a);
			break;
		case T_SECTION:
			if (!p.section(HOME)) {
				a.section = HOME;
				f(a);
				break;
			}
			if (p.faction == ELD)
				for (int i = 0; i < p.nsect; i++)
					if (p.level[i] < 2) {
						a.section = p.sect[i];
						f(a);
					}
			if (p.nsect < 3)
				for (int key : {LEFT, RIGHT, BACK}) {
					int x, y, h;
					section_rect(side, key, x, y, h);
					if (s.tile[cell(x, y)]) continue;
					a.section = (uint8_t)key;
					f(a);
				}
			break;
		case T_HOME:
			each_cell(side, HOME, [&](int c) {
				if (!s.free(c)) return;
				a.to = (int16_t)c;
				f(a);
			});
			break;
		default:
			for (int i = 0; i < s.nunits; i++) {
				Unit &u = s.units[i];
				if (!u.alive || p.mana < card_cost(card, &u) || !fits(s, u, d.target, card, side)) continue;
				a.to = u.pos;
				f(a);
			}
	}
}
static void return_hosts(State &s);
static void play_card(State &s, const Action &a) {
	int side = s.turn, card = a.what;
	Player &p = s.pl[side];
	const CardCfg &d = CARDCFG[card];
	bool aimed = d.target != T_NONE && d.target != T_SECTION && d.target != T_HOME && d.target != T_DEADHOST;
	Unit *u = aimed ? s.at(a.to) : nullptr;
	p.mana -= (int16_t)card_cost(card, u);
	p.ap--;
	for (int i = 0; i < p.nhand; i++)
		if (p.hand[i] == card) {
			for (int k = i; k + 1 < p.nhand; k++) p.hand[k] = p.hand[k + 1];
			p.nhand--;
			break;
		}
	if (p.ndiscard < 320) p.discard[p.ndiscard++] = (uint8_t)card;
	else warn_full("discard");
	switch (d.type) {
		case RITE: make_hero(s, *u, d.role); return;
		case ITEM:
			u->items[u->nitems++] = (uint8_t)card;
			if (card == plate_armor) refresh_hp(s, *u);
			return;
		case RUNE: u->slots[u->nslots++] = (uint8_t)card; return;
		case TRAP:
			if (u->form != MECH) u->slots[u->nslots++] = (uint8_t)card;
			else
				for (int i = 0; i < u->nparts; i++)
					if (!u->parts[i].trap) {
						u->parts[i].trap = (uint8_t)(card + 1);
						break;
					}
			return;
		case LAND: {
			int i = 0;
			while (i < p.nsect && p.sect[i] != a.section) i++;
			if (i == p.nsect) {
				p.sect[p.nsect] = a.section;
				p.level[p.nsect++] = 0;
				if (a.section != HOME) {
					s.added[s.nadded][0] = (uint8_t)side;
					s.added[s.nadded++][1] = a.section;
				}
			}
			p.level[i]++;
			each_cell(side, a.section, [&](int c) { s.tile[c] = (uint8_t)(1 | 2 | side << 2); });
			return;
		}
	}
	switch (card) {
		case mend_: mend(*u, K.mend_n); break;
		case haste: grant_free_move(*u); break;
		case aegis: add_shield(*u, K.aegis_n); break;
		case insight:
			for (int i = 0; i < K.insight_n; i++) draw(s, side);
			break;
		case war_cry: p.war_cry = true; break;
		case recall_: step_to(s, *u, recall_cell(s, *u)); break;
		case blueprints: add_research(s, side, K.blueprints_n); break;
		case overdrive:
			u->hp--;
			u->next_bonus += (int16_t)K.overdrive_n;
			grant_free_move(*u);
			break;
		case conscription: {
			Unit &x = add_piece(s, side, PAWN, a.to);
			x.has_moved = x.acted = x.fresh = true;
			break;
		}
		case infest: infect(s, *u, K.infest_n, side); break;
		case brood_surge:
			for (int i = 0; i < K.brood_n; i++) {
				List free;
				for (int k = 0; k < s.nunits; k++) {
					Unit &t = s.units[k];
					if (t.alive && t.side == side && t.form == HERO && t.base != KING && is_rooted(t)) free_around(s, t, free, true);
				}
				if (!free.n) each_cell(side, HOME, [&](int c) {
						if (s.free(c)) free.add(c);
					});
				if (free.n) spawn_helling(s, side, free.v[roll(s, free.n)]);
			}
			break;
		case dark_rebirth:
			for (int i = 0; i < p.nresp; i++) p.resp[i].turns = 1;
			return_hosts(s);
			break;
		case egg_wings:
		case egg_eye:
			u->form = EGG;
			u->egg_kind = card == egg_wings ? 1 : 2;
			u->timer = (int8_t)(card == egg_wings ? K.egg_wings_turns : K.egg_eye_turns);
			u->armor = (int8_t)K.egg_armor;
			u->role = NOROLE;
			break;
		case incubate:
			for (int i = 0; i < K.incubate_n; i++) advance_egg(s, king_of(s, side));
			draw(s, side);
			break;
		case wyrmfire: hit(s, *u, K.wyrmfire_n, false, nullptr, a.to); break;
		case scrap_drop:
			for (int i = 0; i < K.scrap_drop_n; i++) {
				List free;
				free_around(s, *u, free);
				add_scrap(s, free.v[roll(s, free.n)], 1);
			}
			break;
		case rebuild:
			if (u->form == HERO) {
				evolve(s, *u);
				break;
			}
			for (int role : PART_ORDER) {
				if (!(u->lost >> role & 1)) continue;
				u->lost &= (uint8_t)~(1 << role);
				u->parts[u->nparts++] = {(uint8_t)role, (int8_t)K.part_hp, (int8_t)K.part_hp, 0};
				break;
			}
			break;
		case overclock: memset(u->cd, 0, sizeof u->cd); break;
	}
}

static int random_free_cell(State &s, int key) {
	List free;
	each_cell(s.turn, key, [&](int c) {
		if (s.free(c) && scrap_at(s, c) < 0) free.add(c);
	});
	return free.n ? free.v[roll(s, free.n)] : -1;
}
static bool on_land(const State &s, const Unit &u, int side) {
	int want = 1 | 2 | side << 2;
	for (int i = 0; i < u.n; i++)
		if (s.tile[u.pos + u.ofs[i]] == want) return true;
	return false;
}
static int home_cell_near(const State &s, int x0, const Shape &shape) {
	static const int DX[9] = {0, -1, 1, -2, 2, -3, 3, -4, 4};
	int side = s.turn;
	for (int row = 0; row < 4; row++)
		for (int dx : DX) {
			int x = x0 + dx;
			if (x < 0 || x >= 8) continue;
			int c = cell(x, side == 0 ? row : 7 - row);
			for (int k = 0; k < shape.n; k++) {
				bool ok = true;
				for (int i = 0; i < shape.n; i++) ok = ok && s.free(c - shape.o[side][k] + shape.o[side][i]);
				if (ok) return c - shape.o[side][k];
			}
		}
	return -1;
}
static void return_hosts(State &s) {
	Player &p = s.pl[s.turn];
	int n = p.nresp;
	Respawn list[24];
	memcpy(list, p.resp, sizeof list);
	p.nresp = 0;
	for (int i = 0; i < n; i++) {
		Respawn r = list[i];
		int c = r.turns <= 1 ? home_cell_near(s, 4, HEROES[p.faction][r.base][r.role].shape) : -1;
		if (c < 0) {
			r.turns = (int8_t)std::max(1, r.turns - 1);
			p.resp[p.nresp++] = r;
			continue;
		}
		Unit &u = add_piece(s, s.turn, r.base, c);
		make_hero(s, u, r.role);
		u.lives = r.lives;
		u.has_moved = true;
	}
}
static void start_turn(State &s) {
	int me = s.turn;
	Player &p = s.pl[me];
	p.max_mana = (int16_t)std::min(K.mana_growth_cap, p.max_mana + 1);
	p.mana = (int16_t)std::min(K.mana_cap, p.max_mana + p.momentum);
	p.momentum = 0;
	p.ap = (int16_t)K.ap;
	for (int i = 0; i < s.nep;) {
		Unit *pawn = by_id(s, s.ep_id[i]);
		if (pawn && pawn->side != me) {
			i++;
			continue;
		}
		s.nep--;
		for (int k = i; k < s.nep; k++) s.ep_cell[k] = s.ep_cell[k + 1], s.ep_id[k] = s.ep_id[k + 1];
	}
	Unit *king = king_of(s, me);
	bool inspired = false;
	for (int i = 0; i < s.nunits; i++) {
		Unit &u = s.units[i];
		if (!u.alive || u.side != me) continue;
		u.acted = u.fresh = u.charge_used = false;
		u.guard_ready = true;
		u.shield = 0;
		for (int k = 0; k < SKILLS; k++) u.cd[k] = u.cd[k] ? u.cd[k] - 1 : 0;
		if (int ward = u.slot(rune_ward) + u.item(dragonscale)) add_shield(u, ward);
		if (u.form != HERO) continue;
		if (u.role == SUP) inspired = true;
		if (king && king->form == HERO && &u != king) {
			if (king->role == SUP) mend(u, 1);
			else if (king->role == TAN) add_shield(u, 1);
		}
	}
	if (inspired) gain_mana(s, me, 1);
	advance_egg(s, king);
	if (king && king->form == DRAGON && king->n == 1) grow(s, *king, DRAGON_SHAPE, me);
	if (p.nsect) switch (p.faction) {
			case IRON: add_research(s, me, p.nsect); break;
			case DRG:
				for (int i = 0; i < s.nunits; i++)
					if (s.units[i].alive && s.units[i].side == me && on_land(s, s.units[i], me)) mend(s.units[i], 1);
				break;
			case ELD:
				if (s.turn_number % K.land_wakes_every == 0)
					for (int i = 0; i < s.nunits; i++)
						if (s.units[i].alive && s.units[i].side != me && on_land(s, s.units[i], me)) infect(s, s.units[i], 1, me);
				for (int i = 0; i < p.nsect; i++)
					if (p.level[i] >= 2 || s.turn_number % K.land_wakes_every == 0)
						if (int c = random_free_cell(s, p.sect[i]); c >= 0) spawn_helling(s, me, c);
				break;
			case AET:
				for (int i = 0; i < p.nsect; i++)
					if (int c = random_free_cell(s, p.sect[i]); c >= 0) add_scrap(s, c, 1);
				break;
		}
	return_hosts(s);
	draw(s, me);
	if (king && king->form == HERO && king->role == ARC) draw(s, me);
}
static void end_turn(State &s) {
	for (int i = 0; i < s.nunits; i++) {
		Unit &u = s.units[i];
		if (!u.alive || u.side != s.turn) continue;
		if (u.stunned > 0) u.stunned--;
		u.extra = u.free_moves = 0;
	}
	s.pl[s.turn].war_cry = false;
	s.turn = (int8_t)(1 - s.turn);
	if (s.turn == 0 && ++s.turn_number > K.draw_turn) {
		s.draw_game = true;
		return;
	}
	start_turn(s);
}
static void apply(State &s, const Action &a) {
	switch (a.t) {
		case 0: {
			Unit &u = s.units[a.slot];
			if (u.free_moves) u.free_moves--;
			else s.pl[s.turn].ap--;
			spend_move(u);
			if (a.section) attack(s, u, a.to);
			else walk(s, u, a.to);
			break;
		}
		case 1: use_skill(s, s.units[a.slot], a.what, a.to); break;
		case 2: play_card(s, a); break;
		case 3: end_turn(s); break;
	}
}
static bool can_act(const State &s, const Unit &u) { return u.side == s.turn && !u.acted && !u.stunned && s.winner == -1; }
static bool can_move(const State &s, const Unit &u) { return can_act(s, u) && (s.pl[s.turn].ap > 0 || u.free_moves); }
static bool can_go_on(const State &s) {
	if (s.pl[s.turn].ap > 0) return true;
	for (int i = 0; i < s.nunits; i++)
		if (s.units[i].alive && s.units[i].free_moves && can_act(s, s.units[i])) return true;
	return false;
}
static void actions(State &s, std::vector<Action> &out) {
	out.clear();
	if (s.winner != -1 || s.draw_game || !can_go_on(s)) return;
	for (int i = 0; i < s.nunits; i++) {
		Unit &u = s.units[i];
		if (!u.alive || u.side != s.turn) continue;
		Action a;
		a.slot = (int16_t)i;
		if (can_move(s, u)) {
			List moves, attacks;
			options(s, u, &moves, &attacks);
			a.section = 1;
			for (int k = 0; k < attacks.n; k++) a.to = attacks.v[k], out.push_back(a);
			a.section = 0;
			for (int k = 0; k < moves.n; k++) a.to = moves.v[k], out.push_back(a);
		}
		SkillIds ids;
		skill_ids(u, ids);
		a.t = 1;
		for (int k = 0; k < ids.n; k++) {
			if (!ready(s, u, ids.v[k])) continue;
			List to;
			skill_targets(s, u, ids.v[k], to);
			a.what = ids.v[k];
			for (int j = 0; j < to.n; j++) a.to = to.v[j], out.push_back(a);
		}
	}
	uint64_t seen = 0;
	Player &p = s.pl[s.turn];
	for (int i = 0; i < p.nhand; i++) {
		if (seen >> p.hand[i] & 1) continue;
		seen |= 1ull << p.hand[i];
		card_options(s, p.hand[i], [&](const Action &a) { out.push_back(a); });
	}
}

static int WIDTH[3] = {1, 3, 6};
static const double NOISE[3] = {2.5, 0.25, 0.0};
static const int SAFETY[3] = {0, 3, 8};
static const double WORTH[7] = {1.0, 3.0, 3.0, 5.0, 9.0, 0.0, 1.1};
static const double KING_LOST = 500.0;

static double wealth(const Player &p) {
	double n = p.nhand * 0.5 + p.mana * 0.06 + p.momentum * 0.15 + p.tier * 3.0 + p.research * 0.35;
	for (int i = 0; i < p.nsect; i++) n += 1.2 + p.level[i] * 0.8;
	for (int i = 0; i < p.nresp; i++) n += WORTH[p.resp[i].base] * 0.6 + 1.0;
	return n;
}
static int advance(const Unit &u) { return u.side == 0 ? Y(u.pos) : 7 - Y(u.pos); }
static double worth(const Unit &u) {
	double v = WORTH[u.base];
	switch (u.form) {
		case THRALL: return v * 0.5;
		case FLOCK: return u.n * 1.1 + (u.n > 1 ? 0.5 : 0.0) + advance(u) * 0.05;
		case HUSK: return 1.0 + u.hp * 0.4;
		case HERO:
			v += 2.5 + u.hp * 0.7 + (u.evolved ? 0.8 : 0.0) + u.scrap * 0.4;
			if (u.base == KING) v += 5.0;
			else if (u.role == SUP) v += 0.6;
			break;
		case EGG: v = 4.0 + (6 - u.timer) * 1.5 + u.armor; break;
		case DRAGON:
		case DRAGONEYE: v = 16.0 + u.armor * 1.5; break;
		case MECH:
			v = 9.0;
			for (int i = 0; i < u.nparts; i++) v += 4.0 + u.parts[i].hp;
			break;
	}
	v += u.nitems * 1.3 + u.nslots * 0.9 + u.next_bonus * 0.3 + u.shield * 0.3;
	if (u.infection > 0) v -= v * 1.1 * pow((double)u.infection / infection_limit(u), 1.5) + 0.2;
	int steps = advance(u);
	if (u.base == PAWN) v += steps * 0.12 + (steps >= 5 ? 1.5 : 0.0);
	else if (u.base != KING && u.form != EGG && !is_rooted(u)) {
		v += std::min(steps, 4) * 0.14;
		if (steps == 0 && u.base != ROOK) v -= 0.3;
		int x = X(u.pos);
		if (x >= 2 && x <= 5 && steps >= 2) v += 0.2;
	}
	return v;
}
static bool square_covered(const State &s, const Unit &t, int at) {
	int back = -forward(t.side);
	for (int dx = -1; dx <= 1; dx += 2) {
		const Unit *p = s.at(at + D(dx, back));
		if (p && p->side == t.side && p != &t) return true;
	}
	for (int d : JUMPS) {
		const Unit *n = s.at(at + d);
		if (n && n->side == t.side && n != &t && n->base == KNIGHT && !is_rooted(*n)) return true;
	}
	for (int k = 0; k < 8; k++)
		for (int i = 1; i < 8; i++) {
			int c = at + ALL8[k] * i;
			if (!s.tile[c]) break;
			const Unit *u = s.at(c);
			if (!u) continue;
			if (u->side == t.side && u != &t && !is_rooted(*u))
				if (u->base == QUEEN || u->base == (k < 4 ? ROOK : BISHOP) || (i == 1 && u->base == KING)) return true;
			break;
		}
	return false;
}
struct Sight {
	uint64_t seen[16];
	int n;
	uint8_t victim[64];
};
static void look_around(State &s, const Unit &u, Sight &out) {
	memset(out.seen, 0, sizeof out.seen);
	out.n = 0;
	List attacks;
	s.seen = out.seen;
	options(s, u, nullptr, &attacks);
	s.seen = nullptr;
	for (int k = 0; k < attacks.n; k++) {
		Unit *list[8];
		int n = victims(s, u, attacks.v[k], list);
		for (int j = 0; j < n && out.n < 64; j++) out.victim[out.n++] = (uint8_t)s.slot_of(list[j]);
	}
}
typedef __m256i Wide;
static inline Wide differ(const void *a, const void *b, int at) {
	return _mm256_xor_si256(_mm256_loadu_si256((const Wide *)((const char *)a + at)), _mm256_loadu_si256((const Wide *)((const char *)b + at)));
}
static inline bool same_unit(const Unit &a, const Unit &b) {
	static_assert(sizeof(Unit) > 128 && sizeof(Unit) <= 160, "compared in five steps");
	Wide d = _mm256_or_si256(_mm256_or_si256(differ(&a, &b, 0), differ(&a, &b, 32)), _mm256_or_si256(differ(&a, &b, 64), differ(&a, &b, 96)));
	d = _mm256_or_si256(d, differ(&a, &b, (int)sizeof(Unit) - 32));
	return _mm256_testz_si256(d, d);
}
static inline bool same_attacker(const Unit &a, const Unit &b) {
	Wide d = differ(&a, &b, 0);
	return (_mm256_movemask_epi8(_mm256_cmpeq_epi8(d, _mm256_setzero_si256())) & 0xffffff) == 0xffffff;
}
static inline bool meet(const uint64_t *a, const uint64_t *b) {
	Wide any = _mm256_setzero_si256();
	for (int i = 0; i < 16; i += 4)
		any = _mm256_or_si256(any, _mm256_and_si256(_mm256_loadu_si256((const Wide *)(a + i)), _mm256_loadu_si256((const Wide *)(b + i))));
	return !_mm256_testz_si256(any, any);
}
struct Known {
	double value[UNITS];
	Sight sight[UNITS];
};
static double danger(State &s, int side, const double *value, const Sight *const *sight) {
	double hurt[UNITS], cheapest[UNITS], chances[UNITS];
	int hurt_at[UNITS], chance_at[UNITS], nh = 0, nc = 0;
	bool is_hurt[UNITS] = {}, is_chance[UNITS] = {};
	Side sides[2];
	look_at_side(s, 0, sides[0]);
	look_at_side(s, 1, sides[1]);
	int king_attackers = 0;
	Unit *king = nullptr;
	for (int i = 0; i < s.nunits; i++) {
		Unit &u = s.units[i];
		if (!u.alive) continue;
		if (u.base == KING && u.side == side) king = &u;
		if (u.stunned > 1 || u.form == EGG || !sight[i]->n) continue;
		int damage = damage_of(s, u, sides[u.side]);
		for (int j = 0; j < sight[i]->n; j++) {
			int id = sight[i]->victim[j];
			Unit &t = s.units[id];
			if (u.side == side) {
				double c;
				if (t.bare_king()) c = 2.0;
				else if (t.base != KING) c = std::max(is_chance[id] ? chances[id] : 0.0, value[id] * std::min(1.0, (double)damage / (t.hp + t.shield)));
				else continue;
				if (!is_chance[id]) is_chance[id] = true, chance_at[nc++] = id;
				chances[id] = c;
			} else if (t.bare_king())
				king_attackers++;
			else {
				int pool = t.hp + t.shield + t.armor;
				for (int p = 0; p < t.nparts; p++) pool += t.parts[p].hp;
				if (!is_hurt[id]) is_hurt[id] = true, hurt_at[nh++] = id, hurt[id] = 0.0, cheapest[id] = 99.0;
				hurt[id] = std::min(1.0, hurt[id] + (double)damage / pool);
				cheapest[id] = std::min(cheapest[id], value[i]);
			}
		}
	}
	double total = 0.0;
	if (king_attackers > 0 && king) {
		int saves = 0;
		Near list;
		near(s, *king, side, 2, list);
		for (int i = 0; i < list.n; i++) {
			Unit &g = *list.v[i];
			if (g.form == HERO && ((g.role == TAN && units_dist(g, *king) == 1) || g.slot(royal_switch))) saves++;
		}
		total += king_attackers > saves ? KING_LOST : 6.0;
	}
	double top[3] = {-INFINITY, -INFINITY, -INFINITY};
	for (int k = 0; k < nh; k++) {
		Unit &t = s.units[hurt_at[k]];
		double loss = value[hurt_at[k]] * hurt[hurt_at[k]];
		bool covered = false;
		for (int i = 0; i < t.n && !covered; i++) covered = square_covered(s, t, t.pos + t.ofs[i]);
		if (covered) loss = std::max(loss * 0.2, loss - cheapest[hurt_at[k]] * 0.7);
		for (int i = 0; i < 3; i++)
			if (loss > top[i]) std::swap(loss, top[i]);
	}
	static const double SHARE[3] = {0.7, 0.4, 0.2};
	for (int i = 0; i < std::min(3, nh); i++) total += top[i] * SHARE[i];
	double best[2] = {-INFINITY, -INFINITY};
	for (int k = 0; k < nc; k++) {
		double g = chances[chance_at[k]];
		for (int i = 0; i < 2; i++)
			if (g > best[i]) std::swap(g, best[i]);
	}
	for (int i = 0; i < std::min(2, nc); i++) total -= best[i] * 0.25;
	return total;
}
static double score(State &s, int side, const State *before = nullptr, const Known *known = nullptr, Known *keep = nullptr) {
	if (s.winner != -1) return s.winner == side ? 1000.0 : -1000.0;
	double total = wealth(s.pl[side]) - wealth(s.pl[1 - side]);
	double value[UNITS];
	const Sight *sight[UNITS];
	static thread_local Sight fresh[UNITS];
	uint64_t changed[16] = {};
	if (before && before->nadded != s.nadded) before = nullptr;
	if (before) {
		for (int i = 0; i < 1024; i += 32) {
			Wide equal = _mm256_cmpeq_epi8(_mm256_loadu_si256((const Wide *)(before->grid + i)), _mm256_loadu_si256((const Wide *)(s.grid + i)));
			changed[i >> 6] |= (uint64_t)(uint32_t)~_mm256_movemask_epi8(equal) << (i & 32);
		}
		auto mark = [&](int c) { changed[c >> 6] |= 1ull << (c & 63); };
		if (before->nep != s.nep || memcmp(before->ep_cell, s.ep_cell, s.nep * 2)) {
			for (int i = 0; i < before->nep; i++) mark(before->ep_cell[i]);
			for (int i = 0; i < s.nep; i++) mark(s.ep_cell[i]);
		}
		for (int i = 0; i < before->nunits; i++) {
			const Unit &u = s.units[i];
			if (u.side == before->units[i].side) continue;
			for (int k = 0; k < u.n; k++) mark(u.pos + u.ofs[k]);
		}
	}
	for (int i = 0; i < s.nunits; i++) {
		Unit &u = s.units[i];
		if (!u.alive) continue;
		const Unit *old = before && i < before->nunits ? &before->units[i] : nullptr;
		double v = value[i] = old && same_unit(*old, u) ? known->value[i] : worth(u);
		if (u.faction == AET && u.form == HERO && !u.evolved)
			for (int k = 0; k < s.nscrap; k++)
				if (unit_dist(u, s.scrap_cell[k]) <= 2) v += 0.35 * s.scrap_n[k];
		total += u.side == side ? v : -v;
		if (old && same_attacker(*old, u) && !meet(known->sight[i].seen, changed)) {
			sight[i] = &known->sight[i];
			continue;
		}
		Sight &found = keep ? keep->sight[i] : fresh[i];
		look_around(s, u, found);
		sight[i] = &found;
	}
	if (keep) {
		for (int i = 0; i < s.nunits; i++)
			if (s.units[i].alive) {
				keep->value[i] = value[i];
				if (sight[i] != &keep->sight[i]) keep->sight[i] = *sight[i];
			}
	}
	return total - danger(s, side, value, sight);
}

template <class T> struct Arena {
	std::vector<std::unique_ptr<T>> v;
	size_t used = 0;
	T &take() {
		if (used == v.size()) v.emplace_back(new T);
		return *v[used++];
	}
};
static thread_local Arena<State> arena;
static thread_local Arena<Known> knowledge;

static bool find_kill(State &s, int &budget, Action &first) {
	std::vector<Action> strikes;
	size_t mark = arena.used;
	State &c = arena.take();
	bool found = false;
	for (int i = 0; i < s.nunits && !found; i++) {
		Unit &u = s.units[i];
		if (!u.alive || !can_move(s, u)) continue;
		List attacks;
		options(s, u, nullptr, &attacks);
		for (int k = 0; k < attacks.n && !found; k++) {
			Action a;
			a.slot = (int16_t)i;
			a.to = attacks.v[k];
			a.section = 1;
			Unit *list[8];
			int n = victims(s, u, a.to, list);
			for (int j = 0; j < n; j++)
				if (list[j]->base == KING) {
					c.copy(s);
					apply(c, a);
					if (c.winner == s.turn) {
						first = a;
						found = true;
						break;
					}
				}
			strikes.push_back(a);
		}
	}
	bool more = s.pl[s.turn].ap >= 2;
	for (int i = 0; i < s.nunits && !more; i++) more = s.units[i].alive && s.units[i].free_moves;
	if (!found && more)
		for (auto &a : strikes) {
			if (--budget < 0) break;
			c.copy(s);
			apply(c, a);
			if (c.winner != -1) continue;
			Action next;
			if (find_kill(c, budget, next)) {
				first = a;
				found = true;
				break;
			}
		}
	arena.used = mark;
	return found;
}
static const int DOUBLE_STRIKE_TRIES = 300;
static bool strike_king(State &s, int slot, Action &first) {
	Unit &u = s.units[slot];
	if (!can_move(s, u)) return false;
	List attacks;
	options(s, u, nullptr, &attacks);
	size_t mark = arena.used;
	State &c = arena.take();
	bool found = false;
	for (int k = 0; k < attacks.n && !found; k++) {
		Unit *list[8];
		int n = victims(s, u, attacks.v[k], list);
		bool king = false;
		for (int j = 0; j < n; j++) king |= list[j]->base == KING;
		if (!king) continue;
		Action a;
		a.slot = (int16_t)slot;
		a.to = attacks.v[k];
		a.section = 1;
		c.copy(s);
		apply(c, a);
		if (c.winner == s.turn) first = a, found = true;
	}
	arena.used = mark;
	return found;
}
static bool strike_twice(State &s, int slot, int &budget, Action &first) {
	Unit &u = s.units[slot];
	size_t mark = arena.used;
	State *awake = &s;
	bool stim = !u.extra;
	if (stim) {
		SkillIds ids;
		skill_ids(u, ids);
		int id = -1;
		for (int k = 0; k < ids.n; k++)
			if (SKILL[ids.v[k]] == "stim") id = ids.v[k];
		if (id < 0 || !ready(s, u, id)) return false;
		first.t = 1;
		first.what = (uint8_t)id;
		first.section = 0;
		first.slot = (int16_t)slot;
		first.to = u.pos;
		awake = &arena.take();
		awake->copy(s);
		apply(*awake, first);
	}
	Unit &hero = awake->units[slot];
	Action last;
	bool found = strike_king(*awake, slot, last);
	if (found && !stim) first = last;
	if (!found && can_move(*awake, hero)) {
		List moves, attacks;
		options(*awake, hero, &moves, &attacks);
		State &c = arena.take();
		for (int k = 0; k < attacks.n + moves.n && !found; k++) {
			if (--budget < 0) break;
			Action a;
			a.slot = (int16_t)slot;
			a.section = k < attacks.n;
			a.to = k < attacks.n ? attacks.v[k] : moves.v[k - attacks.n];
			c.copy(*awake);
			apply(c, a);
			if (c.winner != -1 || !c.units[slot].alive || c.units[slot].side != s.turn) continue;
			found = strike_king(c, slot, last);
			if (found && !stim) first = a;
		}
	}
	arena.used = mark;
	return found;
}
static bool find_double_strike(State &s, int &budget, Action &first) {
	for (int i = 0; i < s.nunits; i++)
		if (s.units[i].alive && s.units[i].side == s.turn && strike_twice(s, i, budget, first)) return true;
	if (s.pl[s.turn].ap < 3) return false;
	size_t mark = arena.used;
	State &c = arena.take();
	bool found = false;
	for (int i = 0; i < s.nunits && !found && budget >= 0; i++) {
		Unit &u = s.units[i];
		if (!u.alive || !can_move(s, u)) continue;
		List attacks;
		options(s, u, nullptr, &attacks);
		for (int k = 0; k < attacks.n && !found; k++) {
			if (--budget < 0) break;
			Action a, next;
			a.slot = (int16_t)i;
			a.to = attacks.v[k];
			a.section = 1;
			c.copy(s);
			apply(c, a);
			if (c.winner != -1) continue;
			found = find_double_strike(c, budget, next);
			if (found) first = a;
		}
	}
	arena.used = mark;
	return found;
}
static bool enemy_can_kill(State &s) {
	if (s.winner != -1) return false;
	size_t mark = arena.used;
	State &c = arena.take();
	c.copy(s);
	end_turn(c);
	int budget = 150;
	Action a;
	bool can = find_kill(c, budget, a);
	if (!can) {
		budget = DOUBLE_STRIKE_TRIES;
		can = find_double_strike(c, budget, a);
	}
	arena.used = mark;
	return can;
}
static uint32_t godot_hash(uint64_t v) {
	v = (~v) + (v << 18);
	v = v ^ (v >> 31);
	v = v * 21;
	v = v ^ (v >> 11);
	v = v + (v << 6);
	v = v ^ (v >> 22);
	return (uint32_t)v;
}
static void copy_seen_by(const State &real, State &s, int side, int64_t salt) {
	s.copy(real);
	s.rng = ((real.rng ^ (salt * 7919)) & 0x7fffffff) | 1;
	for (int i = 0; i < s.nunits; i++) {
		Unit &u = s.units[i];
		if (!u.alive || u.side == side) continue;
		int n = 0;
		for (int k = 0; k < u.nslots; k++)
			if (CARDCFG[u.slots[k]].type != TRAP) u.slots[n++] = u.slots[k];
		u.nslots = (uint8_t)n;
		n = 0;
		for (int k = 0; k < u.kept_slots; k++)
			if (CARDCFG[u.slots[k]].type != TRAP) u.slots[n++] = u.slots[k];
		u.kept_slots = (uint8_t)n;
		for (int k = 0; k < u.nparts; k++) u.parts[k].trap = 0;
	}
	Player &foe = s.pl[1 - side];
	foe.nhand = 0;
	foe.ndeck = foe.ndiscard = 0;
	shuffle(s, s.pl[side].deck, s.pl[side].ndeck);
}

struct Plan {
	State *s;
	Action first;
	bool begun;
	double score;
	Known *known;
};
static Action choose(const State &real, int level, int64_t salt) {
	arena.used = knowledge.used = 0;
	int side = real.turn;
	State &start = arena.take();
	copy_seen_by(real, start, side, salt);
	int budget = 600;
	Action a;
	if (find_kill(start, budget, a)) return a;
	budget = DOUBLE_STRIKE_TRIES;
	if (level > 0 && find_double_strike(start, budget, a)) return a;
	int64_t seed = salt * 31 + real.turn_number * 7 + real.pl[side].ap;
	double loud = level == 0 ? DECKS[real.pl[side].style].easy_noise : NOISE[level];
	Known &all = knowledge.take();
	std::vector<Plan> open = {{&start, {}, false, score(start, side, nullptr, nullptr, &all), &all}}, done = open;
	struct Job {
		int plan;
		Action a;
		double score;
	};
	static thread_local std::vector<Job> jobs, single;
	single.clear();
	static thread_local std::vector<Action> list;
	while (!open.empty()) {
		jobs.clear();
		for (size_t p = 0; p < open.size(); p++) {
			actions(*open[p].s, list);
			for (auto &x : list) jobs.push_back({(int)p, x, 0.0});
		}
		size_t mark = arena.used;
		State &c = arena.take();
		for (size_t i = 0; i < jobs.size(); i++) {
			c.copy(*open[jobs[i].plan].s);
			apply(c, jobs[i].a);
			double noise = ((double)(godot_hash((uint64_t)(seed * 1009 + (int64_t)i)) % 1000) / 1000.0 - 0.5) * loud;
			double now = score(c, side, open[jobs[i].plan].s, open[jobs[i].plan].known);
#ifdef VERIFY
			if (now != score(c, side)) fprintf(stderr, "the shortcut is wrong\n"), exit(3);
#endif
			jobs[i].score = now + noise;
		}
		arena.used = mark;
		std::vector<Plan> next;
		godot_sort(jobs, [](const Job &x, const Job &y) { return x.score > y.score; });
		if (single.empty()) single = jobs;
		double last = INFINITY;
		for (auto &j : jobs) {
			if ((int)next.size() >= WIDTH[level]) break;
			if (std::fabs(j.score - last) <= 0.0001) continue;
			State &n = arena.take();
			n.copy(*open[j.plan].s);
			apply(n, j.a);
			Known &k = knowledge.take();
			if (n.winner == -1 && can_go_on(n)) score(n, side, open[j.plan].s, open[j.plan].known, &k);
			next.push_back({&n, open[j.plan].begun ? open[j.plan].first : j.a, true, j.score, &k});
			last = j.score;
		}
		open = next;
		done.insert(done.end(), open.begin(), open.end());
	}
	godot_sort(done, [](const Plan &x, const Plan &y) { return x.score > y.score; });
	const Plan *best = &done[0];
	double best_score = -INFINITY;
	bool safe = SAFETY[level] == 0;
	for (int i = 0; i < std::min((int)done.size(), std::max(1, SAFETY[level])); i++) {
		if (done[i].score <= best_score) break;
		bool lost = SAFETY[level] > 0 && enemy_can_kill(*done[i].s);
		double value = done[i].score - (lost ? KING_LOST * 0.5 : 0.0);
		if (value > best_score) best_score = value, best = &done[i], safe = !lost;
	}
	if (!safe) {
		State &c = arena.take(), &d = arena.take();
		for (auto &j : single) {
			c.copy(start);
			apply(c, j.a);
			if (!enemy_can_kill(c)) return j.a;
		}
		std::vector<Action> known;
		actions(start, known);
		for (auto &j : single) {
			c.copy(start);
			apply(c, j.a);
			actions(c, list);
			for (auto &x : list) {
				if (std::any_of(known.begin(), known.end(), [&](const Action &y) { return x.t == y.t && x.what == y.what && x.section == y.section && x.slot == y.slot && x.to == y.to; })) continue;
				d.copy(c);
				apply(d, x);
				if (!enemy_can_kill(d)) return j.a;
			}
		}
	}
	if (best->begun) return best->first;
	Action end;
	end.t = 3;
	return end;
}

static void new_match(State &s, const Deck &a, const Deck &b, int64_t seed) {
	memset((void *)&s, 0, offsetof(State, units));
	static const int RANK[8] = {ROOK, KNIGHT, BISHOP, QUEEN, KING, BISHOP, KNIGHT, ROOK};
	s.next_id = s.turn_number = 1;
	s.winner = -1;
	s.pl[0].faction = (uint8_t)a.faction;
	s.pl[1].faction = (uint8_t)b.faction;
	for (int x = 0; x < 8; x++)
		for (int y = 0; y < 8; y++) s.tile[cell(x, y)] = 1;
	s.rng = (seed & 0x7fffffff) | 1;
	for (int x = 0; x < 8; x++) {
		add_piece(s, 0, RANK[x], cell(x, 0));
		add_piece(s, 0, PAWN, cell(x, 1));
		add_piece(s, 1, PAWN, cell(x, 6));
		add_piece(s, 1, RANK[x], cell(x, 7));
	}
	for (int side = 0; side < 2; side++) {
		Player &p = s.pl[side];
		p.ap = 3;
		const Deck &d = side ? b : a;
		p.style = (uint8_t)(&d - &DECKS[0]);
		p.ndeck = (int16_t)d.cards.size();
		memcpy(p.deck, d.cards.data(), d.cards.size());
		shuffle(s, p.deck, p.ndeck);
		for (int i = 0; i < K.hand_start + side; i++) draw(s, side);
	}
	s.pl[0].max_mana = s.pl[0].mana = 1;
	s.pl[0].ap = (int16_t)K.first_ap;
}
static void tidy(State &s) {
	int n = 0;
	uint8_t to[UNITS + 1] = {};
	for (int i = 0; i < s.nunits; i++)
		if (s.units[i].alive) {
			to[i + 1] = (uint8_t)(n + 1);
			if (i != n) s.units[n] = s.units[i];
			n++;
		}
	if (n == s.nunits) return;
	s.nunits = n;
	for (auto &g : s.grid) g = to[g];
}

static std::vector<std::pair<int, int>> pairings() {
	std::vector<std::pair<int, int>> out;
	for (int i = 0; i < (int)DECKS.size(); i++)
		for (int j = 0; j < (int)DECKS.size(); j++)
			if (i != j) out.push_back({i, j});
	return out;
}

static std::string show(const State &s, const Action &a) {
	char b[96];
	int x = X(a.to), y = Y(a.to);
	if (a.t == 0) snprintf(b, sizeof b, "%s %d %d %d", a.section ? "h" : "m", s.units[a.slot].id, x, y);
	else if (a.t == 1) snprintf(b, sizeof b, "s %d %s %d %d", s.units[a.slot].id, SKILL[a.what].c_str(), x, y);
	else if (a.t == 2) snprintf(b, sizeof b, "c %s %d %d %s", CARD[a.what].c_str(), x, y, CARDCFG[a.what].target == T_SECTION ? SECTION[a.section].c_str() : "-");
	else return "e";
	return b;
}
static std::string cards_text(const uint8_t *v, int n) {
	std::string out;
	for (int i = 0; i < n; i++) out += (i ? "," : "") + CARD[v[i]];
	return out;
}
static std::string show(State &s) {
	std::ostringstream o;
	o << "T" << (int)s.turn << " " << s.turn_number << " " << (int)s.winner << " " << s.next_id << " " << s.rng;
	for (auto &p : s.pl) {
		o << "|P" << p.ap << " " << p.mana << " " << p.max_mana << " " << p.momentum << " " << p.research << " " << (int)p.tier << " " << p.dragon_eye << p.war_cry
		  << " h" << cards_text(p.hand, p.nhand) << " d" << cards_text(p.deck, p.ndeck) << " x" << cards_text(p.discard, p.ndiscard) << " r";
		for (int i = 0; i < p.nresp; i++) o << BASE[p.resp[i].base] << ROLE[p.resp[i].role] << (int)p.resp[i].lives << (int)p.resp[i].turns << ",";
		o << " l";
		for (int i = 0; i < p.nsect; i++) o << SECTION[p.sect[i]] << (int)p.level[i] << ",";
	}
	for (int i = 0; i < s.nunits; i++) {
		Unit &u = s.units[i];
		if (!u.alive) continue;
		o << "|U" << u.id << " " << (int)u.side << " " << BASE[u.base] << " " << FORM[u.form] << " " << ROLE[u.role] << " " << X(u.pos) << "," << Y(u.pos) << " ";
		for (int k = 0; k < u.n; k++) {
			int c = cell(0, 0) + u.ofs[k];
			o << X(c) << ":" << Y(c) << ",";
		}
		o << " " << (int)u.hp << "/" << (int)u.max_hp << " " << (int)u.armor << " " << (int)u.shield << " " << u.next_bonus << " " << (int)u.infection << " " << (int)u.stunned << " "
		  << u.has_moved << u.acted << u.fresh << u.guard_ready << u.charge_used << u.evolved << (int)u.extra << (int)u.free_moves << " c";
		for (int k = 0; k < SKILLS; k++)
			if (u.cd[k]) o << SKILL[k] << (int)u.cd[k] << ",";
		o << " i" << cards_text(u.items, u.nitems) << " s" << cards_text(u.slots, u.nslots) << " h";
		for (int k = 0; k < u.nhitters; k++) o << u.hitters[k] << ",";
		o << " " << u.scrap << " " << (int)u.lives << " " << (int)u.timer << " p";
		for (int k = 0; k < u.nparts; k++)
			o << ROLE[u.parts[k].role] << (int)u.parts[k].hp << "/" << (int)u.parts[k].max << (u.parts[k].trap ? CARD[u.parts[k].trap - 1] : "") << ",";
		int lost = 0;
		for (int k = u.lost; k; k >>= 1) lost += k & 1;
		o << " k" << lost << " " << u.kept_items + u.kept_slots;
	}
	o << "|S";
	for (int i = 0; i < s.nscrap; i++) o << X(s.scrap_cell[i]) << ":" << Y(s.scrap_cell[i]) << "=" << s.scrap_n[i] << ",";
	return o.str();
}

static void load(const char *path) {
	std::ifstream f(path);
	if (!f) {
		fprintf(stderr, "no config %s\n", path);
		exit(2);
	}
	std::map<std::string, int *> numbers;
#define N(name, value) numbers[#name] = &K.name;
	NUMBERS(N)
#undef N
	std::string line;
	while (std::getline(f, line)) {
		if (!line.empty() && line.back() == '\r') line.pop_back();
		std::vector<std::string> w;
		std::stringstream ss(line);
		for (std::string x; std::getline(ss, x, '\t');) w.push_back(x);
		if (w.empty()) continue;
		auto num = [&](int i) { return atoi(w[i].c_str()); };
		if (w[0] == "number") {
			if (!numbers.count(w[1])) {
				fprintf(stderr, "unknown number %s\n", w[1].c_str());
				exit(2);
			}
			*numbers[w[1]] = num(2);
		} else if (w[0] == "rite")
			RITE_COST[find(BASE, w[1])] = num(2);
		else if (w[0] == "card")
			CARDCFG[find(CARD, w[1])] = {find(TYPE, w[2]), num(3), find(TARGET, w[4]), w[5] == "-" ? -1 : find(FACTION, w[5]), w[6] == "-" ? 0 : find(ROLE, w[6]),
				num(7), w[8].find("hero") != std::string::npos, w[8].find("king") != std::string::npos, w[8].find("helling") != std::string::npos};
		else if (w[0] == "skill")
			SKILLCFG[find(SKILL, w[1])] = {num(2), num(3), find(AIM, w[4]), num(5), num(6)};
		else if (w[0] == "hero") {
			HeroCfg &h = HEROES[find(FACTION, w[1])][find(BASE, w[2])][find(ROLE, w[3])];
			h.hp = num(4);
			h.damage = num(5);
			h.move = find(PATTERN, w[6]);
			h.skill = find(SKILL, w[8]);
			std::string a = w[7];
			h.same = a == "as_move" || a == w[6];
			h.ranged = a.size() > 5 && a.substr(a.size() - 5) == "_shot";
			if (h.ranged && a != "pawn_shot") a = a.substr(0, a.size() - 5);
			h.attack = a == "as_move" ? h.move : find(PATTERN, a);
			std::stringstream sq(w[9]);
			h.shape.n = 0;
			for (int x, y; sq >> x >> y; h.shape.n++)
				for (int side = 0; side < 2; side++) h.shape.o[side][h.shape.n] = (int16_t)(D(x, y) * forward(side));
		} else if (w[0] == "deck") {
			Deck d;
			d.name = w[2];
			d.faction = find(FACTION, w[1]);
			d.easy_noise = atof(w[4].c_str());
			std::stringstream cs(w[3]);
			for (std::string c; cs >> c;) d.cards.push_back((uint8_t)find(CARD, c));
			DECKS.push_back(d);
		}
	}
	const int dragon[4][2] = {{0, 0}, {1, 0}, {0, -1}, {1, -1}};
	DRAGON_SHAPE.n = 4;
	for (int i = 0; i < 4; i++)
		for (int side = 0; side < 2; side++) DRAGON_SHAPE.o[side][i] = (int16_t)(D(dragon[i][0], dragon[i][1]) * forward(side));
	for (int f2 = 0; f2 < 4; f2++)
		for (int c = 0; c < CARDS; c++)
			if (CARDCFG[c].type <= RUNE && (CARDCFG[c].faction == -1 || CARDCFG[c].faction == f2)) POOL[f2].push_back(c);
}

int main(int argc, char **argv) {
	if (argc < 6) return 2;
#ifdef _WIN32
	SetPriorityClass(GetCurrentProcess(), 0x4000);
#endif
	load(argv[1]);
	std::string mode = argv[2];
	auto pairs = pairings();
	int64_t seed = atoll(argv[4]);
	if (mode == "play") {
		int games = atoi(argv[3]), level = atoi(argv[5]), threads = argc > 6 ? atoi(argv[6]) : 1, only = argc > 7 ? atoi(argv[7]) : -1;
		struct Sum {
			int won[2] = {}, drawn = 0;
			int64_t turns = 0;
		};
		std::vector<Sum> sums(pairs.size());
		std::vector<std::pair<int, int>> todo;
		for (int g = 0; g < games; g++)
			for (int p = 0; p < (int)pairs.size(); p++)
				if (only < 0 || pairs[p].first == only || pairs[p].second == only) todo.push_back({p, g});
		std::atomic<size_t> next{0};
		std::mutex lock;
		std::vector<std::thread> workers;
		for (int t = 0; t < threads; t++)
			workers.emplace_back([&] {
				auto s = std::make_unique<State>();
				for (size_t i; (i = next++) < todo.size();) {
					auto [p, g] = todo[i];
					int64_t n = (int64_t)g * (int64_t)pairs.size() + p;
					new_match(*s, DECKS[pairs[p].first], DECKS[pairs[p].second], seed + n * 101);
					while (s->winner == -1 && !s->draw_game) {
						apply(*s, choose(*s, level, seed + n + 1));
						tidy(*s);
					}
					std::lock_guard<std::mutex> hold(lock);
					if (s->winner == -1) sums[p].drawn++;
					else sums[p].won[s->winner]++;
					sums[p].turns += s->turn_number;
				}
			});
		for (auto &w : workers) w.join();
		for (size_t p = 0; p < pairs.size(); p++)
			if (sums[p].won[0] + sums[p].won[1] + sums[p].drawn)
				printf("%d %d %d %d %d %lld\n", pairs[p].first, pairs[p].second, sums[p].won[0], sums[p].won[1], sums[p].drawn, (long long)sums[p].turns);
		if (overflow) fprintf(stderr, "a list was full %d times: %s\n", (int)overflow, full.load());
		return 0;
	}
	int p = atoi(argv[3]), n = atoi(argv[5]);
	bool wild = mode == "wild";
	auto s = std::make_unique<State>();
	new_match(*s, DECKS[pairs[p].first], DECKS[pairs[p].second], seed);
	printf("%s\t%s\t%s\t%s\t%lld\t%d\n", FACTION[DECKS[pairs[p].first].faction].c_str(), FACTION[DECKS[pairs[p].second].faction].c_str(),
		DECKS[pairs[p].first].name.c_str(), DECKS[pairs[p].second].name.c_str(), (long long)seed, wild ? -1 : n);
	std::vector<Action> list;
	uint64_t dice = (uint64_t)seed * 0x9E3779B97F4A7C15ull | 1;
	auto toss = [&](int k) {
		dice ^= dice << 13, dice ^= dice >> 7, dice ^= dice << 17;
		return (int)(dice % (uint64_t)k);
	};
	for (int step = 0; s->winner == -1 && !s->draw_game && (!wild || step < n); step++) {
		actions(*s, list);
		Action a;
		a.t = 3;
		if (!wild) a = choose(*s, n, seed + 1);
		else if (!list.empty() && toss(12)) {
			for (int tries = 0; tries < 6; tries++) {
				a = list[toss((int)list.size())];
				if (a.t || !toss(3)) break;
			}
			auto c = std::make_unique<State>();
			c->copy(*s);
			apply(*c, a);
			if (c->winner != -1 && toss(8)) a.t = 3;
		}
		std::string said = show(*s, a), all;
		for (auto &x : list) all += show(*s, x) + ";";
		double before = score(*s, s->turn);
		apply(*s, a);
		tidy(*s);
		printf("%s\t%.6f\t%s\t%s\n", said.c_str(), before, all.c_str(), show(*s).c_str());
	}
	return 0;
}
