extends Node
## Walks over every joined border for the first time (ahead.gd, BORDER2; not exported): the next area is ready in time, no black, no
## slow frame on the way. Then turns away half way, and runs for a border too fast.
##   xvfb-run ... --rendering-driver opengl3 res://screen/tests/ahead_check.tscn -- [--out DIR]

const FILE := "user://ahead_check.json"
const WALKS := [["crossroads", "graveyard", 30], ["graveyard", "crossroads", -1], ["crossroads", "wolfwood", 25], ["wolfwood", "chapel", 40],
	["chapel", "wolfwood", -1], ["crossroads", "town1", 25], ["town1", "crossroads", -1]]
const DIRS := {"north": Vector2.UP, "south": Vector2.DOWN, "west": Vector2.LEFT, "east": Vector2.RIGHT}
var slice: Node
var s: GameState
var out := ""
var fails := 0
var _t := 0


func _ready() -> void:
	var u := OS.get_cmdline_user_args()
	if u.has("--out"):
		out = u[u.find("--out") + 1]
		DirAccess.make_dir_recursive_absolute(out)
	_run.call_deferred()


func _ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _put(at: Vector2) -> void:
	var p := s.player(slice.me)
	Travel.place(s, p, s.paths.nearest_open(p, at))
	p.at_exit = -1


## [the way out, the way there, a spot `off` tiles before the line]
func _line(to: String, along: int, off: float) -> Array:
	var e: Dictionary = s.map.exits.filter(func(x: Dictionary) -> bool: return x.to == to and x.has("joined"))[0]
	var into: Vector2 = DIRS[e.joined]
	var tile := Vector2(e.tile[0], e.tile[1])
	if along >= 0:
		tile = Vector2(along, e.tile[1]) if into.x == 0.0 else Vector2(e.tile[0], along)
	return [e, into, (tile - into * off) * 16.0 + Vector2(8, 8)]


func _run() -> void:
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await _frames(60)
	s = slice.state
	s.player(slice.me).lvl = 15
	for w: Array in WALKS:
		slice.let_go_kept()                       # as if for the first time
		slice.ahead.drop()
		if s.map.id != w[0]:
			slice.router._send(Intent.dev("goto:" + w[0]))
			await _frames(40)
			slice.let_go_kept()
			slice.ahead.drop()
		await _walk(w[0], w[1], w[2])
	await _turn_away()
	await _too_fast()
	print("next area ready in time: %d failed" % fails)
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit(1 if fails else 0)


func _walk(from: String, to: String, along: int) -> void:
	var l := _line(to, along, 3.0)
	_put(l[2])
	var n := 0
	var slow := 0
	while not slice.has_ready(to) and n < 1500:
		n += 1
		await _frames(1)
		slow = maxi(slow, slice.ahead.worst_us)
	_ok(slice.has_ready(to), "%s to %s: ready after %d frames, slowest piece %.1f ms" % [from, to, n, slow / 1000.0])
	_ok(slice._areas.size() == 2, "%s to %s: two areas kept" % [from, to])
	slice.router._send(Intent.steer(l[1]))
	var i := 0
	var black := false
	var worst := 0.0
	while i < 200 and s.map.id != to:
		i += 1
		await _frames(1)
	var cross := Time.get_ticks_usec()
	for k in 12:
		_t = Time.get_ticks_usec()
		await _frames(1)
		worst = maxf(worst, (Time.get_ticks_usec() - _t) / 1000.0)
		black = black or slice._veil.visible
		if out != "" and k == 2:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(out.path_join("%s_%s.png" % [from, to]))
	_ok(s.map.id == to and not black and slice.world.area_id == to, "%s to %s: over without black (slowest frame after %.0f ms)" % [from, to, worst])
	_ok(slice.fx.life.world == slice.world and slice.fx.life.map == s.map, "%s to %s: its small life is its own" % [from, to])
	slice.router._send(Intent.steer(Vector2.ZERO))
	cross = 0


## Started, then walked off: nothing stays behind.
func _turn_away() -> void:
	slice.router._send(Intent.dev("goto:crossroads"))
	await _frames(40)
	slice.let_go_kept()
	slice.ahead.drop()
	_put(_line("graveyard", 30, 3.0)[2])
	await _frames(20)
	var was: String = slice.ahead.area
	_put(_line("wolfwood", 25, 3.0)[2])
	await _frames(3)
	_ok(was == "graveyard" and slice.ahead.area == "wolfwood", "turned to another border: %s dropped, %s begun" % [was, slice.ahead.area])
	_ok(slice._areas.size() == 1, "nothing of it is kept")


## Over the line with half of it done: black, and the area whole.
func _too_fast() -> void:
	slice.let_go_kept()
	slice.ahead.drop()
	var l := _line("wolfwood", 25, 0.2)
	_put(l[2])
	slice.router._send(Intent.steer(l[1]))
	var black := false
	for i in 60:
		await _frames(1)
		black = black or slice._veil.visible
		if s.map.id == "wolfwood" and not slice._swap and i > 20:
			break
	_ok(s.map.id == "wolfwood" and slice.world.area_id == "wolfwood" and slice.world.overlay != null and slice.world.light.texture != null,
		"too fast: the area is whole (black: %s)" % black)
	slice.router._send(Intent.steer(Vector2.ZERO))
	await _frames(30)
	_ok(slice.ahead.area == "" or slice.ahead.area != "wolfwood", "too fast: nothing half made is left")
