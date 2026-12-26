class_name LootCard
extends Control
## The good-drop card near the top: an item better than common shows its picture and name for a moment; more than one
## waits its turn (fx.js banner). Never takes a touch. Hears events only; nothing runs per frame.

const TOP := 344.0                        # under your cast bar, left of the minimap
const ROOM := 100.0                       # what it takes up: the next thing starts this much lower
const HOLD := 2.6                         # seconds, the web game's; shorter while others wait
const HOLD_BUSY := 1.8
const H := 92.0
const SQUARE := 72.0

var state: GameState
var me := -1
var _card: Control
var _head: Label
var _name: Label
var _timer: Timer
var _queue: Array[Dictionary] = []
var _now: Dictionary = {}


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card = Control.new()
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.visible = false
	_card.draw.connect(_draw_card)
	add_child(_card)
	_head = UiTheme.label(_card, UiTheme.SMALL, UiTheme.INK)
	_head.position = Vector2(SQUARE + 26, 14)
	_name = UiTheme.label(_card, UiTheme.HEAD, UiTheme.INK)
	_name.position = Vector2(SQUARE + 26, 40)
	_timer = Timer.new()
	_timer.one_shot = true
	_timer.timeout.connect(_next)
	add_child(_timer)
	s.events.listen(_on_event)


func layout(page_size: Vector2) -> void:
	size = page_size
	_place()


## Here so every HUD piece has the same shape: a press always goes through it.
func covers(_page_pos: Vector2) -> bool:
	return false


## Draws one card nearly invisible, so the first good drop doesn't stop the game (see DeathPanel.warm). Drops that come
## in meanwhile wait their turn as usual.
func warm() -> void:
	if not _now.is_empty():
		return
	UiTheme.warm_items()
	UiTheme.ghost(self, true)
	_now = {"id": &"gravemail"}
	_head.text = UiTheme.LETTERS
	_name.text = UiTheme.LETTERS
	_place()
	_card.visible = true
	_card.queue_redraw()
	for i in UiTheme.WARM_FRAMES:
		await get_tree().process_frame
	UiTheme.ghost(self, false)
	_next()


func _on_event(kind: StringName, d: Dictionary) -> void:
	if kind != &"loot" or d.get("player", -1) != me:
		return
	var it := UiTheme.item(d.id)
	if it == null or it.rarity == &"junk" or it.rarity == &"common":
		return
	_queue.append(d)
	if _now.is_empty():
		_next()


func _next() -> void:
	if _queue.is_empty():
		_now = {}
		_card.visible = false
		return
	_now = _queue.pop_front()
	var it := UiTheme.item(_now.id)
	var n: int = _now.get("n", 1)
	_head.text = String(it.rarity).capitalize() + " drop" + (" · bags full" if _now.get("full", false) else "")
	_head.add_theme_color_override("font_color", UiTheme.rarity_color(it.rarity))
	_name.text = it.display_name + ("" if n == 1 else " ×%d" % n)
	_place()
	_card.visible = true
	_card.queue_redraw()
	_timer.start(HOLD if _queue.is_empty() else HOLD_BUSY)


func _place() -> void:
	if _now.is_empty():
		return
	var text := maxf(UiTheme.text_width(self, _name.text, UiTheme.HEAD), UiTheme.text_width(self, _head.text, UiTheme.SMALL))
	_card.size = Vector2(SQUARE + 26 + text + 24, H)
	if Pc.on:
		_card.position = Vector2(roundf((size.x - _card.size.x) / 2.0), Pc.NOTE_Y)
		return
	_card.position = Vector2(roundf(maxf(12.0, (size.x - Minimap.SIZE.x - Minimap.RIGHT - _card.size.x) / 2.0)), TOP)


func _draw_card() -> void:
	if _now.is_empty():
		return
	UiTheme.draw_panel(_card)
	var r := Rect2(10, 10, SQUARE, SQUARE)
	_card.draw_rect(r, UiTheme.rarity_color(UiTheme.item(_now.id).rarity))
	_card.draw_rect(r.grow(-3), UiTheme.WELL_FULL)
	UiTheme.draw_icon(_card, _now.id, r.get_center(), 64.0)
