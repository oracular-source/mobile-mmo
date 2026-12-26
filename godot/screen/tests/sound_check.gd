extends Node
## Check of the sound layer (not exported), no speakers needed:
##   godot --headless --path godot res://screen/tests/sound_check.tscn
## 1. every sound in board.json has files that load; every monster type and event leads to one; 2. the limits hold (too many
## at once, bursts, cooldowns, loot timer); 3. loudness and left/right measured at the speaker come out as asked;
## 4. a real fight through the rules makes sound. `-- --measure FILE` also writes the levels of a set of sounds as JSON, for
## comparing with the web game's own.

const SPOTS := [["hit_blade", 0, 0], ["crit_blade", 0, 0], ["level_up", 0, 0], ["nope", 0, 0],
	["bite:rat", 12, 0], ["bite:beetle", 12, 0], ["bite:gnaw", 14, 0], ["bite:ironshell", -14, 0],
	["notice:rat", 70, 30], ["notice:beetle", -80, 0], ["notice:trat", 60, 0], ["notice:palerat", 60, 0], ["notice:brat", 60, 0],
	["die:rat", 12, 0], ["die:gnaw", 14, 0], ["die:ironshell", 14, 0], ["gnaw_squeal", 40, 0],
	["amb_chirp", 60, -60], ["amb_tw_crackle", 30, 0], ["brook_d", 12, 0], ["amb_rt_scurry", 40, 0], ["splash_in", 0.01, 0],
	["crit_caw", 0.01, 0], ["dog_bark", 0.01, 0], ["crit_clop", 0.01, 0], ["amb_tw_horse", 0.01, 0], ["amb_rt_drip", 0.01, 0], ["crit_bat", 0.01, 0],
	["amb_gy_bell", 0.01, 0], ["amb_ch_finch", 0.01, 0], ["amb_gy_lap", 0.01, 0], ["amb_tw_anvil", 0.01, 0], ["notice:wolf", 0.01, 0], ["dog_bark", 120, 0], ["amb_gy_bell", 200, 0]]

var state := GameState.new(RulesTuning.load_default())
var auth := HostAuthority.new(state)
var board := SoundBoard.new()
var tape: AudioEffectCapture
var me := -1
var fails := 0


func _ready() -> void:
	_run.call_deferred()


func _check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	fails += 0 if ok else 1


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _ringing() -> int:
	var n := 0
	for v: SoundVoices.Voice in board.voices._flat + board.voices._placed:
		n += 1 if v.until > board.voices.now and not v.scenery else 0
	return n


func _hush() -> void:
	for v: SoundVoices.Voice in board.voices._flat + board.voices._placed:
		v.until = -1.0
		v.node.stop()
	for c: SoundVoices.Def in board.voices._defs.values():
		c.clock.at = -99.0


## What the speaker gets: total energy left and right, and the loudest 50 ms.
func _hear(play: Callable, secs: float) -> Dictionary:
	_hush()
	await _wait(0.08)
	tape.clear_buffer()
	play.call()
	await _wait(secs)
	var f := tape.get_buffer(tape.get_frames_available())
	var l := 0.0
	var r := 0.0
	var top := 0.0
	var w := int(AudioServer.get_mix_rate() * 0.05)
	var sum := 0.0
	for i in f.size():
		l += f[i].x * f[i].x
		r += f[i].y * f[i].y
		sum += f[i].length_squared()
		if i >= w:
			sum -= f[i - w].length_squared()
		top = maxf(top, sum)
	return {"l": l / AudioServer.get_mix_rate(), "r": r / AudioServer.get_mix_rate(), "rms50": 10.0 * log(maxf(top / w / 2.0, 1e-12)) / log(10.0)}


func _spot(what: String, x: float, y: float) -> void:
	var p := what.split(":")
	var type := StringName(p[1]) if p.size() > 1 else &""
	if p[0] == "bite":
		var l := SoundBoard.Later.new()
		l.type = type
		l.x = x
		l.y = y
		board._bite(l)
	elif type != &"":
		board._voice(type, p[0], x, y)
	elif x == 0.0:
		board.voices.at_you(what)
	else:
		board.voices.at(what, x, y)


func _run() -> void:
	tape = AudioEffectCapture.new()
	tape.buffer_length = 12.0
	AudioServer.add_bus_effect(0, tape)
	state.rng.seed_to(7)
	state.enter_area("crossroads")
	me = Progress.new_player(state, load("res://game/data/generated/classes/warrior.tres"), 1, state.map.start).id
	add_child(board)
	board.setup(state, me, func(_id: int) -> Node: return null)
	var v := board.voices
	board.set_process(false)                    # quiet surroundings: no birds, no music
	var t0 := Time.get_ticks_usec()
	v.want(v.board.sounds.keys())
	while not v.ready_all():
		await get_tree().process_frame
	print("getting every file ready: %d ms" % ((Time.get_ticks_usec() - t0) / 1000))

	for id: String in v.board.sounds:
		if v._defs[id].takes.size() != v.board.sounds[id].files.size():
			_check(false, id + ": a file is missing")
	for area: String in v.board.areas:
		var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://game/areas/generated/%s/area.json" % area))
		for type: String in info.mob_types:
			_check(v.board.voices.has(type), "%s: a %s has a voice" % [area, type])
	_check(true, "%d sounds, every file loads" % v.board.sounds.size())

	v.map = null
	v.ear = Vector2.ZERO
	var wob: float = v._defs["level_up"].wobble
	v._defs["level_up"].wobble = 0.0            # exact levels for the next three
	var c := await _hear(func() -> void: v.at_you("level_up"), 1.6)
	var a := await _hear(func() -> void: v.far_off("level_up", 1.0, 0.0), 1.6)
	var b := await _hear(func() -> void: v.far_off("level_up", 1.0, 0.8), 1.6)
	_check(c.l > 0.0 and absf(c.l / c.r - 1.0) < 0.02, "a sound at you is the same left and right")
	_check(absf(a.l / c.l - 0.5) < 0.03 and absf(a.r / a.l - 1.0) < 0.05, "placed straight ahead: 3 dB under, both sides even (%.2f %.2f)" % [a.l / c.l, a.r / a.l])
	var want := pow(tan(1.8 * PI / 4.0), 2.0)
	_check(absf(10.0 * log(b.r / b.l / want) / log(10.0)) < 0.6 and absf((b.l + b.r) / c.l - 1.0) < 0.05, "far right: right/left as the web pans (%.1f, web %.1f)" % [b.r / b.l, want])

	v._defs["level_up"].wobble = wob

	_hush()
	await _wait(0.05)
	var n := 0
	for i in 6:
		n += 1 if v.at_you("hurt") else 0
		await _wait(0.03)
	_check(n < 6 and n <= int(v.board.sounds.hurt.max), "too many hurts at once: %d of 6 play" % n)
	_hush()
	v.at_you("nope")
	await _wait(0.05)
	_check(not v.at_you("nope"), "'can't do that' isn't spammed")
	_hush()
	var played := 0
	for i in 3:
		for id: String in v.board.sounds:
			played += 1 if v.at(id, 5, 0) else 0
	_check(_ringing() <= int(v.board.limit), "everything at once: %d ringing, limit %d" % [_ringing(), int(v.board.limit)])
	_check(not v.at("notice_rat", 9000, 0), "out of hearing: silent")

	var i := OS.get_cmdline_user_args().find("--measure")
	if i >= 0:
		var out := {}
		for s: Array in SPOTS:
			var got := []
			for k in 4:
				var h := await _hear(_spot.bind(s[0], s[1], s[2]), 1.8 if s[0] in ["amb_tw_crackle", "level_up"] else 1.0)
				got.append(h)
			out["%s@%d,%d" % [s[0], int(s[1]), int(s[2])]] = got
		v.now += 100.0
		board.music.enter("crossroads")
		board.music.now += 10.0
		board.music._cur.next = 0.0
		var end := Time.get_ticks_msec() + 25000
		while Time.get_ticks_msec() < end:
			board.music.tick(get_process_delta_time())
			if Time.get_ticks_msec() < end - 10000:
				tape.clear_buffer()
			await get_tree().process_frame
		var f := tape.get_buffer(tape.get_frames_available())
		var e := 0.0
		for q in f:
			e += q.length_squared()
		out["music"] = 10.0 * log(maxf(e / f.size() / 2.0, 1e-12)) / log(10.0)
		var w := FileAccess.open(OS.get_cmdline_user_args()[i + 1], FileAccess.WRITE)
		w.store_string(JSON.stringify(out, " "))
		w.close()
	await _events()
	print("%d failed" % fails)
	get_tree().quit(1 if fails else 0)


## Each event by hand, then a real fight run by the rules.
func _events() -> void:
	board.set_process(true)
	board.voices.map = state.map
	var p := state.player(me)
	board.voices.ear = p.pos()
	var m := state.mobs[0]
	m.x = p.x + 12.0
	m.y = p.y
	var said := func(kind: StringName, d: Dictionary, id: String, after: float) -> void:
		_hush()
		state.events.emit(kind, d)
		await _wait(after)
		_check(_heard(id), "%s -> %s" % [kind, id])
	await said.call(&"notice", {"mob": m.id, "player": me}, "notice_" + _family(m), 0.02)
	await said.call(&"hurt", {"mob": m.id, "player": me, "dmg": 3}, "attack_" + _family(m), 0.12)
	_check(_heard("hurt"), "... with the thud under it")
	await said.call(&"hit", {"mob": m.id, "player": me, "dmg": 3, "crit": false, "kind": &"direct", "label": ""}, "hit_" + board._weapon, 0.02)
	await said.call(&"cast_failed", {"player": me, "ability": &"bash", "why": &"cooldown"}, "nope", 0.02)
	await said.call(&"level_up", {"player": me, "lv": 2}, "level_up", 0.02)
	await said.call(&"mob_killed", {"mob": m.id, "type": m.type, "player": me, "items": [&"cring", &"rsword"]}, "die_" + _family(m), 0.02)
	var chime := ""
	for id: String in ["chime_blue", "chime_pink"]:
		chime = id if Bags.item(&"cring").rarity == (&"rare" if id == "chime_blue" else &"named") else chime
	await _wait(0.6)
	_check(chime == "" or _heard(chime), "a good drop chimes after the death cry (%s)" % chime)
	Travel.go(state, p, "rat_tunnel")
	await get_tree().process_frame
	_check(board.voices.map.id == "rat_tunnel" and board.music._cur.data.piece == "tunnel", "walking into the tunnel changes its scenery and song")
	var g: MobModel
	for o in state.mobs:
		g = o if o.type == &"gnaw" else g
	if g:
		board.voices.ear = g.pos()
		await said.call(&"calls_adds", {"mob": g.id}, "gnaw_squeal", 0.02)
	_hush()
	Travel.go(state, p, "crossroads")
	p.hp = 1.0e6
	var kinds := {}
	state.events.listen(func(kind: StringName, _d: Dictionary) -> void: kinds[kind] = true)
	for o in state.mobs:
		if o.type == &"rat":
			p.x = o.x + 10.0
			p.y = o.y
			break
	auth.submit(me, Intent.auto_attack(true))
	var top := 0
	for q in 240:
		auth.step(GameState.TICK)
		board.listener_at(p.pos())
		top = maxi(top, _ringing())
		await get_tree().process_frame
	_check(top > 0, "a real fight is heard (%d at once at most; events %s)" % [top, kinds.keys()])


func _family(m: MobModel) -> String:
	return "beetle" if m.type == &"beetle" else "rat" if m.type == &"rat" else String(m.type)


func _heard(id: String) -> bool:
	var d: SoundVoices.Def = board.voices._defs[id]
	for v: SoundVoices.Voice in board.voices._flat + board.voices._placed:
		if v.until > board.voices.now and d.takes.has(v.node.stream):
			return true
	return false
