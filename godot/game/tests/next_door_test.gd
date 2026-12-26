extends SceneTree
## Seeing over a joined border, and walking over it (rules/next_door.gd):  godot --headless --path godot -s res://game/tests/next_door_test.gd

const D := GameState.TICK
var fails := 0
var t := RulesTuning.load_default()
var s: GameState
var a: HostAuthority
var p: PlayerModel


func ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


func _initialize() -> void:
	for id: String in ["crossroads", "town1", "graveyard", "wolfwood", "chapel"]:
		_borders(id)
	_kills()
	_home()
	_alone()
	print("next door checks: %d failed" % fails)
	quit(1 if fails else 0)


func _start(area: String) -> void:
	s = GameState.new(t)
	s.rng.seed_to(11)
	s.enter_area(area)
	a = HostAuthority.new(s)
	p = Progress.new_player(s, load("res://game/data/generated/classes/warrior.tres"), 15, s.map.start)


func _run(secs: float) -> void:
	for i in int(secs / D):
		a.step(D)


func _spots(w: GameState) -> Dictionary:
	var out := {}
	for m in w.mobs:
		out[m.id] = [m.pos(), m.lv, m.hp, m.type]
	return out


## Stands on the way out over that border and lets the rules carry them.
func _walk_over(e: Dictionary) -> bool:
	var tile: Array = e.trigger_tiles[e.trigger_tiles.size() / 2]
	p.exit_guard = -1
	p.at_exit = -1
	p.x = tile[0] * 16 + 8
	p.y = tile[1] * 16 + 8
	for i in 60:
		a.step(D)
		if s.map.id == e.to:
			return true
	return false


func _borders(id: String) -> void:
	_start(id)
	for e: Dictionary in s.map.exits:
		if not e.has("joined"):
			continue
		_start(id)
		_run(0.1)
		var what := "%s to %s (%s)" % [id, e.to, e.name]
		ok(s.next.has(e.to), what + ": they are there before you cross")
		var w: GameState = s.next[e.to]
		var tile: Array = e.trigger_tiles[e.trigger_tiles.size() / 2]
		Travel.place(s, p, Vector2(tile[0] * 16 + 8, tile[1] * 16 + 8) - Vector2(32, 0) * (1 if e.joined == "east" else -1 if e.joined == "west" else 0)
			- Vector2(0, 32) * (1 if e.joined == "south" else -1 if e.joined == "north" else 0))
		p.at_exit = -1
		var was := _spots(w)
		_run(8.0)
		if s.map.id != id:
			ok(false, what + ": still here")
			continue
		if not was.is_empty():
			ok(w.mobs.any(func(m: MobModel) -> bool: return m.pos() != was[m.id][0]), what + ": they stroll while you watch")
		var before := _spots(w)
		var mine := s.mobs.map(func(m: MobModel) -> int: return m.id)
		ok(_walk_over(e), what + ": over")
		var same := s.mobs.all(func(m: MobModel) -> bool: return before.has(m.id) and before[m.id][1] == m.lv and before[m.id][2] == m.hp and before[m.id][0].distance_to(m.pos()) < 12.0)
		ok(s.mobs.size() == before.size() and same, what + ": the same monsters, same place, level and health (%d)" % s.mobs.size())
		ok(s.next.has(id) and s.next[id].mobs.all(func(m: MobModel) -> bool: return m.id in mine), what + ": and yours wait behind you")
		ok(s.next.keys().all(func(k: String) -> bool: return NextDoor._meets(s.map, k)), what + ": nobody else is kept")
		ok(s.player(p.id) == p and s.rooms != null and s.rooms.map == s.map, what + ": you, and the area's rooms")


## Killed ones stay dead on both sides and come back on their clock; a fight is dropped, and its monster walks home and heals.
func _kills() -> void:
	_start("crossroads")
	_run(0.1)
	var out: Dictionary = s.map.exits.filter(func(e: Dictionary) -> bool: return e.to == "graveyard")[0]
	var dead: MobModel = s.mobs[0]
	var sp := dead.sp
	Combat.hit_mob(s, dead, 9999.0, &"direct", "test", p)
	ok(dead.dead and sp.timer > 5.0, "one falls")
	var foe: MobModel = s.mobs[1]
	foe.maxhp = 500.0
	foe.hp = 300.0
	foe.x += 90.0
	Combat.engage(s, foe, p)
	foe.stun = 9.0
	var n := s.mobs.size()
	_walk_over(out)
	var w: GameState = s.next["crossroads"]
	ok(w.mobs.size() == n - 1 and sp.mob == null, "it stays dead behind you")
	ok(foe.state == &"return" and foe.threat.is_empty() and foe.stun == 0.0, "the one you fought lets go")
	ok(not s.mobs.has(foe) and not Combat.in_combat(s, p), "and can't follow you over")
	_run(30.0)
	ok(foe.state == &"idle" and foe.hp == foe.maxhp and foe.pos().distance_to(Vector2(foe.hx, foe.hy)) < 40.0, "it walks home and heals")
	var left := sp.timer
	_run(5.0)
	ok(sp.mob != null or absf(left - sp.timer - 5.0) < 0.1, "the dead one's clock runs on")
	sp.timer = minf(sp.timer, 1.0)
	_run(1.5)
	ok(sp.mob != null and w.mobs.has(sp.mob), "and it comes back there")


## Waking after death, or any way in but the border: fresh, as always.
func _home() -> void:
	_start("crossroads")
	_run(0.1)
	var was := s.mobs.map(func(m: MobModel) -> int: return m.id)
	Travel.go(s, p, "graveyard", "")
	ok(not s.next.has("crossroads"), "a jump leaves nobody waiting")
	Travel.go(s, p, "crossroads", "")
	ok(s.mobs.all(func(m: MobModel) -> bool: return not m.id in was), "and finds everyone fresh")
	Travel.go(s, p, "rat_tunnel", "")
	_run(0.2)
	ok(s.next.is_empty(), "nothing next to a tunnel")


## Together there is none of this yet, and alone a fight rolls the same dice as before.
func _alone() -> void:
	_start("crossroads")
	_run(0.1)
	var w := Worlds.new(s, a, p.id)
	_run(0.1)
	ok(s.next.is_empty(), "with friends: off")
	w.close()
	_run(0.1)
	ok(s.next.size() == 3, "alone again: back (%d)" % s.next.size())
	var t0 := Time.get_ticks_usec()
	_run(10.0)
	var ms := (Time.get_ticks_usec() - t0) / 1000.0 / 300.0
	var keep := s.map.joins
	s.map.joins = []
	t0 = Time.get_ticks_usec()
	_run(10.0)
	var bare := (Time.get_ticks_usec() - t0) / 1000.0 / 300.0
	s.map.joins = keep
	print("     a tick: %.2f ms with neighbours, %.2f without" % [ms, bare])
	s.forget_areas()
	s.enter_area("crossroads")
	t0 = Time.get_ticks_usec()
	NextDoor.open(s)
	print("     making all three the first time: %.0f ms" % ((Time.get_ticks_usec() - t0) / 1000.0))
	s.next.clear()
	t0 = Time.get_ticks_usec()
	NextDoor.open(s)
	print("     and again: %.1f ms" % ((Time.get_ticks_usec() - t0) / 1000.0))
