extends SceneTree
## Brother Iris, his candle wisps and the finale, on the real rules with no screen:
##   godot --headless --path godot -s res://game/tests/boss_iris_test.gd
## His monsters aren't in the generated data yet, so they are written out here from js/data/mobs.js, and the sanctum is a
## bare room with its candlesticks and finale line (dungeon1_f2) at their real spots.

var fails := 0
var t := RulesTuning.load_default()
var warrior: ClassDef = load("res://game/data/generated/classes/warrior.tres")
var s: GameState
var a: HostAuthority
var p: PlayerModel
var m: MobModel
var iris: Iris
var log: Array = []


func ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


func def(id: StringName, hp: float, hpl: float, dmg: float, dmgl: float, speed: float, aggro: float, armor: float, reach: float, kinds: Array, rank := MonsterDef.Rank.NAMED) -> MonsterDef:
	var d := MonsterDef.new()
	d.id = id
	d.js_id = id
	d.display_name = String(id)
	d.hp = hp
	d.hp_per_level = hpl
	d.damage = dmg
	d.damage_per_level = dmgl
	d.speed = speed
	d.aggro = aggro
	d.armor = armor
	d.reach = reach
	d.rank = rank
	d.levels = Vector2i(15, 15)
	for k: StringName in kinds + [&"chase_and_swing"]:
		var b := BehaviourDef.new()
		b.kind = k
		b.can_end_tick = true
		d.behaviours.append(b)
	return d


## A fresh room with him at his spot and a level 15 Warrior; sanctum: the real room's id, candles and finale.
func room(sanctum := false, at := Vector2(272, 150)) -> void:
	s = GameState.new(t)
	s.rng.seed_to(11)
	s.monsters = {
		&"malrec": def(&"malrec", 240, 60, 4.2, 1.6, 26, 70, 0.1, 38, [&"candle_wake", &"iris_think", &"heal_cast", &"cast"], MonsterDef.Rank.BOSS),
		&"cwisp": def(&"cwisp", 30, 6, 0, 0, 11, 0, 0, 13, [], MonsterDef.Rank.NORMAL),
		&"deacon": def(&"deacon", 55, 22, 3.2, 1.45, 27, 56, 0.15, 17, [], MonsterDef.Rank.NORMAL),
		&"dead": def(&"dead", 26, 12, 2.4, 1.1, 18, 40, 0, 11, [], MonsterDef.Rank.NORMAL),
		&"prior": def(&"prior", 230, 58, 5, 2, 23, 60, 0.1, 26, [&"grasp"]),
		&"bellringer": def(&"bellringer", 210, 54, 5.6, 2.2, 25, 58, 0.15, 25, [&"toll"]),
	}
	s.monsters[&"cwisp"].gives_xp = false
	s.monsters[&"cwisp"].params = {"float": 1}
	var g := GameMap.arena()
	if sanctum:
		g.id = Iris.ROOM
		g.zone = "d2"
		g.finale = {"x0": 8, "y0": 1, "x1": 24, "y1": 12, "ring": 0}
		for c: Array in [[12, 3], [21, 3], [9, 6], [24, 6], [12, 10], [21, 10]]:
			g.objects.append({"kind": "candlestand", "tile": c})
		g._slow0 = g.slow_tile.duplicate()
		g.open_tile.resize(g.w * g.h)
		for ty in g.h:
			for tx in g.w:
				g.open_tile[ty * g.w + tx] = 0 if g.blocked(tx * 16 + 8, ty * 16 + 8) else 1
	s.set_map(g)
	a = HostAuthority.new(s)
	p = Progress.new_player(s, warrior, 15, at)
	p.hp = 1e6                                   # the checks read the damage, not whether you survive it
	m = put(&"malrec", Vector2(272, 74))
	iris = m.boss
	log = []
	s.events.listen(func(k: StringName, d: Dictionary) -> void: log.append([k, d]))


func put(type: StringName, at: Vector2, group := "") -> MobModel:
	var sp := SpawnPoint.new()
	sp.type = type
	sp.x = at.x
	sp.y = at.y
	sp.lv = Vector2i(15, 15)
	sp.no_respawn = true
	sp.group = group
	return s.spawn(sp)


func run(secs: float, until := Callable(), each := Callable()) -> bool:
	for i in int(secs * 30):
		if each.is_valid():
			each.call()
		p.hp = maxf(p.hp, 1.0)
		a.step(GameState.TICK)
		if until.is_valid() and until.call():
			return true
	return not until.is_valid()


func stand(at: Vector2) -> void:
	p.x = at.x
	p.y = at.y


func heard(k: StringName, label := "") -> Array:
	return log.filter(func(e: Array) -> bool: return e[0] == k and (label == "" or e[1].get("label", e[1].get("name", "")) == label))


func _initialize() -> void:
	var t0 := Time.get_ticks_msec()
	fires()
	ring()
	casts()
	wisps()
	opens()
	entrance()
	finale()
	print("Brother Iris checks: %d failed, %.1f s" % [fails, (Time.get_ticks_msec() - t0) / 1000.0])
	quit(1 if fails else 0)


func fires() -> void:
	room()
	run(3)
	ok(m.state != &"chase" or iris.breath_t > 0.0, "he waits until he notices you")
	room()
	Combat.engage(s, m, p)
	m.root = 999.0
	run(0.5)
	var c := m.pos()
	ok(absf(iris.fire_at[0].x - c.x + iris.fire_at[1].x - c.x) < 0.01 and iris.fire_h[0] > 8.0, "two fires go round him opposite ways")
	log.clear()
	run(1.2, Callable(), func() -> void: stand(iris.fire_at[0]))
	ok(heard(&"spell_hurt", "Circling fire").size() == 1, "touching a circling fire burns, once per 1.4 s")
	log.clear()
	run(5, Callable(), func() -> void: stand(m.pos() + Vector2(0, 100)))
	ok(heard(&"spell_hurt", "Circling fire").is_empty(), "standing clear of them doesn't")
	# How far out the breaths go: close, middle, far.
	room()
	Combat.engage(s, m, p)
	m.root = 999.0
	iris.sweep_cd = 999.0
	var far: Array[float] = [0.0, 0.0, 0.0]
	run(20.3, Callable(), func() -> void:
		stand(m.pos() + Vector2(0, 140))
		var i := int(iris.breath_t / 6.8) % 3
		far[i] = maxf(far[i], iris.ring_r))
	ok(absf(far[0] - 44) < 1.0 and absf(far[1] - 64) < 1.0 and absf(far[2] - 84) < 1.0, "the breaths go out close, middle, far (%.0f %.0f %.0f)" % far)


func ring() -> void:
	room(true)
	iris.entrance = &""
	s.run.keep[&"iris_woke"] = true
	Combat.engage(s, m, p)
	ok(run(15, func() -> bool: return not iris.move.is_empty()), "Ring of Fire starts")
	ok(iris.sweep_cd == 22.0 and s.time > 13.0, "from the first breath home after eight seconds, then every 22")
	log.clear()
	run(5.0, Callable(), func() -> void: stand(iris.fire_at[1]))
	ok(m.pos().distance_to(Iris.MIDDLE) < 1.0, "he glides to the middle for it")
	var burns := heard(&"spell_hurt", "Ring of Fire")
	ok(burns.size() >= 3 and heard(&"mob_swing").is_empty(), "a sweeping fire burns (%d times standing in it), and he doesn't swing" % burns.size())
	log.clear()
	run(1.0, Callable(), func() -> void: stand(m.pos() + Vector2(0, 14)))
	ok(heard(&"spell_hurt").is_empty(), "between the fires you're safe")
	m.stun = 1.0
	run(0.2)
	ok(iris.move.is_empty() and heard(&"iris_fires_falter").size() == 1, "a stun ends it")


func casts() -> void:
	room()
	Combat.engage(s, m, p)
	m.root = 999.0
	iris.sweep_cd = 999.0
	var away := func() -> void: stand(m.pos() + Vector2(0, 110))
	ok(run(8, func() -> bool: return not iris.cast.is_empty(), away) and iris.cast.name == "Ash Bolt", "out of reach, he casts Ash Bolt")
	ok(run(3, func() -> bool: return not iris.bolts.is_empty(), away), "it leaves his sleeve")
	var d0 := p.hp
	ok(run(2, func() -> bool: return iris.bolts.is_empty(), away) and heard(&"spell_hurt", "Ash Bolt").size() == 1 and p.hp < d0, "and hits when it gets there")
	run(9, func() -> bool: return not iris.cast.is_empty(), away)
	m.stun = 0.5
	run(0.1, Callable(), away)
	ok(iris.cast.is_empty() and heard(&"boss_interrupted").size() == 1, "a stun breaks it")
	log.clear()
	run(9, func() -> bool: return not iris.cast.is_empty(), away)
	run(2, func() -> bool: return iris.cast.is_empty(), func() -> void: stand(m.pos() + Vector2(0, 200)))
	ok(iris.bolts.is_empty() and heard(&"bolt_missed").size() == 1, "out of range when it goes: it falls short")
	log.clear()
	run(12, Callable(), func() -> void: stand(m.pos() + Vector2(0, 36)))
	ok(heard(&"boss_cast").is_empty() and not heard(&"mob_swing").is_empty(), "up close he swings instead")
	# Rite of Mending: his deacons only, below half.
	room()
	m.sp.group = "g"
	var dea := put(&"deacon", Vector2(230, 90), "g")
	Combat.engage(s, m, p)
	dea.root = 999.0
	dea.hp = dea.maxhp * 0.4
	m.hp = m.maxhp * 0.9
	iris.sweep_cd = 999.0
	iris._bolt_cd = 999.0
	run(9, func() -> bool: return not heard(&"boss_healed").is_empty())
	ok(is_equal_approx(dea.hp, Rules.js_round(dea.maxhp * 0.4 + dea.maxhp * 0.25)) and m.hp < m.maxhp, "Rite of Mending heals the hurt deacon by a quarter, never himself")
	dea.hp = dea.maxhp * 0.2
	run(12, func() -> bool: return not iris.cast.is_empty())
	m.stun = 0.5
	run(3)
	ok(heard(&"boss_healed").size() == 1 and heard(&"boss_interrupted").size() == 1, "a stun stops it")


func wisps() -> void:
	room(true)
	iris.entrance = &""
	s.run.keep[&"iris_woke"] = true
	Combat.engage(s, m, p)
	iris.sweep_cd = 999.0
	m.hp = m.maxhp * 0.8
	run(0.2)
	ok(heard(&"iris_wake").size() == 1 and s.mobs.size() == 1, "a sixth of his health gone: a candle flares")
	run(1)
	var w: MobModel = s.mobs[-1]
	var c: int = heard(&"iris_wake")[0][1].candle
	ok(w.type == &"cwisp" and w.state == &"drift" and iris.candle_dark(s, c), "its wisp sets off and that candle goes dark")
	Combat.hit_mob(s, w, 10.0, &"direct", "test", p)
	ok(w.state == &"drift" and heard(&"notice").size() <= 1, "hitting it doesn't make it fight")
	w.root = 2.0
	var at := w.pos()
	run(1)
	ok(w.pos() == at, "a root stops it")
	w.root = 0.0
	w.x = m.x + 30.0
	w.y = m.y
	var hp0 := m.hp
	ok(run(6, func() -> bool: return not heard(&"wisp_heals").is_empty()) and is_equal_approx(m.hp, hp0 + Rules.js_round(m.maxhp * 0.08)), "one that reaches him heals him 8%")
	run(0.2)
	ok(not s.mobs.has(w) and not iris.candle_dark(s, c) and heard(&"mob_killed").is_empty(), "and is gone, no kill")
	m.hp = m.maxhp * 0.6
	run(1.2)
	w = s.mobs[-1]
	ok(heard(&"iris_wake").size() == 2 and w.type == &"cwisp", "a second at two sixths")
	Combat.hit_mob(s, w, 9999.0, &"direct", "test", p)
	ok(w.dead and heard(&"mob_killed").size() == 1 and heard(&"mob_killed")[0][1].xp == 0, "it can be killed, for nothing")
	# He falls with one still out (no finale in this room).
	room()
	Combat.engage(s, m, p)
	m.hp = m.maxhp * 0.8
	run(1.5)
	Combat.hit_mob(s, m, 99999.0, &"direct", "test", p)
	run(1.2)
	ok(s.mobs.is_empty() and s.run.finale == null, "he dies: his wisps go out with him")
	ok(heard(&"mob_killed").size() == 1 and heard(&"mob_killed")[0][1].xp > 0, "outside the sanctum it is a plain kill")


func opens() -> void:
	room(true)
	iris.entrance = &""
	s.run.keep[&"iris_woke"] = true
	Combat.engage(s, m, p)
	m.hp = m.maxhp * 0.5
	run(0.1)
	ok(iris.open_t >= 0.0 and iris.stage(m) == &"breaking_open", "at half health he breaks open")
	log.clear()
	var hp0 := m.hp
	Combat.hit_mob(s, m, 50.0, &"direct", "test", p)
	ok(m.hp < hp0, "and can be hit all the while")
	m.stun = 1.0
	run(2.9, Callable(), func() -> void: stand(m.pos() + Vector2(0, 120)))
	ok(iris.lower_arms == 1.0 and iris.open_t > 2.9 and heard(&"mob_swing").is_empty(), "the arms come out, stunned or not; he does nothing else")
	run(1.4)
	ok(heard(&"iris_candle_lifts").size() == 6 and iris.candle_at(m, 0).what == &"float" and absf(iris.candle_at(m, 0).h - 58) < 2.0, "six candles float over his head")
	log.clear()
	m.hp = m.maxhp * 0.44
	run(2.5)
	ok(heard(&"iris_candle_out").size() == 1 and heard(&"iris_candle_heal").size() == 1 and iris.candle_at(m, 0).what == &"out", "at 44% the first burns out and heals him")
	ok(heard(&"iris_candle_heal")[0][1].amount == Rules.js_round(m.maxhp * 0.025), "by 2.5%")
	m.hp = m.maxhp * 0.04
	log.clear()
	run(1.4)
	var one := heard(&"iris_candle_out").size()
	m.hp = m.maxhp * 0.04
	run(1.6, Callable(), func() -> void: m.hp = m.maxhp * 0.04)
	ok(one == 1 and heard(&"iris_candle_out").size() == 2 and heard(&"iris_wake").is_empty(), "a big hit burns them one at a time; no more wisps")
	ok(run(8, func() -> bool: return not iris.move.is_empty(), func() -> void: m.hp = m.maxhp * 0.3) and iris.move.k == &"sweep2", "his Ring of Fire is the quicker one")
	# You fall: he goes home whole.
	Combat.player_die(s, p, m)
	ok(run(12, func() -> bool: return m.state == &"idle"), "you fall: he goes home")
	run(0.1)
	ok(iris.open_t < 0.0 and m.hp == m.maxhp and iris.move.is_empty() and iris.burnt.is_empty() and iris.candle_at(m, 0).what == &"stand" and iris.entrance == &"", "and is as he was at the start, already up")


func entrance() -> void:
	room(true)
	m.sp.group = "g"
	var dea := put(&"deacon", Vector2(216, 90), "g")
	run(4)
	ok(iris.entrance == &"pray" and m.pos() == Vector2(272, 74) and dea.pos() == Vector2(216, 90) and dea.state == &"idle", "76 px off: the empty robe and his deacon lie still")
	stand(Vector2(272, 128))
	run(1)
	ok(iris.entrance == &"rise" and m.state == &"idle" and dea.state == &"idle", "54 px: he rises, not fighting yet")
	run(1.7)
	ok(iris.entrance == &"" and m.state == &"chase" and dea.state == &"chase" and iris.candle_stage == 4, "then he and his deacon turn on you")
	ok(heard(&"iris_candles_lit").size() == 4, "the candles caught in four rings")
	room(true)
	m.sp.group = "g"
	dea = put(&"deacon", Vector2(216, 90), "g")
	run(0.2)
	Combat.hit_mob(s, dea, 10.0, &"direct", "test", p)
	run(0.2)
	ok(iris.entrance == &"rise", "hitting a deacon wakes him")
	run(3)
	var again := put(&"malrec", Vector2(200, 200))
	run(0.1)
	ok((again.boss as Iris).entrance == &"", "once a run")


func _down() -> void:
	Combat.hit_mob(s, m, 99999.0, &"direct", "test", p)


func finale() -> void:
	room(true, Vector2(272, 170))
	s.run.keep[&"iris_woke"] = true
	Combat.engage(s, m, p)
	run(0.2)
	_down()
	ok(heard(&"finale_starts").size() == 1 and heard(&"mob_killed").is_empty() and p.target_id == -1, "he falls: the finale, and his payout waits")
	var f := s.run.finale
	var be := s.mob(f.bell)
	var pr := s.mob(f.prior)
	ok(be.maxhp == Rules.js_round((210 + 54 * 15) * 0.75) and be.pos() == Vector2(228, 88) and pr.pos() == Vector2(316, 88), "the Bellringer and the Prior stand either side, at three quarters health")
	run(2.9)
	ok(be.pos() == Vector2(228, 88) and pr.pos() == Vector2(316, 88), "three seconds taking shape")
	run(0.4)
	ok(s.map.slow_at(100 * 2.0, 100) and s.map.slow_at(272, 170) and s.paths.slow_x == 0.5, "the room is under water, and it is slow going")
	be.root = 999.0
	pr.root = 999.0
	stand(Vector2(272, 170))
	var y0 := p.y
	run(1.0)
	ok(p.y < y0 - 3.0 and p.y > y0 - 8.0, "the water drags you toward the Prior (%.1f px a second)" % (y0 - p.y))
	# Turns: never both at once.
	var both := 0
	var order: Array = []
	for i in 30 * 30:
		stand(Vector2(272, 150))
		p.hp = 1e6
		a.step(GameState.TICK)
		if be.boss and pr.boss and not be.boss.cast.is_empty() and not pr.boss.cast.is_empty():
			both += 1
	for e in heard(&"boss_cast"):
		order.append(e[1].name)
	var swap := true
	for i in range(1, order.size()):
		swap = swap and order[i] != order[i - 1]
	if be.boss:
		ok(both == 0 and order.size() >= 4 and swap, "they take turns, never both at once: %s" % [order])
	else:
		print("skip the turns: prior.gd and bellringer.gd aren't here yet")
	# Everyone down: it waits.
	Combat.player_die(s, p, be)
	run(0.1)
	ok(f.state == &"armed" and not s.map.slow_at(272, 170) and s.paths.slow_x == t.wade, "you fall: the water sinks")
	run(0.2)
	ok(s.mobs.is_empty(), "and the two go, with whatever they called up")
	p.dead = false
	p.hp = 1e6
	stand(Vector2(272, 260))
	run(1)
	ok(f.state == &"armed", "waking outside the sanctum: nothing yet")
	stand(Vector2(272, 150))
	run(0.1)
	ok(f.state == &"on" and heard(&"finale_starts").size() == 2, "walking back in starts it again")
	run(4)
	# The Prior first: the water goes with him.
	log.clear()
	Combat.hit_mob(s, s.mob(f.prior), 99999.0, &"direct", "test", p)
	run(4.5)
	ok(heard(&"finale_drains").size() == 1 and not s.map.slow_at(272, 170) and f.state == &"on", "the Prior falls first: the water drains")
	var pays := heard(&"mob_killed").size()
	Combat.hit_mob(s, s.mob(f.bell), 99999.0, &"direct", "test", p)
	run(0.1)
	var last: Array = heard(&"mob_killed")[-1]
	ok(f.state == &"done" and pays == 1 and last[1].type == &"malrec" and last[1].xp > 0, "both down: now his death counts")
	ok(heard(&"dungeon_cleared").size() == 1 and heard(&"dungeon_cleared")[0][1].x == 272.0 and s.run.chest.y == 88.0, "and the dungeon is cleared where he stood")
	# The Bellringer first: wading to the end.
	room(true, Vector2(272, 150))
	s.run.keep[&"iris_woke"] = true
	run(0.1)
	_down()
	run(4)
	Combat.hit_mob(s, s.mob(s.run.finale.bell), 99999.0, &"direct", "test", p)
	run(2)
	ok(s.map.slow_at(272, 170), "the Bellringer first: the water stays")
	var foot := s.run.finale.bell_foot
	ok(heard(&"bell_lands").size() == 1 and s.map.blocked(foot.get_center().x, foot.get_center().y) and not s.map.blocked(p.x, p.y), "his bell lies solid where it fell, nobody inside it")
	var free := s.map.solid.count(1)
	Combat.player_die(s, p, s.mob(s.run.finale.prior))
	run(0.1)
	p.dead = false
	p.hp = 1e6
	stand(Vector2(272, 150))
	run(0.1)
	ok(s.run.finale.state == &"on" and s.map.solid.count(1) == free - foot.get_area(), "another try takes it away")
	run(4)
	Combat.hit_mob(s, s.mob(s.run.finale.bell), 99999.0, &"direct", "test", p)
	run(2)
	Combat.hit_mob(s, s.mob(s.run.finale.prior), 99999.0, &"direct", "test", p)
	run(1)
	ok(s.run.finale.state == &"done" and s.map.slow_at(272, 170) and s.paths.slow_x == t.wade, "won: it stays for good, only the ordinary wading")
	# Leaving mid-finale puts it back to wait.
	room(true)
	s.run.keep[&"iris_woke"] = true
	run(0.1)
	_down()
	run(1)
	run(3)
	var home := s.map
	s.run.finale.leaving(s)                      # DungeonRun.leaving calls it before the next floor comes in
	ok(s.run.finale.state == &"armed" and not home.slow_at(272, 170), "walking out mid-finale: it waits, dry")
