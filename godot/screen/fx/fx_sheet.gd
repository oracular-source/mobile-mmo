class_name FxSheet
extends RefCounted
## One animation (or a set of pictures) on the shared effects sheet, assets/fx/fx.png (tools/godot_export_fx.py). Everything
## the effect layers draw comes from that one picture, loose pixels too (its white pixel), so a whole layer is one draw call.

const DIR := "res://assets/fx/"
const DOT := Rect2(0, 0, 1, 1)

static var tex: Texture2D
static var info := {}             # fx.json: `weapon` (class -> what its hits look like), `stomp` (class -> where dust rises)
static var _all := {}
static var _more := {}            # other sheets by path: [picture, its json]

var pic: Texture2D                # the sheet its pictures are on
var fps := 0.0
var life := 0.0
var _src: Array[Rect2] = []       # empty size = nothing drawn on that frame
var _off := PackedVector2Array()
var _flip_x := PackedFloat32Array()


static func of(name: String) -> FxSheet:
	if tex == null:
		tex = load(DIR + "fx.png")
		info = JSON.parse_string(FileAccess.get_file_as_string(DIR + "fx.json"))
	if not _all.has(name):
		_all[name] = FxSheet.new(info.sheets[name], tex)
	return _all[name]


## Pictures on a sheet of their own (assets/<path>.png + .json, tools/godot_export_life_pics.py): animals only one area has.
static func from(path: String, name: String) -> FxSheet:
	var key := path + ":" + name
	if not _all.has(key):
		_all[key] = FxSheet.new(about(path).sheets[name], _more[path][0])
	return _all[key]


static func about(path: String) -> Dictionary:
	if not _more.has(path):
		_more[path] = [load("res://assets/%s.png" % path), JSON.parse_string(FileAccess.get_file_as_string("res://assets/%s.json" % path))]
	return _more[path][1]


## Every sheet in use, for the warm-up.
static func warm() -> Array:
	return [tex] + _more.values().map(func(m: Array) -> Texture2D: return m[0])


func _init(d: Dictionary, sheet: Texture2D) -> void:
	pic = sheet
	fps = d.fps
	for f: Variant in d.frames:
		if f is Array:
			_src.append(Rect2(f[0], f[1], f[2], f[3]))
			_off.append(Vector2(f[4], f[5]))
			_flip_x.append(f[6] if f.size() > 6 else 1.0 - f[4] - f[2])
		else:
			_src.append(Rect2())
			_off.append(Vector2.ZERO)
			_flip_x.append(0.0)
	life = _src.size() / fps if fps > 0.0 else 0.0


## Picture i with its spot at `at`. rows: only its top rows, standing on the spot (a frog half under water), 0 = all of it.
func put(on: CanvasItem, at: Vector2, i: int, flip := false, tint := Color.WHITE, rows := 0) -> void:
	if i < 0 or i >= _src.size() or _src[i].size.x == 0.0:
		return
	var src := _src[i]
	var to := Rect2(at + _off[i], src.size)
	if flip:
		to.position.x = at.x + _flip_x[i]
	if rows > 0:
		src.size.y = rows
		to.size.y = rows
		to.position.y = at.y - rows
	if flip:
		to.size.x = -to.size.x        # Godot's way to draw a piece mirrored
	on.draw_texture_rect_region(pic, to, src, tint)


func size() -> int:
	return _src.size()


func rows(i: int) -> int:
	return int(_src[i].size.y)


## The animation at t seconds.
func play(on: CanvasItem, at: Vector2, t: float, flip := false, tint := Color.WHITE) -> void:
	put(on, at, int(t * fps), flip, tint)


## A plain coloured rectangle.
static func px(on: CanvasItem, x: float, y: float, w: float, h: float, c: Color) -> void:
	on.draw_texture_rect_region(tex, Rect2(x, y, w, h), DOT, c)


## JavaScript's Math.round, so pixels land where the web game puts them.
static func r(v: float) -> float:
	return floorf(v + 0.5)


static func rv(v: Vector2) -> Vector2:
	return (v + Vector2(0.5, 0.5)).floor()


static func see(c: Color, a: float) -> Color:
	return Color(c.r, c.g, c.b, a)
