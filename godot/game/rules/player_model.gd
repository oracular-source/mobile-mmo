class_name PlayerModel
extends Actor
## One player character. The class is a field (not a global, review-rules.md A): many players can live in one process,
## and switching class is swapping cls and rebuilding the abilities.

var cls: ClassDef
var abilities: Dictionary = {}       # id -> AbilityDef as it is now (forks laid on top; the base record never changes)
var loadout: Array[StringName] = []  # the 8 buttons; slot 0 is the main attack
var fork_pick: Dictionary = {}       # fork level -> "a" / "b"
var lvl: int = 1
var xp: int = 0
var xp_frozen: bool = false          # the sim's fights: XP is counted but never levels you mid-fight (sim.js resetPlayer)
var hp: float = 1.0
var mp: float = 0.0
var dead: bool = false
var dead_at: float = 0.0
var sit: bool = false
var buffs: Dictionary = {}           # buff id -> seconds left
var stance_x: float = 0.0            # Iron Stance's share (fork), 0 = the default
var stance_hit: float = 0.0
var ls_used: bool = false            # Last Stand spent this fight
var cds: Dictionary = {}             # ability id -> seconds left
var gcd: float = 0.0                 # the skills' shared wait (skills only; the main attack has its own clock)
var swing_t: float = 0.0             # seconds to the next main-attack swing
var auto_attack: bool = false
var pose_ability: StringName          # which ability the swing or cast pose belongs to (the screen picks its pictures)
var cast: Dictionary = {}            # a cast bar: {a, target, time}; empty = not casting
var queued: Dictionary = {}          # a tapped skill waiting for the wait to end: {a, until}
var target_id: int = -1
var goal: Vector2 = Vector2.INF      # where a move order walks to; INF = standing
var steer: Vector2 = Vector2.ZERO    # a held joystick/key direction; ZERO = none
var stuck_t: float = 0.0
var stun_t: float = 0.0
var slow_t: float = 0.0              # slowed by a boss for this long, walking at slow_x of full speed
var slow_x: float = 1.0
var arriving: bool = false
var arrive_t: float = 0.0
var at_exit: int = -1                # the way out you stand on (travel.gd), so it asks once per step onto it
var at_summon: int = -1              # the summon spot you stand at (summon.gd), so it offers once per approach
var exit_guard: int = -1             # the way out you just came by, asleep for a moment
var exit_guard_t: float = 0.0
var exit_tap: int = -1               # a hole you tapped: you step in when you get there
var rim_t: float = 0.0               # seconds pushing at a hole's edge
var souls: Array[Dictionary] = []    # {area, x, y, xp, born}: XP left where you fell (combat.js soulDrop)
var soul_told: bool = false          # the one-time "you lost your soul" tip has been shown
var death: Dictionary = {}           # the last "died" event while you lie there (who, what it cost); empty = alive
var kills: Dictionary = {}           # journal: monster type -> kills
var copper: int = 0
var bags: Array[Dictionary] = Bags.empty()   # 16 squares: {} or {id, n, lv}; only bags.gd changes them
var worn: Dictionary = {}            # slot -> {id, n, lv}; only gear.gd changes it
var stats: Dictionary = {}           # stat -> the sum of what is worn (gear.gd refresh)
var tricks: Array = []               # the tricks of worn pinks that work for this class
var over: Array[Dictionary] = []     # items waiting for a free square
var loot_mem: Dictionary = {"first": {}, "dry": {}, "blue_at": {}}


func stat(k: StringName) -> float:
	return stats.get(k, 0.0)


func max_hp() -> float:
	return Rules.max_hp(cls, lvl, stat(&"stamina"))


func max_mp() -> float:
	return Rules.max_mp(cls, lvl, stat(&"wisdom"))


## fx.js:69: the Drowned Prior's Cowl wades faster.
func wading(x: float) -> float:
	for t: Dictionary in tricks:
		if t.has("wade"):
			return x * float(t.wade)
	return x


func has_goal() -> bool:
	return goal != Vector2.INF


func casting() -> bool:
	return not cast.is_empty()


func main_attack() -> AbilityDef:
	return abilities.get(loadout[0]) if not loadout.is_empty() else null


func ability(ab_id: StringName) -> AbilityDef:
	return abilities.get(ab_id)


func buff(b: StringName) -> float:
	return buffs.get(b, 0.0)


## Lays the picked fork sides over the class's base abilities (state.js applyForks, without editing anything in place).
func rebuild_abilities() -> void:
	abilities.clear()
	for a in cls.abilities:
		abilities[a.id] = a
	for f in cls.forks:
		if lvl < f.level or not fork_pick.has(f.level):
			continue
		for o in f.options:
			if o.id == StringName(fork_pick[f.level]) and abilities.has(f.ability_id):
				abilities[f.ability_id] = (abilities[f.ability_id] as AbilityDef).with_overrides(o.overrides)


## state.js syncBar: unlearned spells come off the bar, newly learned ones fill the next empty slot, lowest level first.
func sync_bar() -> void:
	var known := func(ab_id: StringName) -> bool: return abilities.has(ab_id) and lvl >= (abilities[ab_id] as AbilityDef).level
	var out: Array[StringName] = []
	for i in 8:
		out.append(loadout[i] if i < loadout.size() and known.call(loadout[i]) else &"")
	var order: Array[AbilityDef] = []
	for a in cls.abilities:
		if lvl >= a.level:
			order.append(a)
	order.sort_custom(func(p: AbilityDef, q: AbilityDef) -> bool: return p.level < q.level or (p.level == q.level and cls.abilities.find(p) < cls.abilities.find(q)))
	for a in order:
		if not out.has(a.id):
			var e := out.find(&"")
			if e >= 0:
				out[e] = a.id
	loadout = out
