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
		var built := m.solid.duplicate()
		var paths := Pathing.new(m, t.wade)
		paths.warm()
		var worst := 0
		var good := true
		var doors: Array[Rect2i] = [Rect2i(22, 16, 2, 1), Rect2i(21, 1, 4, 2), Rect2i(16, 29, 2, 2), Rect2i(0, 0, 1, 1), Rect2i(15, 20, 1, 1), Rect2i(15, 21, 1, 1)]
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
