class_name SwordPanel
extends Control
## What unfolds from the sword button (js/ui.js autoPill): Pick next, Auto, Chat log. They're set between fights, so they don't
## take room on the screen. A row acts when you let go of it: the panel opens under the thumb that tapped the sword.

signal log_pressed
signal said(text: String, color: Color)

const U := UiTheme.CSS
const ORDER := ["off", "pick", "hit"]
const SHOWS := {"off": "Off", "pick": "On", "hit": "On, and attack"}
const SAYS := {"off": "do nothing", "pick": "select the next monster fighting you (no attack)", "hit": "select and attack the next monster fighting you"}
const ROW := Color("#33333a")
const OFF_INK := Color("#8d8a83")
const ON_INK := Color("#f2eee4")
const WORDS := 28
const VALUE := 24

var settings: GameSettings
var _down := -1


func setup(s: GameSettings) -> void:
	settings = s
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false
	s.changed.connect(func(key: StringName) -> void:
		if key in [&"nextTgt", &"autoCast"]:
			queue_redraw())


func row(i: int) -> Rect2:
	var y: float = [6.0, 56.0, 108.0][i]
	return Rect2(6 * U, y * U, size.x - 12 * U, 46 * U)


func _at(p: Vector2) -> int:
	for i in 3:
		if row(i).has_point(p):
			return i
	return -1


func _gui_input(e: InputEvent) -> void:
	if not e is InputEventScreenTouch:
		return
	accept_event()
	var was := _down
	_down = _at(e.position) if e.pressed else -1
	queue_redraw()
	if e.pressed or was < 0 or was != _at(e.position):
		return
	match was:
		0:
			var to: String = ORDER[(ORDER.find(settings.at(&"nextTgt")) + 1) % 3]
			settings.put(&"nextTgt", to)
			said.emit("When your target dies: %s." % SAYS[to], UiTheme.DIM)
		1:
			settings.put(&"autoCast", not settings.at(&"autoCast"))
			said.emit("Auto attack %s." % ("on" if settings.at(&"autoCast") else "off"), UiTheme.DIM)
		2:
			visible = false
			log_pressed.emit()


func _draw() -> void:
	var words := BarPaint.Words.new(get_theme_default_font())
	BarPaint.plate(self, Rect2(Vector2.ZERO, size), BarPaint.RIM, Color(0.067, 0.067, 0.082, 0.96))
	var next: String = settings.at(&"nextTgt")
	_row(words, 0, "Pick next", SHOWS.get(next, "Off"), next != "off")
	_row(words, 1, "Auto", "On" if settings.at(&"autoCast") else "Off", settings.at(&"autoCast"))
	var r := row(2)
	draw_rect(Rect2(r.position - Vector2(0, 3), Vector2(r.size.x, 2)), Color("#35353b"))
	if _down == 2:
		draw_rect(r, UiTheme.BUTTON_DOWN)
	UiIcons.draw(self, "h_chat", Color.WHITE, Vector2(r.position.x + 40, r.get_center().y), 52)
	_left(words, "Chat log", Vector2(r.position.x + 79, r.get_center().y), UiTheme.INK)
	words.draw(self)


func _row(words: BarPaint.Words, i: int, title: String, value: String, on: bool) -> void:
	var r := row(i)
	if on or _down == i:
		draw_rect(r, UiTheme.BUTTON_DOWN if _down == i else ROW)
	if on:
		BarPaint.frame(self, r, BarPaint.RIM_DOWN, 2.0)
	var ink := ON_INK if on else OFF_INK
	_left(words, title, Vector2(r.position.x + 21, r.get_center().y), ink)
	words.put(value, Vector2(r.end.x - 21, r.get_center().y), VALUE, ink, INF, true)


func _left(words: BarPaint.Words, t: String, at: Vector2, c: Color) -> void:
	words.put(t, at + Vector2(UiTheme.text_width(self, t, WORDS) / 2.0, 0), WORDS, c)
