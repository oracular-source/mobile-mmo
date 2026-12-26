class_name AreaWater
extends Node2D
## The water that always moves outdoors and in the rat tunnel (js/water2.js w2Draw): the creek's current running downstream, shores
## creeping, ripples and rings in still water. See-through pictures laid over the painted water, a loop each, all on one sheet of
## numbers with a small palette (assets/<area>/water_loops.png + .json, tools/godot_export_water.py), so it is one draw call.
## Only the pieces in view are drawn, and only again when a picture turns or the view has moved on. A child of the ground picture:
## over it, under everything else. Dungeon 1's water is fx/bosses/rooms/water.gd.

const SHADER := preload("res://screen/area_water.gdshader")
const PAD := 48.0                    # px round the view that are drawn along, so walking rarely asks for a new drawing
const NUMS := 7                      # numbers a piece in the lists below


## One loop: its pictures all turn together.
class Loop:
	var frames := 1
	var step := 0.1
	var pieces := PackedInt32Array() # x, y on the ground, w, h, x, y on the sheet, pictures in a row; again and again
	var now := -1


static var clock := -1.0             # a check can hold the loops at a moment (seconds); -1 = they run

var _sheet: Texture2D
var _loops: Array[Loop] = []
var _seen := Rect2()                 # what the last drawing covers
var _warm := true


## The water of the area whose pictures lie in `dir`, on its ground picture. Nothing where no water moves.
static func lay(ground: Node2D, dir: String) -> void:
	if not ResourceLoader.exists(dir + "water_loops.png"):
		return
	var w := AreaWater.new()
	w._setup(load(dir + "water_loops.png"), JSON.parse_string(FileAccess.get_file_as_string(dir + "water_loops.json")))
	ground.add_child(w)


func _setup(sheet: Texture2D, info: Dictionary) -> void:
	_sheet = sheet
	for l: Dictionary in info.loops:
		var o := Loop.new()
		o.frames = l.frames
		o.step = l.step
		for p: Array in l.pieces:
			for v: float in p:
				o.pieces.append(int(v))
		_loops.append(o)
	var im := Image.create_empty(256, 1, false, Image.FORMAT_RGBA8)      # number 0 = nothing
	for i: int in info.palette.size():
		var c: Array = info.palette[i]
		im.set_pixel(i + 1, 0, Color8(int(c[0]), int(c[1]), int(c[2]), int(c[3])))
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	mat.set_shader_parameter("palette", ImageTexture.create_from_image(im))
	material = mat


func _process(_d: float) -> void:
	var t := clock if clock >= 0.0 else Time.get_ticks_msec() / 1000.0
	var turned := false
	for l in _loops:
		var f := int(t / l.step) % l.frames
		turned = turned or f != l.now
		l.now = f
	var view := get_viewport().canvas_transform.affine_inverse() * get_viewport_rect()
	if not _seen.encloses(view):
		_seen = view.grow(PAD)
		visible = _warm or _any()
		turned = true
	if turned and visible:
		queue_redraw()


func _any() -> bool:
	for l in _loops:
		for i in range(0, l.pieces.size(), NUMS):
			if _seen.intersects(Rect2(l.pieces[i], l.pieces[i + 1], l.pieces[i + 2], l.pieces[i + 3])):
				return true
	return false


func _draw() -> void:
	if _warm:                        # behind the black veil: sheet and shader once, wherever he stands, so nothing stops the phone later
		_warm = false
		_seen = Rect2()
		draw_texture_rect_region(_sheet, Rect2(get_viewport().canvas_transform.affine_inverse() * (get_viewport_rect().size / 2.0), Vector2.ONE), Rect2(0, 0, 1, 1))
	for l in _loops:
		var p := l.pieces
		for i in range(0, p.size(), NUMS):
			var at := Rect2(p[i], p[i + 1], p[i + 2], p[i + 3])
			if _seen.intersects(at):
				@warning_ignore("integer_division")
				draw_texture_rect_region(_sheet, at, Rect2(p[i + 4] + l.now % p[i + 6] * p[i + 2], p[i + 5] + l.now / p[i + 6] * p[i + 3], p[i + 2], p[i + 3]))
