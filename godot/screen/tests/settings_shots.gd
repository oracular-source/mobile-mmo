extends Node
## The Settings page, what each setting does, and the chat, played with real touches (not exported). Own save file.
##   xvfb-run -a -s "-screen 0 720x1540x24" godot --path godot --rendering-driver opengl3 --resolution 720x1363 res://screen/tests/settings_shots.tscn -- --out /tmp/settings

const FILE := "user://settings_shots_save.json"
var slice: Node
var hud: Control
var win := Demo.new()
var out := "/tmp/settings"
var fails := 0


class Demo:
	extends UiWindow

	func _build() -> void:
		title = "Settings"

	func _fill(top: bool) -> void:
		var pg := UiPage.new(scroll)
		SettingsPage.fill(self, pg)
		if top:
			scroll.to(0.0)


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[1] if a.size() > 1 else out
	DirAccess.make_dir_recursive_absolute(out)
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	slice.keeper.data.settings["mute"] = true
	add_child(slice)
	_run.call_deferred()


func _wait(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	fails += 0 if ok else 1


func _touch(i: int, at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = at
	e.pressed = down
	Input.parse_input_event(e)
	await get_tree().process_frame


func _slide(i: int, from: Vector2, to: Vector2) -> void:
	for k in range(1, 9):
		var e := InputEventScreenDrag.new()
		e.index = i
		e.position = from.lerp(to, k / 8.0)
		Input.parse_input_event(e)
		await get_tree().process_frame


func _tap(at: Vector2, i := 0) -> void:
	await _touch(i, at, true)
	await _touch(i, at, false)
	await _wait(0.1)


func _key(k: Key, shift := false) -> void:
	for down: bool in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = k
		e.keycode = k
		e.shift_pressed = shift
		e.pressed = down
		Input.parse_input_event(e)
		await get_tree().process_frame


func _on(c: Control, at := Vector2(0.5, 0.5)) -> Vector2:
	return c.get_global_transform_with_canvas() * (c.size * at)


func _screen(map_pos: Vector2) -> Vector2:
	return get_viewport().get_canvas_transform() * (map_pos + slice.world.origin)


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))


## The row of choices that has this answer in it.
func _seg(words: String, nth := 0) -> UiSeg:
	for c in win.scroll.content.get_children():
		if c is UiSeg and not c.is_queued_for_deletion() and c._choices.any(func(q: Array) -> bool: return q[1] == words):
			if nth == 0:
				return c
			nth -= 1
	return null


func _pick(words: String, nth := 0) -> void:
	var s := _seg(words, nth)
	if s == null:
		_check(false, "a row with " + words)
		return
	win.scroll.show_part(s.position.y, s.size.y)
	await get_tree().process_frame
	var i: int = s._choices.find_custom(func(q: Array) -> bool: return q[1] == words)
	await _tap(s.get_global_transform_with_canvas() * s._box(i).get_center())


func _button(words: String) -> UiTheme.TouchButton:
	for c in win.scroll.content.get_children():
		if c is UiTheme.TouchButton and not c.is_queued_for_deletion() and c.text == words:
			return c
	return null


func _press(words: String) -> void:
	var b := _button(words)
	win.scroll.show_part(b.position.y, b.size.y)
	await get_tree().process_frame
	await _tap(_on(b))


func _run() -> void:
	await _wait(1.5)
	var s: GameState = slice.state
	var p := s.player(slice.me)
	hud = slice.hud
	var g: GameSettings = slice.settings
	var chat: Chat = hud.chat
	hud.add_child(win)
	win.settings = g
	win.setup(s, slice.me)
	win.layout(hud.size)
	hud.windows.add(&"settings", win)
	_check(not g.at(&"sound") and AudioServer.is_bus_mute(0) and not slice.keeper.data.settings.has("mute"), "the old mute is Sound: Mute now")
	hud.windows.open(&"settings")
	await _wait(0.2)
	await _shot("1_settings")
	await _pick("On")
	_check(g.at(&"sound") and not AudioServer.is_bus_mute(0), "Sound on")
	var bar: UiSlider = win.scroll.content.get_children().filter(func(c: Node) -> bool: return c is UiSlider)[0]
	await _touch(0, _on(bar, Vector2(0.7, 0.5)), true)
	await _slide(0, _on(bar, Vector2(0.7, 0.5)), _on(bar, Vector2(0.35, 0.5)))
	await _touch(0, _on(bar, Vector2(0.35, 0.5)), false)
	_check(g.at(&"allVol") == 35 and is_equal_approx(slice.sound.level("Master"), 0.35), "Master volume follows the thumb (%d)" % g.at(&"allVol"))
	await _pick("Off")
	_check(not slice.sound.music._allowed, "Music off")
	await _pick("Close")
	await _wait(0.4)
	_check(slice.zoom.now == float(slice.zoom.closest()) and slice.work.zoom_bar._v == slice.zoom.now, "Zoom Close, and its slider goes along")
	slice.zoom.go(slice.zoom.normal())
	await _wait(0.4)
	_check(_seg("Normal").value() == slice.zoom.normal(), "a pinch moves the row")
	await _press("More settings")
	await _wait(0.1)
	_check(_seg("Joystick") != null and win.scroll.offset() > 300.0, "More settings folds out and comes up")
	await _shot("2_more")
	await _pick("Visible")
	await _pick("Spell pad")
	await _wait(0.1)
	_check(_seg("Short") != null, "the pad brings its rows")
	await _pick("Grid")
	await _pick("No junk or whites")
	await _wait(0.1)
	_check(p.pick_up == &"nowhite", "Pick up reaches the rules")
	await _pick("Off", 3)
	_check(not g.at(&"minimap") and not hud.minimap.visible, "Minimap off")
	await _pick("On", 3)
	win.scroll.to(99999.0)
	await _wait(0.1)
	await _shot("3_end")
	_check(slice.work.pc, "a computer has the keys' rows")
	# Keys: slot 2 on Q, then a taken key, then a swap with slot 3.
	var rows: Array = win.scroll.content.get_children().filter(func(c: Node) -> bool: return c is SettingsPage.KeyRow and not c.is_queued_for_deletion())
	win.scroll.show_part(rows[0].position.y - 60.0, 700.0)
	await get_tree().process_frame
	await _tap(_on(rows[1]))
	await _shot("4_keys")
	await _key(KEY_W)
	_check(slice.work.note.contains("walking"), slice.work.note)
	await _key(KEY_Q)
	_check(KeyBinds.label(g, KeyBinds.SPELLS, 1) == "Q", slice.work.note)
	slice.work.wait_for(KeyBinds.SPELLS, 2)
	await _key(KEY_Q)
	_check(KeyBinds.label(g, KeyBinds.SPELLS, 2) == "Q" and KeyBinds.label(g, KeyBinds.SPELLS, 1) == "3", slice.work.note)
	KeyBinds.reset(g, KeyBinds.SPELLS)
	_check(KeyBinds.label(g, KeyBinds.SPELLS, 2) == "3" and KeyBinds.label(g, KeyBinds.PETS, 5) == "Shift+6", "and back to 1 - 8")
	hud.windows.close()
	# Loot left on the ground.
	var n := chat.lines.size()
	Bags.give(s, p, &"rat_tail" if Bags.item(&"rat_tail") else _junk(), 1, 1)
	await get_tree().process_frame
	_check(chat.lines.size() == n + 1 and chat.lines[-1].text.begins_with("You leave the"), chat.lines[-1].text)
	g.put(&"pickUp", "all")
	# Three ways to walk.
	await _wait(0.4)
	var p0 := p.pos()
	var spot := _screen(p.pos() + Vector2(0, -40))
	await _tap(spot)
	await _wait(0.4)
	_check(p.pos().distance_to(p0) < 1.0, "Joystick: a tap on the ground doesn't walk")
	await _touch(0, spot, true)
	await _slide(0, spot, spot + Vector2(0, -90))
	await _wait(0.2)
	_check(not slice.work.stick._was.is_empty(), "the stick shows while it steers")
	await _shot("5_stick")
	var m := _near(s, p)
	m.x = p.x + 30.0
	m.y = p.y
	await _wait(0.1)
	await _tap(_screen(m.pos() - Vector2(0, 6)), 1)
	_check(p.target_id == m.id, "a second finger targets while the thumb steers")
	await _touch(0, spot + Vector2(0, -90), false)
	_check(p.pos().distance_to(p0) > 5.0, "a drag walks")
	g.put(&"move", "tap")
	await _wait(0.3)
	p0 = p.pos()
	await _tap(_screen(p.pos() + Vector2(0, 40)))
	await _wait(0.6)
	_check(p.pos().distance_to(p0) > 5.0, "Tap to walk walks")
	slice.router._send(Intent.stop())
	g.put(&"move", "hold")
	await _wait(0.2)
	p0 = p.pos()
	spot = _screen(p.pos() + Vector2(0, -50))
	await _touch(0, spot, true)
	await _wait(0.6)
	_check(p.pos().distance_to(p0) > 5.0, "Hold to walk walks toward the finger")
	await _touch(0, spot, false)
	await _wait(0.2)
	p0 = p.pos()
	await _wait(0.3)
	_check(p.pos().distance_to(p0) < 1.0, "and stops when it lifts")
	g.put(&"move", "joy")
	# A name over the target (never in the scenes that film; asked for here).
	TargetName.allowed = true
	slice.router._send(Intent.set_target(m.id))
	await _wait(0.2)
	_check(not slice.work.names._was.is_empty(), "the target's name")
	await _shot("6_name")
	g.put(&"mobNames", false)
	await _wait(0.1)
	_check(slice.work.names._was.is_empty(), "and off")
	# The chat.
	n = chat.lines.size()
	Combat.hit_mob(s, m, 3.0, &"direct", "Strike", p)
	_check(chat.lines[n].kind == &"fight" and not chat._shown.has(chat.lines[n]), chat.lines[n].text)
	Combat.hit_mob(s, m, 9999.0, &"direct", "Strike", p)
	Bags.give(s, p, &"orb1", 1, 0)
	await _wait(0.3)
	await _shot("7_chat")
	hud.chat_log.open()
	await _wait(0.1)
	await _shot("8_log")
	for i in 400:
		hud.say("Line %d of a long fight" % i, UiTheme.INK, &"fight")
	await _wait(0.1)
	var sc: UiScroll = hud.chat_log._scroll
	_check(sc.at_end() and chat.lines.size() <= Chat.KEEP + Chat.SPARE, "it follows, and keeps %d lines" % chat.lines.size())
	await _touch(0, _on(sc), true)
	await _slide(0, _on(sc), _on(sc) + Vector2(0, 200))
	await _wait(0.1)
	await _touch(0, _on(sc) + Vector2(0, 200), false)
	await _wait(0.3)
	var top := _first(hud.chat_log)
	for i in 60:
		hud.say("New %d" % i, UiTheme.INK, &"fight")
	await _wait(0.1)
	_check(_first(hud.chat_log) == top and hud.chat_log._jump.visible, "scrolled up it holds still: %s, %s" % [top, hud.chat_log._jump.text])
	await _shot("9_log_held")
	await _tap(_on(hud.chat_log._jump))
	_check(sc.at_end() and not hud.chat_log._jump.visible, "the button goes to the end")
	var tabs: UiSeg = hud.chat_log._tabs
	await _tap(tabs.get_global_transform_with_canvas() * tabs._box(2).get_center())
	_check(hud.chat_log._list.all(func(l: Chat.Line) -> bool: return l.kind == &"loot"), "Loot shows %d lines" % hud.chat_log._list.size())
	await _tap(_on(hud.chat_log._shut))
	_check(not hud.chat_log.is_open(), "x closes it")
	var t0 := Time.get_ticks_usec()
	for i in 1000:
		s.events.emit(&"hit", {"mob": m.id, "player": p.id, "dmg": 12, "crit": false, "kind": &"direct", "label": "Strike", "bonus": false, "pet": -1})
	print("1000 hits heard by everyone: %.1f ms" % ((Time.get_ticks_usec() - t0) / 1000.0))
	SaveFile.new(FILE).erase()
	print("settings checks: %d failed" % fails)
	slice.keeper.state = null
	get_tree().quit(1 if fails else 0)


func _first(l: ChatLog) -> String:
	return l._list[maxi(0, l._y.bsearch(l._scroll.offset() + 1.0) - 1)].text


func _near(s: GameState, p: PlayerModel) -> MobModel:
	var best: MobModel = null
	for o in s.mobs:
		if not o.dead and (best == null or o.dist_to(p) < best.dist_to(p)):
			best = o
	return best


func _junk() -> StringName:
	for id: StringName in UiTheme._boxes:
		var it := Bags.item(id)
		if it and it.rarity == &"junk":
			return id
	return &""
