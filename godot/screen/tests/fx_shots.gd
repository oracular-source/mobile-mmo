extends Node
## The Godot half of tools/godot_fx_compare.py (not exported): plays each scene in its list and saves a strip of pictures, cut
## round him, at the same moments the web half was filmed. Run through that tool; needs --fixed-fps 60.

const FILE := "user://fx_shots_save.json"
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
	for name: String in job.scenes:
		var q: Dictionary = job.scenes[name]
		if s.map.id != q.area:
			slice.router._send(Intent.dev("goto:" + q.area))
			await _frames(60)
		var cls := StringName(q.get("cls", "warrior"))
		if p.cls.id != cls:
			PlayerSwitch.switch(slice, cls)
			await _frames(8)
			p = s.player(slice.me)
		await _scene(q, int(job.cell) * int(job.zoom), out.path_join("godot_%s.png" % name))
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _scene(q: Dictionary, size: int, path: String) -> void:
	s.mobs.clear()
	s.grounds.clear()
	p.lvl = int(q.get("lvl", 12))
	p.worn = {}
	for k: String in q.get("gear", {}):
		p.worn[StringName(k)] = {"id": StringName(q.gear[k]), "n": 1, "lv": 5}
	Gear.refresh(p)
	p.rebuild_abilities()
	p.sync_bar()
	p.hp = p.max_hp()
	p.mp = p.max_mp()
	p.buffs.clear()
	p.decoy = null
	p.pets.clear()
	p.cds.clear()
	p.goal = Vector2.INF
	p.auto_attack = false
	p.target_id = -1
	p.dir = 1
	p.face = Vector2(1, 1)
	p.x = q.at[0]
	p.y = q.at[1]
	await _frames(30)
	if q.get("mob"):
		var sp := SpawnPoint.new()
		sp.type = StringName(q.mob[0])
		sp.lv = Vector2i(9, 9)
		sp.x = p.x + q.mob[1]
		sp.y = p.y + q.mob[2]
		var m := s.spawn(sp)
		m.stun = 99.0
		m.maxhp = 99999.0
		m.hp = m.maxhp
		m.dir = -1
		p.target_id = m.id
		for o: Array in q.get("more", []):          # others already fighting him
			sp.x = p.x + o[1]
			sp.y = p.y + o[2]
			sp.type = StringName(o[0])
			var e := s.spawn(sp)
			e.stun = 99.0
			e.maxhp = 99999.0
			e.hp = e.maxhp
			e.dir = -1
			e.state = &"chase"
			e.threat[p.id] = 5.0
	if q.get("pet"):
		Pets.summon(s, p, p.ability(StringName(q.pet[0])).params.get("pet", {}))
		p.pets[0].x = p.x + q.pet[1]
		p.pets[0].y = p.y + q.pet[2]
	await _frames(3)
	p.gcd = 0.0
	p.swing_t = 0.0
	if q.get("ab", "") == "charm":                 # no cast bar here: only what it looks like once it holds
		Pets.charm(s, p, s.mobs[0], 30.0, 0.0)
	elif q.has("ab"):
		var a := p.ability(StringName(q.ab))
		var was := a.params
		a.params = was.merged(q.get("with", {}), true)
		Cast.try_cast(s, p, a, Cast.Source.AUTO)
		a.params = was
	if q.has("away"):
		p.x += q.away[0]
		p.y += q.away[1]
	if q.get("bite"):
		var m: MobModel = s.mobs[0]
		m.stun = 0.0
		m.atk = 9.0
		Combat.engage(s, m, p)
		m.face = (p.pos() - m.pos()).normalized()
		m.set_pose(&"swing", s.time)
	if q.get("do", "") == "level":
		s.events.emit(&"level_up", {"player": p.id, "lv": 2, "learned": []})
	var look: Array = q.get("look", [0, 0])
	var strip := Image.create_empty(size * q.frames.size(), size, false, Image.FORMAT_RGB8)
	var at := 0
	for i: int in q.frames.size():
		await _frames(int(q.frames[i]) - at)
		at = int(q.frames[i])
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var v: ActorView = slice.actors.view(p.id)
		var c := get_viewport().canvas_transform * (v.position + Vector2(look[0], look[1] - 8))
		strip.blit_rect(im, Rect2i(Vector2i(c.round()) - Vector2i(size, size) / 2, Vector2i(size, size)), Vector2i(i * size, 0))
		if q.get("soak", -1) == q.frames[i]:           # a hit his shield takes
			Defence.absorb(s, p, 5.0)
	strip.save_png(path)
