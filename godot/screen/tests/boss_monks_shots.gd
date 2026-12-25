extends Node
## The Godot half of tools/godot_monks_compare.py (not exported): sets each of the two monks' moves up in his own room and saves a
## strip of pictures at the same moments as the web half. Run through that tool; needs --fixed-fps 60.

const FILE := "user://monks_shots_save.json"
var slice: Node
var s: GameState
var p: PlayerModel
var m: MobModel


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
	slice.get_node("HUD").visible = false
	slice.pops.visible = false
	for name: String in job.scenes:
		print("scene ", name)
		var q: Dictionary = job.scenes[name]
		if s.map.id != q.area:
			slice.router._send(Intent.dev("goto:" + q.area))
			await _frames(60)
		await _scene(q, out.path_join("godot_%s.png" % name))
	if OS.get_cmdline_user_args().has("--fight"):
		await _fights(out)
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()


## Only what is about to be looked at is drawn: the rest of the time the rules run on without pictures.
func _frames(n: int) -> void:
	for i in n:
		RenderingServer.render_loop_enabled = i >= n - 5
		if p and not p.dead:
			p.hp = p.max_hp()
		await get_tree().process_frame


func _scene(q: Dictionary, path: String) -> void:
	var z := int(q.z)
	slice.zoom.setup(get_viewport().get_visible_rect().size, z)
	s.mobs.clear()
	p.lvl = 15
	p.worn = {}
	Gear.refresh(p)
	p.rebuild_abilities()
	p.hp = p.max_hp()
	p.goal = Vector2.INF
	p.auto_attack = false
	p.target_id = -1
	p.dir = 1
	p.face = Vector2.ZERO
	p.slow_t = 0.0
	p.stun_t = 0.0
	p.x = q.at[0] + q.you[0]
	p.y = q.at[1] + q.you[1]
	var sp := SpawnPoint.new()
	sp.type = StringName(q.type)
	sp.lv = Vector2i(15, 15)
	sp.x = q.at[0]
	sp.y = q.at[1]
	sp.group = "g_prior"
	m = s.spawn(sp)
	m.speed_own = 0.001
	m.maxhp = 99999.0
	m.hp = m.maxhp
	m.atk = 9.0
	m.boss.cd = 99.0
	Combat.engage(s, m, p)
	await _frames(6)
	match q.do:
		"cast":
			m.boss.cd = 0.0
		"swing":
			m.atk = 0.5
		"vanish":
			m.hp = 1.0
			m.boss.hurt_to(s, m, p)
		"die":
			m.boss.finale = true
			m.hp = 1.0
			Combat.hit_mob(s, m, 50.0, &"direct", "Strike", p)
		"rise":
			m.boss.rise_cd = 0.0
	var size := Vector2i(int(q.cell[0]), int(q.cell[1])) * z
	var strip := Image.create_empty(size.x * q.frames.size(), size.y, false, Image.FORMAT_RGB8)
	var at := 0
	for i: int in q.frames.size():
		await _frames(int(q.frames[i]) - at)
		at = int(q.frames[i])
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var c: Vector2 = get_viewport().canvas_transform * (Vector2(q.at[0] + q.look[0], q.at[1] + q.look[1] - 8.0) + slice.world.origin)
		strip.blit_rect(im, Rect2i(Vector2i(c.round()) - size / 2, size), Vector2i(i * size.x, 0))
	strip.save_png(path)
	await _frames(200)                                       # what is still playing ends before the next one


## Both fights and the finale as they really run, to see that nothing is printed; a picture every few seconds.
func _fights(out: String) -> void:
	slice.pops.visible = true
	slice.zoom.setup(get_viewport().get_visible_rect().size, 3)
	for id: String in ["dungeon1", "dungeon1_f2"]:
		slice.router._send(Intent.dev("goto:crossroads"))
		await _frames(60)
		slice.router._send(Intent.dev("goto:" + id))
		await _frames(60)
		var boss: MobModel = s.mobs.filter(func(o: MobModel) -> bool: return o.type in [&"prior", &"bellringer"])[0]
		p.x = boss.x
		p.y = boss.y + 30.0
		Combat.engage(s, boss, p)
		await _shoot(out, "fight_" + id, 9, 200)
		boss.hp = boss.maxhp * 0.26
		Combat.hit_mob(s, boss, 900.0, &"direct", "Strike", p)
		await _shoot(out, "leave_" + id, 4, 60)
	var iris: MobModel = s.mobs.filter(func(o: MobModel) -> bool: return o.type == &"iris")[0]
	s.mobs.assign([iris])
	p.x = iris.x + 10.0
	p.y = iris.y + 40.0
	iris.dead = true
	Finale.start_after(s, iris, p)
	await _shoot(out, "finale", 9, 100)
	for id: int in [s.run.finale.prior, s.run.finale.bell]:
		var b := s.mob(id)
		Combat.hit_mob(s, b, 99999.0, &"direct", "Strike", p)
		p.x = b.x
		p.y = b.y + 12.0
		await _shoot(out, "end_%s" % b.type, 5, 40)


func _shoot(out: String, name: String, n: int, every: int) -> void:
	for i in n:
		await _frames(every)
		await RenderingServer.frame_post_draw
		print("%s %d: %d draws" % [name, i, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
		get_viewport().get_texture().get_image().save_png(out.path_join("%s_%d.png" % [name, i]))
