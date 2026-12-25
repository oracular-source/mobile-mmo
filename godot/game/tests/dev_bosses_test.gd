extends SceneTree
## Dev menu → Bosses, on the real rules: every class lands near every boss, levelled, dressed, whole, and unseen.
##   godot --headless --path godot -s res://game/tests/dev_bosses_test.gd

var fails := 0


func ok(c: bool, what: String) -> void:
	if not c:
		print("FAIL ", what)
		fails += 1


func _initialize() -> void:
	var t := RulesTuning.load_default()
	for cls in PlayerSwitch.ORDER:
		var s := GameState.new(t)
		s.rng.seed_to(5)
		s.enter_area("crossroads")
		var a := HostAuthority.new(s)
		var p := Progress.new_player(s, load(PlayerSwitch.CLASSES % cls), 3, s.map.start)
		a.submit(p.id, Intent.dev("boss:iris"))
		a.step(GameState.TICK)
		ok(s.map.id == "crossroads", "refused without the dev switch")
		a.dev = true
		for type: StringName in DevTools.BOSSES:
			var b: Dictionary = DevTools.BOSSES[type]
			a.submit(p.id, Intent.dev("boss:" + type))
			a.step(GameState.TICK)
			var m: MobModel = null
			for o in s.mobs:
				if o.type == type and not o.dead:
					m = o
			var tag := "%s %s: " % [cls, type]
			ok(s.map.id == b.area and m != null, tag + "in his area with him up")
			if m == null:
				continue
			ok(p.lvl >= m.lv and p.hp == p.max_hp(), tag + "level %d, whole" % p.lvl)
			ok(p.worn.size() >= 6, tag + "dressed (%d)" % p.worn.size())
			ok(p.dist_to(m) > 60.0 and p.dist_to(m) < 190.0 and not s.map.blocked(p.x, p.y), tag + "a short walk off (%d px)" % int(p.dist_to(m)))
			ok(b.area.begins_with("dungeon1") == s.run.on and s.run.chest.is_empty(), tag + "a fresh run in the dungeon")
			for i in 90:
				a.step(GameState.TICK)
			ok(not s.mobs.any(func(o: MobModel) -> bool: return o.state == &"chase"), tag + "nobody has noticed you after 3 s")
			ok(s.paths.steps_between(p.pos(), m.pos()) in range(1, 40), tag + "the way is open")
			if cls == &"warrior":
				print(tag, "lv ", p.lvl, " hp ", p.max_hp(), " worn ", p.worn.values().map(func(w: Dictionary) -> String: return "%s@%d" % [w.id, w.lv]))
	print("dev bosses: %d failed" % fails)
	quit(1 if fails else 0)
