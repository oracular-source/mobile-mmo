extends Node
## The Godot half of tools/godot_iris_compare.py (not exported): the real slice in Dungeon 1's sanctum, Brother Iris's fight set
## to the same moments the web half was filmed at, one strip of pictures a scene. Needs --fixed-fps 60. With --headless it
## only plays them through: no errors may show.

const FILE := "user://boss_iris_shots_save.json"
var slice: Node
var s: GameState
var p: PlayerModel
var home := Vector2.ZERO


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var out: String = OS.get_cmdline_user_args()[1]
	var job: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(out.path_join("scenes.json")))
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await _frames(30)
	s = slice.state
	p = s.player(slice.me)
	p.lvl = 15
	p.rebuild_abilities()
	p.sync_bar()
	slice.zoom.setup(get_viewport().get_visible_rect().size, int(job.zoom))
	slice.get_node("HUD").visible = false
	slice.pops.visible = false
	slice.router._send(Intent.dev("goto:dungeon1_f2"))
	await _frames(60)
	home = Vector2(job.home[0], job.home[1])
	var size := Vector2i(int(job.w), int(job.h)) * int(job.zoom)
	var most := 0
	for n: int in job.scenes.size():
		var q: Dictionary = job.scenes[n]
		_set_up(q, n)
		var strip := Image.create_empty(size.x * q.frames.size(), size.y, false, Image.FORMAT_RGB8)
		var at := 0
		for i: int in q.frames.size():
			await _frames(int(q.frames[i]) - at)
			at = int(q.frames[i])
			if DisplayServer.get_name() == "headless":       # only looking for errors
				continue
			await RenderingServer.frame_post_draw
			most = maxi(most, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
			var im := get_viewport().get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			var c: Vector2 = get_viewport().canvas_transform * (home + slice.world.origin + Vector2(q.mid[0], q.mid[1]))
			strip.blit_rect(im, Rect2i(Vector2i(c.round()) - size / 2, size), Vector2i(i * size.x, 0))
		if DisplayServer.get_name() != "headless":
			strip.save_png(out.path_join("godot_%s.png" % q.name))
		print("%s: %d draw calls" % [q.name, most])
		most = 0
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()


func _frames(n: int) -> void:
	for i in n:
		if p:
			p.hp = p.max_hp()
		RenderingServer.render_loop_enabled = i >= n - 3        # only the pictures that are kept get drawn: much faster
		await get_tree().process_frame


func _him() -> MobModel:
	for m in s.mobs:
		if m.boss is Iris and not m.dead:
			return m
	return null


func _set_up(q: Dictionary, n: int) -> void:
	p.x = home.x + q.you[0]
	p.y = home.y + q.you[1]
	p.goal = Vector2.INF
	p.auto_attack = false
	p.target_id = -1
	s.time = 1000.0 + n * 100.0
	if q.do == "win":
		for id: int in [s.run.finale.bell, s.run.finale.prior]:
			_kill(s.mob(id))
		return
	var m := _him()
	if m == null or q.do == "":
		return
	for o: MobModel in s.mobs.duplicate():
		if o != m:
			s.mobs.erase(o)
	var iris := m.boss as Iris
	m.x = home.x
	m.y = home.y
	m.state = &"chase"
	m.maxhp = 1e5
	m.hp = 1e5 * float(q.get("hp", 1.0))
	m.atk = 9.0
	m.pose = &"idle"
	iris.cast = {}
	iris.move = {}
	iris.angle = 0.0
	iris.ring_r = Iris.ORBIT
	iris.breath_t = 0.0
	iris.breath_k = 0.0
	iris.sweep_cd = 99.0
	iris.fight_t = n * 100.0
	iris._bolt_cd = 0.0 if q.do == "bolt" else 99.0
	iris._heal_cd = 99.0
	iris._wakes = 0 if q.do == "wake" else 2
	Combat.engage(s, m, p)
	match q.do:
		"late":
			iris.open_t = 6.0
		"ring":
			iris.move = {"k": &"sweep2" if iris.open_t >= 0.0 else &"sweep", "t": 0.0}
		"swing":
			m.atk = 0.7
		"die":
			_kill(m)


func _kill(m: MobModel) -> void:
	if m and not m.dead:
		m.hp = 1.0
		Combat.hit_mob(s, m, 1e6, &"direct", "a blow", p)
