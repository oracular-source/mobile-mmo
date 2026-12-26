class_name QuestLine
extends Control
## The line under your name and health: the Seeing Stone and what to do now (js/frames.js questLine). It flashes when news
## lands, then pulses teal until you've looked. Tapping the stone opens its window; tapping the words shows the other open
## part. Also says what the quest line has to say: log lines and banners (signals `said` and `big`).
## Drawn only when its words, its frame or its eye change.

signal tapped                             # the stone: open its window (or the wizard answers)
signal said(text: String, color: Color)
signal big(title: String, line: String, col: Color)

const AT := Vector2(8, TopFrames.QUEST_Y)   # page px, under your effects; more rows of them push it down (hud_windows.gd)
const H := 60.0
const PX := 4.0                           # page px per stone pixel (the web's 2 css px); calling at level 10: 5.5
const PX_CALL := 5.5
const FONT := 24
const FLASH := 1.6                        # 8 quick steps (css stoneflash)
const TEAL := Color("#8fe6de")
const MAX_W := 700.0

var state: GameState
var me := -1
var room := MAX_W:                        # less when your target has more rows of effects beside it
	set(v):
		if v != room:
			room = v
			read()
var tap_me := false                       # the wizard's tour: "tap this"
var _text := ""
var _due := false
var _call := false
var _flip := false
var _flash_at := -100.0
var _drawn := []
var _w := 0.0


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	position = AT
	mouse_filter = Control.MOUSE_FILTER_STOP
	s.events.listen(_on_event)
	read()


func layout(_page_size: Vector2) -> void:
	_drawn = []


func set_me(id: int) -> void:
	me = id
	_flip = false
	_due = false
	read()


func covers(page_pos: Vector2) -> bool:
	return visible and Rect2(position, size).has_point(page_pos)


## Takes its words from the rules; called when an event says something changed.
func read() -> void:
	var p := state.player(me)
	if p == null:
		return
	_text = Pc.words(Quests.goal(p, _flip))
	visible = _text != ""
	var due := visible and Quests.glows(p)
	if due and not _due:
		flash()
	_due = due
	_call = Quests.calling(p) and not Tutorial.on(p)
	_w = minf(UiTheme.text_width(self, _text, FONT), room - _words_x())
	size = Vector2(_words_x() + _w + 16.0, H)
	_drawn = []


func flash() -> void:
	_flash_at = SeeingStone.now()


func _words_x() -> float:
	return SeeingStone.CELL * (PX_CALL if _call else PX) + 6.0


func _process(_d: float) -> void:
	if not visible:
		return
	var t := SeeingStone.now() - _flash_at
	var on := t < FLASH and fposmod(t, 0.2) >= 0.1
	var frame := SeeingStone.tap_me() if tap_me else SeeingStone.Frame.RING if on else SeeingStone.Frame.REST if t < FLASH \
			else SeeingStone.pulse() if _due else SeeingStone.Frame.REST
	var col := (TEAL if on else Color.WHITE) if t < FLASH else TEAL if _due else UiTheme.INK
	var look := [frame, SeeingStone.eye(), col]
	if look != _drawn:
		_drawn = look
		queue_redraw()


func _draw() -> void:
	if _drawn.is_empty():
		return
	var s := maxf(0.01, get_global_transform_with_canvas().get_scale().x)       # whole screen pixels per stone pixel
	var px := maxf(1.0, roundf((PX_CALL if _call else PX) * s)) / s
	SeeingStone.draw(self, _drawn[0], _drawn[1], Rect2(Vector2.ZERO, Vector2.ONE * SeeingStone.CELL * px))
	var font := get_theme_default_font()
	var at := Vector2(_words_x(), SeeingStone.CELL * PX / 2.0 + 9.0)
	draw_string_outline(font, at, _text, HORIZONTAL_ALIGNMENT_LEFT, _w, FONT, 5, Color.BLACK)
	draw_string(font, at, _text, HORIZONTAL_ALIGNMENT_LEFT, _w, FONT, _drawn[2])


func _gui_input(e: InputEvent) -> void:
	if not e is InputEventScreenTouch:
		return
	accept_event()
	if not e.pressed or state.player(me) == null:
		return
	if e.position.x > _words_x() and Quests.can_flip(state.player(me)):
		_flip = not _flip
		read()
	else:
		tapped.emit()


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me:
		return
	var orb := UiTheme.rarity_color(&"orb")
	match kind:
		&"quest_changed", &"tut_changed":
			read()
		&"quest_progress":
			said.emit("%s: %d/%d" % [d.text, d.n, d.of], Color("#c9b6ff"))
		&"quest_done":
			big.emit("Quest complete", "%s: turn it in at the Seeing Stone" % d.text, orb)
			said.emit("%s: done! Open the Seeing Stone to turn it in." % d.text, orb)
			_news()
		&"quest_turned_in":
			if int(d.xp) > 0:
				said.emit("Quest turned in: %s. You gain %d experience!" % [d.text, d.xp], Color("#c9a227"))
			_news()
		&"quest_step":
			big.emit("Quest line", "%s: done" % d.name, orb)
		&"stone_given":
			big.emit("Seeing Stone", "Tap it at the top to open it", orb)
			said.emit("The wizard gives you a Seeing Stone. Tap it at the top of the screen to open it.", orb)
		&"dev_said":
			said.emit(d.text, UiTheme.WARN)


func _news() -> void:
	SeeingStone.news()
	flash()
