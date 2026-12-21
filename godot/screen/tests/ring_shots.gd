extends Node
## Pictures of the target ring and spacing on small and big monsters (not exported): far, stepping in, in reach.
##   xvfb-run -s "-screen 0 720x1280x24" godot --path godot --rendering-driver opengl3 res://screen/tests/ring_shots.tscn -- --out /tmp/ring

var slice: Node


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var out: String = OS.get_cmdline_user_args()[1]
	DirAccess.make_dir_recursive_absolute(out)
	var f := SaveFile.new("user://ring_save.json")
	f.erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(f)
	add_child(slice)
	await get_tree().create_timer(0.8).timeout
	slice.router._send(Intent.dev("goto:rat_tunnel"))
	await get_tree().create_timer(1.5).timeout
	var s: GameState = slice.state
	var p := s.player(slice.me)
	p.lvl = 9
	p.hp = 200.0
	for type: StringName in [&"trat", &"gnaw"]:
		var m: MobModel = s.mobs.filter(func(o: MobModel) -> bool: return o.type == type)[0]
		s.mobs.assign([m])
		m.hp = m.maxhp
		p.x = m.x - 75.0
		p.y = m.y + 2.0
		await get_tree().create_timer(0.3).timeout
		slice.router._send(Intent.set_target(m.id))
		await get_tree().create_timer(0.3).timeout
		await _shot(out, "%s_1_far" % type)
		Combat.engage(s, m, p)                     # he comes to you and stops where he stops
		await get_tree().create_timer(3.0).timeout
		print("%s stands %.0f px off, reach ok: %s" % [type, p.dist_to(m), Cast.in_reach(p, m)])
		await _shot(out, "%s_2_met" % type)
		slice.router._send(Intent.auto_attack(true))
		await get_tree().create_timer(0.12).timeout
		await _shot(out, "%s_3_swing" % type)
		s = slice.state
		s.enter_area("rat_tunnel")
	f.erase()
	slice.keeper.state = null
	get_tree().quit()


func _shot(out: String, name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))
