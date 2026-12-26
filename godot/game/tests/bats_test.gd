extends SceneTree
## The crypt's own bats (behaviours/bat_ways.gd), headless:
##   godot --headless --path godot -s res://game/tests/bats_test.gd
## Asleep until someone comes within 3 tiles, awake in about 0.6 s, a bite about every 4 s with flitting off between, and home and
## asleep again once nobody is left to bite.

var fails := 0


func _check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	fails += 0 if ok else 1


func _initialize() -> void:
	var s := GameState.new(RulesTuning.load_default())
	s.rng.seed_to(5)
	s.enter_area("crypt")
	var auth := HostAuthority.new(s)
	var p := Progress.new_player(s, load("res://game/data/generated/classes/warrior.tres"), 7, s.map.start)
	var bats := s.mobs.filter(func(m: MobModel) -> bool: return m.type == &"cbat")
	var b: MobModel = bats[0]
	_check(bats.size() >= 6 and bats.all(func(m: MobModel) -> bool: return m.lying > 0.0), "%d bats, all asleep" % bats.size())
	var home := b.pos()
	var bites: Array[float] = []
	var drops := [0]
	s.events.listen(func(kind: StringName, d: Dictionary) -> void:
		if kind == &"bat_drops":
			drops[0] += 1
		if kind == &"mob_swing" and d.mob == b.id:
			bites.append(s.time))
	var stand := func(r: float) -> void:                  # an open spot that far off, in its sight
		for a in 32:
			var q := home + Vector2.from_angle(a * TAU / 32.0) * r
			if not s.map.blocked(q.x, q.y) and s.map.sight_clear(home.x, home.y, q.x, q.y):
				p.x = q.x
				p.y = q.y
				return
	stand.call(66.0)
	for i in 60:
		auth.step(GameState.TICK)
	_check(b.lying > 0.0 and drops[0] == 0, "you 4 tiles off: they sleep on")
	stand.call(34.0)
	var far := 0.0
	var ways := {}
	for i in 30 * 25:
		p.hp = p.max_hp()
		auth.step(GameState.TICK)
		ways[b.mem.get("bat", &"")] = true
		if bites.size() > 0:
			far = maxf(far, b.dist_to(p))
	_check(drops[0] >= 2, "someone close: the pack drops off the wall (%d)" % drops[0])
	var gaps: Array = range(1, bites.size()).map(func(i: int) -> float: return bites[i] - bites[i - 1])
	var mean: float = gaps.reduce(func(a: float, g: float) -> float: return a + g, 0.0) / maxi(1, gaps.size())
	_check(bites.size() >= 5 and mean > 3.9 and mean < 4.6, "a bite every %.1f s (4 in the web game)" % mean)
	_check(ways.has(&"off") and ways.has(&"hang") and ways.has(&"in") and far > 12.0 and far < 40.0, "it flits off between bites (up to %.0f px)" % far)
	p.x = s.map.start.x
	p.y = s.map.start.y
	for m in s.mobs:
		m.threat.clear()
		if m.state == &"chase":
			m.state = &"return"
	for i in 30 * 30:
		p.hp = p.max_hp()
		auth.step(GameState.TICK)
	_check(b.lying > 0.0 and b.pos().distance_to(home) < 1.0, "left alone: home and asleep again")
	print("%d failed" % fails)
	quit(1 if fails else 0)
