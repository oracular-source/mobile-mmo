extends Node
## The Godot half of tools/godot_wind_compare.py (not exported): the same spot of each windy area at the same moments of the same
## gust, the draw calls still and in the gust, and the pictures of the clip. Run through that tool; needs --fixed-fps 60.

const FILE := "user://wind_shots_save.json"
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
	slice.get_node("HUD").visible = false
	slice.pops.visible = false
	for id: String in job.scenes:
		var q: Dictionary = job.scenes[id]
		var w := await _stand(q, int(job.zoom))
		w.steady = true
		var still := await _calls(20)
		_gust(w, float(q.from))
		var at := 0
		for f: int in job.frames:
			await _frames(f - at)
			at = f
			await _save(out.path_join("godot_%s_%d.png" % [id, f]))
		_gust(w, float(q.from))
		w._to_drop = w._many
		var most := await _calls(240)
		w.start(s)
		await _frames(2)
		await _save(out.path_join("godot_%s_after.png" % id))
		print("%s: draw calls %d still, %d in the gust; wind's own work at most %.2f ms a frame; walked through a bush: %s" % [id, still, most, await _work(w, q), await _rustle(w)])
	if job.has("clip"):
		var q: Dictionary = job.clip
		var w := await _stand(q, int(q.zoom))
		w.steady = false
		w.gust()
		for i in int(q.shots):
			await _frames(int(q.every))
			await _save(out.path_join("clip_%03d.png" % i))
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()


func _gust(w: WorldWind, from: float) -> void:
	w.start(s)
	w.gust(1.0)
	w._from = from + slice.world.origin.x
	w._drop_x = w._from
	w._to_drop = 0


func _stand(q: Dictionary, zoom: int) -> WorldWind:
	if s.map.id != q.area:
		slice.router._send(Intent.dev("goto:" + q.area))
		await _frames(60)
	s.mobs.clear()
	s.spawns.clear()
	p.x = q.at[0]
	p.y = q.at[1]
	p.goal = Vector2.INF
	slice.zoom.setup(get_viewport().get_visible_rect().size, zoom)
	await _frames(60)
	return slice.world.wind


func _save(path: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	var v: ActorView = slice.actors.view(p.id)
	var c := Vector2i((get_viewport().canvas_transform * v.position).round())
	var out := Image.create_empty(720, 900, false, Image.FORMAT_RGB8)      # his feet always at the same place in the picture
	out.blit_rect(im, Rect2i(c - Vector2i(360, 500), Vector2i(720, 900)), Vector2i.ZERO)
	out.save_png(path)


## Waits play undrawn (much faster on a machine without a graphics card), the last frames drawn. Only right with --fixed-fps.
func _frames(n: int) -> void:
	for i in n:
		RenderingServer.render_loop_enabled = n - i <= 3
		await get_tree().process_frame


func _calls(n: int) -> int:
	var most := 0
	for i in n:
		await get_tree().process_frame
		most = maxi(most, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
	return most


## The slowest of the wind's own ticks through a whole gust.
func _work(w: WorldWind, q: Dictionary) -> float:
	_gust(w, float(q.from))
	w._to_drop = w._many
	var worst := 0.0
	for i in 240:
		await _frames(1)
		var t := Time.get_ticks_usec()
		w.tick(0.0)
		worst = maxf(worst, (Time.get_ticks_usec() - t) / 1000.0)
	return worst


## He steps through the bush nearest to him: does it sway, do leaves fall, does it come to rest?
func _rustle(w: WorldWind) -> String:
	w.start(s)
	var best: WindTree
	var inside := Rect2(0, 0, s.map.w_px, s.map.h_px).grow(-40.0)      # not where the way out is
	var at: Vector2 = p.pos() + slice.world.origin
	for t in w._all:
		if t.look.brush and inside.has_point(Vector2(t.x1, t.y1) - slice.world.origin) and not s.map.blocked(t.x1 - slice.world.origin.x, t.y1 - slice.world.origin.y) and (best == null or at.distance_to(Vector2(t.x0, t.y1)) < at.distance_to(Vector2(best.x0, best.y1))):
			best = t
	if best == null:
		return "none here he can reach"
	p.x = best.x1 - slice.world.origin.x
	p.y = best.y1 - slice.world.origin.y
	await _frames(20)
	w.start(s)
	await _frames(45)
	p.x -= 4.0
	await _frames(12)
	var said := "sways %s, %d leaves" % [best.busy and best._shown < 0, w._live.size()]
	await _frames(60)
	return said + (", at rest again" if not best.busy and best._shown == 0 else ", STILL SWAYING")
