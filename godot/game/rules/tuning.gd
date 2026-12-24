class_name RulesTuning
extends RefCounted
## Rules-wide numbers (XP curve, crit, rolls, aggro, loot odds...), straight from the web game's JS via the converter
## (tools/godot_convert_data.py writes data/generated/tuning.json). A sim may change a copy to try other numbers.

const PATH := "res://game/data/generated/tuning.json"

var raw: Dictionary = {}
var gcd: float = 1.5               # state.js GCD: the main attack's swing time, and the skills' shared wait
var player_speed: float = 34.0     # state.js PSPEED, px a second
var crit_x: float = 1.5            # classes.js CRIT.x
var roll_hit: Vector2 = Vector2(0.85, 1.15)   # combat.js ROLL.hit
var roll_soft: Vector2 = Vector2(0.9, 1.1)    # combat.js ROLL.soft
var dot_tick: float = 3.0
var hot_tick: float = 2.0          # combat.js HOT_TICK
var root_break: float = 0.25       # combat.js ROOT_BREAK
var mana_grow: float = 0.5         # classes.js MANA_GROW
var mana_regen: Dictionary = {}    # state.js MANA_REGEN
var chill: float = 0.12            # MOBX: speed lost per Frost Bolt stack, how many, how long they last
var chill_max: int = 4
var chill_secs: float = 8.0
var rapid_x: float = 0.5           # combat.js HASTE.rapid
var cast_push: float = 0.15
var mob_swing: float = 2.0         # combat.js MOBX.atk
var snare_keep: float = 0.5        # MOBX.snare
var aslow_default: float = 1.6     # MOBX.aslow
var stance_take: float = 0.75      # BUFFX.stance
var wade: float = 0.6              # fx.js WADE
var lvgap: Dictionary = {}
var aggro: Dictionary = {}
var xp_kill: Dictionary = {}
var kills_per_level: Array = []
var level_cap: int = 16
var std_mob: Dictionary = {}
var tough_range: Vector2 = Vector2(0.5, 2.0)
var area_xp: Dictionary = {}
var group_xp: Array = []
var loot: Dictionary = {}
var pools: Dictionary = {}
var soul_xp: float = 0.05
var soul_free_lv: int = 4
var soul_touch: float = 10.0
var arrive: Dictionary = {}
var zone_of: Dictionary = {}
var _need: PackedInt64Array = PackedInt64Array()


static func load_default() -> RulesTuning:
	var t := RulesTuning.new()
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	if typeof(d) != TYPE_DICTIONARY:
		push_error("can't read %s (run tools/godot_convert_data.py)" % PATH)
		return t
	t._read(d)
	return t


func _read(d: Dictionary) -> void:
	raw = d
	gcd = d.GCD
	player_speed = d.PSPEED
	crit_x = d.CRIT.x
	roll_hit = Vector2(d.ROLL.hit[0], d.ROLL.hit[1])
	roll_soft = Vector2(d.ROLL.soft[0], d.ROLL.soft[1])
	dot_tick = d.DOT_TICK
	hot_tick = d.HOT_TICK
	root_break = d.ROOT_BREAK
	mana_grow = d.MANA_GROW
	mana_regen = d.MANA_REGEN
	chill = d.MOBX.chill
	chill_max = int(d.MOBX.chillMax)
	chill_secs = d.MOBX.chillT
	rapid_x = d.HASTE.rapid
	cast_push = d.CAST_PUSH
	mob_swing = d.MOBX.atk
	snare_keep = d.MOBX.snare
	aslow_default = d.MOBX.aslow
	stance_take = d.BUFFX.stance
	wade = d.WADE
	lvgap = d.LVGAP
	aggro = d.AGGRO
	xp_kill = d.XP_KILL
	kills_per_level = d.KILLS_PER_LEVEL
	level_cap = int(d.LEVEL_CAP)
	std_mob = d.STD_MOB
	tough_range = Vector2(d.TOUGH_RANGE[0], d.TOUGH_RANGE[1])
	area_xp = d.AREA_XP
	group_xp = d.GROUP_XP
	loot = d.LOOT
	pools = d.pools
	soul_xp = d.SOUL_XP
	soul_free_lv = int(d.SOUL_FREE_LV)
	soul_touch = d.SOUL_TOUCH
	arrive = d.ARRIVE
	zone_of = d.ZONE_OF
	# combat.js NEED: XP for each level = that many even-level standard kills.
	_need.resize(kills_per_level.size())
	for lv in kills_per_level.size():
		_need[lv] = Rules.js_round(float(kills_per_level[lv]) * Rules.xp_even(self, lv))


## XP needed to finish level `lv` (combat.js need).
func need(lv: int) -> int:
	if lv >= 0 and lv < _need.size():
		return _need[lv]
	return _need[_need.size() - 1]
