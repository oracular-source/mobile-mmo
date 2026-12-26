class_name Campfire
extends Control
## The start screen's picture: the crossroads' campfire at night (filmed from the game itself, tests/start_backdrop.gd) with
## your characters round it. The picked one stands, the rest sit; a tap picks. Everything at a whole number of screen pixels.

signal picked(id: StringName)

const SHEET := "res://assets/start/campfire.png"
const CELL := Vector2(160, 300)
const FIRE := Vector2(80, 150)           # where the fire is in the picture
const ACROSS := 6
const FRAMES := 24
const FPS := 8.0
const ZOOM := 6.0                        # page px a game px, at most
const TAP := 80.0
const NAMES := 6                         # more than this many characters: only the picked one's name shows
# Places round the fire, game px from it, filled in this order; the last few sit on the log or behind the rest.
const SPOTS: Array[Vector2] = [Vector2(-25, 10), Vector2(25, 10), Vector2(-20, -13), Vector2(21, -13), Vector2(-46, 2), Vector2(43, 0),
	Vector2(1, -27), Vector2(-42, -21), Vector2(-17, 29), Vector2(9, 29), Vector2(-22, -36), Vector2(24, -36), Vector2(-43, 22), Vector2(33, 27)]
const WARM := Color(0.92, 0.86, 0.78)    # what the night and the firelight make of someone here
const NIGHT := Color("#0d120d")
const FAR := Color(0.70, 0.68, 0.64)

var fire_y := 690.0                      # page px: where the fire stands
var _sheet: Texture2D
var _who: Array[Dictionary] = []         # {id, name, level, fig, at}
var _pick := &""
var _k := ZOOM
var _t := 0.0
var _frame := 0
var _names := Control.new()              # over the figures


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	_names.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_names.draw.connect(_draw_names)


func _ready() -> void:
	add_child(_names)


## chars: [{id, name (or its class), level, worn}], in the order they take their places.
func show_all(chars: Array[Dictionary], pick: StringName) -> void:
	if _sheet == null:
		_sheet = load(SHEET)
	for w in _who:
		w.fig.queue_free()
	_who.clear()
	for i in mini(chars.size(), SPOTS.size()):
		var c := chars[i]
		var fig := HeroFigure.new()
		add_child(fig)
		_who.append({"id": c.id, "name": c.name, "level": c.level, "worn": c.worn, "fig": fig, "spot": SPOTS[i]})
	var by_depth := _who.duplicate()
	by_depth.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.spot.y < b.spot.y)
	for w: Dictionary in by_depth:
		move_child(w.fig, -1)
	move_child(_names, -1)
	turn_to(pick)


func turn_to(pick: StringName) -> void:
	_pick = pick
	for w in _who:
		var far := clampf(((w.spot as Vector2) / Vector2(1.0, 0.8)).length() / 46.0 - 0.6, 0.0, 1.0)
		w.fig.dress(w.id, w.worn, -1 if w.spot.x > 0 else 1, w.id != _pick)
		w.fig.modulate = Color.WHITE if w.id == _pick else WARM.lerp(FAR, far)
	place()


func place() -> void:
	var ui := maxf(0.01, get_global_transform_with_canvas().get_scale().x)
	# On a PC the picture stands between dark sides, so it may be larger: as tall as the window.
	_k = maxf(1.0, ceilf(size.y / CELL.y * 1.2 * ui) if Pc.on else floorf(ZOOM * ui)) / ui
	for w in _who:
		w.fig.scale = Vector2(_k, _k)
		w.fig.position = _snap(Vector2(size.x / 2.0, fire_y) + w.spot * _k)
	_names.size = size
	_names.queue_redraw()
	queue_redraw()


func _snap(p: Vector2) -> Vector2:
	var to := get_global_transform_with_canvas()
	return to.affine_inverse() * (to * p).round()


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_t += delta
	var f := int(_t * FPS) % FRAMES
	if f != _frame:
		_frame = f
		queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if not (e is InputEventScreenTouch and e.pressed):
		return
	accept_event()
	var best := &""
	var near := TAP
	for w in _who:
		var d: float = e.position.distance_to(w.fig.position - Vector2(0, 9.0 * _k))
		if d < near:
			near = d
			best = w.id
	if best != &"" and best != _pick:
		picked.emit(best)


func _draw() -> void:
	if _sheet == null:
		return
	draw_rect(Rect2(Vector2.ZERO, size), NIGHT)
	var src := Rect2(Vector2(_frame % ACROSS, _frame / ACROSS) * CELL, CELL)
	draw_texture_rect_region(_sheet, Rect2(_snap(Vector2(size.x / 2.0, fire_y) - FIRE * _k), CELL * _k), src)
	if Pc.on:                                 # its sides fade into the night instead of ending in a line
		var half := CELL.x * _k / 2.0
		var fade := 14.0 * _k
		for s: float in [-1.0, 1.0]:
			var out := size.x / 2.0 + s * (half + 2.0)
			var inner := out - s * fade
			draw_polygon(PackedVector2Array([Vector2(out, 0), Vector2(inner, 0), Vector2(inner, size.y), Vector2(out, size.y)]),
				PackedColorArray([NIGHT, Color(NIGHT, 0), Color(NIGHT, 0), NIGHT]))


func _draw_names() -> void:
	var font := get_theme_default_font()
	for w in _who:
		var on: bool = w.id == _pick
		if not on and _who.size() > NAMES:
			continue
		var words := "%s %d" % [w.name, w.level]
		var fs := 26 if on else 20
		var up: bool = w.spot.y < 5.0 or w.spot.y > 20.0
		var y: float = -(22.0 if on else 18.0) * _k if up else 44.0
		var x := clampf(w.fig.position.x - UiTheme.text_width(self, words, fs) / 2.0, 8.0, size.x - UiTheme.text_width(self, words, fs) - 8.0)
		var at := Vector2(x, w.fig.position.y + y)
		_names.draw_string_outline(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 6, Color.BLACK)
		_names.draw_string(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UiTheme.FRESH if on else UiTheme.DIM)
