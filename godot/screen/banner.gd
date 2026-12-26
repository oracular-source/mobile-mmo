class_name Banner
extends Control
## The panel near the top for a moment that changes the room (js/fx.js banner): a title and a line under it; more than one waits
## its turn. Never takes a touch. Today it hears the rooms (RoomWords.banner); anything else can call show_words.

const TOP := 388.0                       # under the good-drop card, which can show at the same time
const HOLD := 2.6                        # seconds, the web game's; shorter while others wait
const HOLD_BUSY := 1.8
const SIDE := 26.0

var state: GameState
var me := -1
var _card := Control.new()
var _title: Label
var _line: Label
var _timer := Timer.new()
var _queue: Array[Array] = []


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.visible = false
	_card.draw.connect(func() -> void: UiTheme.draw_panel(_card))
	add_child(_card)
	_title = UiTheme.label(_card, UiTheme.HEAD, UiTheme.FRESH)
	_line = UiTheme.label(_card, UiTheme.SMALL, UiTheme.INK)
	_timer.one_shot = true
	_timer.timeout.connect(_next)
	add_child(_timer)
	s.events.listen(func(kind: StringName, d: Dictionary) -> void:
		var w := RoomWords.banner(state, kind, d)
		if not w.is_empty():
			show_words(w[0], w[1], w[2])
		elif kind == &"area_changed":
			_queue.clear()
			_next())


func layout(page_size: Vector2) -> void:
	size = page_size
	_fit()


func covers(_page_pos: Vector2) -> bool:
	return false


## Draws it once, nearly invisible, so the first real one costs nothing (see DeathPanel.warm).
func warm() -> void:
	if _card.visible:
		return
	UiTheme.ghost(self, true)
	_set_words(UiTheme.LETTERS, UiTheme.LETTERS, UiTheme.FRESH)
	for i in UiTheme.WARM_FRAMES:
		await get_tree().process_frame
	UiTheme.ghost(self, false)
	_next()


func show_words(title: String, line: String, col: Color) -> void:
	_queue.append([title, line, col])
	if not _card.visible:
		_next()


func _next() -> void:
	_card.visible = false
	if _queue.is_empty():
		_timer.stop()
		return
	var w: Array = _queue.pop_front()
	_set_words(w[0], w[1], w[2])
	_timer.start(HOLD if _queue.is_empty() else HOLD_BUSY)


func _set_words(title: String, line: String, col: Color) -> void:
	_title.text = title
	_title.add_theme_color_override("font_color", col)
	_line.text = line
	_fit()
	_card.visible = true


func _fit() -> void:
	var a := UiTheme.text_width(self, _title.text, UiTheme.HEAD)
	var b := UiTheme.text_width(self, _line.text, UiTheme.SMALL)
	_card.size = Vector2(maxf(a, b) + SIDE * 2, 84)
	_title.position = Vector2(roundf((_card.size.x - a) / 2.0), 10)
	_line.position = Vector2(roundf((_card.size.x - b) / 2.0), 46)
	_card.position = Vector2(roundf((size.x - _card.size.x) / 2.0), TOP)
	_card.queue_redraw()
