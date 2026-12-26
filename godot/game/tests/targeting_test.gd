extends SceneTree
## Next, Back, Tab, what happens when your target dies, Auto, and the eight buttons' own rules, with no screen (1 s):
##   godot --headless --path godot -s res://game/tests/targeting_test.gd

var fails := 0
var t := RulesTuning.load_default()
var s: GameState
var a: HostAuthority
var p: PlayerModel
var heard: Array[StringName] = []


func ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


## A fresh arena with rats at these distances to your right.
func arena(cls: String, lv: int, at: Array) -> void:
	s = GameState.new(t)
	s.rng.seed_to(11)
	s.set_map(GameMap.arena())
	a = HostAuthority.new(s)
	p = Progress.new_player(s, load("res://game/data/generated/classes/%s.tres" % cls), lv, s.map.start)
	p.xp_frozen = true
	heard = []
	s.events.listen(func(k: StringName, _d: Dictionary) -> void: heard.append(k))
	for dx: float in at:
		var sp := SpawnPoint.new()
		sp.type = &"rat"
		sp.lv = Vector2i(1, 1)
		sp.x = p.x + dx
		sp.y = p.y
		sp.no_respawn = true
		s.spawns.append(sp)
		s.spawn(sp)


func send(i: Intent) -> void:
	a.submit(p.id, i)
	a.step(GameState.TICK)


func opt(what: StringName, v: String) -> void:
	send(Intent.option_value(what, v))


func run(secs: float) -> void:
	for i in int(secs * 30):
		a.step(GameState.TICK)


func _initialize() -> void:
	stepping()
	when_it_dies()
	auto()
	bar()
	print("targeting: %d failed" % fails)
	quit(1 if fails else 0)


func stepping() -> void:
	arena("warrior", 5, [60.0, 30.0, 90.0, 400.0])
	for m in s.mobs:
		m.stun = 99.0                          # so the order stays put
	var near := s.mobs[1].id
	var mid := s.mobs[0].id
	var far := s.mobs[2].id
	var went: Array[int] = []
	for i in 4:
		send(Intent.target_step(1))
		went.append(p.target_id)
	ok(went == [near, mid, far, near], "Next goes nearest first and round again, never the one out of reach")
	send(Intent.target_step(-1))
	ok(p.target_id == far, "Back is Next in reverse")
	p.target_id = -1
	send(Intent.target_step(-1))
	ok(p.target_id == far, "Back with nothing picked starts at the far end")
	p.target_id = -1
	went = []
	for i in 3:
		send(Intent.target_step(1, Vector2(500, 500)))
		went.append(p.target_id)
	send(Intent.target_step(-1, Vector2(500, 500)))
	ok(went == [near, mid, far] and p.target_id == mid, "Tab walks outward, Shift+Tab goes back one")
	s.mobs[1].lying = 1.0
	p.target_id = -1
	send(Intent.target_step(1))
	ok(p.target_id == mid, "one waiting in the ground isn't picked")
	arena("warrior", 5, [])
	send(Intent.target_step(1))
	ok(heard.has(&"no_targets") and p.target_id == -1, "nobody near: it says so")


## Your target dies with another one on you.
func _kill(how: String, auto_on := "true") -> MobModel:
	arena("warrior", 8, [14.0, 16.0, 100.0])
	for m in s.mobs:
		m.maxhp = 5000.0
		m.hp = 5000.0
	if how != "":
		opt(&"nextTgt", how)
		opt(&"autoCast", auto_on)
	send(Intent.set_target(s.mobs[0].id))
	Combat.engage(s, s.mobs[1], p)
	run(0.3)
	KillPayout.kill(s, s.mobs[0], p)
	run(0.1)
	return s.mobs[1]


func when_it_dies() -> void:
	var m := _kill("")
	ok(p.target_id == -1, "nobody told any settings: nothing is picked (the sims)")
	m = _kill("off")
	ok(p.target_id == -1, "off: nothing is picked")
	m = _kill("pick")
	var hp := m.hp
	run(4.0)
	ok(p.target_id == m.id and m.hp == hp, "pick: the one fighting you is selected and Auto leaves it alone")
	send(Intent.set_target(m.id))
	run(4.0)
	ok(m.hp < hp, "...until you tap it")
	m = _kill("pick")
	hp = m.hp
	send(Intent.cast_slot(0))
	run(5.0)
	ok(p.held_id == -1 and m.hp < hp, "...or cast")
	m = _kill("hit")
	hp = m.hp
	run(4.0)
	ok(p.target_id == m.id and m.hp < hp, "hit: selected and attacked")
	m = _kill("hit")
	ok(p.target_id != s.mobs[-1].id, "never one that isn't fighting")


func auto() -> void:
	arena("warrior", 5, [14.0])
	var m := s.mobs[0]
	m.maxhp = 5000.0
	m.hp = 5000.0
	send(Intent.set_target(m.id))
	run(3.0)
	ok(m.hp == 5000.0, "without Auto a target is only a target")
	opt(&"autoCast", "true")
	run(2.0)
	ok(m.hp < 5000.0, "Auto swings at your target by itself")
	opt(&"autoRoot", "false")
	m.root = 60.0
	m.root_brk = 0.0001
	var hp := m.hp
	run(3.0)
	ok(m.hp == hp or m.root <= 0.0, "not at a rooted one when that's off")
	Combat.player_die(s, p, null)
	ok(p.auto_attack, "Auto is still on after a death")
	opt(&"mezPick", "near")
	Combat.respawn(s, p)
	opt(&"mezPick", "near")
	ok(p.mez_nearest_add, "sleep goes on the nearest add")


func bar() -> void:
	arena("magician", 12, [])
	var was := p.loadout.duplicate()
	send(Intent.swap_slots(0, 3))
	ok(p.loadout[0] == was[3] and p.loadout[3] == was[0] and p.main_attack().id == was[3], "two buttons trade places")
	send(Intent.set_slot(5, was[0]))
	ok(p.loadout[5] == was[0] and p.loadout[3] == was[5], "a spell already on the bar trades places")
	send(Intent.set_slot(6, &""))
	ok(p.loadout[6] == &"", "a button can be emptied")
	send(Intent.swap_slots(0, 6))
	send(Intent.set_slot(0, &""))
	send(Intent.set_slot(6, p.loadout[0]))
	ok(p.loadout[0] == was[3] and heard.count(&"bar_refused") == 3, "but the main one must hold a spell")
	send(Intent.set_slot(6, was[6]))
	ok(p.loadout[6] == was[6], "a learned spell goes onto an empty button")
	send(Intent.set_slot(6, &"palm"))
	ok(p.loadout[6] == was[6], "another class's doesn't")
	p.queued = {"a": p.ability(p.loadout[2]), "until": s.time + 9.0}
	p.gcd = 1.0
	send(Intent.cast_slot(2))
	ok(p.queued.is_empty(), "tapping the waiting spell takes it back")
