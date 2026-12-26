extends Node
## Clips of what the wind (screen/wind/wind_touch.gd, flames.gd; not exported): one gust at each spot of
## <out>/scenes.json {"touch": bool, "zoom": 4, "scenes": {name: {area, at, look (middle of the picture, map px), size, shots, go, gust}}}.
## Run with --fixed-fps 60; a picture every 4 frames.

const FILE := "user://touch_shots_save.json"
var slice: Node


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var out: String = OS.get_cmdline_user_args()[1]
	var job: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(out.path_join("scenes.json")))
	WindTouch.on = job.touch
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
		await _frames(40)
		seed(7)
		var w: WorldWind = slice.world.wind
		w.start(s)
		if q.gust > 0.0:
			w.gust(q.gust)
		var size := Vector2i(q.size[0], q.size[1]) * int(job.zoom)
		var slowest := 0.0
		for i in int(q.shots):
			if q.has("go"):
				for g: Array in q.go:
					if i == int(g[0]):
						p.goal = Vector2(g[1], g[2])
			await _frames(4)
			var t := Time.get_ticks_usec()
			w.tick(0.0)
			slowest = maxf(slowest, (Time.get_ticks_usec() - t) / 1000.0)
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			var c: Vector2 = get_viewport().canvas_transform * (Vector2(q.look[0], q.look[1]) + slice.world.origin)
			im.get_region(Rect2i(Vector2i(c.round()) - size / 2, size)).save_png(out.path_join("%s_%03d.png" % [name, i]))
		print("%s: wind's own work at most %.2f ms" % [name, slowest])
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()


func _frames(n: int) -> void:
	for i in n:
		RenderingServer.render_loop_enabled = n - i <= 2
		await get_tree().process_frame
