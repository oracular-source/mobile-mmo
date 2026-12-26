class_name AreaGlow
extends Node2D
## Daylight falling into a cave (web game world.js drawGlows, A.shafts and A.motes): pale beams slanting down from the upper
## left, breathing slowly, with dust drifting in them. Ground-picture pixels. Drawn after the darkness and the flames.
## (The glow caps follow the flames' cover rule, so flames.gd draws them.)
## The web game lightens with 'screen': out = c + under * (1 - c). Godot has no screen blend for canvas items, so the colours
## go out ready-multiplied with the average of c as their see-through part: the same to within 2 of 255, no shader and no
## screen copy. One picture holds the beam and a white pixel, so everything but the two landing spots is one draw call.

const H := 70                                 # a beam's height
const LEFT := 30                              # the beam picture's left edge, px left of where it lands
const BEAM := Color("#cfdcea")
const DUST := Color("#f4f8ff")
const MOTES: Array[Color] = [Color("#8f8a76"), Color("#c8c0a8")]
const WHITE := Rect2(0, H, 1, 1)
const WHITE_DAY := Rect2(0, 0, 1, 1)

static var _beam: ImageTexture                # the same for every beam: brightness is its colour when drawn

var _shafts: Array[Vector3] = []              # x, y, phase
var _motes: PackedVector2Array = []
var _spot := PackedVector2Array()             # the landing spot's outline round (0, 0)
var _day: Texture2D                           # the rat tunnel's one daylight (day.png: its wedge, ready-multiplied; pixel 0,0 white)
var _foot := Vector2.ZERO                     # the foot of the hole it falls through
var _spills: Array[Dictionary] = []           # light spilling in by a doorway: its dust
var _walk: Array = []
var _corner := Vector2.ZERO
var _dice := PackedFloat32Array()             # one roll per speck
var _shown := false


func setup(meta: Dictionary, area_id: String) -> void:
	if meta.get("day"):
		_day = load("res://assets/%s/day.png" % area_id)
		_foot = Vector2(meta.day[0], meta.day[1])
	for f: Dictionary in meta.get("spills", []):
		_spills.append(f)
	_walk = meta.walk
	_corner = Vector2(meta.origin[0], meta.origin[1])
	for i in 64:
		_dice.append(randf())
	for s: Dictionary in meta.get("shafts", []):
		_shafts.append(Vector3(s.x, s.y, s.phase))
	for m: Dictionary in meta.get("motes", []):
		_motes.append(Vector2(m.x, m.y))
	set_process(not _shafts.is_empty() or not _motes.is_empty() or not _spills.is_empty() or _day != null)
	if not is_processing():
		return
	var pre := CanvasItemMaterial.new()
	pre.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	material = pre
	for i in 32:
		_spot.append(Vector2(cos(i * TAU / 32) * 9.0, sin(i * TAU / 32) * 4.0))
	if _beam == null:
		_beam = _make_beam()


## Screen-blend colour at strength a (see the note at the top).
static func _screen(c: Color, a: float) -> Color:
	return Color(c.r * a, c.g * a, c.b * a, (c.r + c.g + c.b) / 3.0 * a)


static func _js_round(v: float) -> int:
	return floori(v + 0.5)


static func _beam_x(i: int) -> int:
	return -_js_round((H - i) * 0.4)


static func _make_beam() -> ImageTexture:
	var im := Image.create_empty(LEFT + 6, H + 1, false, Image.FORMAT_RGBA8)
	for i in H:
		var t := float(i) / H
		var w := 3 + _js_round(t * 7)
		var x := LEFT + _beam_x(i) - (w >> 1)
		for k in w:
			im.set_pixel(x + k, i, _screen(BEAM, 0.20 * pow(t, 1.3)))
		im.set_pixel(x - 1, i, _screen(BEAM, 0.08 * t))       # a softer fringe each side
		im.set_pixel(x + w, i, _screen(BEAM, 0.08 * t))
	im.set_pixel(0, H, Color.WHITE)
	return ImageTexture.create_from_image(im)


func _process(_d: float) -> void:
	var view := get_viewport().canvas_transform.affine_inverse() * get_viewport_rect()
	var show_now := false
	for s in _shafts:
		show_now = show_now or view.intersects(Rect2(s.x - LEFT, s.y - H, LEFT + 10, H + 4))
	for m in _motes:
		show_now = show_now or view.intersects(Rect2(m.x - 10, m.y - 26, 20, 27))
	show_now = show_now or _day != null and view.intersects(Rect2(_foot + DAY_AT, _day.get_size()))
	for f in _spills:
		show_now = show_now or view.intersects(Rect2(f.x - f.len, f.y - f.len, f.len * 2, f.len * 2))
	if show_now or _shown:
		queue_redraw()
	_shown = show_now


func _dot(x: float, y: float, c: Color) -> void:
	draw_texture_rect_region(_beam, Rect2(x, y, 1, 1), WHITE, c)


func _draw() -> void:
	if not _shown:
		return
	var t := Time.get_ticks_msec() / 1000.0
	for s in _shafts:
		draw_set_transform(Vector2(s.x, s.y))
		draw_colored_polygon(_spot, _screen(BEAM, 0.08 * _breath(t, s.z)))
	draw_set_transform(Vector2.ZERO)
	for j in _motes.size():
		var m := _motes[j]
		for i in 5:
			var ph := fposmod(t * 0.25 + i / 5.0 + j * 0.13, 1.0)
			_dot(_js_round(m.x - 6 + i * 3 + sin(t * 0.7 + i + j) * 3), _js_round(m.y - ph * 26), MOTES[i % 2])
	if _day:
		_draw_day(t)
	for f in _spills:
		_draw_spill(f, t)
	for s in _shafts:
		var b := _breath(t, s.z)
		draw_texture_rect_region(_beam, Rect2(s.x - LEFT, s.y - H, LEFT + 6, H), Rect2(0, 0, LEFT + 6, H), Color(b, b, b, b))
	for s in _shafts:
		for i in 7:
			var ph := fposmod(t * 0.06 + i / 7.0 + s.z, 1.0)
			var k := floori(ph * H)
			var w := 3 + _js_round(ph * 7)
			_dot(_js_round(s.x + _beam_x(k) - (w >> 1) + (i * 3) % w + sin(t * 0.8 + i) * 1.2), s.y - H + k,
				_screen(DUST, maxf(0.0, 0.85 * sin(ph * PI) * (0.55 + 0.45 * sin(t * 2.3 + i * 1.7)))))


## js/tunnel2.js tun2Day: daylight down the sinkhole, breathing slowly, dust sinking through it.
const DAY_AT := Vector2(-52, -26)
const DAY_DUST := Color("#e6ece4")
const SPILL_DUST := Color("#dfe6ea")

func _draw_day(t: float) -> void:
	var b := 0.88 + 0.12 * sin(t * 0.45)
	var size := _day.get_size()
	draw_texture_rect_region(_day, Rect2(_foot + DAY_AT + Vector2(0, 1), size - Vector2(0, 1)), Rect2(0, 1, size.x, size.y - 1), Color(b, b, b, b))
	for i in 11:
		var ph := fposmod(t * 0.035 + i * 0.091, 1.0)
		var x := _foot.x + ph * 10.0 + (_dice[i] * 2.0 - 1.0) * (9.0 + ph * 20.0) + sin(t * 0.5 + i * 2) * 2.5
		draw_texture_rect_region(_day, Rect2(_js_round(x), _js_round(_foot.y - 16.0 + ph * 82.0), 1, 1), WHITE_DAY,
			_screen(DAY_DUST, 0.7 * sin(ph * PI) * (1.0 - ph * 0.6) * (0.55 + 0.45 * sin(t * 1.7 + i * 1.9))))


## js/world.js drawGlows, A.spills: the light itself is in the light picture; only its dust moves, and never over a wall.
func _draw_spill(f: Dictionary, t: float) -> void:
	for i in int(f.dust):
		var ph := fposmod(t * 0.03 + _dice[(i * 2) % 64], 1.0)
		var q: float = ph * f.len * 0.8
		var s: float = (_dice[(i * 2 + 1) % 64] * 2.0 - 1.0) * (f.hw + f.sp * q) * 0.9 + sin(t * 0.5 + i * 2.1) * 3.0
		var at := Vector2(f.x + f.ux * q - f.uy * s, f.y + f.uy * q + f.ux * s - 6.0)
		var tile := Vector2i(((at - _corner) / 16.0).floor())
		if tile.y < 0 or tile.y >= _walk.size() or tile.x < 0 or tile.x >= _walk[tile.y].length() or _walk[tile.y][tile.x] != "1":
			continue
		var a: float = 0.75 * sin(ph * PI) * (1.0 - q / f.len) * (0.6 + 0.4 * sin(t * 1.4 + i * 1.9))
		_dot(_js_round(at.x), _js_round(at.y), Color(SPILL_DUST * a, a))


static func _breath(t: float, phase: float) -> float:
	return 0.8 + 0.2 * sin(t * 0.5 + phase)
