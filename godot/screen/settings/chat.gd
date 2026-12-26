class_name Chat
extends Control
## Everything the game has said to you, and the last few lines of it standing see-through at the bottom left (js/fx.js log,
## css #log): no box, a dark edge, a colour per kind, never in the way of a touch. The fight's own lines (hits, misses, heals)
## are only kept for the Chat log window (chat_log.gd): their numbers already float over heads. As in the web game the lines
## don't fade: they stay until newer ones push them up. Redrawn only when a line comes.
##   hud.say("You loot: Rat Tail", UiTheme.INK, &"loot")          kinds: &"main" &"loot" &"fight"

signal added(line: Line)
signal dropped(n: int)                    # the oldest n lines were let go

const KEEP := 300
const SPARE := 50                         # dropped this many at a time
const SHOWN := 5
const SHOWN_PC := 8
const FONT := 22
const W := 317.0                          # up to the spell grid (web 44%)
const H := 165.0
const SIDE := 11.0

var _w := W                               # wider on a PC
var _h := H
var floor_y := 15.0                       # page px free under it
var lines: Array[Line] = []
var _shown: Array[Line] = []


class Line:
	extends RefCounted
	var text: String
	var color: Color
	var kind: StringName
	var times := 1                        # the same line again: one line with x2, x3
	var tall := 0.0                       # its height in the Chat log window, once measured

	func words() -> String:
		return text if times == 1 else "%s ×%d" % [text, times]


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true
	size = Vector2(W, H)


## left: left-handed, the spells stand on the left, so this moves right.
func layout(page: Vector2, left := false) -> void:
	_w = W
	_h = H
	var up := floor_y
	if Pc.on:                                 # bottom left beside the bar; in a narrow window over it (css/pc.css #log)
		left = false
		_h = 247.0
		_w = minf(787.0, page.x / 2.0 - 626.0)
		if page.x < 1120.0 * UiTheme.CSS:
			_w = minf(page.x * 0.44, page.x / 2.0 - 170.0)     # clear of your cast bar
			up = Pc.WIN_FLOOR
	size = Vector2(_w, _h)
	position = Vector2(page.x - _w - SIDE if left else SIDE, page.y - up - _h)
	queue_redraw()


func say(text: String, color := UiTheme.INK, kind := &"main") -> void:
	if text == "":
		return
	var l := Line.new()
	l.text = text
	l.color = color
	l.kind = &"main" if kind == &"" else kind
	lines.append(l)
	if lines.size() > KEEP + SPARE:
		lines = lines.slice(SPARE)
		dropped.emit(SPARE)
	added.emit(l)
	if l.kind == &"fight":
		return
	if not _shown.is_empty() and _shown[-1].text == text:
		l.times = _shown[-1].times + 1
		_shown[-1] = l
	else:
		_shown.append(l)
		if _shown.size() > (SHOWN_PC if Pc.on else SHOWN):
			_shown.pop_front()
	queue_redraw()


## Another character: nothing of the old one's.
func clear() -> void:
	var n := lines.size()
	lines.clear()
	_shown.clear()
	dropped.emit(n)
	queue_redraw()


## From the bottom up; a line that doesn't fit whole is left out.
func _draw() -> void:
	var font := get_theme_default_font()
	var y := _h
	for i in range(_shown.size() - 1, -1, -1):
		var l := _shown[i]
		var h := font.get_multiline_string_size(l.words(), HORIZONTAL_ALIGNMENT_LEFT, _w - 6.0, FONT).y
		if y - h < 0.0 and i < _shown.size() - 1:
			return
		y -= h
		var at := Vector2(3.0, y + font.get_ascent(FONT))
		draw_multiline_string_outline(font, at, l.words(), HORIZONTAL_ALIGNMENT_LEFT, _w - 6.0, FONT, -1, 6, Color(0, 0, 0, 0.85))
		draw_multiline_string(font, at, l.words(), HORIZONTAL_ALIGNMENT_LEFT, _w - 6.0, FONT, -1, l.color)
