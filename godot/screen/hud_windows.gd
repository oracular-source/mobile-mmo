class_name HudWindows
extends Node
## Which window is open (bags, bank, stone, stable...), in one place: opens the one the rules ask for (`open_window`), keeps
## one open at a time, tells the rules what is open and picked in it (`changed` -> Intent.window), and makes room for the
## talk panel. A window is a Control the size of the page with open(), close(), is_open(), signals opened / closed and, if
## things can be picked in it, picked(name). It may have box() -> Rect2 (page px, where it stands when nobody pushes it);
## without one its `_panel` (and `_card`) count. Keep one under about 950 page px high, so a talk fits above it.
##   windows.add(&"bank", bank)     in hud.setup, after the window's own setup

signal changed(window: StringName, picked: StringName)

const GAP := 8.0

var state: GameState
var me := -1
var current := &""
var below := 0.0                         # page px: nothing at the top may start above this (0 = nobody talks)
var minimap: Control                     # steps aside while a talk and a window are both up there
var _all := {}                           # name -> Control
var _picked := &""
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


func open(id: StringName) -> void:
	if not _all.has(id):
		return
	if is_open(id):
		changed.emit(id, _picked)            # the rules just forgot what was picked in it
	else:
		_all[id].call(&"open")


func close() -> void:
	if current != &"":
		_all[current].call(&"close")


func is_open(id := current) -> bool:
	return id != &"" and current == id


func _opened(id: StringName) -> void:
	var was := current
	current = id
	_picked = &""
	if was != &"" and was != id:
		_all[was].call(&"close")             # says nothing: the new one is what's open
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
	var push := 0.0
	below = 0.0
	if _talk.is_open():
		_talk.beside_map(minimap != null and current == &"")
		var y := _talk.top
		var h := _talk.box().size.y
		if current != &"":
			var w := box()
			if y + h + GAP > w.position.y and w.size.y > 0.0:
				y = maxf(GAP, w.position.y - GAP - h)
				push = clampf(y + h + GAP - w.position.y, 0.0, maxf(0.0, page.y - GAP - w.end.y))
		if y != _talk.box().position.y:
			_talk.place(y)
		below = y + h + GAP
	for id: StringName in _all:
		_slide(_all[id], push if id == current else 0.0)
	var card := maxf(LootCard.TOP, below)                    # the good-drop card, and the rest under it
	for c in _tops:
		_slide(c, card - LootCard.TOP if c is LootCard else maxf(0.0, card + LootCard.ROOM - Banner.TOP) if below > 0.0 else 0.0)
	if minimap:
		minimap.visible = not (_talk.is_open() and current != &"")


func _slide(c: Control, y: float) -> void:
	if c.position.y != y:
		c.position.y = roundf(y)
