extends Control
## The portrait HUD (layer 5 listener): FPS and build id, your health, the target frame, XP and level, the action bar,
## a short log line, the respawn button. Laid out on a 720-wide page and scaled to the screen. Reads the state and hears
## GameState.events; never writes the game. Presses go out as signals for the input router.

signal slot_pressed(slot: int)
signal respawn_pressed
signal summon_pressed
signal leave_run_pressed
signal dev_pressed(what: String)     # the developer menu asks the rules for something
signal start_over
signal mute_pressed
signal stone_pressed                  # the quest line's stone
signal class_picked(id: StringName)    # the class picker: play that class now

const W := 720.0
const SlotScript := preload("res://screen/action_slot.gd")
const BarScript := preload("res://screen/hud_bar.gd")
const PLACE_Y := 480.0              # the area's name as you arrive: under the banner's place
const LOG_LINES := 4
const LOG_LIFE := 7.0
const LOG_ROWS := 5                # rows of text that fit; long lines wrap
const LOG_ROW_H := 31.0

var state: GameState
var settings: GameSettings         # set before setup (slice.gd)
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
var bag := BagWindow.new()
var bank := BankWindow.new()
var loot_card := LootCard.new()
var death := DeathPanel.new()
var summon := SummonPanel.new()
var run_panel := RunPanel.new()
var banner := Banner.new()
var talk_panel := TalkPanel.new()
var windows := HudWindows.new()   # which window is open; makes room for a talk
var _said := {}                   # what people said that the log already had
var stable := StableWindow.new()
var mount := MountButton.new()
var _dev: DevMenu
var picker := ClassPicker.new()
var stone := StoneWindow.new()
var quest_line := QuestLine.new()
var bosses := BossPicker.new()    # Dev menu: straight to a boss
var minimap := Minimap.new()
var map := MapWindow.new()
var glow := TourGlow.new()        # what the wizard wants tapped next
var _place: Label                 # the area's name, shown for a moment as you arrive
var perf: PerfReport
var muted := false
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
	_log.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_log.clip_text = true
	_dev = DevMenu.new()
	add_child(_dev)
	_dev.setup(self)
	_place = _label(Vector2(0, PLACE_Y), 44, Color("#e8e2cf"))
	_place.size = Vector2(W, 60)
	_place.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_place.add_theme_constant_override("outline_size", 10)
	_place.modulate.a = 0.0
	for c: Control in [minimap, quest_line, banner, mount, summon, run_panel, bag, bank, stone, stable, map, loot_card, talk_panel, death]:       # death last: it sits on top
		add_child(c)
		c.call(&"setup", s, player_id)
	add_child(windows)
	windows.setup(s, player_id, talk_panel, [loot_card, banner, summon, run_panel])
	windows.add(&"bags", bag)
	windows.add(&"bank", bank)
	windows.add(&"stone", stone)
	windows.add(&"stable", stable)
	windows.add(&"map", map)
	windows.minimap = minimap
	minimap.pressed.connect(toggle_map)
	add_child(glow)
	glow.setup(s, player_id, self)
	add_child(picker)                                # over everything while it's open
	picker.picked.connect(func(id: StringName) -> void: class_picked.emit(id))
	add_child(bosses)
	bosses.picked.connect(func(type: StringName) -> void: dev_pressed.emit("boss:" + type))
	quest_line.tapped.connect(func() -> void:             # tapped again: closed
		if stone.is_open():
			stone.close()
		else:
			stone_pressed.emit())
	quest_line.said.connect(_say)
	quest_line.big.connect(banner.show_words)
	stone.said.connect(_say)
	death.respawn_pressed.connect(func() -> void: respawn_pressed.emit())
	summon.summon_pressed.connect(func() -> void: summon_pressed.emit())
	run_panel.leave_pressed.connect(func() -> void: leave_run_pressed.emit())
	s.events.listen(_on_event)


## Screen px this page covers with something you can press (the input router doesn't treat these as world taps).
func covers(screen_pos: Vector2) -> bool:
	var p := screen_pos / ui
	for b in _slots:
		if Rect2(b.position, b.size).has_point(p):
			return true
	for c: Control in [talk_panel, bag, bank, stone, stable, map, minimap, death, summon, run_panel]:       # some slide down under a talk
		if c.call(&"covers", p - c.position):
			return true
	return quest_line.covers(p) or mount.covers(p) or picker.visible or bosses.visible or _dev.covers(p)


func layout(view: Vector2) -> void:
	ui = view.x / W
	scale = Vector2(ui, ui)
	var h := view.y / ui
	size = Vector2(W, h)
	var y := h - 82 - 28
	for i in 8:
		_slots[i].position = Vector2(11 + i * 88, y)
	_xp.position = Vector2(11, y - 28)
	_log.position = Vector2(14, y - 40 - LOG_ROWS * LOG_ROW_H)
	_log.size = Vector2(590, LOG_ROWS * LOG_ROW_H)                 # the bag button stands to its right
	for c: Control in [minimap, quest_line, banner, mount, summon, run_panel, bag, bank, stone, stable, map, loot_card, talk_panel, death]:
		c.call(&"layout", size)
	picker.layout(size)
	bosses.layout(size)


## Another character is "me" now (player_switch.gd): everything here follows it; windows of the old one close.
func set_me(id: int) -> void:
	me = id
	for b in _slots:
		b.me = id
	_lines.clear()
	_log.text = ""
	for c: Control in [mount, summon, run_panel, bag, bank, stone, stable, map, loot_card, death, glow]:
		c.set(&"me", id)
	windows.close()
	windows.me = id
	talk_panel.set_me(id)
	_said.clear()
	quest_line.set_me(id)
	minimap.set_me(id)
	bag.call(&"_refresh")
	death.call(&"hide_panel")


## The minimap was tapped, or M pressed.
func toggle_map() -> void:
	if windows.is_open(&"map"):
		windows.close()
	else:
		windows.open(&"map")


## How big the pins are on both maps (a setting, changed on the map).
func set_pins(pin_size: String) -> void:
	map.pin_size = pin_size
	minimap.pin_size = pin_size
	minimap.refresh()


## The class picker (Dev menu): shows each class with its saved level.
func open_picker() -> void:
	picker.open(state.player(me).cls.id, _saved_levels.call() if _saved_levels.is_valid() else {})


var _saved_levels: Callable           # slice: class id -> level of its saved character


func refresh() -> void:
	var p := state.player(me)
	if p == null:
		return
	_perf_line()
	var mx := p.max_hp()
	_me_name.text = "%s   Lv %d" % [p.cls.display_name, p.lvl]
	_hp.set_bar(p.hp / mx, Color("#b83a2e"), "%d / %d" % [ceili(p.hp), int(mx)])
	var need := state.tuning.need(p.lvl)
	_xp.set_bar(float(p.xp) / need if need > 0 else 1.0, Color("#7a5cc4"), "Level %d   %d%%" % [p.lvl, int(100.0 * p.xp / maxf(1, need))])
	var t := state.mob(p.target_id)
	_tg_box.visible = t != null and not t.dead
	if _tg_box.visible:
		_tg_name.text = "%s   Lv %d" % [t.def.display_name.capitalize() if t.def.display_name.begins_with("a ") else t.def.display_name, t.lv]
		var c := UiTheme.con(t.lv - p.lvl)
		if c != _tg_col:                     # only on change: a theme override every frame re-lays out the label
			_tg_col = c
			_tg_name.add_theme_color_override("font_color", c)
		_tg_hp.set_bar(t.hp / t.maxhp, Color("#b83a2e"), "%d%%" % ceili(100.0 * t.hp / t.maxhp))
	for b in _slots:
		b.refresh()
	windows.arrange(size)
	_place.position.y = maxf(PLACE_Y, windows.below)
	while not _lines.is_empty() and state.time - _lines[0][1] > LOG_LIFE:
		_lines.pop_front()
	var text := "\n".join(_lines.map(func(l: Array) -> String: return l[0]))
	if text != _log.text:
		_log.text = text
		_log.lines_skipped = 0
		_log.lines_skipped = maxi(0, _log.get_line_count() - LOG_ROWS)   # the newest line is always there


## Draws the bag, the loot card, the death and summon panels once, nearly invisible, so their first real showing costs nothing
## (his report, Dec 20 18:48: one 65 ms frame as he died). Called behind the black veil, after the first layout.
func warm() -> void:
	for c: Control in [banner, summon, run_panel, bag, bank, stone, stable, map, loot_card, talk_panel, death]:
		c.call(&"warm")


## The area's name, big, fading after a moment.
func _announce(t: String) -> void:
	_place.text = t
	_place.modulate.a = 1.0
	var tw := create_tween()
	tw.tween_interval(1.6)
	tw.tween_property(_place, "modulate:a", 0.0, 0.8)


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


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.has("mob") and kind in [&"calls_adds", &"flees"]:
		var m := state.mob(d.mob)
		_say(("%s squeals, and rats pour out of the walls!" if kind == &"calls_adds" else "%s turns tail and runs, squeaking for help!") % (m.def.display_name.left(1).to_upper() + m.def.display_name.substr(1)))
		return
	if kind == &"summoned":                      # everyone here sees him come; whoever laid the key reads that first
		if d.player == me:
			_say(SummonPanel.act_line(d))
		_say("%s appears!" % state.monster_def(d.type).display_name)
		return
	if d.get("player", -1) != me:
		return
	_say(TownWords.line(kind, d))                 # what the townsfolk did with your things
	var tb := TownWords.banner(kind, d)
	if not tb.is_empty():
		banner.show_words(tb[0], tb[1], tb[2])
	var line_of := StableWindow.words(kind, d, state.player(me))
	if line_of != "":
		_say(line_of)
	var big := StableWindow.banner(kind, d)
	if not big.is_empty():
		banner.show_words(big[0], big[1], big[2])
	match kind:
		&"talk_line":                          # every line once, however often they say it
			var line: String = d.text if d.act else "%s says, \"%s\"" % [d.name, d.text]
			if not _said.has(line):
				_said[line] = true
				_say(line)
		&"summon_spot":
			var line := SummonPanel.spot_line(state, d)
			if line != "":
				_say(line)
		&"summon_refused":
			if d.why == &"up":
				_say("%s is already here." % state.monster_def(d.type).display_name)
		&"glances":
			if d.first:
				_say("Your hit glances off %s's shell. Damage over time gets through." % state.mob(d.mob).def.display_name)
		&"mob_killed":
			var bits: Array = []
			if int(d.xp) > 0:
				bits.append("+%d XP" % d.xp)
			if int(d.coin) > 0:
				bits.append("%d copper" % d.coin)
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
			_say("You have been slain by %s." % d.by_name if d.by_name != "" else "You have died.")
		&"respawned":
			_say({"crossroads": "You wake on the road by Town 1.", "rat_tunnel": "You wake under the sinkhole."}.get(state.map.id, "You wake in the %s." % state.map.display_name))
		&"place_found":
			_say("Added to your map: %s." % d.name)
		&"soul_back":
			_say("You take back your soul. %d experience returns." % d.xp)
		&"loot":
			_say("You loot: %s%s" % [_item(d.id), "  (bags full, it waits)" if d.full else ""])
		&"area_changed":
			if d.chased:
				_say("You slip away. What was chasing you loses your trail.")
			_say("You climb out of the dark into the open air." if d.from == "rat_tunnel" else state.map.enter_text)
			_announce(state.map.display_name)
		&"exit_closed":
			_say("That way isn't in the Godot build yet.")
		&"cast_failed":
			var why := {&"out_of_range": "Too far away", &"no_target": "No target", &"no_sight": "Can't see it",
				&"cooldown": "Not ready yet", &"not_learned": "Not learned yet", &"stunned": "You're stunned", &"bags_full": "Your bags are full"}
			if why.has(d.why):
				_say(why[d.why])


func _item(id: StringName) -> String:
	if not _item_names.has(id):
		var path := "res://game/data/generated/items/%s.tres" % id
		_item_names[id] = (load(path) as ItemDef).display_name if ResourceLoader.exists(path) else String(id)
	return _item_names[id]


func _say(t: String) -> void:
	if t == "":
		return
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
