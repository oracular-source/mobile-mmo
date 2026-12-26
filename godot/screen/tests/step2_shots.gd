extends Node
## Plays step 2 on the real slice with real touches and saves pictures (not exported). Uses its own save file.
##   xvfb-run -s "-screen 0 720x1280x24" godot --path godot --rendering-driver opengl3 res://screen/tests/step2_shots.tscn -- --out /tmp/s2

const FILE := "user://shots_save.json"
var slice: Node
var out := "/tmp/s2"
var fails := 0


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() >= 2:
		out = a[1]
	DirAccess.make_dir_recursive_absolute(out)
	SaveFile.new(FILE).erase()
	_run.call_deferred()


func _boot() -> void:
	if slice:
		slice.keeper.save_now()
		slice.free()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	slice.settings.put(&"move", "tap")          # a tap on the ground walks


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	fails += 0 if ok else 1


func _touch(i: int, at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = at
	e.pressed = down
	Input.parse_input_event(e)


func _drag(i: int, at: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.index = i
	e.position = at
	Input.parse_input_event(e)


func _tap(at: Vector2) -> void:
	_touch(0, at, true)
	_touch(0, at, false)


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))
	print("shot ", name)


func _spot(map_pos: Vector2) -> Vector2:
	return get_viewport().get_canvas_transform() * (map_pos + slice.world.origin)


func _run() -> void:
	_boot()
	await _wait(1.5)
	var s: GameState = slice.state
	var p := s.player(slice.me)
	await _shot("1_crossroads")
	# To the hole: stand near it, tap it.
	p.x = 616.0
	p.y = 420.0
	await _wait(0.5)
	await _shot("2_sinkhole")
	_tap(_spot(Vector2(656, 376)))
	await _wait(2.5)
	_check(s.map.id == "rat_tunnel", "tapping the hole goes down it")
	await _shot("3_tunnel_arrive")
	# Pinch.
	var z0: float = slice.zoom.now
	_touch(0, Vector2(300, 600), true)
	_touch(1, Vector2(420, 600), true)
	await _wait(0.05)
	for i in 8:
		_drag(0, Vector2(300 - i * 12, 600))
		_drag(1, Vector2(420 + i * 12, 600))
		await get_tree().process_frame
	var mid: float = slice.zoom.now
	_touch(0, Vector2(216, 600), false)
	_touch(1, Vector2(504, 600), false)
	await _wait(0.5)
	_check(mid > z0 and slice.zoom.now > z0 and is_equal_approx(slice.zoom.now, roundf(slice.zoom.now)), "spreading two fingers zooms in and settles on a whole step (%.1f -> %.2f -> %.1f)" % [z0, mid, slice.zoom.now])
	_check(not p.has_goal() and p.steer == Vector2.ZERO, "a pinch doesn't walk")
	await _shot("4_zoomed_in")
	slice.zoom.nudge(-1)
	await _wait(0.4)
	# A fight with a tunnel rat; its loot; the bag.
	var m: MobModel = null
	for o in s.mobs:
		if m == null or o.dist_to(p) < m.dist_to(p):
			m = o
	p.x = m.x - 14.0
	p.y = m.y
	slice.router.pick(m)
	await _wait(1.2)
	await _shot("5_fight")
	Bags.give(s, p, &"gravemail", 1, 6)
	Bags.give(s, p, &"cap", 1, 3)
	await _wait(0.6)
	await _shot("6_loot_card")
	slice.hud.bag.open()
	await _wait(0.4)
	await _shot("7_bag")
	var at0 := p.pos()
	s.mobs.clear()
	p.auto_attack = false
	_tap(Vector2(360, 150))
	await _wait(0.4)
	_check(not slice.hud.bag.is_open() and p.pos().distance_to(at0) < 1.0, "a tap outside closes the bags and doesn't walk")
	# Gnawbone and his rats.
	slice.router._send(Intent.dev("goto:crossroads"))
	await _wait(1.0)
	slice.router._send(Intent.dev("goto:rat_tunnel"))
	await _wait(1.2)
	var g: MobModel = s.mobs.filter(func(o: MobModel) -> bool: return o.type == &"gnaw")[0]
	p.x = g.x - 22.0
	p.y = g.y + 6.0
	p.lvl = 9
	p.hp = 400.0
	await _wait(0.3)
	await _shot("g0_gnawbone")
	Combat.engage(s, g, p)
	g.hp = g.maxhp * 0.6
	await _wait(0.1)
	await _shot("g_call")
	var add: MobModel = s.mobs[-1]
	p.x = add.x + 14.0                         # over to the hole, to see one climb out
	p.y = add.y + 16.0
	for i in 7:
		await _wait(0.2)
		await _shot("g%d_squeal" % (i + 1))
	slice.router._send(Intent.dev("goto:crossroads"))
	await _wait(1.0)
	slice.router._send(Intent.dev("goto:rat_tunnel"))
	await _wait(1.0)
	s.mobs.clear()
	# Death and the soul.
	p.x = 100.0
	p.y = 230.0
	p.lvl = 6
	p.xp = 100
	Combat.player_die(s, p, null)
	await _wait(1.8)
	await _shot("8_dead")
	var fell := Vector2(p.souls[0].x, p.souls[0].y)
	slice.router._send(Intent.respawn())
	await _wait(0.4)
	_check(not p.dead and not slice.hud.death.covers(Vector2(360, 540)), "Respawn wakes you and the panel goes")
	p.x = fell.x - 24.0
	p.y = fell.y
	await _wait(0.4)
	await _shot("9_soul")
	p.x = fell.x - 4.0
	await _wait(0.2)
	await _shot("10_soul_back")
	_check(p.souls.is_empty() and p.xp == 100, "touching the soul gives the XP back")
	# Close and reopen the game.
	var here := p.pos()
	_boot()
	await _wait(1.0)
	s = slice.state
	p = s.player(slice.me)
	_check(s.map.id == "rat_tunnel" and p.lvl == 6 and p.pos().distance_to(here) < 2.0 and Bags.count(p, &"gravemail") == 1, "closing and reopening puts you back with your things")
	await _shot("11_reloaded")
	# Back up, and down again: the kept pictures come back.
	for to in ["crossroads", "rat_tunnel", "crossroads"]:
		slice.router._send(Intent.dev("goto:" + to))
		var t0 := Time.get_ticks_msec()
		while slice.world.area_id != to:
			await get_tree().process_frame
		print("swap to %s: %d ms" % [to, Time.get_ticks_msec() - t0])
		await _wait(0.8)
	await _shot("12_back_up")
	SaveFile.new(FILE).erase()
	print("step 2 screen checks: %d failed" % fails)
	slice.keeper.state = null
	get_tree().quit(1 if fails else 0)
