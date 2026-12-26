extends Control
## The portrait HUD (layer 5 listener): makes and places everything on the screen that isn't the world: the top frames, the
## minimap, the buttons under the thumbs, the chat, every window. Laid out on a 720-wide page and scaled to the screen; with a mouse
## on a wide window the page is as wide as the window and everything has its PC place (pc.gd). Reads
## the state and hears GameState.events; never writes the game. Presses go out as signals for the input router.

signal respawn_pressed
signal summon_pressed
signal leave_run_pressed
signal dev_pressed(what: String)     # the developer menu asks the rules for something
signal start_over
signal stone_pressed                  # the quest line's stone
signal class_picked(id: StringName, words: String)    # the start screen: play that class now
signal delete_character(id: StringName)
signal scale_changed                  # the UI size changed: slice.gd lays everything out again

const W := 720.0
const PLACE_Y := 600.0              # the area's name as you arrive: under the banner's place

var state: GameState
var settings: GameSettings         # set before setup (slice.gd)
var me := -1
var ui := 1.0                     # page px -> screen px
var perf: PerfReport
# The game screen
var frames := TopFrames.new()     # both top frames, effects, pet, your cast bar (frames/)
var minimap := Minimap.new()
var fps_badge := FpsBadge.new()   # the FPS and the build id at the minimap
var quest_line := QuestLine.new()
var bar := ActionBar.new()        # everything under the thumbs (bar/)
var chat := Chat.new()            # what the game says: the lines at the bottom left (settings/chat.gd)...
var chat_log := ChatLog.new()     # ...the window with all of it...
var _words := ChatWords.new()     # ...and what is said when
var banner := Banner.new()
var loot_card := LootCard.new()
var talk_panel := TalkPanel.new()
var summon := SummonPanel.new()
var run_panel := RunPanel.new()
var death := DeathPanel.new()
var glow := TourGlow.new()        # what the wizard wants tapped next
var _place: Label                 # the area's name, shown for a moment as you arrive
# Windows
var windows := HudWindows.new()   # which window is open; makes room for a talk
var menu := MenuWindow.new()
var bag := BagsWindow.new()       # gear and bags, the bank, the Journal
var stone := StoneWindow.new()
var stable := StableWindow.new()
var map := MapWindow.new()
var start := StartScreen.new()    # over everything: pick a class and play (start/start_screen.gd)
var spell_tip := SpellTip.new()   # PC: what the spell under the mouse does
var bosses := BossPicker.new()    # Dev menu: straight to a boss
var _dev: DevMenu
var _parts: Array[Control] = []   # all that share setup, layout and set_me, back to front


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(chat)
	frames.settings = settings
	bar.settings = settings
	bar.minimap = minimap
	menu.settings = settings
	_place = _label(Vector2(0, PLACE_Y), 44, Color("#e8e2cf"))
	_place.size = Vector2(W, 60)
	_place.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_place.add_theme_constant_override("outline_size", 10)
	_place.modulate.a = 0.0
	_parts = [bar, frames, minimap, quest_line, banner, loot_card, summon, run_panel, bag, stone, stable, map, menu, talk_panel, death]   # death last: it sits on top
	for c in _parts:
		add_child(c)
		c.call(&"setup", s, player_id)
	add_child(fps_badge)
	move_child(fps_badge, minimap.get_index() + 1)   # over the minimap, under every window
	_dev = DevMenu.new()
	add_child(_dev)
	move_child(_dev, bag.get_index())
	_dev.setup(self)
	chat_log.setup(chat)
	add_child(chat_log)
	move_child(chat_log, bag.get_index())            # under the windows and the talk
	_words.setup(s, self)
	_setup_windows()
	add_child(spell_tip)
	spell_tip.setup(s, self)
	add_child(glow)
	glow.setup(s, player_id, self)
	add_child(start)
	add_child(bosses)
	_wire()
	s.events.listen(_on_event)


func _setup_windows() -> void:
	add_child(windows)
	windows.setup(state, me, talk_panel, [loot_card, banner, summon, run_panel])
	windows.add(&"menu", menu)
	windows.add_tabs([&"bags", &"bank", &"journal"], bag)
	bag.use_portrait(frames)
	windows.add(&"stone", stone)
	windows.add(&"stable", stable)
	windows.add(&"map", map)
	windows.minimap = minimap
	windows.frames = frames
	windows.quest_line = quest_line
	windows.settings = settings
	windows.changed.connect(func(win: StringName, _picked: StringName) -> void:
		if win == &"" and menu.only != &"":     # it was open over the start screen: back to its place
			menu.only = &""
			move_child(menu, talk_panel.get_index())
		if win != &"":                       # a window opened over the buttons: done arranging
			bar.arrange(false)
		if win == &"bags":
			frames.seen_bags())


func _wire() -> void:
	frames.portrait_pressed.connect(windows.open.bind(&"bags"))
	minimap.pressed.connect(toggle_map)
	bar.said.connect(say)
	bar.menu_pressed.connect(func() -> void:             # pressed again: closed
		if windows.is_open(&"menu"):
			windows.close()
		else:
			open(&"menu"))
	bar.log_pressed.connect(open.bind(&"log"))
	menu.arrange_pressed.connect(func() -> void: bar.arrange(true))
	menu.go_out.connect(_from_menu)
	quest_line.tapped.connect(func() -> void:
		if stone.is_open():
			stone.close()
		else:
			stone_pressed.emit())
	quest_line.said.connect(say)
	quest_line.big.connect(banner.show_words)
	death.respawn_pressed.connect(func() -> void: respawn_pressed.emit())
	summon.summon_pressed.connect(func() -> void: summon_pressed.emit())
	run_panel.leave_pressed.connect(func() -> void: leave_run_pressed.emit())
	start.play.connect(func(id: StringName, words: String) -> void: class_picked.emit(id, words))
	start.settings_pressed.connect(_settings_over_start)
	start.delete_character.connect(func(id: StringName) -> void: delete_character.emit(id))
	bosses.picked.connect(func(type: StringName) -> void: dev_pressed.emit("boss:" + type))
	fps_badge.show_fps = settings.at(&"fps")
	settings.changed.connect(func(key: StringName) -> void:
		if key == &"fps":
			fps_badge.show_fps = settings.at(key)
			fps_badge.queue_redraw()
		elif key == &"left":
			chat.layout(size, settings.at(key))
		elif key == &"uiSize" and Pc.on:
			scale_changed.emit())


## Screen px this page covers with something you can press (the input router doesn't treat these as world taps).
func covers(screen_pos: Vector2) -> bool:
	var p := screen_pos / ui
	for c: Control in [talk_panel, bag, stone, stable, map, menu, death, summon, run_panel]:       # some slide down under a talk
		if c.call(&"covers", p - c.position):
			return true
	return bar.covers(p) or frames.covers(p) or minimap.covers(p) or chat_log.covers(p) or quest_line.covers(p) or start.visible \
			or bosses.visible or _dev.covers(p - _dev.position)


func layout(view: Vector2) -> void:
	ui = Pc.update(view, settings.at(&"uiSize"))
	scale = Vector2(ui, ui)
	size = Vector2(view.x / ui, view.y / ui)
	_place.size.x = size.x
	spell_tip.hide_now()
	chat.layout(size, settings.at(&"left"))
	chat_log.layout(size)
	for c in _parts:
		c.call(&"layout", size)
	start.layout(size)
	bosses.layout(size)


## Another character is "me" now (player_switch.gd): everything here follows it; windows of the old one close.
func set_me(id: int) -> void:
	me = id
	windows.close()
	windows.me = id
	chat.clear()
	_words.set_me()
	for c: Control in _parts + [glow]:
		if c.has_method(&"set_me"):
			c.call(&"set_me", id)
		else:
			c.set(&"me", id)
	death.call(&"hide_panel")


## Opens any window by name: the Menu's pages (menu, spells, skills, settings, help...), the chat log, the start screen, the
## rest as hud_windows.gd knows them.
func open(what: StringName) -> void:
	if what == &"menu":
		windows.open(&"menu")
	elif MenuWindow.PAGES.has(what):
		menu.open_at(what)
	elif what == &"stone":
		stone_pressed.emit()                     # the rules open it, with the wizard's news
	elif what == &"log":
		chat_log.toggle()
	elif what == &"class":
		open_start()
	else:
		windows.open(what)


## The Menu's Bags, Map and Quests: their Back arrow returns to the page they were opened from.
func _from_menu(what: StringName, page: StringName) -> void:
	windows.open_with_back(what, menu.open_at.bind(page), open.bind(what))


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


## The start screen: as the game begins (fresh), or later to change class.
func open_start(fresh := false) -> void:
	var now := state.player(me).cls.id
	windows.close()
	if start.visible:
		return
	start.open(&"" if fresh else now, now, _characters.call() if _characters.is_valid() else {})


var _characters: Callable             # slice: class id -> {level, name, asked, area, worn} of its character


## Settings from the start screen: the Menu comes in front of it while that page is open.
func _settings_over_start() -> void:
	move_child(menu, start.get_index())
	menu.only = &"settings"
	menu.open_at(&"settings")


func refresh() -> void:
	if state.player(me) == null:
		return
	frames.refresh()
	bar.refresh()
	windows.arrange(size)
	chat.visible = not (Pc.on and chat_log.is_open())        # the log stands where the lines do
	fps_badge.position = minimap.position
	if fps_badge.map_size != minimap.size:
		fps_badge.map_size = minimap.size
		fps_badge.queue_redraw()
	_place.position.y = 330.0 if Pc.on else maxf(PLACE_Y, windows.below)
	_dev.position = DevMenu.pc_place(size) if Pc.on else Vector2(-246.0 if bar.round_pad() else 0.0, 0)      # sword and Menu stand where Dev does


## Draws the windows and panels once, nearly invisible, so their first real showing costs nothing
## (his report, Dec 20 18:48: one 65 ms frame as he died). Called behind the black veil, after the first layout.
func warm() -> void:
	for c in _parts:
		if c.has_method(&"warm"):
			c.call(&"warm")


## The area's name, big, fading after a moment.
func _announce(t: String) -> void:
	_place.text = t
	_place.modulate.a = 1.0
	var tw := create_tween()
	tw.tween_interval(1.6)
	tw.tween_property(_place, "modulate:a", 0.0, 0.8)


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me:
		return
	match kind:
		&"area_changed":
			_announce(state.map.display_name)
		&"fork_picked", &"fork_refused":
			for l in MenuWords.lines(state, kind, d, state.player(me)):
				say(l, UiTheme.BETTER if kind == &"fork_picked" else UiTheme.FRESH)
	var b := MenuWords.banner(kind, d, state.player(me))
	if not b.is_empty():
		banner.show_words(b[0], b[1], b[2])


## A line in the chat. kind: &"main", &"loot", or &"fight" (only in the Chat log window). Words and colours: settings/chat_words.gd.
func say(text: String, color := UiTheme.INK, kind := &"main") -> void:
	chat.say(Pc.words(text), color, kind)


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
