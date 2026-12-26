extends SceneTree
## Skill choices: picking, swapping by a fire, saving, and the wizard's level 10 call. godot --headless --path godot -s res://game/tests/forks_test.gd

var fails := 0
var s: GameState
var a: HostAuthority
var p: PlayerModel
var heard: Array = []


func ok(good: bool, what: String) -> void:
	print(("ok   " if good else "FAIL ") + what)
	fails += 0 if good else 1


func _pick(level: int, side: StringName) -> Array:
	heard.clear()
	a.submit(p.id, Intent.pick_fork(level, side))
	a.step(GameState.TICK)
	return heard.filter(func(e: Array) -> bool: return e[0] in [&"fork_picked", &"fork_refused"])


func _initialize() -> void:
	s = GameState.new(RulesTuning.load_default())
	a = HostAuthority.new(s)
	s.events.listen(func(k: StringName, d: Dictionary) -> void: heard.append([k, d]))
	s.enter_area("crossroads")
	p = Progress.new_player(s, load("res://game/data/generated/classes/magician.tres"), 9, Vector2(328, 420))
	ok(Loadout.fork_due(p) == null, "nothing to choose at level 9")
	ok(Loadout.near_fire(s, p), "beside the crossroads campfire")
	var rest := func(at: Vector2) -> float:
		var was := p.pos()
		p.x = at.x
		p.y = at.y
		p.sit = true
		p.hp = 1.0
		for i in 30:
			a.step(GameState.TICK)
		var got_back := p.hp - 1.0
		p.sit = false
		p.x = was.x
		p.y = was.y
		return got_back
	var by: float = rest.call(p.pos())
	var off: float = rest.call(p.pos() + Vector2(0, 60))
	ok(absf(by / off - 2.0) < 0.05, "sitting by the fire rests you twice as fast (%.1f against %.1f)" % [by, off])
	ok(Rules.xp_pay(s.tuning, 6, s.monster_def(&"cbat"), 6, "crypt") == 8, "a crypt bat bites slowly, and pays like it")
	p.y += 60.0
	ok(not Loadout.near_fire(s, p), "60 px further off is not beside it")
	var got := _pick(10, &"a")
	ok(got.size() == 1 and got[0][1].why == &"locked" and p.fork_pick.is_empty(), "level 10's choice is locked at 9")

	p.stone.orb = 1
	p.xp = s.tuning.need(9)
	heard.clear()
	Progress.level_ups(s, p)
	ok(p.lvl == 10 and Loadout.fork_due(p).level == 10, "at 10 a choice waits")
	ok(p.stone.ten == 1 and heard.any(func(e: Array) -> bool: return e[0] == &"stone_calls"), "and the stone calls")
	var base := p.cls.ability(&"detonate")
	got = _pick(10, &"a")
	ok(got[0][0] == &"fork_picked" and got[0][1].first and got[0][1].name == "Volatile", "the first pick is free, away from any fire")
	ok(p.ability(&"detonate").radius == 42.0 and base.radius == 30.0 and Loadout.fork_name(p, &"detonate") == "Volatile", "Detonate changes, the base record doesn't")
	ok(Loadout.fork_due(p) == null and _pick(10, &"a").is_empty(), "nothing waits, and the same side again does nothing")
	got = _pick(10, &"b")
	ok(got[0][1].get("why", &"") == &"no_fire" and p.fork_pick[10] == "a", "no swapping away from a fire")
	p.y -= 60.0
	got = _pick(10, &"b")
	ok(got[0][0] == &"fork_picked" and not got[0][1].first and p.ability(&"detonate").params.has("rebirth") and p.ability(&"detonate").radius == 30.0,
		"by the fire it swaps, and nothing of the old side stays")
	ok(_pick(10, &"c").is_empty() and _pick(11, &"a").is_empty(), "a side or a level that doesn't exist does nothing")

	a.submit(p.id, Intent.stone())
	a.step(GameState.TICK)
	ok(p.stone.ten == 2 and Talk.is_open(p), "a tap on the stone hears the wizard out")
	var saved: Dictionary = JSON.parse_string(JSON.stringify(SaveSchema.pack(s, p)))
	var q := SaveSchema.unpack(s, p.cls, saved)
	ok(q.fork_pick == p.fork_pick and q.ability(&"detonate").params.has("rebirth") and q.stone.ten == 2, "the choice comes back from the save, and he doesn't call again")
	saved.forks = {}
	saved.stone.ten = 0
	ok(SaveSchema.unpack(s, p.cls, saved).stone.ten == 1, "a character past 10 that was never called is called as it loads")
	saved.stone.orb = 0
	ok(SaveSchema.unpack(s, p.cls, saved).stone.ten == 0, "not without the stone")

	for file in DirAccess.get_files_at("res://game/data/generated/classes"):
		if file.get_extension() == "tres":
			p = Progress.new_player(s, load("res://game/data/generated/classes/" + file), 15, Vector2(328, 420))
			var bad := []
			for f in p.cls.forks:
				for o in f.options:
					_pick(f.level, o.id)
					if Loadout.fork_name(p, f.ability_id) != o.display_name:
						bad.append(o.display_name)
			ok(not p.cls.forks.is_empty() and bad.is_empty() and Loadout.fork_due(p) == null, "%s: every side can be picked %s" % [p.cls.id, bad])
	print("skill choice checks: %d failed" % fails)
	quit(fails)
