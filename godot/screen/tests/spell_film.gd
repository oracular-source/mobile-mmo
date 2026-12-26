extends Node
## Films spells on the real screen for the showcase (not exported): frames of each clip in tools/godot_spell_film.py's list,
## at the game's true light. Run through that tool.

const FILE := "user://spell_film_save.json"
var slice: Node
var s: GameState


func _ready() -> void:
	_run.call_deferred()


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _run() -> void:
	var out: String = OS.get_cmdline_user_args()[1]
	var job: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(out.path_join("clips.json")))
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await _frames(60)
	s = slice.state
	slice.zoom.setup(get_viewport().get_visible_rect().size, int(job.zoom))
	slice.get_node("HUD").visible = false
	slice.ring.visible = false
	for name: String in job.clips:
		await _clip(name, job.clips[name], int(job.zoom), out)
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()


## Every other frame is drawn (30 a second); the ones between only play, which is quicker without a graphics card.
func _clip(name: String, q: Dictionary, zoom: int, out: String) -> void:
	if s.map.id != q.area:
		slice.router._send(Intent.dev("goto:" + q.area))
		await _frames(60)
	PlayerSwitch.switch(slice, StringName(q.cls))
	await _frames(8)
	var p := s.player(slice.me)
	p.lvl = int(q.lvl)
	p.worn = {}
	for k: String in q.gear:
		p.worn[StringName(k)] = {"id": StringName(q.gear[k]), "n": 1, "lv": 5}
	Gear.refresh(p)
	p.rebuild_abilities()
	p.sync_bar()
	p.goal = Vector2.INF
	p.auto_attack = false
	p.x = q.at[0] - slice.world.origin.x      # ground picture px
	p.y = q.at[1] - slice.world.origin.y
	p.buffs.clear()
	p.pets.clear()
	s.grounds.clear()
	s.mobs.clear()
	for w: Array in q.get("mobs", []):
		var sp := SpawnPoint.new()
		sp.type = StringName(w[0])
		sp.lv = Vector2i(maxi(1, p.lvl - 8), maxi(1, p.lvl - 8))       # few resists
		sp.x = p.x + w[1]
		sp.y = p.y + w[2]
		var m := s.spawn(sp)
		m.maxhp = 99999.0
		m.hp = m.maxhp
		m.stun = 0.0 if q.get("fight") else 99.0
	if q.has("pet"):
		AbilityKinds.of(&"pet").apply(s, p, p.ability(StringName(q.pet)), null, 1.0)
	p.target_id = s.mobs[0].id if not s.mobs.is_empty() else -1
	p.face = Vector2(1, 0.2)
	await _frames(150)                          # the last clip's bodies are gone by then
	var size := Vector2i(int(q.crop[0]), int(q.crop[1])) * zoom
	var c: Vector2 = p.pos() + slice.world.origin + Vector2(q.look[0], q.look[1])
	var secs: float = q.secs
	for i in int(secs * 60.0):
		for e: Array in q.casts:
			if i == int(float(e[0]) * 60.0):
				p.mp = p.max_mp()
				p.hp = p.max_hp()
				p.cds.clear()
				p.gcd = 0.0
				p.swing_t = 0.0
				if e.size() > 2:
					p.target_id = s.mobs[int(e[2])].id
				var why := Cast.try_cast(s, p, p.ability(StringName(e[1])), Cast.Source.BOT)
				if why != &"":
					push_warning("%s: %s %s" % [name, e[1], why])
		RenderingServer.render_loop_enabled = i % 2 == 0      # needs --fixed-fps 60
		await get_tree().process_frame
		if i % 2 == 0:
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image()
			var mid := Vector2i((get_viewport().canvas_transform * c).round())
			im = im.get_region(Rect2i(mid - size / 2, size))
			im.convert(Image.FORMAT_RGB8)
			im.save_png(out.path_join("%s_%03d.png" % [name, i / 2]))
	RenderingServer.render_loop_enabled = true
