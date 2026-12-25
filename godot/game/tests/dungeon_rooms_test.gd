extends SceneTree
## Dungeon 1's rooms on the real maps: the flood, doors and walk grids, seals, the Prior's locked room, chests, the run.
##   godot --headless --path godot -s res://game/tests/dungeon_rooms_test.gd
## Needs both floors: python3 tools/godot_import_map.py dungeon1 and dungeon1_f2 (skips with a message without them).
## Their monsters are stand-ins (the crossroads' rats and beetles under the dungeon's names): the rooms are what's tested.

const F1 := "dungeon1"
const F2 := "dungeon1_f2"
var fails := 0
var t := RulesTuning.load_default()
var warrior: ClassDef = load("res://game/data/generated/classes/warrior.tres")


func ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


func _initialize() -> void:
	if not AreaStore.has(F1) or not AreaStore.has(F2):
		print("skipped: Dungeon 1's maps aren't imported (python3 tools/godot_import_map.py dungeon1, then dungeon1_f2)")
		quit(0)
		return
	grids()
	flood()
	prior_room()
	run_of_two_floors()
	small_rooms()
	print("dungeon room checks: %d failed" % fails)
	quit(1 if fails else 0)


func same_grid(a: Pathing, b: Pathing) -> bool:
	a.warm()
	b.warm()
	var p := a.baked()
	var q := b.baked()
	return p.open == q.open and p.no == q.no and p.nbr == q.nbr


## A door shutting redoes only the tiles round it, and gets exactly what a whole rebuild would.
func grids() -> void:
	for id: String in [F1, F2]:
		var m := AreaStore.load_map(id, t)
		m.restore()                              # its seals start shut: open them, to compare with the bare ground
		var built := m.solid.duplicate()
		var paths := Pathing.new(m, t.wade)
		paths.warm()
		var worst := 0
		var good := true
		var doors: Array[Rect2i] = [Rect2i(22, 16, 2, 1), Rect2i(21, 1, 4, 2), Rect2i(0, 0, 1, 1)]
		if id == F2:
			doors = [Rect2i(16, 29, 2, 2), Rect2i(15, 20, 1, 1)]
		for d in doors:
			m.shut_tiles(d)
			var t0 := Time.get_ticks_usec()
			paths.warm()
			worst = maxi(worst, Time.get_ticks_usec() - t0)
			good = good and same_grid(paths, Pathing.new(m, t.wade)) and m.blocked(d.position.x * 16 + 8, d.position.y * 16 + 8)
		m.open_tiles(doors[0])
		good = good and same_grid(paths, Pathing.new(m, t.wade))
		ok(good, "%s: a door's walk grid update matches a full rebuild (slowest %.1f ms)" % [id, worst / 1000.0])
		m.restore()
		ok(m.solid == built and same_grid(paths, Pathing.new(m, t.wade)), "%s: restore puts every tile back as built" % id)


func flood() -> void:
	var s := GameState.new(t)
	var m := AreaStore.load_map(F2, t)
	s.map = m
	var pool := m.slow_tile.duplicate()
	var room := Rect2i(int(m.finale.x0), int(m.finale.y0), int(m.finale.x1 - m.finale.x0) + 1, int(m.finale.y1 - m.finale.y0) + 1)
	var floor_tiles := Flood.dry_floor(m, room)
	ok(floor_tiles.size() > 120 and not floor_tiles.has(Vector2i(8, 1)), "the sanctum's open floor: %d tiles, no walls" % floor_tiles.size())
	var rise := func() -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		for i in floor_tiles.size():
			out.append({"x": floor_tiles[i].x, "y": floor_tiles[i].y, "at": 3.0 * i / floor_tiles.size()})
		return out
	var f := Flood.new(m)
	var run := func(secs: float) -> void:
		for i in roundi(secs * 30):
			f.tick(s, GameState.TICK)
	var v := m.version
	f.start_rise(s, rise.call())
	run.call(1.5)
	ok(f.state == Flood.State.RISING and absi(f.wet.size() * 2 - floor_tiles.size()) < 40, "half way up, half the floor is wading water")
	run.call(1.6)
	var last := floor_tiles[-1]
	ok(f.state == Flood.State.FULL and m.slow_at(last.x * 16 + 8, last.y * 16 + 8) and m.version == v, "full, and no walk grid was touched")
	f.sink_now(s)
	ok(f.state == Flood.State.DRY and m.slow_tile == pool, "sinking puts the floor back and leaves the cistern's pool")
	f.start_rise(s, rise.call())
	run.call(1.0)
	f.hurry(0.5)
	run.call(1.0)
	ok(f.state == Flood.State.FULL, "hurried, the rest comes in at once")
	f.drain(s, Vector2(17 * 16, 6 * 16))
	run.call(1.0)
	ok(not m.slow_at(8.5 * 16, 6.5 * 16) and m.slow_at(17 * 16, 6 * 16), "draining: the edges are dry, the middle isn't yet")
	run.call(3.1)
	ok(f.state == Flood.State.DRY and m.slow_tile == pool and not f.drained, "gone after 4 s, the cistern's pool still there")


# --- on the running game ---------------------------------------------------------------------------------------------

func world(area: String) -> Array:
	var s := GameState.new(t)
	s.rng.seed_to(7)
	t.raw.CHEST_ODDS["dungeon1"] = {"unc": 0.6, "rare": 0.15, "cu": 34, "lv": 15}   # items.js:261
	for id: String in [F1, F2, "chapel"]:
		for q: Dictionary in AreaStore.load_map(id, t).spawns if AreaStore.has(id) else []:
			if s.monsters.has(StringName(q.type)):
				continue
			var d: MonsterDef = load("res://game/data/generated/monsters/rat.tres").duplicate()
			d.id = StringName(q.type)
			d.aggro = 0.0
			s.monsters[d.id] = d
	s.enter_area(area)
	tame(s)
	var a := HostAuthority.new(s)
	var p := Progress.new_player(s, warrior, 15, s.map.start)
	var log: Array = []
	s.events.listen(func(k: StringName, d: Dictionary) -> void: log.append([k, d]))
	return [s, a, p, log]


## The bosses' own scripts have their own tests; here they stand still unless a check gives one back.
func tame(s: GameState) -> void:
	for m in s.mobs:
		m.boss = null


func run(a: Authority, secs: float) -> void:
	for i in roundi(secs * 30):
		a.step(GameState.TICK)


func heard(log: Array, k: StringName) -> Array:
	return log.filter(func(e: Array) -> bool: return e[0] == k)


func put(p: PlayerModel, tx: float, ty: float) -> void:
	p.x = tx * 16 + 8
	p.y = ty * 16 + 8
	p.goal = Vector2.INF


func one(s: GameState, type: StringName) -> MobModel:
	for m in s.mobs:
		if m.type == type and not m.dead:
			return m
	return null


func prior_room() -> void:
	var w := world(F1)
	var s: GameState = w[0]
	var a: HostAuthority = w[1]
	var p: PlayerModel = w[2]
	var log: Array = w[3]
	var lock: LockedRoom = s.rooms.locks[0]
	var f := s.rooms.flood
	ok(s.map.blocked(22 * 16, 2 * 16) and not s.map.blocked(22 * 16 + 8, 16 * 16 + 8), "the way down is under water, the door is open")
	put(p, 22, 14.5)
	run(a, 0.1)
	ok(not lock.shut, "on the doorstep nothing happens")
	put(p, 22, 12)
	run(a, 0.1)
	ok(lock.shut and s.map.blocked(22 * 16 + 8, 16 * 16 + 8) and heard(log, &"lock_shut").size() == 1, "two steps in, the portcullis drops")
	ok(s.paths.steps_between(p.pos(), s.map.start) == Pathing.FAR, "and there is no way round it")
	run(a, 1.5)
	var half := s.map.slow_tile.count(1)
	run(a, 1.7)
	ok(f.state == Flood.State.FULL and Flood.dry_floor(s.map, lock.room).is_empty() and half < s.map.slow_tile.count(1), "in 3 s the whole floor is water")
	Combat.player_die(s, p, null)
	run(a, 0.1)
	var built: PackedByteArray = AreaStore.load_map(F1, t).slow_tile
	ok(not lock.shut and s.map.slow_tile == built and not heard(log, &"lock_opened")[0][1].won, "you die: the water sinks back and the door lifts")
	Combat.respawn(s, p)
	put(p, 22, 12)
	run(a, 1.0)
	ok(lock.shut and f.state == Flood.State.RISING, "the next try starts the same")
	# A friend outside: the door waits for them, unless he's pulled.
	Combat.player_die(s, p, null)
	run(a, 0.1)
	Combat.respawn(s, p)
	var friend := Progress.new_player(s, warrior, 15, s.map.start)
	put(p, 22, 12)
	run(a, 0.2)
	ok(not lock.shut, "with a friend still outside it waits")
	var prior := one(s, &"prior")
	Combat.engage(s, prior, p)
	run(a, 0.1)
	ok(lock.shut, "pull him and it drops anyway")
	Combat.player_die(s, p, null)
	put(friend, 20, 12)
	run(a, 0.1)
	ok(lock.shut, "one of two dead: the room stays shut")
	Combat.respawn(s, p)
	s.players.erase(friend.id)
	put(p, 22, 12)
	run(a, 3.5)
	# He vanishes: chest where he stood, the kill lands when his animation is over.
	prior.boss = Bosses.make(&"prior")
	Combat.hit_mob(s, prior, 9999.0, &"direct", "test", p)
	run(a, 0.1)
	var c: RoomChest = s.rooms.chests[-1]
	ok(s.rooms.chests.size() == 2 and c.pop_at > s.time, "a chest will drop in where he vanished (the hall's own stays)")
	put(p, c.x / 16 - 0.5, c.y / 16 - 0.5)
	var copper := p.copper
	run(a, 2.0)
	ok(c.opened.is_empty() and lock.shut and f.state == Flood.State.FULL, "not there yet, and the water waits for his wail to end")
	run(a, 0.4)
	ok(lock.done and f.state == Flood.State.DRAINING and not s.map.blocked(22 * 16, 2 * 16) and not s.map.blocked(22 * 16 + 8, 16 * 16 + 8), "his end opens the door and the way down, and the water drains")
	run(a, 0.3)
	var got := heard(log, &"chest_opened")
	ok(got.size() == 1 and got[0][1].coin >= 34 and got[0][1].coin < 68 and p.copper >= copper + 34 and got[0][1].items.size() >= 1, "the chest opens once it has landed: copper and gear")
	run(a, 3.5)
	ok(f.drained and s.map.slow_tile.count(1) == 0, "4 s later all of it is gone, his old pool too")
	put(p, 22, 12)
	run(a, 0.5)
	ok(not lock.shut and s.paths.steps_between(p.pos(), s.map.start) < 60, "the room never locks again this run")


func run_of_two_floors() -> void:
	var w := world(F1)
	var s: GameState = w[0]
	var a: HostAuthority = w[1]
	var p: PlayerModel = w[2]
	var log: Array = w[3]
	var up := s.mobs.size()
	var killed := 0
	for m: MobModel in s.mobs.duplicate():
		if m.type == &"prior" or killed < 3 and m.type == &"cskel":
			KillPayout.kill(s, m, p)
			killed += 1
	run(a, 1.0)
	ok(s.spawns.all(func(sp: SpawnPoint) -> bool: return sp.no_respawn), "nothing comes back while you're inside")
	ok(s.run.tally[p.id].kills == killed and s.run.tally[p.id].xp > 0, "the run counts kills and XP")
	put(p, 22, 3)
	p.x = 23 * 16
	(w[1] as HostAuthority).submit(p.id, Intent.steer(Vector2.UP))
	run(a, 4)
	ok(s.map.id == F2 and s.run.on, "down the stairs he left open, same run")
	tame(s)
	ok(s.map.blocked(16 * 16 + 8, 29 * 16 + 8), "the Bellringer's gate is shut")
	var pool := s.map.slow_tile.count(1)
	var bell := one(s, &"bellringer")
	var xp: int = s.run.tally[p.id].xp
	bell.boss = Bosses.make(&"bellringer")
	Combat.hit_mob(s, bell, 9999.0, &"direct", "test", p)
	Travel.go(s, p, F1, "down")
	ok(s.run.tally[p.id].kills == killed + 1 and s.run.tally[p.id].xp > xp, "leaving while the Bellringer is still vanishing: the kill counts")
	ok(s.mobs.size() == up - killed and one(s, &"prior") == null and not s.map.blocked(22 * 16, 2 * 16), "back up: the dead stay dead, the way stays open")
	run(a, 1.0)
	Travel.go(s, p, F2, "up")
	tame(s)
	ok(one(s, &"bellringer") == null and not s.map.blocked(16 * 16 + 8, 29 * 16 + 8) and s.map.slow_tile.count(1) == pool, "his gate is open; the cistern keeps its water")
	# The end: the last chest, the stairs out, the way back.
	s.rooms.flood.start_rise(s, [{"x": 10, "y": 6, "at": 0.0}] as Array[Dictionary])
	put(p, 12, 8)
	s.run.cleared(s, Vector2(17 * 16, 5 * 16))
	run(a, 1.0)
	ok(heard(log, &"dungeon_cleared").size() == 1 and not s.run.stairs_up(s), "cleared: the stairs are still rising")
	put(p, 16.5, 5.4)
	run(a, 0.1)
	var got := heard(log, &"final_chest_opened")
	ok(got.size() == 1 and got[0][1].coin >= 20 and got[0][1].coin < 35, "the last chest: %s copper and %s" % [got[0][1].coin, got[0][1].items])
	put(p, 16, 2)
	run(a, 0.2)
	ok(heard(log, &"run_done").is_empty(), "too early to leave")
	run(a, 3.0)
	var done := heard(log, &"run_done")
	ok(done.size() == 1 and done[0][1].kills == killed + 1 and done[0][1].secs >= 8, "on the stairs: the summary, once")
	p.souls.append({"area": F2, "x": 50.0, "y": 50.0, "xp": 5, "born": 0.0})
	a.submit(p.id, Intent.leave_run())
	run(a, 0.1)
	if AreaStore.has("chapel"):
		ok(s.map.id == "chapel", "yes takes you back to the chapel")
		ok(heard(log, &"souls_moved").size() == 1 and not p.souls.any(func(q: Dictionary) -> bool: return q.area == F2), "a soul left inside waits by the door")
	else:
		ok(s.map.id == F2 and heard(log, &"exit_closed").size() == 1, "yes asks for the chapel, which isn't in this build yet")
	Travel.go(s, p, "crossroads", "")
	ok(not s.run.on and s.events.listeners.size() == 1, "outside, the run is over")
	Travel.go(s, p, F1, "out")
	tame(s)
	ok(s.run.on and s.mobs.size() == up and one(s, &"prior") != null and s.map.blocked(22 * 16, 2 * 16) and s.map.slow_tile == AreaStore.load_map(F1, t).slow_tile and s.run.chest.is_empty(), "walking in again: everyone is up, the way is shut, the pool is back")
	ok(s.run.tally.is_empty() and s.time - s.run.t0 < 0.1, "a new clock and a new count")


func small_rooms() -> void:
	# A named's chest, on the second floor.
	var w := world(F2)
	var s: GameState = w[0]
	var a: HostAuthority = w[1]
	var p: PlayerModel = w[2]
	var log: Array = w[3]
	put(p, 22, 32.5)
	run(a, 0.2)
	ok(heard(log, &"chest_shut").size() == 1 and heard(log, &"chest_shut")[0][1].why == "guard", "the chest won't open while the Bellringer stands, and says so once")
	KillPayout.kill(s, one(s, &"bellringer"), p)
	put(p, 19, 31)
	run(a, 0.1)
	put(p, 22, 32.5)
	run(a, 0.1)
	put(p, 19, 31)
	run(a, 0.1)
	put(p, 22, 32.5)
	run(a, 0.1)
	ok(heard(log, &"chest_opened").size() == 1 and heard(log, &"chest_shut")[-1][1].why == "emptied", "then it does, once a run")
	# Mid-finale you leave: the water goes. Brother Iris fell, his payout still waiting: he stays fallen.
	var iris := one(s, &"iris")
	KillPayout._fall(s, iris)
	s.rooms.flood.start_rise(s, [{"x": 10, "y": 6, "at": 0.0}] as Array[Dictionary])
	run(a, 0.2)
	ok(s.map.slow_at(10.5 * 16, 6.5 * 16), "water in the sanctum")
	Travel.go(s, p, F1, "down")
	Travel.go(s, p, F2, "up")
	ok(one(s, &"iris") == null and not s.map.slow_at(10.5 * 16, 6.5 * 16), "walk out mid-finale: he stays down, the water is gone")
	# Outside: a chest fills again; an altar's slab and a barred gate, on a made-up corner of the crossroads.
	w = world("crossroads")
	s = w[0]
	a = w[1]
	p = w[2]
	log = w[3]
	s.mobs.clear()
	s.spawns.clear()
	s.map.seals = [{"x0": 27, "y0": 38, "x1": 28, "y1": 38, "by": "test_altar"}]
	s.map.bars = [{"tx": 27, "ty": 42, "id": "test_gate", "from": "W"}]
	s.map.objects.append({"kind": "test_altar", "tile": [27, 40], "size": [1, 1]})
	s.map.chests = [{"x": 27 * 16 + 8, "y": 45 * 16 + 8, "small": true}]
	s.rooms = AreaRooms.new(s)
	put(p, 28, 42)
	run(a, 0.1)
	ok(s.map.blocked(27.5 * 16, 42.5 * 16) and heard(log, &"bar_stuck").size() == 1, "a gate barred from the other side won't budge")
	put(p, 24, 42)
	run(a, 0.1)
	put(p, 26, 42)
	run(a, 0.1)
	ok(not s.map.is_shut(27, 42) and s.gates.has("test_gate"), "from inside you lift the bar for good")
	put(p, 27, 39)
	run(a, 0.1)
	ok(s.rooms.seals[0].open and not s.map.is_shut(27, 38), "a hand on the altar opens the slab")
	put(p, 27, 45)
	run(a, 0.1)
	put(p, 20, 45)
	run(a, 0.1)
	put(p, 27, 45)
	run(a, 0.1)
	ok(heard(log, &"chest_opened").size() == 1 and heard(log, &"chest_shut")[0][1].mins == 20, "a lockbox opens; empty, it says 20 minutes")
	s.rooms.chests[0].opened[p.id] -= 1200.0
	put(p, 20, 45)
	run(a, 0.1)
	put(p, 27, 45)
	run(a, 0.1)
	ok(heard(log, &"chest_opened").size() == 2, "20 minutes on it is full again")
