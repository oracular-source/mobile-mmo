class_name DarkLights
extends Node2D
## Lights that move (js/render.js `zl`, lightStamp): a rare monster's soft cold light, a lantern carried by a boss, a wisp.
## Each cuts a hole in the baked darkness (dark_lights.gdshader on the darkness picture) and adds a little colour. The shader
## is only put on while such a light is near, so the rest of the time the darkness costs what it always did.

const MAX := 14                   # Brother Iris's sanctum: 8 candles, 2 fires, a shot, his wisps (same number in the shader)
const SHADER := preload("res://screen/fx/dark_lights.gdshader")
const WARM := Color(1.0, 150.0 / 255.0, 60.0 / 255.0)
const COOL := Color(170.0 / 255.0, 200.0 / 255.0, 215.0 / 255.0)

static var _stamp: ImageTexture

var dark: Sprite2D                # the area's darkness picture
var _mat := ShaderMaterial.new()
var _at := PackedVector4Array()   # x, y, radius
var _tint := PackedColorArray()
var _n := 0
var _was := 0


func _init() -> void:
	_mat.shader = SHADER
	_at.resize(MAX)
	_tint.resize(MAX)
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	material = add
	if _stamp == null:            # strength falls off with the square, a little flattened, like lightStamp
		var im := Image.create_empty(64, 64, false, Image.FORMAT_RGBA8)
		for y in 64:
			for x in 64:
				var v := maxf(0.0, 1.0 - Vector2(x - 31.5, (y - 31.5) * 1.15).length() / 32.0)
				im.set_pixel(x, y, Color(1, 1, 1, v * v))
		_stamp = ImageTexture.create_from_image(im)


func new_area(sheet: Sprite2D, darkness: float) -> void:
	if is_instance_valid(dark):
		dark.material = null
	dark = sheet
	_mat.set_shader_parameter("night", maxf(0.01, darkness))
	_was = 0


func begin() -> void:
	_n = 0


## warm, cool: how much of each colour it adds, 0-255 (the web game's w and c).
func add(at: Vector2, radius: float, warm: float, cool: float) -> void:
	if _n >= MAX:
		return
	at = FxSheet.rv(at)
	_at[_n] = Vector4(at.x, at.y, radius, 0.0)
	_tint[_n] = FxSheet.see(WARM, warm / 255.0) if warm > 0.0 else FxSheet.see(COOL, cool / 255.0)
	_n += 1


func finish() -> void:
	if _n == 0 and _was == 0 or not is_instance_valid(dark):
		return
	_was = _n
	visible = _n > 0
	dark.material = _mat if _n > 0 else null
	if _n > 0:
		_mat.set_shader_parameter("lights", _at)
		_mat.set_shader_parameter("count", _n)
		queue_redraw()


func _draw() -> void:
	for i in _n:
		var r := _at[i].z
		draw_texture_rect(_stamp, Rect2(_at[i].x - r, _at[i].y - r, r * 2.0, r * 2.0), false, _tint[i])


## Something to show once at load, so the phone has the shader ready (warmup.gd).
func warm(on: CanvasItem) -> void:
	on.material = _mat
