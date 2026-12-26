extends SceneTree
## What you've explored: uncovered as you walk, kept per area and character, saved small.
## godot --headless --path godot -s res://game/tests/explored_test.gd

var fails := 0


func ok(good: bool, what: String) -> void:
	print(("ok   " if good else "FAIL ") + what)
	fails += 0 if good else 1


func _initialize() -> void:
	var s := GameState.new(RulesTuning.load_default())
	var a := HostAuthority.new(s)
	var found: Array = []
	var news := [0]
	s.events.listen(func(k: StringName, d: Dictionary) -> void:
		if k == &"place_found":
			found.append(d.name)
		news[0] += 1 if k == &"explored" else 0)
	s.enter_area("crossroads")
	var war: ClassDef = load("res://game/data/generated/classes/warrior.tres")
	var p := Progress.new_player(s, war, 5, s.map.start)
	a.step(GameState.TICK)
	var at := Vector2i(p.pos() / GameMap.T)
	ok(Explored.has_seen(p, "crossroads", at.x, at.y) and Explored.has_seen(p, "crossroads", at.x, at.y - 7), "a circle around you is uncovered")
	ok(not Explored.has_seen(p, "crossroads", at.x, at.y - 9), "and nothing past it")
	var n: int = news[0]
	for i in 30:
		a.step(GameState.TICK)
	ok(news[0] == n, "standing still uncovers nothing and says nothing")
	for id: String in Places.all().areas:
		var d := Places.of(id)
		s.enter_area(id)
		ok(s.map.w == int(d.w) and s.map.h == int(d.h), "%s: the map picture and the area are the same size" % id)
		for q: Dictionary in d.pins:
			found.clear()
			p.x = (q.x + 0.5) * GameMap.T
			p.y = (q.y + 0.5) * GameMap.T
			var knew := Explored.has_seen(p, id, int(q.x), int(q.y))
			Explored.tick(s, p)
			if not knew:
				ok(found.has(q.name), "%s: finding %s is said" % [id, q.name])
	var t0 := Time.get_ticks_usec()
	for i in 200:
		p.x = (5 + i % 40) * 16.0
		p.y = (5 + i / 40 * 5) * 16.0
		Explored.tick(s, p)
	print("a step onto a new tile: %.3f ms" % ((Time.get_ticks_usec() - t0) / 200000.0))
	var saved: Dictionary = JSON.parse_string(JSON.stringify(Explored.pack(p)))
	print("saved for ten areas: %d letters" % JSON.stringify(saved).length())
	var q := PlayerModel.new()
	saved["crypt"] = "9x9:AAAA"
	saved["nowhere"] = "1x1:AA=="
	Explored.unpack(q, saved)
	ok(q.explored.crossroads == p.explored.crossroads and q.explored.wolfwood == p.explored.wolfwood, "it comes back from the save exactly")
	ok(not q.explored.has("crypt") and not q.explored.has("nowhere"), "a map that changed size starts dark, an unknown one is dropped")
	print("explored checks: %d failed" % fails)
	quit(1 if fails else 0)
