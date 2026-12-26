extends Node
## The Godot half of tools/godot_water_compare.py (not exported): stands at each spot of its list on the real slice, holds the water
## at the web game's moments and saves a strip of pictures.

const FILE := "user://water_shots_save.json"
var slice: Node


func _ready() -> void:
	_run.call_deferred()


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _run() -> void:
	var out: String = OS.get_cmdline_user_args()[1]
	var job: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(out.path_join("scenes.json")))
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await _frames(60)
	var s: GameState = slice.state
	var p := s.player(slice.me)
	slice.zoom.setup(get_viewport().get_visible_rect().size, int(job.zoom))
	slice.get_node("HUD").visible = false
	slice.pops.visible = false
	for name: String in job.scenes:
		var q: Dictionary = job.scenes[name]
		if s.map.id != q.area:
			slice.router._send(Intent.dev("goto:" + q.area))
			await _frames(60)
		s.mobs.clear()
		s.spawns.clear()
		p.x = q.at[0]
		p.y = q.at[1]
		p.goal = Vector2.INF
		p.hp = p.max_hp()
		await _frames(30)
		var size := Vector2i(q.size[0], q.size[1]) * int(job.zoom)
		var strip := Image.create_empty(size.x * q.times.size(), size.y, false, Image.FORMAT_RGB8)
		for i: int in q.times.size():
			AreaWater.clock = q.times[i]
			slice.fx.time = q.times[i]
			await _frames(2)
			slice.fx.time = q.times[i]
			await _frames(1)
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			var c: Vector2 = get_viewport().canvas_transform * (Vector2(p.x + q.look[0], p.y + q.look[1]) + slice.world.origin)
			strip.blit_rect(im, Rect2i(Vector2i(c.round()) - size / 2, size), Vector2i(i * size.x, 0))
		strip.save_png(out.path_join("godot_%s.png" % name))
		var water := slice.world.get_child(0).get_child(0) as CanvasItem if slice.world.get_child(0).get_child_count() else null
		if water:
			var n := int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
			slice.world.get_child(0).remove_child(water)
			await _frames(3)
			print("%s: %d draw calls with the water, %d without" % [name, n, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))])
			slice.world.get_child(0).add_child(water)
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()
