class_name Rules
extends RefCounted
## Pure formulas: same inputs, same answer, no state changed. Each names the JS it came from.

const FROM_LEARN := {&"hot": true, &"ground": true, &"trap": true, &"song": true}   # combat.js:29


## JS Math.round (halves go up, also for negatives), so results match the web game exactly.
static func js_round(x: float) -> int:
	return int(floor(x + 0.5))


## state.js lvAt: a value that grows each level past `from`.
static func lv_at(arr: PackedFloat64Array, from: int, lv: int) -> float:
	if arr.is_empty():
		return 0.0
	return arr[0] + arr[1] * maxf(0.0, lv - from)


## combat.js:30 abVal: hits, heals and a snare's ticks grow from level 0; ground, traps, songs and HoTs from the learn level.
static func ab_val(a: AbilityDef, key: StringName, lv: int) -> float:
	var arr: PackedFloat64Array
	match key:
		&"damage": arr = a.damage
		&"heal": arr = a.heal
		_: arr = PackedFloat64Array(a.params.get(String(key), []))
	if arr.is_empty():
		return 0.0
	var from_zero := (key == &"damage" or key == &"heal" or key == &"dot") and not FROM_LEARN.has(a.kind.id)
	return lv_at(arr, 0 if from_zero else a.level, lv)


## state.js at(): every timer and extra grows from the learn level (durations, a fork's numbers).
static func at(a: AbilityDef, arr: PackedFloat64Array, lv: int) -> float:
	return lv_at(arr, a.level, lv)


const HP_PER_STA := 3.0              # items.js STATS
const MP_PER_WIS := 5.0
const MELEE_PER_STR := 0.02
const SPELL_PER_INT := 0.03
const CRIT_PER_DEX := 0.005
const REGEN_PER_WIS := 0.03
# state.js BUFFX: what the self buffs do.
const BARK_TAKE := 0.75              # Barkskin: the share of a hit you still take
const WARD_HP := 1.1                 # Spirit Ward: health and armour
const WARD_AC := 8.0
const SPRINT_X := 1.5
const HIDE_X := 0.7                  # sneaking is slower


## state.js maxHP: the class's own plus stamina from gear.
static func max_hp(c: ClassDef, lv: int, sta := 0.0, x := 1.0) -> float:
	return js_round((c.hp[0] + c.hp[1] * lv + sta * HP_PER_STA) * x)


static func max_mp(c: ClassDef, lv: int, wis := 0.0) -> float:
	if not c.has_mana:
		return 0.0
	return js_round(c.mana[0] + c.mana[1] * lv + wis * MP_PER_WIS)


## How much bigger a class's bare mana bar is than at level 1.
static func mana_growth(c: ClassDef, lv: int) -> float:
	return (c.mana[0] + c.mana[1] * lv) / (c.mana[0] + c.mana[1])


## state.js manaCost: an ability's level-1 cost, growing at half the pace the mana bar does.
static func mana_cost(t: RulesTuning, c: ClassDef, a: AbilityDef, lv: int) -> float:
	if a.mana <= 0.0 or not c.has_mana:
		return a.mana
	return js_round(a.mana * (1.0 + t.mana_grow * (mana_growth(c, lv) - 1.0)))


## state.js fightRegen x wisRegen: mana back per second in a fight.
static func fight_regen(t: RulesTuning, p: PlayerModel) -> float:
	if not p.cls.has_mana:
		return 0.0
	return float(t.mana_regen.base) * pow(mana_growth(p.cls, p.lvl), float(t.mana_regen.grow)) * (1.0 + p.stat(&"wisdom") * REGEN_PER_WIS)


## state.js meleeMult and spellMult: strength for weapon skills and bow shots, intelligence for spells.
static func power(p: PlayerModel, a: AbilityDef) -> float:
	return melee_power(p) if a.melee or a.params.has("bow") else spell_power(p)


static func melee_power(p: PlayerModel) -> float:
	return 1.0 + p.stat(&"strength") * MELEE_PER_STR


static func spell_power(p: PlayerModel) -> float:
	return (1.0 + p.stat(&"intelligence") * SPELL_PER_INT * float(p.cls.params.get("intX", 1.0))) * float(p.cls.params.get("spellX", 1.0))


## state.js pSpeed: walking, riding, sneaking or sprinting, px a second.
static func run_speed(t: RulesTuning, p: PlayerModel) -> float:
	return t.player_speed * (Mounts.speed() if p.riding else 1.0) * (HIDE_X if p.hidden() else 1.0) * (SPRINT_X if p.buff(&"sprint") > 0.0 else 1.0)


## A number an ability keeps in `params` as [base, per level], grown from the learn level (state.js at(arr, a)).
static func extra(a: AbilityDef, key: String, lv: int) -> float:
	return lv_at(PackedFloat64Array(a.params.get(key, [])), a.level, lv)


## Seconds a stun, root, snare or DoT lasts on this monster.
static func secs_on(a: AbilityDef, p: PlayerModel, m: MobModel) -> float:
	return at(a, a.duration, p.lvl) * dur_x(m.lv - p.lvl)


## state.js critChance: the class's own base plus dexterity from gear.
static func crit_chance(p: PlayerModel) -> float:
	return p.cls.crit_chance + p.stat(&"dexterity") * CRIT_PER_DEX


## combat.js:720 resistAt: d = monster level minus yours.
static func resist_at(d: int) -> float:
	return clampf(0.05 + (d * 0.10 if d > 0 else d * 0.015), 0.02, 0.9)


## combat.js:723 durX: stuns, snares and DoTs last longer on lower monsters.
static func dur_x(d: int) -> float:
	return clampf(1.0 - 0.15 * d, 0.25, 1.5)


## combat.js:150 xpEven.
static func xp_even(t: RulesTuning, lv: int) -> float:
	return js_round(t.xp_kill.base * pow(t.xp_kill.grow, lv - 1))


## combat.js:153 toughness: (health with armour x damage) against a standard mob, square-rooted, capped.
static func toughness(t: RulesTuning, d: MonsterDef, lv: int) -> float:
	if d.rank != MonsterDef.Rank.NORMAL:
		return 1.0
	var s := t.std_mob
	var ehp: float = (d.hp + d.hp_per_level * lv) / (1.0 - d.armor) / (s.hp + s.hpl * lv)
	var hit: float = (d.damage + d.damage_per_level * lv) / (s.dmg + s.dmgl * lv) / float(d.params.get("atkX", 1.0))   # atkX: a slow biter (the crypt bats)
	return clampf(sqrt(ehp * hit), t.tough_range.x, t.tough_range.y)


## combat.js:159 xpFor: higher monsters pay more, lower less; named and rares 3x, bosses 6x. Not rounded.
static func xp_for(t: RulesTuning, lv: int, d: MonsterDef, player_lv: int) -> float:
	if not d.gives_xp:
		return 0.0
	var mult := clampf(1.0 + 0.2 * (lv - player_lv), 0.1, 1.6)
	var rank_x := 6.0 if d.rank == MonsterDef.Rank.BOSS else 3.0 if d.rank != MonsterDef.Rank.NORMAL else 1.0
	return xp_even(t, lv) * toughness(t, d, lv) * mult * rank_x


## combat.js:163 xpPay: rounded once, never under 1 for a kill that pays at all. area: the area name ("crossroads").
static func xp_pay(t: RulesTuning, lv: int, d: MonsterDef, player_lv: int, area: String, share: float = 1.0) -> int:
	var v := xp_for(t, lv, d, player_lv) * float(t.area_xp.get(area, 1.0)) * share
	return maxi(1, js_round(v)) if v > 0.0 else 0


## combat.js:85 noticeRange: higher monsters see a bit further, lower ones a bit less, times the zone's knob.
static func notice_range(t: RulesTuning, m: MobModel, player_lv: int, zone: String) -> float:
	var own := IdleWays.notice(m)                    # lying in wait, or lost in a chant
	if own > 0.0:
		return own
	var a := t.aggro
	var k := minf(a.cap, maxf(a.floor, 1.0 + a.step * (m.lv - player_lv)))
	return m.def.aggro * k * float(a.zone.get(zone, 1.0))


## combat.js:54 respawnTime: 2 minutes, 5 for named, rares and bosses.
static func respawn_time(m: MobModel) -> float:
	return 120.0 if m.def.rank == MonsterDef.Rank.NORMAL else 300.0


## The kill's coin (combat.js:501 killCoin), rolled by the caller's dice.
static func kill_coin(t: RulesTuning, rng: GameRng, lv: int) -> int:
	return int(floor((rng.rr(0, 3) + lv) * float(t.loot.coin)))
