class_name IrisSheet
extends RefCounted
## Brother Iris's pictures: assets/iris/iris_moves.png + .json (tools/godot_export_iris.py). His poses, his eye, fires, shots,
## candles, the finale's souls and the watching eye are one picture, so whatever he shows costs one more draw call a layer.

const FILE := "res://assets/iris/iris_moves"
const DOT := Rect2(0, 0, 1, 1)    # the sheet's white pixel, for loose dots

static var tex: Texture2D
static var info := {}
static var _parts := {}           # name -> [AtlasTexture or null]
static var _solid: BitMap         # which pixels of the sheet are drawn
# What of him covers things that pass behind him: the pose he shows now.
static var _pose := Rect2i()      # on the sheet
static var _pose_at := Vector2.ZERO


static func load_all() -> void:
	if tex:
		return
	info = JSON.parse_string(FileAccess.get_file_as_string(FILE + ".json"))
	tex = load(FILE + ".png")
	_solid = BitMap.new()
	_solid.create_from_image_alpha(tex.get_image(), 0.5)
	for name: String in info.pics:
		var list: Array[AtlasTexture] = []
		for q: Variant in info.pics[name]:
			var a: AtlasTexture = null
			if q is Array:
				a = AtlasTexture.new()
				a.atlas = tex
				a.region = Rect2(q[0], q[1], q[2], q[3])
			list.append(a)
		_parts[name] = list


static func count(name: String) -> int:
	return info.pics[name].size()


## Picture i as a texture of its own (for a Sprite2D), null if it is empty. Its top-left goes at `off`.
static func part(name: String, i: int) -> AtlasTexture:
	return _parts[name][i]


static func off(name: String, i: int) -> Vector2:
	var q: Variant = info.pics[name][i]
	return Vector2(q[4], q[5]) if q is Array else Vector2.ZERO


## Picture i standing on `at`. flip: mirrored round that spot. rows: only its top rows (0 = all).
static func put(on: CanvasItem, name: String, i: int, at: Vector2, flip := false, a := 1.0, rows := 0) -> void:
	var q: Variant = info.pics[name][i]
	if not q is Array:
		return
	var h: float = minf(q[3], rows) if rows > 0 else q[3]
	var to := Rect2(at.x + q[4], at.y + q[5], q[2], h)
	if flip:
		to.position.x = at.x + float(info.odd[name]) - q[4] - q[2]
		to.size.x = -to.size.x
	on.draw_texture_rect_region(tex, to, Rect2(q[0], q[1], q[2], h), Color(1, 1, 1, a))


static func dot(on: CanvasItem, x: float, y: float, w: float, h: float, c: Color) -> void:
	on.draw_texture_rect_region(tex, Rect2(x, y, w, h), DOT, c)


## js/render.js shadow(x, y, r).
static func shadow(on: CanvasItem, at: Vector2, r: float) -> void:
	dot(on, at.x - r, at.y - 1, r * 2 + 1, 2, Color(0, 0, 0, 0.5))
	dot(on, at.x - r + 1, at.y + 1, r * 2 - 1, 1, Color(0, 0, 0, 0.5))


# ---------- Passing behind him: his fires glow over the darkness, so his body can't cover them by itself (js malCovers) ----------

static func covers_with(name: String, i: int, at: Vector2) -> void:
	var q: Array = info.pics[name][i]
	_pose = Rect2i(q[0], q[1], q[2], q[3])
	_pose_at = at + Vector2(q[4], q[5])


static func covers_nothing() -> void:
	_pose = Rect2i()


## Picture i, only where his body isn't in front of it: row by row, in as few pieces as it takes.
static func put_behind(on: CanvasItem, name: String, i: int, at: Vector2) -> void:
	var q: Array = info.pics[name][i]
	var from := at + Vector2(q[4], q[5])
	if not Rect2(from, Vector2(q[2], q[3])).intersects(Rect2(_pose_at, _pose.size)):
		put(on, name, i, at)
		return
	var shift := Vector2i((from - _pose_at).round())          # his body's pixel under the picture's top-left
	for y in int(q[3]):
		var start := -1
		for x in int(q[2]) + 1:
			var seen: bool = x < int(q[2]) and not _hidden(shift + Vector2i(x, y))
			if seen and start < 0:
				start = x
			elif not seen and start >= 0:
				on.draw_texture_rect_region(tex, Rect2(from.x + start, from.y + y, x - start, 1), Rect2(q[0] + start, q[1] + y, x - start, 1))
				start = -1


static func _hidden(p: Vector2i) -> bool:
	return Rect2i(Vector2i.ZERO, _pose.size).has_point(p) and _solid.get_bitv(_pose.position + p)
