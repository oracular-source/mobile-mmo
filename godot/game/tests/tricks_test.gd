extends SceneTree
## Every pink's trick, for every class it works for, against the same cast without it (rules/tricks.gd). A second or two.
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
	var mob := func(k: StringName) -> Callable: return func(st: Array) -> float: return st[0].mobs[0].get(k)
	_heals("druid", &"b1crook", &"root", 0.02)
	_longer("rogue", &"b1dagger", &"gouge", 0.5, mob.call(&"stun"))
	_longer("wizard", &"b1staff", &"freeze", 0.5, mob.call(&"root"))
	_longer("paladin", &"b1mace", &"hbash", 0.5, mob.call(&"stun"))
	_longer("enchanter", &"b1scepter", &"mez", 1.0, mob.call(&"mez"))
	_longer("ranger", &"b1bow", &"ensnare", 1.0, mob.call(&"snare"))
	_longer("shaman", &"b1spear", &"drowsy", 1.0, mob.call(&"aslow"))
	_longer("bard", &"b1rapier", &"lullaby", 1.0, mob.call(&"mez"))
	_longer("paladin", &"malmace", &"consec", 1.0, func(st: Array) -> float: return st[0].grounds[0].t)
	_longer("enchanter", &"malscepter", &"phantasm", 1.0, func(st: Array) -> float: return st[2].decoy.t)
	_heals("monk", &"b1fists", &"mfeign", 0.03)
	_heals("rogue", &"malknife", &"evade", 0.03)
	_heals("shaman", &"malspear", &"canni", float(_stage("shaman", &"")[2].ability(&"canni").params.hpCost) * 0.15)
	_heals("warrior", &"malaxe", &"cleave", 0.02)    # 1% for each of the two
	_cut("necro", &"b1staff", &"raise", 0.1)
	_cut("shadowknight", &"malaxe", &"harm", 0.1)
	_dots("druid", &"malcrook", &"snare")
	_dots("cleric", &"malmace", &"turn")
	_dots("magician", &"malscepter", &"detonate", func(st: Array) -> void: _pet(st, &"fire"))

	# Shield Bash also taunts: it turns from whoever it hated more.
	var r := _both("warrior", &"b1blade", &"bash", func(st: Array) -> bool:
		return st[0].mobs[0].threat[st[2].id] > 500.0, func(st: Array) -> void: st[0].mobs[0].pet_threat[st[2].id] = 500.0)
	ok(not r[0] and r[1], "b1blade: a Warrior's Shield Bash also taunts")
	# Siphon and Lifetap also mend the pet.
	for q: Array in [["shadowknight", &"b1blade", &"siphon", &"minion"], ["necro", &"malstaff", &"tap", &"raise"]]:
		r = _both(q[0], q[1], q[2], func(st: Array) -> float: return st[2].pets[0].hp, func(st: Array) -> void:
			_pet(st, q[3])
			st[2].pets[0].hp = 5.0
			st[2].hp = 20.0)
		ok(r[0] == 5.0 and r[1] > 5.0, "%s: %s's %s mends the pet too (%d)" % [q[1], q[0], q[2], r[1] - r[0]])
	# A Cleric's heals spark onto undead.
	for id: StringName in [&"mheal", &"gheal", &"renew"]:
		r = _both("cleric", &"b1mace", id, func(st: Array) -> float: return st[0].mobs[1].maxhp - st[0].mobs[1].hp)
		ok(r[1] > r[0], "b1mace: a Cleric's %s sparks onto undead (%d, %d)" % [id, r[0], r[1]])
	# The elemental's first hit.
	for id: StringName in [&"earth", &"fire"]:
		r = _both("magician", &"b1scepter", id, func(st: Array) -> float: return st[2].pets[0].first_hit)
		ok(r[0] == 1.0 and r[1] == 1.25, "b1scepter: a Magician's %s lands its first hit harder" % id)
	var stp := _stage("magician", &"b1scepter")
	_cast(stp, &"earth")
	for i in 200:
		stp[1].step(GameState.TICK)
		if stp[2].pets.is_empty() or stp[2].pets[0].first_hit == 1.0:
			break
	ok(not stp[2].pets.is_empty() and stp[2].pets[0].first_hit == 1.0, "...once")
	# Blink's frost.
	r = _both("wizard", &"malstaff", &"blink", func(st: Array) -> float: return st[0].mobs[0].snare)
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
	# Nothing in the data was forgotten.
	for f in ResourceLoader.list_directory("res://game/data/generated/items"):
		var it := load("res://game/data/generated/items/" + f) as ItemDef
		for c: String in it.tricks if it else {}:
			ok(checked.has("%s %s" % [it.id, c]), "%s (%s) has a check" % [it.id, c])
	print("tricks: %d failed" % failed)
	quit(1 if failed else 0)


func _pet(st: Array, id: StringName) -> void:
	var p: PlayerModel = st[2]
	AbilityKinds.of(&"pet").apply(st[0], p, p.ability(id), null, 1.0)


## The named ones, for any class.
func _everyone() -> void:
	for id: StringName in [&"gnawring", &"fangring", &"scarhands", &"priorcowl", &"bellband"]:
		checked["%s all" % id] = Bags.item(id) != null and not Bags.item(id).tricks.is_empty()
	var st := _stage("warrior", &"gnawring", &"rat")
	var p: PlayerModel = st[2]
	var h := p.hp
	KillPayout.kill(st[0], st[0].mobs[0], p)
	ok(p.hp - h == maxi(1, Rules.js_round(p.max_hp() * 0.02)), "gnawring: a rat killed heals you (%d)" % (p.hp - h))
	st = _stage("warrior", &"fangring")
	var bites := [0]
	st[0].events.listen(func(k: StringName, d: Dictionary) -> void: bites[0] += 1 if k == &"hit" and d.label == Bags.item(&"fangring").display_name else 0)
	_cast(st, &"strike")
	_cast(st, &"strike")
	ok(bites[0] == 1, "fangring: the first strike on a monster bites, once (%d)" % bites[0])
	for wear: StringName in [&"", &"fangruff"]:          # no such item yet: only its rule is here (js/data/items.js TRICKS)
		st = _stage("warrior", &"", &"wolf")
		if wear != &"":
			st[2].tricks = [{"noFlee": 1, "item": "Greyfang's Ruff"}]
		var m: MobModel = st[0].mobs[0]
		m.hp = m.maxhp * 0.05
		for i in 5:
			st[2].hp = st[2].max_hp()
			st[1].step(GameState.TICK)
		ok(m.fled == (wear == &""), "fangruff: a hurt wolf %s" % ("runs without it" if wear == &"" else "can't run from it"))
	st = _stage("warrior", &"scarhands")
	p = st[2]
	p.hp = p.max_hp()
	ok(Tricks.harden(st[0], p, 5.0) == 5.0, "scarhands: a small hit is a small hit")
	p.hp = p.max_hp() * 0.3
	ok(is_equal_approx(Tricks.harden(st[0], p, p.max_hp() * 0.1), p.max_hp() * 0.09) and p.hide_t == 5.0, "...one that takes you under a quarter hardens your hide")
	st[0].mobs.clear()
	for i in 160:
		st[1].step(GameState.TICK)
	p.hp = p.max_hp() * 0.3
	ok(p.hide_t == 0.0 and Tricks.harden(st[0], p, p.max_hp() * 0.1) == p.max_hp() * 0.1, "...for 5 seconds, and not again within the minute")
	st = _stage("warrior", &"priorcowl")
	ok(is_equal_approx(st[2].wading(0.5), 0.55), "priorcowl: you wade 10% faster")
	ok(not Tricks.worn(_stage("warrior", &"bellband")[2], "stun").is_empty(), "bellband: worn, for the Bellringer's toll")
