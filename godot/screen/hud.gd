extends Control
## The portrait HUD (layer 5 listener): FPS and build id, your health, the target frame, XP and level, the action bar,
## a short log line, the respawn button. Laid out on a 720-wide page and scaled to the screen. Reads the state and hears
## GameState.events; never writes the game. Presses go out as signals for the input router.

signal slot_pressed(slot: int)
signal respawn_pressed

const W := 720.0
const SlotScript := preload("res://screen/action_slot.gd")
const BarScript := preload("res://screen/hud_bar.gd")
const LOG_LINES := 4
const LOG_LIFE := 7.0

var state: GameState
var me := -1
var ui := 1.0                     # page px -> screen px
var _fps: Label
var _tg_col := Color(0, 0, 0, 0)
# FPS line, measured over each second: the slowest frame, draw calls and things drawn (for his phone reports).
var _last_us := 0
var _worst_ms := 0.0
var _shown_worst := 0.0
var _sec_start := 0
var _me_name: Label
var _hp: Control
var _tg_box: Control
var _tg_name: Label
var _tg_hp: Control
var _xp: Control
var _slots: Array = []
var _log: Label
var _lines: Array = []            # [text, game time]
var _respawn: Button
var _copy: Button
var _cap: Button
var perf: PerfReport
var _item_names := {}


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fps = _label(Vector2(12, 8), 18, Color(1, 1, 1, 0.8))
	_me_name = _label(Vector2(12, 34), 22, Color("#e8e2cf"))
	_hp = _bar(Vector2(12, 64), Vector2(300, 24))
	_tg_box = Control.new()
	_tg_box.position = Vector2(W - 312, 34)
	_tg_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_tg_box)
	_tg_name = _label(Vector2.ZERO, 22, Color.WHITE, _tg_box)
	_tg_hp = _bar(Vector2(0, 30), Vector2(300, 24), _tg_box)
	for i in 8:
		var b: Control = SlotScript.new()
		b.slot = i
		b.state = s
		b.me = player_id
		b.size = Vector2(82, 82)
		b.pressed.connect(func(k: int) -> void: slot_pressed.emit(k))
		add_child(b)
		_slots.append(b)
	_xp = _bar(Vector2.ZERO, Vector2(698, 18))
	_log = _label(Vector2.ZERO, 20, Color("#e8e2cf"))
	_log.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	_respawn = Button.new()
	_respawn.text = "Wake at the crossroads"
	_respawn.add_theme_font_size_override("font_size", 30)
	_respawn.size = Vector2(420, 90)
	_respawn.visible = false
	_respawn.pressed.connect(func() -> void: respawn_pressed.emit())
	add_child(_respawn)
	_copy = Button.new()
	_copy.text = "Copy FPS report"
	_copy.add_theme_font_size_override("font_size", 18)
	_copy.position = Vector2(12, 96)
	_copy.size = Vector2(190, 40)
	_copy.modulate.a = 0.75
	_copy.pressed.connect(_copy_report)
	add_child(_copy)
	# Frame cap test (his jitter, Dec 20 17:00): ~100 fps on a 120 Hz screen means some frames stay up twice as long
	# as others, which reads as jitter; a steady 60 can look smoother than an uneven 100. He picks by eye.
	_cap = Button.new()
	_cap.add_theme_font_size_override("font_size", 18)
	_cap.position = Vector2(210, 96)
	_cap.size = Vector2(150, 40)
	_cap.modulate.a = 0.75
	_cap.pressed.connect(_toggle_cap)
	add_child(_cap)
	_show_cap()
	s.events.listen(_on_event)


func _toggle_cap() -> void:
	Engine.max_fps = 0 if Engine.max_fps == 60 else 60
	_show_cap()


func _show_cap() -> void:
	_cap.text = "Cap: 60 fps" if Engine.max_fps == 60 else "Cap: none"


func _copy_report() -> void:
	if perf == null:
		return
	DisplayServer.clipboard_set(perf.text())
	_copy.text = "Copied! Paste it in chat"
	get_tree().create_timer(2.5).timeout.connect(func() -> void: _copy.text = "Copy FPS report")


## Screen px this page covers with something you can press (the input router doesn't treat these as world taps).
func covers(screen_pos: Vector2) -> bool:
	var p := screen_pos / ui
	for b in _slots:
		if Rect2(b.position, b.size).has_point(p):
			return true
	if Rect2(_copy.position, _copy.size).has_point(p) or Rect2(_cap.position, _cap.size).has_point(p):
		return true
	return _respawn.visible and Rect2(_respawn.position, _respawn.size).has_point(p)


func layout(view: Vector2) -> void:
	ui = view.x / W
	scale = Vector2(ui, ui)
	var h := view.y / ui
	size = Vector2(W, h)
	var y := h - 82 - 28
	for i in 8:
		_slots[i].position = Vector2(11 + i * 88, y)
	_xp.position = Vector2(11, y - 28)
	_log.position = Vector2(14, y - 40 - 4 * 26)
	_log.size = Vector2(690, 4 * 26)
	_respawn.position = Vector2((W - _respawn.size.x) / 2, h * 0.45)


func refresh() -> void:
	var p := state.player(me)
	if p == null:
		return
	_perf_line()
	var mx := Rules.max_hp(p.cls, p.lvl)
	_me_name.text = "%s   Lv %d" % [p.cls.display_name, p.lvl]
	_hp.set_bar(p.hp / mx, Color("#b83a2e"), "%d / %d" % [ceili(p.hp), int(mx)])
	var need := state.tuning.need(p.lvl)
	_xp.set_bar(float(p.xp) / need if need > 0 else 1.0, Color("#7a5cc4"), "Level %d   %d%%" % [p.lvl, int(100.0 * p.xp / maxf(1, need))])
	var t := state.mob(p.target_id)
	_tg_box.visible = t != null and not t.dead
	if _tg_box.visible:
		_tg_name.text = "%s   Lv %d" % [t.def.display_name.capitalize() if t.def.display_name.begins_with("a ") else t.def.display_name, t.lv]
		var c := _con(t.lv - p.lvl)
		if c != _tg_col:                     # only on change: a theme override every frame re-lays out the label
			_tg_col = c
			_tg_name.add_theme_color_override("font_color", c)
		_tg_hp.set_bar(t.hp / t.maxhp, Color("#b83a2e"), "%d%%" % ceili(100.0 * t.hp / t.maxhp))
	for b in _slots:
		b.refresh()
	_respawn.visible = p.dead
	while not _lines.is_empty() and state.time - _lines[0][1] > LOG_LIFE:
		_lines.pop_front()
	_log.text = "\n".join(_lines.map(func(l: Array) -> String: return l[0]))


func _perf_line() -> void:
	var now := Time.get_ticks_usec()
	if _last_us > 0:
		_worst_ms = maxf(_worst_ms, (now - _last_us) / 1000.0)
	_last_us = now
	if now - _sec_start >= 1000000:
		_sec_start = now
		_shown_worst = _worst_ms
		_worst_ms = 0.0
		_fps.text = "%d fps  slowest %d ms  draws %d  objects %d  build %s" % [Engine.get_frames_per_second(),
			roundi(_shown_worst), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), BuildStamp.ID]


## Level-gap colour (EverQuest "con"): grey well below you, then green, blue, white (even), yellow, red.
static func _con(gap: int) -> Color:
	if gap <= -3:
		return Color("#9a9a9a")
	return [Color("#7ee081"), Color("#8fb8ff"), Color.WHITE, Color("#ffe066"), Color("#ff6b5b")][clampi(gap + 2, 0, 4)]


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me:
		return
	match kind:
		&"mob_killed":
			var bits: Array = []
			if int(d.xp) > 0:
				bits.append("+%d XP" % d.xp)
			if int(d.coin) > 0:
				bits.append("%d copper" % d.coin)
			for id: StringName in d.items:
				bits.append(_item(id))
			if not bits.is_empty():
				_say("  ".join(bits))
		&"level_up":
			var names: Array = []
			var p := state.player(me)
			for id: StringName in d.learned:
				var a := p.ability(id) if p else null
				names.append(a.display_name if a else String(id))
			_say("You reached level %d!%s" % [d.lv, ("  New: " + ", ".join(names)) if not names.is_empty() else ""])
		&"died":
			_say("You died." + ("  Your soul holds %d XP where you fell." % d.soul_xp if int(d.soul_xp) > 0 else ""))
		&"respawned":
			_say("You wake at the crossroads.")
		&"soul_back":
			_say("Your soul returns: +%d XP" % d.xp)
		&"cast_failed":
			var why := {&"out_of_range": "Too far away", &"no_target": "No target", &"no_sight": "Can't see it",
				&"cooldown": "Not ready yet", &"not_learned": "Not learned yet", &"stunned": "You're stunned"}
			if why.has(d.why):
				_say(why[d.why])


func _item(id: StringName) -> String:
	if not _item_names.has(id):
		var path := "res://game/data/generated/items/%s.tres" % id
		_item_names[id] = (load(path) as ItemDef).display_name if ResourceLoader.exists(path) else String(id)
	return "Loot: " + _item_names[id]


func _say(t: String) -> void:
	if not _lines.is_empty() and _lines[-1][0] == t:
		_lines[-1][1] = state.time                # the same line again just stays up longer
		return
	_lines.append([t, state.time])
	while _lines.size() > LOG_LINES:
		_lines.pop_front()


func _label(at: Vector2, fs: int, c: Color, parent: Control = self) -> Label:
	var l := Label.new()
	l.position = at
	l.add_theme_font_size_override("font_size", fs)
	l.add_theme_color_override("font_color", c)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", 5)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(l)
	return l


func _bar(at: Vector2, sz: Vector2, parent: Control = self) -> Control:
	var b: Control = BarScript.new()
	b.position = at
	b.size = sz
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(b)
	return b
