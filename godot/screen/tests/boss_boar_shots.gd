extends Node
## The Godot half of tools/godot_boar_compare.py (not exported): the Boar Boss's charge in the real slice, cut round him at
## the same moments the web half was filmed. Needs --fixed-fps 60.

const FILE := "user://boar_shots_save.json"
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
	slice.router._send(Intent.dev("goto:boar_cave"))
	await _frames(60)
	for name: String in job.scenes:
		await _scene(job.scenes[name], Vector2i(int(job.w), int(job.h)) * int(job.zoom), int(job.zoom), out.path_join("godot_%s.png" % name))
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _scene(q: Dictionary, size: Vector2i, z: int, path: String) -> void:
	s.mobs.clear()
	slice.actors.clear(slice.world)            # the last scene's body goes at once
	p.lvl = 13
	p.hp = 1e6
	p.auto_attack = false
	p.goal = Vector2.INF
	p.x = q.you[0]
	p.y = q.you[1]
	var sp := SpawnPoint.new()
	sp.type = &"boarboss"
	sp.lv = Vector2i(13, 13)
	sp.x = q.boss[0]
	sp.y = q.boss[1]
	var m := s.spawn(sp)
	var b := m.boss as BoarBoss
	m.state = &"chase"
	m.threat = {p.id: 1.0}
	m.atk = 99.0
	m.dir = -1 if p.x < m.x else 1
	m.face = (p.pos() - m.pos()).normalized()
	p.target_id = -1
	await _frames(2)
	b.cd = 99.0
	match String(q.get("go", "wind")):
		"die": KillPayout.kill(s, m, p)
		"": m.atk = 0.55
		var ph: b._go(s, m, StringName(ph))
	var strip := Image.create_empty(size.x * q.frames.size(), size.y, false, Image.FORMAT_RGB8)
	var at := 0
	for i: int in q.frames.size():
		for k in int(q.frames[i]) - at:
			await _frames(1)
			p.hp = 1e6
			if q.has("away") and b.locked:
				p.x = q.away[0]
				p.y = q.away[1]
		at = int(q.frames[i])
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var c: Vector2 = get_viewport().canvas_transform * (m.pos() + slice.world.origin - Vector2(0, 12))
		strip.blit_rect(im, Rect2i(Vector2i(c.round()) - Vector2i(size.x, size.y) / 2, size), Vector2i(i * size.x, 0))
	strip.save_png(path)
