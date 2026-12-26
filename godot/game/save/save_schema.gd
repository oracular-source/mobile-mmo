class_name SaveSchema
extends RefCounted
## What a save holds and how old saves are brought up to date. The only file that knows a save's keys (GODOT2: "one
## save-schema file owns every key and upgrade step"). Plain data in, plain data out: no files, no screen.
##
## To change what is saved: raise VERSION, write the new shape in pack/unpack, and add an upgrade step below that turns
## the version before it into the new one. Never edit an old step: someone's phone may still hold that version.
##
##   { version, build, last: "warrior", settings: {zoom}, gates: {id: 1}, bank: [24 squares], characters: { warrior: {level, xp, ...} } }

const VERSION := 4


static func fresh() -> Dictionary:
	return {"version": VERSION, "build": BuildStamp.ID, "last": "", "settings": {}, "gates": {}, "bank": [], "characters": {}}


## version -> the step that makes the next version out of it. Runs oldest first.
static func _steps() -> Dictionary:
	return {1: _v1_to_v2, 2: _v2_to_v3, 3: _v3_to_v4}


## 4 (Dec 25): what you have explored of each area. Starts empty: older characters uncover the map again as they walk.
static func _v3_to_v4(d: Dictionary) -> Dictionary:
	return d


## 3 (Dec 25): town life: the bank, dust, starred items, the stone, quests, the wizard's tour, the horse, enchants (`e` on an item).
## All start empty, which unpack already reads as "none yet": characters from before never had the tour, so they skip it.
static func _v2_to_v3(d: Dictionary) -> Dictionary:
	return d


## 2 (Dec 20, step 3): gear can be worn. Nobody was wearing anything before.
static func _v1_to_v2(d: Dictionary) -> Dictionary:
	for c: Variant in d.characters.values():
		if c is Dictionary:
			c["worn"] = {}
	return d


## Any readable save, brought up to today's shape. Empty = not a save we can use (damaged, or from a newer game).
static func upgrade(d: Variant, steps := _steps(), to := VERSION) -> Dictionary:
	if typeof(d) != TYPE_DICTIONARY or not (d.get("version") is float or d.get("version") is int) or not d.get("characters") is Dictionary:
		return {}
	var v := int(d.version)
	if v < 1 or v > to:
		return {}
	while v < to:
		if not steps.has(v):
			return {}
		d = steps[v].call(d)
		v += 1
		d.version = v
	var out := fresh()
	out.merge(d, true)
	return out


## One character. Fights aren't saved: you come back standing, out of combat, where you were.
static func pack(s: GameState, p: PlayerModel) -> Dictionary:
	return {
		"name": p.char_name, "name_asked": p.name_asked, "level": p.lvl, "xp": p.xp, "hp": p.hp, "mp": p.mp, "dead": p.dead,
		"area": s.map.id, "x": snappedf(p.x, 0.1), "y": snappedf(p.y, 0.1),
		"clock": snappedf(s.time, 0.1),          # game time played: loot's bad-luck timers count in it
		"loadout": p.loadout.map(func(a: StringName) -> String: return String(a)),
		"forks": _text_keys(p.fork_pick),
		"copper": p.copper, "bags": p.bags.map(_pack_item), "over": p.over.map(_pack_item), "worn": _pack_worn(p),
		"souls": p.souls.map(func(q: Dictionary) -> Dictionary: return {"area": q.area, "x": q.x, "y": q.y, "xp": q.xp}),
		"soul_told": p.soul_told,
		"dust": p.dust, "keep": _text_keys(p.keep), "auto_dust": p.auto_dust,
		"stone": p.stone.duplicate(), "quest": p.quest.duplicate(), "tut": p.tut.duplicate(true), "horse": p.horse.duplicate(),
		"kills": _text_keys(p.kills), "first_kill": _text_keys(p.first_kill), "explored": Explored.pack(p),
		"loot_mem": {"first": _text_keys(p.loot_mem.first), "dry": _text_keys(p.loot_mem.dry), "blue_at": _text_keys(p.loot_mem.blue_at),
			"got": _text_keys(p.loot_mem.got)},
	}


## Puts a saved character into the game, in its area. Anything that no longer exists (an item, a spell, an area) is left
## out rather than breaking the load.
static func unpack(s: GameState, cls: ClassDef, d: Dictionary) -> PlayerModel:
	s.time = maxf(s.time, float(d.get("clock", 0.0)))
	var p := _read(s, cls, d)
	_stand(s, p, d)
	return p


## A friend's character coming into a game that is already running: the area and the clock stay as they are.
## later: how much further this game's clock is than theirs, for what counts in game time.
static func unpack_here(s: GameState, cls: ClassDef, d: Dictionary, later: float) -> PlayerModel:
	var p := _read(s, cls, d)
	p.visitor = true
	for k: StringName in p.loot_mem.blue_at:
		p.loot_mem.blue_at[k] += later
	p.hp = clampf(float(d.get("hp", p.hp)), 1.0, p.max_hp())
	p.mp = clampf(float(d.get("mp", p.mp)), 0.0, p.max_mp())
	return p


static func _read(s: GameState, cls: ClassDef, d: Dictionary) -> PlayerModel:
	var p := Progress.new_player(s, cls, clampi(int(d.get("level", 1)), 1, s.tuning.level_cap), Vector2.ZERO)
	p.char_name = CharName.clean(str(d.get("name", "")))
	p.name_asked = bool(d.get("name_asked", false))
	p.xp = maxi(0, int(d.get("xp", 0)))
	var forks: Dictionary = _dict(d, "forks")
	for lv: String in forks:
		p.fork_pick[int(lv)] = String(forks[lv])
	p.rebuild_abilities()
	var bar: Array = _list(d, "loadout")
	if bar.size() == 8:
		p.loadout.assign(bar.map(func(a: Variant) -> StringName: return StringName(str(a))))
	p.sync_bar()                                 # drops what isn't known any more, adds what is new
	p.copper = maxi(0, int(d.get("copper", 0)))
	var i := 0
	for b: Variant in _list(d, "bags").slice(0, Bags.SIZE):
		p.bags[i] = _item(b)
		i += 1
	for b: Variant in _list(d, "over"):
		var e := _item(b)
		if not e.is_empty():
			p.over.append(e)
	var worn := _dict(d, "worn")
	for slot: String in worn:
		var w := _item(worn[slot])
		if not w.is_empty() and Bags.item(w.id).slot == StringName(slot) and Gear.can_wear(p, w.id):
			p.worn[StringName(slot)] = w
	Gear.refresh(p)
	for q: Variant in _list(d, "souls"):
		if q is Dictionary and AreaStore.has(str(q.get("area", ""))) and int(q.get("xp", 0)) > 0:
			p.souls.append({"area": str(q.area), "x": float(q.x), "y": float(q.y), "xp": int(q.xp), "born": -INF})
	p.soul_told = bool(d.get("soul_told", false))
	p.dust = maxi(0, int(d.get("dust", 0)))
	p.keep = _counts(_dict(d, "keep"))
	p.auto_dust = clampi(int(d.get("auto_dust", 0)), 0, 3)
	_fill(p.stone, _dict(d, "stone"))
	Quests.call_late(p)
	_fill(p.quest, _dict(d, "quest"))
	_fill(p.tut, _dict(d, "tut"))
	_fill(p.horse, _dict(d, "horse"))
	p.kills = _counts(_dict(d, "kills"))
	for k: String in _dict(d, "first_kill"):
		p.first_kill[StringName(k)] = str(d.first_kill[k])
	Explored.unpack(p, _dict(d, "explored"))
	var mem := _dict(d, "loot_mem")
	p.loot_mem = {"first": _counts(_dict(mem, "first")), "dry": _counts(_dict(mem, "dry")), "blue_at": {}, "got": _counts(_dict(mem, "got"))}
	for k: String in _dict(mem, "blue_at"):
		p.loot_mem.blue_at[StringName(k)] = float(mem.blue_at[k])
	return p


static func _stand(s: GameState, p: PlayerModel, d: Dictionary) -> void:
	var area := str(d.get("area", ""))
	var at := Vector2(float(d.get("x", 0.0)), float(d.get("y", 0.0)))
	if not AreaStore.has(area) or not s.enter_area(area):
		s.enter_area(START_AREA)
		at = s.map.start
	# A map can change between builds: if the old spot is inside something now, start at the area's own start. A dungeon run
	# isn't saved, so you're at the foot of its stairs with a fresh one.
	Travel.place(s, p, s.map.start if s.map.instance or s.map.blocked(at.x, at.y) or s.map.wet_at(at.x, at.y) else at)
	if bool(d.get("dead", false)):               # closing the game while dead is the same as pressing Respawn
		Combat.respawn(s, p)
	else:
		p.hp = clampf(float(d.get("hp", p.hp)), 1.0, p.max_hp())
		p.mp = clampf(float(d.get("mp", p.mp)), 0.0, p.max_mp())
		Combat.arrive_safe(s, p)


const START_AREA := "crossroads"


static func _pack_worn(p: PlayerModel) -> Dictionary:
	var out := {}
	for slot: StringName in p.worn:
		out[String(slot)] = _pack_item(p.worn[slot])
	return out


static func _pack_item(b: Dictionary) -> Dictionary:
	if b.is_empty():
		return {}
	var out := {"id": String(b.id), "n": b.n, "lv": b.lv}
	if int(b.get("e", 0)) > 0:
		out.e = b.e
	return out


static func _item(b: Variant) -> Dictionary:
	if not b is Dictionary or not b.has("id") or Bags.item(StringName(str(b.id))) == null:
		return {}
	var out := {"id": StringName(str(b.id)), "n": maxi(1, int(b.get("n", 1))), "lv": maxi(0, int(b.get("lv", 0)))}
	if int(b.get("e", 0)) > 0:                       # only enchanted things carry the key
		out.e = mini(int(b.e), int(TownData.shop().enchMax))
	return out


## Saved values over the fresh ones, only for keys that still exist and with the same kind of value (JSON makes whole numbers decimals).
static func _fill(into: Dictionary, saved: Dictionary) -> void:
	for k: String in into:
		var v: Variant = saved.get(k)
		if into[k] is int and (v is float or v is int):
			into[k] = int(v)
		elif typeof(v) == typeof(into[k]):
			into[k] = v


static func pack_bank(bank: Array[Dictionary]) -> Array:
	return bank.map(_pack_item)


static func unpack_bank(saved: Variant) -> Array[Dictionary]:
	var out := Bags.empty_bank()
	if saved is Array:
		for i in mini(saved.size(), out.size()):
			out[i] = _item(saved[i])
	return out


static func _dict(d: Dictionary, k: String) -> Dictionary:
	return d[k] if d.get(k) is Dictionary else {}


static func _list(d: Dictionary, k: String) -> Array:
	return d[k] if d.get(k) is Array else []


static func _text_keys(d: Dictionary) -> Dictionary:
	var out := {}
	for k: Variant in d:
		out[str(k)] = d[k]
	return out


## name -> whole number (JSON reads every number back as a decimal).
static func _counts(d: Dictionary) -> Dictionary:
	var out := {}
	for k: String in d:
		out[StringName(k)] = int(d[k])
	return out
