extends SceneTree
## Checks for the first slice's step 2 (area travel, bags, souls, saving), on the real rules with no screen:
##   godot --headless --path godot -s res://game/tests/step2_test.gd

const FILE := "user://test_save.json"
var fails := 0
var t := RulesTuning.load_default()
var warrior: ClassDef = load("res://game/data/generated/classes/warrior.tres")


func ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


func world(area := "crossroads", lv := 1) -> Array:
	var s := GameState.new(t)
	s.rng.seed_to(7)
	s.enter_area(area)
	var a := HostAuthority.new(s)
	a.dev = true
	var p := Progress.new_player(s, warrior, lv, s.map.start)
	var log: Array = []
	s.events.listen(func(k: StringName, d: Dictionary) -> void: log.append([k, d]))
	return [s, a, p, log]


func run(a: Authority, secs: float, until := Callable()) -> bool:
	for i in int(secs * 30):
		a.step(GameState.TICK)
		if until.is_valid() and until.call():
			return true
	return not until.is_valid()


func heard(log: Array, k: StringName) -> Array:
	return log.filter(func(e: Array) -> bool: return e[0] == k)


func _initialize() -> void:
	travel()
	bosses()
	bags()
	gear()
	souls()
	saving()
	print("step 2 checks: %d failed" % fails)
	quit(1 if fails else 0)


func travel() -> void:
	var w := world()
	var s: GameState = w[0]
	var a: HostAuthority = w[1]
	var p: PlayerModel = w[2]
	s.mobs.clear()                               # the walk is what's tested, not the rats on the way
	s.spawns.clear()
	var hole: Dictionary = s.map.exits.filter(func(e: Dictionary) -> bool: return e.name == "sinkhole")[0]
	a.submit(p.id, Intent.tap_ground(Vector2(hole.pit_center[0], hole.pit_center[1])))
	ok(run(a, 60, func() -> bool: return s.map.id == "rat_tunnel"), "tapping the sinkhole walks there and drops you into the tunnel")
	ok(p.pos().distance_to(Vector2(120, 72)) < 3.0, "you land under the sinkhole %s" % p.pos())
	ok(s.mobs.size() == 23, "the tunnel's monsters are out (%d), Gnawbone and the Pale Rat with them" % s.mobs.size())
	run(a, 3)
	ok(s.map.id == "rat_tunnel", "standing where you land doesn't take you back")
	a.submit(p.id, Intent.steer(Vector2.UP))
	ok(run(a, 5, func() -> bool: return s.map.id == "crossroads"), "walking back to the light brings you up")
	ok(Travel.pit_distance(hole, p.pos()) > 4.0 and not s.map.blocked(p.x, p.y), "you come out beside the hole")
	a.submit(p.id, Intent.steer(Vector2.ZERO))
	run(a, 2)
	# Brushing past the edge: walk along it, not into it.
	p.x = 656.0
	p.y = 404.0
	a.submit(p.id, Intent.steer(Vector2(1, 0)))
	run(a, 1.0)
	ok(s.map.id == "crossroads", "walking past the hole's edge doesn't drop you in")
	p.x = 656.0
	p.y = 404.0
	a.submit(p.id, Intent.steer(Vector2.UP))
	ok(run(a, 3, func() -> bool: return s.map.id == "rat_tunnel"), "pushing into the hole does")
	# A chase ends at the doorway.
	w = world("rat_tunnel")
	s = w[0]
	p = w[2]
	Combat.engage(s, s.mobs[0], p)
	p.target_id = s.mobs[0].id
	Travel.go(s, p, "crossroads", "sinkhole")
	ok(p.target_id == -1 and not Combat.in_combat(s, p) and heard(w[3], &"area_changed")[0][1].chased, "leaving mid-fight ends the fight")
	# A closed road says so once and leaves you standing. (Town 1 is built now, so its road is pointed at nowhere here.)
	for i in s.map.exits.size():
		if s.map.exits[i].to == "town1":
			s.map.exits[i] = s.map.exits[i].duplicate()
			s.map.exits[i].to = "not_built"
	p.x = 408.0
	p.y = 700.0
	(w[1] as HostAuthority).submit(p.id, Intent.steer(Vector2.DOWN))
	run(w[1], 3)
	ok(s.map.id == "crossroads" and heard(w[3], &"exit_closed").size() == 1, "a road to an area that isn't built says so, once")
	# Dying on the doorstep keeps you there.
	s.travel = {"player": p.id, "to": "rat_tunnel", "at": ""}
	p.dead = true
	Travel.apply(s)
	ok(s.map.id == "crossroads", "dying as you step out keeps you where you fell")


func bosses() -> void:
	var w := world("rat_tunnel", 8)
	var s: GameState = w[0]
	var a: HostAuthority = w[1]
	var p: PlayerModel = w[2]
	var by := func(type: StringName) -> MobModel: return s.mobs.filter(func(m: MobModel) -> bool: return m.type == type)[0]
	var g: MobModel = by.call(&"gnaw")
	p.x = g.x - 20.0
	p.y = g.y
	Combat.engage(s, g, p)
	g.hp = g.maxhp * 0.6
	run(a, 0.1)
	var adds := s.mobs.filter(func(m: MobModel) -> bool: return m.climb > 0.0)
	ok(adds.size() == 2 and adds[0].lv == 4 and s.map.holes.has(adds[0].pos()), "Gnawbone's first call brings 2 rats out of the holes")
	var at: Vector2 = adds[0].pos()
	run(a, 1.0)
	ok(adds[0].pos() == at, "they climb before they run")
	run(a, 2.0)
	ok(adds[0].pos() != at and heard(w[3], &"calls_adds").size() == 1, "then they come, and he calls once")
	g.hp = g.maxhp * 0.3
	run(a, 0.1)
	ok(heard(w[3], &"calls_adds").size() == 2, "and again at a third")
	w = world("rat_tunnel", 8)
	s = w[0]
	a = w[1]
	p = w[2]
	var r: MobModel = by.call(&"palerat")
	r = s.mobs.filter(func(m: MobModel) -> bool: return m.type == &"palerat")[0]
	p.x = r.x - 15.0
	p.y = r.y
	p.hp = 1000.0
	Combat.engage(s, r, p)
	r.hp = r.maxhp * 0.25
	var before := Combat.fighting(s, p).size()
	ok(run(a, 20, func() -> bool: return r.called) and Combat.fighting(s, p).size() > before, "the Pale Rat runs for help and brings it (%d on you)" % Combat.fighting(s, p).size())
	r.hp = 1.0
	Combat.hit_mob(s, r, 50.0, &"direct", "test", p)
	ok(heard(w[3], &"loot").any(func(e: Array) -> bool: return Bags.item(e[1].id).rarity in [&"uncommon", &"rare"]), "it always drops something good")


func bags() -> void:
	var w := world()
	var s: GameState = w[0]
	var p: PlayerModel = w[2]
	Bags.give(s, p, &"cap", 1, 3)
	Bags.give(s, p, &"cap", 1, 2)
	ok(p.bags[0].lv == 3 and p.bags[1].lv == 2, "gear takes a square each and keeps its level")
	var stack: StringName = &""
	for f in DirAccess.get_files_at("res://game/data/generated/items"):
		var it: ItemDef = load("res://game/data/generated/items/" + f.trim_suffix(".remap"))
		if it.stackable and it.slot == &"":
			stack = it.id
			break
	Bags.give(s, p, stack, 1, 3)
	Bags.give(s, p, stack, 2, 3)
	ok(p.bags[2].n == 3 and p.bags[2].lv == 0, "%s stacks" % stack)
	for i in 15:
		Bags.give(s, p, &"cap", 1, 1)
	ok(p.over.size() == 2 and Bags.count(p, &"cap") == 17, "full bags: the rest waits, nothing is lost")
	p.bags[5] = {}
	Bags.drain(s, p)
	ok(p.over.size() == 1 and not p.bags[5].is_empty(), "a free square takes the first one waiting")


func gear() -> void:
	var w := world("rat_tunnel", 6)
	var s: GameState = w[0]
	var a: HostAuthority = w[1]
	var p: PlayerModel = w[2]
	s.mobs.clear()
	var bare := p.max_hp()
	Bags.give(s, p, &"gravemail", 1, 14)
	Bags.give(s, p, &"tunic", 1, 1)
	a.submit(p.id, Intent.wear(0))
	run(a, 0.1)
	ok(p.worn[&"chest"].id == &"gravemail" and p.bags[0].is_empty() and p.max_hp() == bare + 9.0, "wearing the mail: +3 stamina is +9 health")
	ok(Gear.compare(p, p.bags[1]) == "down", "a level 1 tunic is marked worse")
	ok(is_equal_approx(Gear.item_stats(p.bags[1])[&"armor_class"], 1.2), "a level 1 drop has 40% of its stats")
	a.submit(p.id, Intent.wear(1))
	run(a, 0.1)
	ok(p.worn[&"chest"].id == &"tunic" and p.bags[1].id == &"gravemail", "swapping puts the old one in the same square")
	Bags.give(s, p, &"gravemail", 1, 3)
	a.submit(p.id, Intent.unwear(&"chest"))
	run(a, 0.1)
	ok(p.worn.is_empty() and p.stats.is_empty() and p.max_hp() == bare, "taking it off takes the stats off")
	for i in 20:
		Bags.give(s, p, &"cap", 1, 1)
	var waiting := p.over.size()
	a.submit(p.id, Intent.wear(3))
	run(a, 0.1)
	ok(p.worn.has(&"head") and waiting > 0 and p.over.size() == waiting - 1, "wearing from full bags lets a waiting item in")
	a.submit(p.id, Intent.unwear(&"head"))
	run(a, 0.1)
	ok(p.worn.has(&"head"), "full bags: it stays on")
	p.bags[3] = {"id": &"gnawring", "n": 1, "lv": 0}
	a.submit(p.id, Intent.wear(3))
	run(a, 0.1)
	ok(p.worn.has(&"ring") and p.tricks.is_empty(), "a pink is stats only: the Gnawed Ring has no trick")
	p.bags[3] = {"id": &"bellband", "n": 1, "lv": 0}
	a.submit(p.id, Intent.wear(3))
	run(a, 0.1)
	ok(p.tricks.size() == 1, "a purple in the same slot brings its trick")
	var q := SaveSchema.unpack(GameState.new(t), warrior, SaveSchema.upgrade(JSON.parse_string(JSON.stringify({"version": 2, "characters": {"warrior": SaveSchema.pack(s, p)}}))).characters.warrior)
	ok(q.worn == p.worn and q.stats == p.stats and q.tricks.size() == 1, "worn gear is saved")
	ok(SaveSchema.upgrade({"version": 1, "characters": {"warrior": {"level": 3}}}).characters.warrior.worn == {}, "a save from step 2 still loads")


func souls() -> void:
	var w := world("rat_tunnel", 3)
	var s: GameState = w[0]
	var a: HostAuthority = w[1]
	var p: PlayerModel = w[2]
	p.xp = 50
	Combat.player_die(s, p, s.mobs[0])
	ok(p.xp == 50 and p.souls.is_empty() and p.death.free, "dying at level 3 costs nothing")
	a.submit(p.id, Intent.respawn())
	run(a, 0.1)
	ok(not p.dead and p.death.is_empty() and s.map.id == "rat_tunnel" and p.pos().distance_to(s.map.start) < 1.0, "respawn puts you at the tunnel's start")
	p.lvl = 6
	p.xp = 100
	var had := p.xp
	p.x = 200.0
	p.y = 120.0
	Combat.player_die(s, p, s.mobs[0])
	var cost := had - p.xp
	ok(cost > 0 and p.souls.size() == 1 and p.death.first_soul and p.death.by_name != "", "dying at level 6 leaves a soul holding %d XP" % cost)
	Combat.respawn(s, p)
	Travel.go(s, p, "crossroads", "sinkhole")
	p.x = 200.0
	p.y = 120.0
	Progress.soul_tick(s, p)
	ok(p.souls.size() == 1, "the soul can't be picked up from another area")
	Travel.go(s, p, "rat_tunnel", "mouth")
	p.x = 203.0
	p.y = 122.0
	Progress.soul_tick(s, p)
	ok(p.souls.is_empty() and p.xp == had, "touching it gives all the XP back")
	for i in 25:
		p.dead = false
		p.xp = 100
		Combat.player_die(s, p, null)
	var held := 0
	for q in p.souls:
		held += int(q.xp)
	ok(p.souls.size() == Combat.SOUL_MAX and held == 25 * cost, "25 deaths keep 20 souls and every point of XP")


func saving() -> void:
	var f := SaveFile.new(FILE)
	f.erase()
	var w := world("rat_tunnel", 6)
	var s: GameState = w[0]
	var a: HostAuthority = w[1]
	var p: PlayerModel = w[2]
	var k := SaveKeeper.new(f)
	ok(k.character(&"warrior").is_empty(), "no save: a new character")
	k.follow(s, p.id)
	run(a, 90)
	p.xp = 77
	p.copper = 345
	p.x = 200.0
	p.y = 120.0
	Bags.give(s, p, &"cap", 1, 4)
	p.souls.append({"area": "crossroads", "x": 300.0, "y": 400.0, "xp": 9, "born": 1.0})
	p.kills[&"rat"] = 12
	p.loot_mem.blue_at[&"ironshell"] = 1.2
	p.fork_pick[10] = "b"
	p.loadout[1] = p.loadout[0]
	p.loadout[0] = &"strike"
	k.tick(0.5)
	ok(not FileAccess.file_exists(FILE), "a burst of loot isn't written at once")
	k.tick(0.6)
	ok(FileAccess.file_exists(FILE), "it is a second later")
	var s2 := GameState.new(t)
	var q := SaveSchema.unpack(s2, warrior, SaveKeeper.new(f).character(&"warrior"))
	ok(q.lvl == 6 and q.xp == 77 and q.copper == 345 and s2.map.id == "rat_tunnel" and q.pos() == Vector2(200, 120), "level, XP, copper and spot come back")
	ok(q.bags == p.bags and q.souls.size() == 1 and q.kills == p.kills and q.loot_mem == p.loot_mem and q.fork_pick == p.fork_pick, "bags, souls, journal, loot luck and skill picks come back")
	ok(s2.time >= 90.0, "the game clock carries on")
	p.dead = true
	k.save_now()
	q = SaveSchema.unpack(GameState.new(t), warrior, SaveKeeper.new(f).character(&"warrior"))
	ok(not q.dead and q.hp > 1.0, "closing the game while dead wakes you up")
	# Damage: half a file, then nothing readable at all.
	var bad := FileAccess.open(FILE, FileAccess.WRITE)
	bad.store_string("{\"version\": 1, \"charac")
	bad.close()
	ok(int(SaveKeeper.new(f).character(&"warrior").get("copper", 0)) == 345, "a damaged save falls back to the one before")
	bad = FileAccess.open(FILE + ".bak", FileAccess.WRITE)
	bad.store_string("nonsense")
	bad.close()
	ok(f.read().characters.is_empty(), "nothing readable: starts new instead of crashing")
	# Things that don't exist any more, and rubbish values.
	q = SaveSchema.unpack(GameState.new(t), warrior, {"level": 99, "area": "atlantis", "bags": [{"id": "no_such_item"}, 5, {"id": "cap"}], "souls": "x", "loadout": ["gone", "", "", "", "", "", "", ""]})
	ok(q.lvl == t.level_cap and q.bags[0].is_empty() and q.bags[2].id == &"cap" and q.loadout.has(&"strike"), "missing areas, items and spells are left out")
	# The upgrade path works before it's ever needed.
	var steps := {1: func(d: Dictionary) -> Dictionary:
		d.settings["zoom"] = 9
		return d}
	ok(SaveSchema.upgrade({"version": 1, "settings": {}, "characters": {}}, steps, 2).settings.zoom == 9, "an old save is upgraded step by step")
	ok(SaveSchema.upgrade({"version": 99, "characters": {}}).is_empty(), "a save from a newer game is left alone")
	f.erase()
