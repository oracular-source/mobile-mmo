class_name HudWindows
extends Node
## Which window is open (bags, bank, stone, stable...), in one place: opens the one the rules ask for (`open_window`), keeps
## one open at a time, tells the rules what is open and picked in it (`changed` -> Intent.window), and makes room for the
## talk panel. A window is a Control the size of the page with open(), close(), is_open(), signals opened / closed and, if
## things can be picked in it, picked(name). It may have box() -> Rect2 (page px, where it stands when nobody pushes it);
## without one its `_panel` (and `_card`) count. Keep one under about 950 page px high, so a talk fits above it.
##   windows.add(&"stable", stable)     in hud.setup, after the window's own setup

signal changed(window: StringName, picked: StringName)

const GAP := 8.0

var state: GameState
var me := -1
var current := &""
var below := 0.0                         # page px: nothing at the top may start above this (0 = nobody talks)
var minimap: Control                     # steps aside while a talk and a window are both up there
var frames: TopFrames                    # their effects and your pet push what is under them down
var quest_line: QuestLine
var settings: GameSettings
var _all := {}                           # name -> Control
var _picked := &""
var _back := {}                          # {id, to}: the next window opened by that name gets a Back arrow
var _talk: TalkPanel
var _tops: Array[Control] = []           # the other panels up there: they slide down under a talk


func setup(s: GameState, player_id: int, talk: TalkPanel, tops: Array[Control]) -> void:
	state = s
	me = player_id
	_talk = talk
	_tops = tops
	s.events.listen(func(kind: StringName, d: Dictionary) -> void:
		if kind == &"open_window" and d.player == me:
			open(d.window))


func add(id: StringName, win: Control) -> void:
	_all[id] = win
	win.connect(&"opened", _opened.bind(id))
	win.connect(&"closed", _closed.bind(id))
	if win.has_signal(&"picked"):
		win.connect(&"picked", func(what: StringName) -> void:
			if current == id and what != _picked:
				_picked = what
				changed.emit(id, what))


## One window with a tab for each of these names (the bags): `tab`, open_tab(name), signal turned(name).
func add_tabs(ids: Array[StringName], win: Control) -> void:
	for id in ids:
		_all[id] = win
	win.connect(&"opened", func() -> void: _opened(win.get(&"tab")))
	win.connect(&"closed", func() -> void:
		if _all.get(current) == win:                     # not when another window has just taken its place
			_closed(current))
	win.connect(&"turned", func(id: StringName) -> void: _opened(id))
	win.connect(&"picked", func(what: StringName) -> void:
		if _all.get(current) == win and what != _picked:
			_picked = what
			changed.emit(current, what))


func open(id: StringName) -> void:
	if not _all.has(id):
		return
	if is_open(id):
		changed.emit(id, _picked)            # the rules just forgot what was picked in it
	elif _all[id].has_method(&"open_tab"):
		_all[id].call(&"open_tab", id)
	else:
		_all[id].call(&"open")


## Open a window from inside another (the Menu): it shows a Back arrow that does `to`. ask: what opens it when that isn't
## this file (the stone, whose window the rules open).
func open_with_back(id: StringName, to: Callable, ask := Callable()) -> void:
	_back = {"id": id, "to": to}
	if ask.is_valid():
		ask.call()
	else:
		open(id)


func close() -> void:
	if current != &"":
		_all[current].call(&"close")


func is_open(id := current) -> bool:
	return id != &"" and current == id


func _opened(id: StringName) -> void:
	var was := current
	current = id
	_picked = &""
	if was != &"" and _all[was] != _all[id]:
		_all[was].call(&"close")             # says nothing: the new one is what's open
	if _all[id].has_method(&"back_to"):
		_all[id].call(&"back_to", _back.to if _back.get("id", &"") == id else Callable())
	_back = {}
	changed.emit(id, &"")


func _closed(id: StringName) -> void:
	if current == id:
		current = &""
		_picked = &""
		changed.emit(&"", &"")


## Where the open window stands, page px, before anyone pushes it.
func box() -> Rect2:
	var w: Control = _all[current]
	if w.has_method(&"box"):
		return w.call(&"box")
	var r := Rect2()
	for part: StringName in [&"_panel", &"_card"]:
		var c := w.get(part) as Control
		if c and c.visible:
			r = Rect2(c.position, c.size) if r.size == Vector2.ZERO else r.merge(Rect2(c.position, c.size))
	return r


## Each frame, cheap: nothing moves unless something changed. The talk stays under the bars if the window leaves it room; else
## it sits right on top of the window, over the bars if it must; else at the very top, and the window makes room (talkPlace).
func arrange(page: Vector2) -> void:
	if Pc.on:
		_arrange_pc()
		return
	var push := 0.0
	below = 0.0
	var map_on: bool = settings == null or settings.at(&"minimap")
	if frames:
		frames.quest_shown = quest_line.visible
		quest_line.position.y = frames.quest_y()
		quest_line.room = TopFrames.RIGHT.x - 12.0 if frames.foe_fx.visible and frames.foe_fx.rows > 1 else QuestLine.MAX_W
		minimap.position.y = maxf(Minimap.AT_Y, frames.right_bottom() + GAP)
		_talk.top = maxf(TalkPanel.TOP, (frames.left_bottom() if map_on else maxf(frames.left_bottom(), frames.right_bottom())) + GAP)
	if _talk.is_open():
		_talk.beside_map(minimap != null and map_on and current == &"")
		var y := _talk.top
		var h := _talk.box().size.y
		var tall := _all.get(current) as UiWindow
		if tall and tall.top_y > 0.0:                    # it reaches up to the frames: the talk takes its top, it starts lower
			y = tall.top_y
			tall.starts_at(y + h + GAP)
		elif current != &"":
			var w := box()
			if y + h + GAP > w.position.y and w.size.y > 0.0:
				y = maxf(GAP, w.position.y - GAP - h)
				push = clampf(y + h + GAP - w.position.y, 0.0, maxf(0.0, page.y - GAP - w.end.y))
		if y != _talk.box().position.y:
			_talk.place(y)
		below = y + h + GAP
	else:
		var tall := _all.get(current) as UiWindow
		if tall:
			tall.starts_at(0.0)
	for id: StringName in _all:
		_slide(_all[id], push if _all[id] == _all.get(current) else 0.0)
	var card := maxf(LootCard.TOP, below)                    # the good-drop card, and the rest under it
	for c in _tops:
		_slide(c, card - LootCard.TOP if c is LootCard else maxf(0.0, card + LootCard.ROOM - SummonPanel.TOP) if below > 0.0 else 0.0)
	if minimap:
		minimap.visible = map_on and not (_talk.is_open() and current != &"")
	if frames:
		frames.arrange(below)


## On a PC nothing gets in each other's way: frames, quest line and talk on the left, windows on the right, drops in the middle.
func _arrange_pc() -> void:
	below = 0.0
	if frames:
		frames.quest_shown = quest_line.visible
		quest_line.position.y = frames.quest_y()
		quest_line.room = QuestLine.MAX_W
		minimap.position.y = Pc.EDGE
		minimap.visible = settings == null or settings.at(&"minimap")
		frames.arrange(0.0)
		_talk.top = frames.left_bottom() + GAP
	_talk.beside_map(false)
	if _talk.is_open() and _talk.box().position.y != _talk.top:
		_talk.place(_talk.top)
	for w: Control in _all.values() + _tops:
		_slide(w, 0.0)


func _slide(c: Control, y: float) -> void:
	if c.position.y != y:
		c.position.y = roundf(y)
