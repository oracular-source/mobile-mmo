extends Node
## The Godot half of tools/godot_rooms_compare.py (not exported): plays each scene in its list on the real slice and saves a strip
## of pictures cut round him. Run through that tool; needs --fixed-fps 60.

const FILE := "user://rooms_shots_save.json"
var slice: Node
var s: GameState
var p: PlayerModel


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var out: String = OS.get_cmdline_user_args()[1]
	var job: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(out.path_join("scenes.json")))
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await _frames(60)
	s = slice.state
	p = s.player(slice.me)
	slice.zoom.setup(get_viewport().get_visible_rect().size, int(job.zoom))
	slice.get_node("HUD").visible = false
	slice.pops.visible = false
	for name: String in job.scenes:
		var q: Dictionary = job.scenes[name]
		if s.map.id != q.area:
			slice.router._send(Intent.dev("goto:" + q.area))
			await _frames(60)
		print("scene ", name)
		await _scene(q, int(job.zoom), out.path_join("godot_%s.png" % name))
	if job.scenes.has("clear"):
		await _panel(out)
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _put(at: Array) -> void:
	p.x = at[0]
	p.y = at[1]
	p.goal = Vector2.INF
	p.hp = p.max_hp()


func _scene(q: Dictionary, zoom: int, path: String) -> void:
	s.mobs.clear()
	if not q.has("keep"):
		p.lvl = 12
		p.worn = {}
		Gear.refresh(p)
		p.dir = 1
		p.face = Vector2(1, 1)
		_put(q.get("from", q.at))
		await _frames(30)
	_put(q.at)
	var r := s.rooms
	match q.get("do", ""):
		"drain", "gate":
			for l in r.locks:
				l.boss_died(s, l.boss)
			for w in r.seals:
				w.boss_died(s, w.boss)
		"pop":
			r.boss_vanished(s, {"x": p.x + 24, "y": p.y - 4, "hx": p.x + 24, "hy": p.y, "secs": 0.2})
		"sanctum":
			var f := s.map.finale
			var mid := Vector2(f.x0 + f.x1 + 1, f.y0 + f.y1 + 1) / 2.0
			var tiles: Array[Dictionary] = []
			var far := 0.01
			for c in Flood.dry_floor(s.map, Rect2i(int(f.x0), int(f.y0), int(f.x1 - f.x0) + 1, int(f.y1 - f.y0) + 1)):
				var d := (Vector2(c) + Vector2(0.5, 0.5)).distance_to(mid)
				far = maxf(far, d)
				tiles.append({"x": c.x, "y": c.y, "at": d})
			for t in tiles:
				t.at = 3.0 * (1.0 - t.at / far)
			r.flood.start_rise(s, tiles)
		"sink":
			r.flood.drain(s, Vector2(272, 112))
		"clear":
			s.run.t0 = s.time - 754.0
			s.run.cleared(s, Vector2(272, 100))
	var size := Vector2i(q.size[0], q.size[1]) * zoom
	var strip := Image.create_empty(size.x * q.frames.size(), size.y, false, Image.FORMAT_RGB8)
	var at := 0
	for i: int in q.frames.size():
		await _frames(int(q.frames[i]) - at)
		at = int(q.frames[i])
		if DisplayServer.get_name() == "headless":         # only looking for errors
			continue
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var v: ActorView = slice.actors.view(p.id)
		var c := get_viewport().canvas_transform * (v.position + Vector2(q.look[0], q.look[1] - 8))
		strip.blit_rect(im, Rect2i(Vector2i(c.round()) - size / 2, size), Vector2i(i * size.x, 0))
	if DisplayServer.get_name() != "headless":
		strip.save_png(path)


## The banner, the words, and the panel on the stairs, with real touches on Stay and Leave.
func _panel(out: String) -> void:
	slice.get_node("HUD").visible = true
	slice.pops.visible = true
	for id: String in ["chapel", "dungeon1", "dungeon1_f2"]:      # in by the front door, so Leave goes back out of it
		slice.router._send(Intent.dev("goto:" + id))
		await _frames(60)
	s.mobs.clear()
	_put([272, 130])
	s.run.tally[p.id] = {"kills": 31, "xp": 4210, "loot": ["Cowl of the Drowned", "Bell-Iron Band"]}
	s.run.t0 = s.time - 754.0
	s.run.cleared(s, Vector2(272, 100))
	await _frames(40)
	_whole(out.path_join("hud_cleared.png"))
	await _frames(240)
	_put([272, 24])
	await _frames(10)
	var panel: RunPanel = slice.hud.run_panel
	print("ok   " if panel.is_open() else "FAIL ", "stepping on the stairs asks")
	_whole(out.path_join("hud_panel.png"))
	_touch(panel._stay)
	await _frames(5)
	print("ok   " if not panel.is_open() and s.map.id == "dungeon1_f2" else "FAIL ", "Stay closes it")
	_put([272, 110])
	await _frames(10)
	_put([272, 24])
	await _frames(10)
	print("ok   " if panel.is_open() else "FAIL ", "coming back asks again")
	_touch(panel._leave)
	await _frames(60)
	print("ok   " if s.map.id == "chapel" else "FAIL ", "Leave takes you out: ", s.map.id)
	_whole(out.path_join("hud_outside.png"))


func _whole(path: String) -> void:
	if DisplayServer.get_name() != "headless":
		get_viewport().get_texture().get_image().save_png(path)


func _touch(b: Control) -> void:
	for down: bool in [true, false]:
		var e := InputEventScreenTouch.new()
		e.pressed = down
		e.position = b.get_global_transform_with_canvas() * (b.size / 2.0)
		Input.parse_input_event(e)
