extends Node
## Walks over each joined border on screen and straight back, with a picture on both sides (rules/next_door.gd; not exported). The same monsters and
## townsfolk must stand in the same place of the picture before and after.
##   godot --headless --path godot res://screen/tests/next_door_shots.tscn
##   xvfb-run ... --fixed-fps 30 res://screen/tests/next_door_shots.tscn -- --out DIR      (the real check: without a window too little is in view)

const FILE := "user://next_door_shots.json"
## from, the way out, where to stand on it (tile along the border)
const WALKS := [["crossroads", "graveyard", 30], ["wolfwood", "chapel", 40], ["crossroads", "wolfwood", 25], ["crossroads", "town1", 25]]
var slice: Node
var s: GameState
var p: PlayerModel
var out := ""
var fails := 0


func _ready() -> void:
	var u := OS.get_cmdline_user_args()
	if u.size() >= 2:
		out = u[1]
		DirAccess.make_dir_recursive_absolute(out)
	_run.call_deferred()


func _ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _shot(name: String) -> void:
	if out == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))


var _n := 0


## A walk straight over, picture by picture.
func _film(from: String) -> void:
	if out != "":
		_n += 1
		await _shot("film_%s_%04d" % [from, _n])


func _run() -> void:
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await _frames(60)
	s = slice.state
	p = s.player(slice.me)
	p.lvl = 15
	p.hp = p.max_hp()
	slice.hud.visible = false
	for w: Array in WALKS:
		slice.router._send(Intent.dev("goto:" + w[0]))
		await _frames(50)
		await _walk(w[0], w[1], w[2], false)
		await _walk(w[1], w[0], -1, true)              # straight back: no black, those pictures are still ready
	print("next door on screen: %d failed" % fails)
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit(1 if fails else 0)


## Everyone drawn: id -> where, in px from the hero (monsters), and the townsfolk's spots.
func _drawn() -> Dictionary:
	var me: ActorView = slice.actors.view(slice.me)
	var got := {}
	for id: int in slice.actors.views:
		var v: ActorView = slice.actors.views[id]
		if v.model is MobModel and v.visible and not v.gone:
			got[id] = v.feet() - me.feet()
	return got


func _walk(from: String, to: String, along: int, ready: bool) -> void:
	p = s.player(slice.me)
	var e: Dictionary = s.map.exits.filter(func(x: Dictionary) -> bool: return x.to == to and x.has("joined"))[0]
	var into: Vector2 = {"north": Vector2.UP, "south": Vector2.DOWN, "west": Vector2.LEFT, "east": Vector2.RIGHT}[e.joined]
	if along >= 0:
		var tile := Vector2(along, e.tile[1]) if into.x == 0.0 else Vector2(e.tile[0], along)
		Travel.place(s, p, s.paths.nearest_open(p, (tile - into * 3.0) * 16.0 + Vector2(8, 8)))
		p.at_exit = -1
	await _frames(40)
	var theirs: Array = slice.actors._past.keys()
	print("     %s to %s: %d of theirs in view" % [from, to, theirs.size()])
	await _shot("%s_%s_1" % [from, to])
	var before := {}
	var dark := 0
	ready = slice._areas.any(func(v: WorldView) -> bool: return v.area_id == to)
	slice.router._send(Intent.steer(into))
	for i in 120:
		var now := _drawn()
		if s.map.id == to:
			break
		before = {}
		for id: int in now:                              # those on the screen
			if absf(now[id].x) < 75.0 and absf(now[id].y) < 150.0:
				before[id] = now[id]
		await _frames(1)
		if ready and i % 3 == 0:
			await _film(from)
	await _shot("%s_%s_2" % [from, to])
	_ok(s.map.id == to, "%s to %s: over" % [from, to])
	await _frames(1)
	while slice._swap:
		await _frames(1)
	dark = 1 if slice._veil.visible and slice._veil.color.a > 0.5 else 0
	await _shot("%s_%s_2b" % [from, to])
	slice.router._send(Intent.steer(Vector2.ZERO))
	var after := _drawn()
	var off := 0.0
	var both := 0
	for id: int in before:
		if after.has(id):
			both += 1
			off = maxf(off, (before[id] as Vector2).distance_to(after[id]))
	_ok(both == before.size(), "%s to %s: all still there (%d of %d)" % [from, to, both, before.size()])
	_ok(dark == (0 if ready else 1), "%s to %s: %s" % [from, to, "no black in between" if ready else "black while it loads"])
	_ok(off < 6.0, "%s to %s: nobody jumps (%.1f px)" % [from, to, off])
	if ready and out != "":
		slice.router._send(Intent.steer(into))
		for i in 25:
			await _film(from)
			await _frames(3)
		slice.router._send(Intent.steer(Vector2.ZERO))
	await _frames(25)
	await _shot("%s_%s_3" % [from, to])
