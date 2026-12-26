class_name UiIcons
extends RefCounted
## The web game's small drawn pictures (js/data/icons.js, the Menu's and the buttons'): a shape in one colour with a lighter and a
## darker shade of it and a black outline (js/ui.js iconURL). Made the first time a shape is wanted in a colour and kept on one
## shared sheet, so a whole bar of them is one draw call. Shapes: assets/ui/icons.json (tools/godot_export_ui.py).

const PATH := "res://assets/ui/icons.json"
const CELL := 20                         # the widest picture (the horse) with its outline
const SIDE := 320                        # 16 x 16 cells

static var _shapes: Dictionary = {}
static var _where: Dictionary = {}       # "shape#colour" -> Rect2 on the sheet
static var _image: Image
static var _sheet: ImageTexture


static func has(shape: String) -> bool:
	_load()
	return _shapes.has(shape)


## Draws it with its middle at a spot, as big as fits in `room` page px at a whole number of screen pixels per picture pixel.
## False = no such picture (draw a plain chip of the colour, as the web does). dim: 0 to 1, how grey (no mana).
static func draw(on: Control, shape: String, color: Color, center: Vector2, room: float, shade := Color.WHITE) -> bool:
	_load()
	if not _shapes.has(shape):
		return false
	var r := _find(shape, color)
	var to := on.get_global_transform_with_canvas()
	var s := maxf(0.01, to.get_scale().x)
	var zoom := maxf(1.0, floorf(room * s / maxf(r.size.x, r.size.y) + 0.01))
	var size := r.size * zoom / s
	var at := to.affine_inverse() * (to * (center - size / 2.0)).round()
	on.draw_texture_rect_region(_sheet, Rect2(at, size), r, shade)
	return true


static func _load() -> void:
	if _shapes.is_empty():
		_shapes = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		_image = Image.create_empty(SIDE, SIDE, false, Image.FORMAT_RGBA8)
		_sheet = ImageTexture.create_from_image(_image)


static func _find(shape: String, color: Color) -> Rect2:
	var key := shape + "#" + color.to_html(false)
	if _where.has(key):
		return _where[key]
	var rows: Array = _shapes[shape].rows
	var tint := {"#": color, "+": color.lerp(Color.WHITE, 0.55), "o": color.lerp(Color.BLACK, 0.35)}
	for k: String in _shapes[shape].get("colors", {}):      # the buttons' own pictures bring their colours
		tint[k] = Color(str(_shapes[shape].colors[k]))
	var n := _where.size()
	@warning_ignore("integer_division")
	var at := Vector2i(n % (SIDE / CELL), n / (SIDE / CELL)) * CELL
	if at.y + CELL > SIDE:                                  # full: start over (hundreds of pictures: never in one sitting)
		_where.clear()
		_image.fill(Color.TRANSPARENT)
		at = Vector2i.ZERO
	var on := {}
	for y in rows.size():
		for x in str(rows[y]).length():
			if tint.has(rows[y][x]):
				on[Vector2i(x + 1, y + 1)] = tint[rows[y][x]]
	for q: Vector2i in on:
		_image.set_pixelv(at + q, on[q])
		for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			if not on.has(q + d):
				_image.set_pixelv(at + q + d, Color("#101012"))
	_sheet.update(_image)
	_where[key] = Rect2(at, Vector2(str(rows[0]).length() + 2, rows.size() + 2))
	return _where[key]
