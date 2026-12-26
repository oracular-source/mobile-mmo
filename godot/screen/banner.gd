class_name Banner
extends Control
## The panel near the top for a moment that changes the room (js/fx.js banner): a title and a line under it; more than one waits
## its turn. Never takes a touch. Today it hears the rooms (RoomWords.banner); anything else can call show_words.

const TOP := 465.0                       # the web game's place: under the minimap, over your head; the good-drop card is above it
const HOLD := 2.6                        # seconds, the web game's; shorter while others wait
const HOLD_BUSY := 1.8
const SIDE := 20.0
const LEAST := 262.0                     # css #banner: 140 to 260 wide, the line wraps inside
const MOST := 488.0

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
	_title = UiTheme.label(_card, 24, UiTheme.FRESH, true)
	_line = UiTheme.label(_card, UiTheme.SMALL, UiTheme.INK, true)
	for l: Label in [_title, _line]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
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
	_queue.append([title, Pc.words(line), col])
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
	var wide := maxf(UiTheme.text_width(self, _title.text, 24), UiTheme.text_width(self, _line.text, UiTheme.SMALL))
	var w := clampf(wide + SIDE * 2 + 2.0, LEAST, MOST)
	var y := UiTheme.stack([_title, _line] as Array[Label], Vector2(SIDE, 8), w - SIDE * 2, 0.0)
	_card.size = Vector2(w, y + 9.0)
	_card.position = Vector2(roundf((size.x - w) / 2.0), Pc.NOTE_Y + 110.0 if Pc.on else TOP)
	_card.queue_redraw()
