extends SceneTree
## Every purple's trick, for every class it works for, against the same cast without it (rules/tricks.gd); that nothing else has one;
## how often purples drop, and that no shop button sweeps one up. A few seconds.
##   godot --headless --path godot -s res://game/tests/tricks_test.gd

const LEVEL := 14
var tuning := RulesTuning.load_default()
var failed := 0
var checked := {}                     # "item class" -> true


func ok(good: bool, what: String) -> void:
	print(("ok   " if good else "FAIL ") + what)
	failed += 0 if good else 1


## A fight with two skeletons (undead, soft enough to hold) beside you, wearing this pink or not.
func _stage(cls: String, item: StringName, type := &"cskel") -> Array:
	var s := GameState.new(tuning)
	s.rng.seed_to(7)
	s.set_map(GameMap.arena())
	var p := Progress.new_player(s, load("res://game/data/generated/classes/%s.tres" % cls), LEVEL, Vector2(208, 160))
	p.xp_frozen = true
	if item != &"":
		var it := Bags.item(item)
		p.worn[it.slot] = {"id": item, "n": 1, "lv": 1}
		Gear.refresh(p)
		p.stats = {}                                 # only the trick, not its stats
	for i in 2:
		var sp := SpawnPoint.new()
		sp.type = type
		sp.x = p.x + 13.0
		sp.y = p.y + i * 8.0
		sp.lv = Vector2i(LEVEL, LEVEL)
		sp.no_respawn = true
		var m := s.spawn(sp)
		m.maxhp *= 20.0
		m.hp = m.maxhp
		Combat.engage(s, m, p)
	p.target_id = s.mobs[0].id
	p.hp = roundf(p.max_hp() * 0.5)
	p.mp = roundf(p.max_mp() * 0.5)
	return [s, HostAuthority.new(s), p]


## Casts it until it lands (a miss is fair) and stops the moment it has.
func _cast(st: Array, id: StringName) -> void:
	var s: GameState = st[0]
	var p: PlayerModel = st[2]
	var a := p.ability(id)
	var missed := [false]
	var hear := func(kind: StringName, _d: Dictionary) -> void:
		if kind == &"miss":
			missed[0] = true
	s.events.listen(hear)
	for tries in 12:
		missed[0] = false
		p.mp = roundf(p.max_mp() * 0.5) if tries else p.mp
		var t := s.mob(p.target_id) if a.targeted else null
		p.cast_for = -1
		Cast.land(s, p, a, t)
		if not missed[0]:
			return


## What this ability leaves behind with and without the pink on, read by `look`.
func _both(cls: String, item: StringName, id: StringName, look: Callable, first := Callable()) -> Array:
	checked["%s %s" % [item, cls]] = true
	var out := []
	for wear: StringName in [&"", item]:
		var st := _stage(cls, wear)
		if first.is_valid():
			first.call(st)
		_cast(st, id)
		out.append(look.call(st))
	return out


func _longer(cls: String, item: StringName, id: StringName, by: float, look: Callable) -> void:
	var r := _both(cls, item, id, look)
	ok(is_equal_approx(r[1] - r[0], by), "%s: %s's %s holds %.1f s longer (%.2f, %.2f)" % [item, cls, id, by, r[0], r[1]])


func _heals(cls: String, item: StringName, id: StringName, share: float) -> void:
	var r := _both(cls, item, id, func(st: Array) -> float: return st[2].hp)
	var want := maxi(1, Rules.js_round(_stage(cls, &"")[2].max_hp() * share))
	ok(is_equal_approx(r[1] - r[0], want), "%s: %s's %s gives back %d health (%d)" % [item, cls, id, want, r[1] - r[0]])


func _cut(cls: String, item: StringName, id: StringName, by: float) -> void:
	checked["%s %s" % [item, cls]] = true
	var secs := []
	for wear: StringName in [&"", item]:
		var st := _stage(cls, wear)
		var p: PlayerModel = st[2]
		p.hp = p.max_hp()
		p.mp = p.max_mp()
		var a := p.ability(id)
		var why := Cast.try_cast(st[0], p, a, Cast.Source.BOT)
		if why != &"":
			print(why)
		for i in ceili(a.cast_time / GameState.TICK) + 2:
			if p.cds.get(id, 0.0) > 0.0:
				break
			for m: MobModel in st[0].mobs:
				m.atk = 9.0
			st[1].step(GameState.TICK)
		secs.append(p.cds.get(id, 0.0))
	ok(secs[0] > 0.0 and absf(secs[1] - secs[0] * (1.0 - by)) < 0.05, "%s: %s's %s is back %d%% sooner (%.1f, %.1f)" % [item, cls, id, by * 100, secs[0], secs[1]])


func _dots(cls: String, item: StringName, id: StringName, first := Callable()) -> void:
	var r := _both(cls, item, id, func(st: Array) -> int:
		return st[0].mobs.filter(func(m: MobModel) -> bool: return m.dots.any(func(d: Dictionary) -> bool: return d.id == &"trick" and d.dmg > 0.0)).size(), first)
	ok(r[0] == 0 and r[1] > 0, "%s: %s's %s leaves its small burn (on %d)" % [item, cls, id, r[1]])


func _initialize() -> void:
	_longer("paladin", &"malmace", &"consec", 1.0, func(st: Array) -> float: return st[0].grounds[0].t)
	_longer("enchanter", &"malscepter", &"phantasm", 1.0, func(st: Array) -> float: return st[2].decoy.t)
	_heals("rogue", &"malknife", &"evade", 0.03)
	_heals("shaman", &"malspear", &"canni", float(_stage("shaman", &"")[2].ability(&"canni").params.hpCost) * 0.15)
	_heals("warrior", &"malaxe", &"cleave", 0.02)    # 1% for each of the two
	_cut("shadowknight", &"malaxe", &"harm", 0.1)
	_dots("druid", &"malcrook", &"snare")
	_dots("cleric", &"malmace", &"turn")
	_dots("magician", &"malscepter", &"detonate", func(st: Array) -> void: _pet(st, &"fire"))

	# Lifetap also mends the pet.
	for q: Array in [["necro", &"malstaff", &"tap", &"raise"]]:
		var r := _both(q[0], q[1], q[2], func(st: Array) -> float: return st[2].pets[0].hp, func(st: Array) -> void:
			_pet(st, q[3])
			st[2].pets[0].hp = 5.0
			st[2].hp = 20.0)
		ok(r[0] == 5.0 and r[1] > 5.0, "%s: %s's %s mends the pet too (%d)" % [q[1], q[0], q[2], r[1] - r[0]])
	# Blink's frost.
	var r := _both("wizard", &"malstaff", &"blink", func(st: Array) -> float: return st[0].mobs[0].snare)
	ok(r[0] == 0.0 and r[1] == 1.5, "malstaff: a Wizard's Blink slows whoever stood there")
	# Spike Trap snaps twice.
	r = _both("ranger", &"malbow", &"trap", func(st: Array) -> int:
		var n := [0]
		st[0].events.listen(func(k: StringName, d: Dictionary) -> void: n[0] += 1 if k == &"hit" and d.label == "Spike Trap" else 0)
		st[0].mobs[0].x = st[2].x + 5.0
		GroundEffects.tick(st[0], GameState.TICK)
		return n[0])
	ok(r == [1, 2], "malbow: a Ranger's Spike Trap snaps twice %s" % str(r))
	# Flying Kick's step back.
	r = _both("monk", &"malwraps", &"fkick", func(st: Array) -> float: return st[0].mobs[0].dist_to(st[2]))
	ok(r[1] > r[0] + 5.0, "malwraps: a Monk's Flying Kick knocks it back (%.0f, %.0f)" % r)
	# Crescendo's mana.
	r = _both("bard", &"malrapier", &"crescendo", func(st: Array) -> float: return st[2].mp, func(st: Array) -> void:
		st[2].songs.append(st[2].cls.abilities.filter(func(a: AbilityDef) -> bool: return a.kind.id == &"song")[0].id))
	ok(r[1] - r[0] == Rules.js_round(_stage("bard", &"")[2].max_mp() * 0.03), "malrapier: a Bard's Crescendo gives mana back (%d)" % (r[1] - r[0]))

	_everyone()
	_drops()
	# Nothing in the data was forgotten, and only purples have a trick.
	for f in ResourceLoader.list_directory("res://game/data/generated/items"):
		var it := load("res://game/data/generated/items/" + f) as ItemDef
		if it == null:
			continue
		if it.rarity == &"purple" and it.slot == &"weapon":
			ok(Array(it.usable_by).all(func(c: String) -> bool: return it.tricks.has(c)), "%s has a trick for everyone who can hold it" % it.id)
		ok(it.tricks.is_empty() != (it.rarity == &"purple"), "%s (%s): %s" % [it.id, it.rarity, "a trick" if it.rarity == &"purple" else "none"])
		for c: String in it.tricks:
			ok(checked.has("%s %s" % [it.id, c]), "%s (%s) has a check" % [it.id, c])
	print("tricks: %d failed" % failed)
	quit(1 if failed else 0)


func _pet(st: Array, id: StringName) -> void:
	var p: PlayerModel = st[2]
	AbilityKinds.of(&"pet").apply(st[0], p, p.ability(id), null, 1.0)


## The ones any class can wear.
func _everyone() -> void:
	checked["priorcowl all"] = true
	checked["bellband all"] = true
	ok(is_equal_approx(_stage("warrior", &"priorcowl")[2].wading(0.5), 0.55), "priorcowl: you wade 10% faster")
	ok(_stage("warrior", &"bellband")[2].tricks[0].stun == 0.8, "bellband: worn, for the Bellringer's toll")


## One in five, never one you have; Iris's come on top of his two items.
func _drops() -> void:
	const N := 4000
	for q: Array in [[&"prior", &"priorcowl"], [&"bellringer", &"bellband"]]:
		var st := _stage("druid", &"", q[0])
		var n := 0
		for i in N:
			n += LootRoller.roll(st[0], st[0].mobs[0], st[2], "dungeon1").count(q[1])
		ok(absf(float(n) / N - 0.2) < 0.02, "%s drops %s %.1f%% of the time" % [q[0], q[1], 100.0 * n / N])
		st[2].worn[Bags.item(q[1]).slot] = {"id": q[1], "n": 1, "lv": 1}
		n = 0
		for i in 200:
			n += LootRoller.roll(st[0], st[0].mobs[0], st[2], "dungeon1").count(q[1])
		ok(n == 0, "...and never when you have it")
	# Their pinks: stats only, for every class, never twice.
	for q: Array in [[&"prior", &"priorhood"], [&"bellringer", &"bellring"]]:
		var st := _stage("druid", &"", q[0])
		var n := 0
		for i in N:
			n += LootRoller.roll(st[0], st[0].mobs[0], st[2], "dungeon1").count(q[1])
		var it := Bags.item(q[1])
		ok(n > N / 8 and n < N / 2 and it.rarity == &"named" and it.usable_by.size() == 14, "%s drops %s %.1f%% of the time, any class wears it" % [q[0], q[1], 100.0 * n / N])
		st[2].worn[it.slot] = {"id": q[1], "n": 1, "lv": 1}
		n = 0
		for i in 200:
			n += LootRoller.roll(st[0], st[0].mobs[0], st[2], "dungeon1").count(q[1])
		ok(n == 0, "...and never when you have it")
	for cls in ["warrior", "necro", "bard", "monk"]:
		var st := _stage(cls, &"")
		var n := 0
		var two := true
		for i in N:
			var got := LootRoller.iris_chest(st[0], st[2])
			var purple := got.filter(func(id: StringName) -> bool: return Bags.item(id).rarity == &"purple")
			n += purple.size()
			two = two and got.size() - purple.size() == 2 and Bags.item(got[0]).rarity == &"named" and Bags.item(got[0]).slot == &"chest"
		ok(absf(float(n) / N - 0.2) < 0.02 and two, "Iris for a %s: his chest piece and a blue, his weapon %.1f%% of the time" % [cls, 100.0 * n / N])
	var p: PlayerModel = _stage("warrior", &"")[2]
	var b := {"id": &"malaxe", "n": 1, "lv": 14}
	p.stone.orb = 1
	p.auto_dust = 3
	ok(not Services.smeltable(p, b) and not Services.quick_safe(p, b) and not Services.auto_breaks(p, &"malaxe") and Services.dust_for(b) == 60,
		"a purple: never smelted, swept up or turned to dust by itself; 60 dust if you break it down")
