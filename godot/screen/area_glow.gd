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

static var _beam: ImageTexture                # the same for every beam: brightness is its colour when drawn

var _shafts: Array[Vector3] = []              # x, y, phase
var _motes: PackedVector2Array = []
var _spot := PackedVector2Array()             # the landing spot's outline round (0, 0)
var _shown := false


func setup(meta: Dictionary, _area_id: String) -> void:
	for s: Dictionary in meta.get("shafts", []):
		_shafts.append(Vector3(s.x, s.y, s.phase))
	for m: Dictionary in meta.get("motes", []):
		_motes.append(Vector2(m.x, m.y))
	set_process(not _shafts.is_empty() or not _motes.is_empty())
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


static func _breath(t: float, phase: float) -> float:
	return 0.8 + 0.2 * sin(t * 0.5 + phase)
