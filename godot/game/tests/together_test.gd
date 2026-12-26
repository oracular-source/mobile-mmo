extends SceneTree
## Playing together (net/), two whole games in one program over a loopback line, no screen:
##   godot --headless --path godot -s res://game/tests/together_test.gd

const T := GameState.TICK
var fails := 0
var tuning := RulesTuning.load_default()
var hs: GameState
var host: HostSession
var ha: HostAuthority
var hp: PlayerModel
var gs: GameState
var guest: GuestAuthority
var line_h: LoopLink
var line_g: LoopLink
var who := -1
var heard_h: Array = []
var heard_g: Array = []


func ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


func _initialize() -> void:
	for late: int in [0, 6]:                     # a perfect line, then ~200 ms each way
		print("--- line held back %d ticks" % late)
		_meet(late)
		_walk()
		_fight()
		_blink_and_die()
		_bytes()
		_refused()
		_leave()
	_no_entry()
	for id: StringName in PlayerSwitch.ORDER:
		_every_skill(id)
	print("together checks: %d failed" % fails)
	quit(1 if fails else 0)


func _new_game() -> GameState:
	var s := GameState.new(tuning)
	s.rng.seed_to(5)
	s.enter_area("crossroads")
	return s


func _cls(id: StringName) -> ClassDef:
	return load("res://game/data/generated/classes/%s.tres" % id)


func _meet(late: int, cls := &"wizard", build := BuildStamp.ID) -> void:
	heard_h.clear()
	heard_g.clear()
	hs = _new_game()
	ha = HostAuthority.new(hs)
	hp = Progress.new_player(hs, _cls(&"warrior"), 6, hs.map.start)
	hs.events.listen(func(k: StringName, d: Dictionary) -> void: heard_h.append([k, d]))
	line_h = LoopLink.new()
	line_h.late = late
	line_h.host()
	host = HostSession.new(hs, ha, line_h, hp.id)
	gs = _new_game()
	gs.time = 500.0
	var mine := Progress.new_player(gs, _cls(cls), 6, gs.map.start)
	mine.copper = 77
	mine.loot_mem.blue_at[&"x"] = 490.0
	line_g = LoopLink.new()
	line_g.late = late
	line_g.join("TEST")
	line_g.send(0, var_to_bytes(["hello", build, cls, SaveSchema.pack(gs, mine), gs.time]))
	guest = null
	for i in 40:
		_tick()
		if guest:
			break
	if build != BuildStamp.ID:
		return
	ok(guest != null, "the guest gets in")
	_run(1.5)
	ok(gs.mobs.size() == hs.mobs.size(), "both see the same number of monsters (%d, %d)" % [gs.mobs.size(), hs.mobs.size()])
	ok(gs.players.size() == 2 and hs.players.size() == 2, "both games hold both players")
	ok(_me().copper == 77 and _them().copper == 77, "their coin came along")
	ok(absf(_them().loot_mem.blue_at[&"x"] - (hs.time - 10.0)) < 3.0, "loot's own clock moved to this game's")
	ok(absf(gs.time - hs.time) < 0.5, "the clocks agree (%.2f, %.2f)" % [gs.time, hs.time])


func _me() -> PlayerModel:
	return gs.player(guest.me)


func _them() -> PlayerModel:
	return hs.player(guest.me)


func _tick() -> void:
	for n: Array in line_h.take():
		if n[0] == "data":
			host.data(n[1], n[2])
		elif n[0] == "close":
			host.closed(n[1])
	host.before_step(T)
	ha.step(T)
	host.after_step()
	for n: Array in line_g.take():
		if n[0] != "data":
			continue
		var m: Array = bytes_to_var(n[2])
		if m[0] == "welcome":
			var p: PlayerModel = gs.players.values()[0]
			gs.players.clear()
			gs.mobs.clear()
			p.id = m[1]
			p.x = m[4].x
			p.y = m[4].y
			gs.players[p.id] = p
			gs.time = m[3]
			guest = GuestAuthority.new(gs, line_g, p.id, m[3])
			gs.events.listen(func(k: StringName, d: Dictionary) -> void: heard_g.append([k, d]))
		elif m[0] == "no":
			heard_g.append([&"no", {"why": m[1]}])
		elif guest:
			guest.data(m)
	if guest:
		guest.step(T)


func _run(secs: float, until := Callable()) -> bool:
	for i in int(secs * 30):
		_tick()
		if until.is_valid() and until.call():
			return true
	return not until.is_valid()


func _count(log: Array, k: StringName) -> int:
	return log.filter(func(e: Array) -> bool: return e[0] == k).size()


func _walk() -> void:
	hs.tuning.arrive                             # (monsters stay calm for the first seconds)
	var from := _me().pos()
	guest.submit(guest.me, Intent.steer(Vector2(1, 0.4)))
	guest.step(T)
	ok(_me().pos() != from, "the guest walks at once, without waiting for the host")
	_run(1.5)
	var gap := _me().pos().distance_to(_them().pos())
	ok(gap < 22.0, "the host sees them close behind (%.1f px)" % gap)
	ok(_them().moved, "and walking")
	guest.submit(guest.me, Intent.steer(Vector2.ZERO))
	_run(1.2)
	ok(_me().pos().distance_to(_them().pos()) < 0.6, "standing: the same spot on both (%.2f px)" % _me().pos().distance_to(_them().pos()))
	ok(_me().pos().distance_to(from) > 30.0, "they really got somewhere")
	ha.submit(hp.id, Intent.steer(Vector2(-1, 0)))
	_run(1.0)
	ha.submit(hp.id, Intent.steer(Vector2.ZERO))
	_run(1.0)
	ok(gs.player(hp.id).pos().distance_to(hp.pos()) < 0.6, "the guest sees the host where he is")


## One monster, both on it.
func _fight() -> void:
	var m: MobModel = hs.mobs.filter(func(x: MobModel) -> bool: return x.type == &"beetle" or x.type == &"rat")[0]
	m.maxhp = 400.0
	m.hp = 400.0
	hp.x = m.x + 14.0                            # both stand by it
	hp.y = m.y
	_place(m.pos() + Vector2(14, 0))
	hp.arriving = false
	_them().arriving = false
	_run(1.0)                                    # the guest hears it was moved
	ok(_me().pos().distance_to(m.pos()) < 60.0, "put by the monster, the guest's phone follows")
	var xp_h := hp.xp + hp.lvl * 100000
	var xp_g := _them().xp + _them().lvl * 100000
	guest.submit(guest.me, Intent.set_target(m.id))
	guest.submit(guest.me, Intent.cast_slot(0))
	ok(_run(6.0, func() -> bool: return _count(heard_g, &"hit") > 0), "the guest's spell lands and they see it")
	ok(_me().target_id == m.id, "the guest's target is the host's")
	ok(m.threat.get(guest.me, 0.0) > 0.0, "the monster hates them for it")
	ok(gs.mob(m.id).hp < 400.0 and gs.mob(m.id).state == &"chase", "the guest sees it hurt and fighting")
	ha.submit(hp.id, Intent.set_target(m.id))
	ha.submit(hp.id, Intent.auto_attack(true))
	guest.submit(guest.me, Intent.auto_attack(true))
	_run(4.0)
	ok(m.threat.size() >= 2, "both are fighting it")
	m.hp = minf(m.hp, 8.0)
	hp.hp = hp.max_hp()
	var a := _count(heard_g, &"mob_killed")
	ok(_run(15.0, func() -> bool: return m.dead), "it falls")
	_run(1.0)
	ok(_count(heard_g, &"mob_killed") - a >= 2, "both kills' pay is heard")
	ok(hp.xp + hp.lvl * 100000 > xp_h and _them().xp + _them().lvl * 100000 > xp_g, "both are paid XP")
	ok(_me().xp == _them().xp and _me().lvl == _them().lvl, "the guest's own XP shows it")
	ok(_me().bags == _them().bags and _me().copper == _them().copper, "bags and coin match")
	_run(1.5)
	ok(gs.mob(m.id) == null, "its body is cleared on both")


## Puts the guest somewhere the way a Blink does, inside a tick.
func _place(to: Vector2) -> void:
	host._before[guest.me] = _them().pos()
	_them().x = to.x
	_them().y = to.y
	host.after_step()


func _blink_and_die() -> void:
	var seq: int = host.guests.values()[0].seq
	_place(hs.paths.nearest_open(_them(), _them().pos() + Vector2(-60, 0)))
	_run(1.0)
	ok(host.guests.values()[0].seq == seq + 1 and _me().pos().distance_to(_them().pos()) < 0.6, "a jump by the rules moves the guest's own phone")
	Combat.player_die(hs, _them(), null)
	_run(1.0)
	ok(_me().dead, "the guest falls on their own phone")
	guest.submit(guest.me, Intent.respawn())
	_run(1.5)
	ok(not _me().dead and _me().pos().distance_to(_them().pos()) < 0.6 and _me().pos().distance_to(hs.map.start) < 1.0, "and gets up again at the start")


func _bytes() -> void:
	line_h.sent = 0
	line_g.sent = 0
	var t0 := Time.get_ticks_usec()
	_run(10.0)
	print("     10 calm seconds: host sends %.1f KB/s, guest %.1f KB/s; both games' work %.2f ms a tick" % [line_h.sent / 10240.0, line_g.sent / 10240.0, (Time.get_ticks_usec() - t0) / 300000.0])
	ok(line_h.sent / 10.0 < 40000.0, "under 40 KB a second")


func _refused() -> void:
	var lv := _them().lvl
	line_g.send(0, var_to_bytes(["ask"] + guest._here(_me()) + [NetCodec.pack_intent(Intent.dev("level"))]))
	for junk: Variant in [[], ["ask"], ["at", 0, Vector2(NAN, 1), true, Vector2.ZERO], ["ask", 0, 1, 2, 3, 4], "x", ["hello", 1, 2, 3, 4], ["ask", 0, Vector2.ZERO, false, Vector2.ZERO, [999, 1]]]:
		line_g.send(0, var_to_bytes(junk))
	line_g.send(0, PackedByteArray([1, 2, 3]))
	_run(1.0)
	ok(_them().lvl == lv and hs.players.size() == 2, "a guest's Dev button and broken packets do nothing")
	var hole: Dictionary = hs.map.exits[0]
	hs.travel = {}
	hp.at_exit = -1
	ok(hs.held, "the ways out are shut while together")
	if hole.has("arrive_px"):
		hp.x = hole.arrive_px[0]
		hp.y = hole.arrive_px[1]


func _leave() -> void:
	var packed := SaveSchema.pack(gs, _me())
	ok(int(packed.copper) == _them().copper and str(packed.area) == "crossroads", "what the guest saves is what they earned")
	line_g.send(0, var_to_bytes(["bye"]))
	_run(1.0)
	ok(hs.players.size() == 1 and host.guests.is_empty(), "the guest leaves; the host plays on")
	host.close()
	ok(not hs.held and hs.events.listeners.size() == 1, "nothing of it stays behind")


func _no_entry() -> void:
	_meet(0, &"wizard", "s000")
	ok(guest == null and _count(heard_g, &"no") == 1 and hs.players.size() == 1, "another build is turned away with a reason")


## Every class as the guest: each skill it has at the top level, cast on a sturdy monster, seen by both.
func _every_skill(id: StringName) -> void:
	var was := fails
	_meet(2, id)
	var p := _them()
	p.lvl = hs.tuning.level_cap
	p.rebuild_abilities()
	p.sync_bar()
	var m: MobModel = hs.mobs.filter(func(x: MobModel) -> bool: return x.type == &"beetle")[0]
	m.maxhp = 90000.0
	m.hp = 90000.0
	_place(m.pos() + Vector2(16, 0))
	_run(0.5)
	ok(_me().lvl == p.lvl and _me().abilities.size() == p.abilities.size(), "%s: levels and skills match" % id)
	var went := 0
	for a in p.cls.abilities:
		p.hp = p.max_hp()
		p.mp = p.max_mp()
		p.cds.clear()
		p.gcd = 0.0
		p.swing_t = 0.0
		p.stun_t = 0.0
		var n := _count(heard_g, &"cast") + _count(heard_g, &"song_on")
		guest.submit(guest.me, Intent.cast_ability(a.id, m.id))
		_run(a.cast_time + 1.2)
		went += 1 if _count(heard_g, &"cast") + _count(heard_g, &"song_on") > n else 0
	_run(1.0)
	ok(went >= p.cls.abilities.size() / 2, "%s: %d of %d skills went off and were seen" % [id, went, p.cls.abilities.size()])
	ok(_me().pets.size() == p.pets.size(), "%s: the same pets (%d)" % [id, p.pets.size()])
	ok(absf(_me().hp - p.hp) < p.max_hp() * 0.05 and _me().buffs.keys().size() == p.buffs.keys().size(), "%s: health and effects match" % id)
	line_g.send(0, var_to_bytes(["bye"]))
	_run(0.5)
	host.close()
	if fails == was:
		print("     %s fine" % id)
