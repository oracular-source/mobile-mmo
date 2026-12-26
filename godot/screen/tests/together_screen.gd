extends Node
## Two whole games on screen in one program, linked by a loopback line: every area together, then every boss fought together. Looks for
## script errors in the drawing half of a friend's phone, and checks that both show the same thing (not exported).
##   godot --headless --path godot res://screen/tests/together_screen.tscn
##   xvfb-run ... res://screen/tests/together_screen.tscn -- --out /tmp/ts     (pictures of the guest's screen)

const FILE := "user://together_%s.json"
var a: Node
var b: Node
var out := ""
var fails := 0


func _ready() -> void:
	var u := OS.get_cmdline_user_args()
	if u.size() >= 2:
		out = u[1]
		DirAccess.make_dir_recursive_absolute(out)
	_run.call_deferred()


func _ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


func _boot(who: String, cls: String) -> Node:
	var f := SaveFile.new(FILE % who)
	f.erase()
	var s: Node = load("res://screen/slice.tscn").instantiate()
	s.keeper = SaveKeeper.new(f)
	s.keeper.data.settings["class"] = cls
	s.party.make_link = func() -> NetLink: return LoopLink.new()
	add_child(s)
	return s


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout


func _until(secs: float, f: Callable) -> bool:
	var t := 0.0
	while t < secs:
		if f.call():
			return true
		await get_tree().process_frame
		t += get_process_delta_time()
	return f.call()


func _shot(name: String) -> void:
	if out == "":
		return
	a.visible = false
	a.get_node(^"HUD").visible = false
	a.get_node(^"Pops").visible = false
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))
	a.get_node(^"HUD").visible = true
	a.get_node(^"Pops").visible = true
	a.visible = true


func _them() -> PlayerModel:
	return a.party._host.worlds.of(b.me).player(b.me)


func _both(to: String) -> void:
	var hs: GameState = a.state
	if hs.map.id != to:
		hs.travel = {"player": a.me, "to": to, "at": ""}
	await _until(3.0, func() -> bool: return hs.map.id == to)
	if a.party._host.worlds.of(b.me) != hs:
		a.party._host.worlds.of(b.me).travel = {"player": b.me, "to": to, "at": ""}
	await _until(6.0, func() -> bool: return b.state.map.id == to and b.world.area_id == to)
	await _wait(1.0)


func _run() -> void:
	a = _boot("a", "warrior")
	b = _boot("b", "cleric")
	await _wait(1.0)
	a.party.host()
	await _wait(0.3)
	b.party.join("TEST")
	_ok(await _until(6.0, func() -> bool: return b.party.is_guest() and a.party.friends().size() == 1 and b.party.friends().size() == 1), "linked")
	await _heal()
	for area: String in ["graveyard", "crypt", "wolfwood", "boar_cave", "chapel", "crossroads", "town1", "crossroads", "rat_tunnel"]:
		await _both(area)
		_ok(b.state.map.id == area and b.state.mobs.size() == a.state.mobs.size() and b.actors.view(a.me) != null, "%s together" % area)
		await _shot(area)
	for type: StringName in DevTools.BOSSES:
		await _boss(type)
	b.party.leave()
	await _wait(1.0)
	_ok(b.party.now == Party.OFF and b.state.players.size() == 1 and b.auth is HostAuthority and a.state.players.size() == 1, "home again")
	await _wait(1.0)
	a.party.leave()
	_ok(a.state.worlds == null, "closed")
	print("together on screen: %d failed" % fails)
	get_tree().quit(1 if fails else 0)


## The guest taps the host's row, then the host himself on the ground, through the real touch code; and heals him (rules/friends.gd).
func _heal() -> void:
	var hs: GameState = a.state
	var h := hs.player(a.me)
	var w := _them()
	w.lvl = 12
	w.rebuild_abilities()
	w.sync_bar()
	hs.players[w.id].x = h.x + 26.0
	hs.players[w.id].y = h.y
	for g: Dictionary in a.party._host.guests.values():
		g.seq += 1
		g.at = w.pos()
		(a.party._host._own.get_or_add(w.id, []) as Array).append([&"@jump", {"seq": g.seq, "at": g.at}])
	await _wait(1.0)
	b.hud.frames.friend.pressed.emit(a.me)
	await _wait(0.5)
	_ok(w.ally_id == a.me and b.friend_ring.visible, "a tap on the row picks him, blue ring and all")
	h.hp = h.max_hp() * 0.3
	b.router.auth.submit(b.me, Intent.cast_ability(&"mheal"))
	for i in 8:
		await _wait(0.33)
		await _shot("heal_%d" % i)
	_ok(h.hp > h.max_hp() * 0.6, "the heal lands on him")
	b.router.auth.submit(b.me, Intent.cast_ability(&"renew"))
	await _wait(0.9)
	_ok(b.state.player(a.me).hots.size() == 1, "and Renew")
	await _shot("renew")
	var q: PlayerModel = b.state.player(a.me)
	var at: Vector2 = b.get_viewport().get_canvas_transform() * (q.pos() - Vector2(0, 9) + b.world.origin)
	_ok(b.router._under(at)[2] == a.me, "a finger on him finds him")
	for down: bool in [true, false]:
		var e := InputEventScreenTouch.new()
		e.index = 0
		e.position = at
		e.pressed = down
		b.router._unhandled_input(e)
	await _wait(0.5)
	_ok(w.ally_id == -1 and not b.friend_ring.visible, "a tap on him lets go")


func _boss(type: StringName) -> void:
	var where: Dictionary = DevTools.BOSSES[type]
	await _both(where.area)
	var hs: GameState = a.state
	var m: MobModel = null
	for x in hs.mobs:
		if x.type == type:
			m = x
	if m == null:
		for sp in hs.spawns:
			if sp.type == type:
				m = hs.spawn(sp)
	if m == null:
		_ok(false, "%s is there" % type)
		return
	m.maxhp = 6000.0
	m.hp = 6000.0
	var sees := 0
	for p: PlayerModel in [hs.player(a.me), _them()]:
		p.dead = false
		p.arriving = false
		p.x = m.x + (18.0 if p.id == a.me else -18.0)
		p.y = m.y + 12.0
		if p.id == b.me:                             # as a jump by the rules
			for g: Dictionary in a.party._host.guests.values():
				g.seq += 1
				g.at = p.pos()
				(a.party._host._own.get_or_add(p.id, []) as Array).append([&"@jump", {"seq": g.seq, "at": g.at}])
	for i in 24:
		for p: PlayerModel in [hs.player(a.me), _them()]:
			p.lvl = 15
			p.hp = p.max_hp()
		if i == 12:                                  # their second half
			m.hp = m.maxhp * 0.4
		Combat.engage(hs, m, hs.player(a.me) if i % 2 else _them())
		b.router.pick(m)
		b.router.cast_slot(0)
		await _wait(1.0)
		var g := b.state.mob(m.id) as MobModel
		if g and m.boss and NetCodec.plain(g.boss).keys() == NetCodec.plain(m.boss).keys() and g.boss.cast.get("name", "") == m.boss.cast.get("name", ""):
			sees += 1
		if i in [4, 9, 16, 21]:
			await _shot("%s_%d" % [type, i])
	_ok((b.state.mob(m.id) != null) == (hs.mob(m.id) != null), "%s: on both screens or neither (%s, dead %s, %s)" % [type, hs.mob(m.id) != null, m.dead, m.state])
	if m.boss:
		_ok(sees >= 14, "%s: his moves show there too (%d of 24 looks)" % [type, sees])
	m.hp = 1.0
	Combat.hit_mob(hs, m, 50.0, &"direct", "test", _them())
	await _wait(6.0)
	_ok(m.dead, "%s falls" % type)
	await _shot("%s_down" % type)
