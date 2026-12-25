extends "res://screen/tests/fx_shots.gd"
## The Godot half of tools/godot_king_compare.py (not exported): the Skeleton King in the real crypt, each scene of its list
## set up and filmed at the same moments as the web half. Run through that tool; needs --fixed-fps 60.

var _king := Vector2.ZERO


func _scene(q: Dictionary, size: int, path: String) -> void:
	_king = Vector2(q.king[0], q.king[1])
	s.mobs.clear()
	s.spawns.clear()
	p.lvl = 12
	p.buffs.clear()
	p.goal = Vector2.INF
	p.auto_attack = false
	p.target_id = -1
	_stand(q.foe)
	await _frames(30)
	print("without him: %d draw calls" % RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	var sp := SpawnPoint.new()
	sp.type = &"boss1"
	sp.lv = Vector2i(9, 9)
	sp.x = _king.x
	sp.y = _king.y
	var m := s.spawn(sp)
	var king := m.boss as SkeletonKing
	m.hp = m.maxhp * float(q.get("hp", 0.9))
	m.state = &"chase"
	m.threat[p.id] = 100.0
	m.atk = float(q.get("atk", 99.0))
	king.bolt = float(q.get("bolt", 99.0))
	if q.has("off"):
		king.head_on = true
		king.head_out = true
		king.head_t = 10.0
		for i in SkeletonKing.BATS:
			var b := MobModel.new()
			b.dead = true
			king.bats.append(b)
	slice.fx._boss_looks()
	(slice.fx._looks[m.id] as KingLook).ribs = int(q.get("ribs", 0))
	var look: Array = q.get("look", [0, -16])
	var strip := Image.create_empty(size * q.frames.size(), size, false, Image.FORMAT_RGB8)
	var n := 0
	for i in int(q.frames[-1]) + 1:
		p.hp = 99999.0
		RenderingServer.render_loop_enabled = range(i, i + 4).any(func(k: int) -> bool: return q.frames.has(float(k)))   # draw only what is saved
		if q.frames.has(float(i)):
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			var c: Vector2 = get_viewport().canvas_transform * (_king + slice.world.origin + Vector2(look[0], look[1]))
			strip.blit_rect(im, Rect2i(Vector2i(c.round()) - Vector2i(size, size) / 2, Vector2i(size, size)), Vector2i(n * size, 0))
			n += 1
			print("%s %d: %d draw calls" % [path.get_file(), i, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
		if i == int(q.get("kill", -1)):
			Combat.hit_mob(s, m, 99999.0, &"direct", "Strike", p)
		if i == int(q.get("kill_bat", -1)):
			Combat.hit_mob(s, king.bats[0], 99999.0, &"direct", "Strike", p)
		if i == int(q.get("reset", -1)):
			m.def.aggro = 0.0
			m.threat.clear()
			m.state = &"idle"
			m.hp = m.maxhp
			king.reset(s, m)
		if q.has("step") and i == int(q.step[0]):
			_stand(q.step[1])
		await get_tree().process_frame
	strip.save_png(path)


func _stand(foe: Array) -> void:
	p.x = _king.x + foe[0]
	p.y = _king.y + foe[1]
