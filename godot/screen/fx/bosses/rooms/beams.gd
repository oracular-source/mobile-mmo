class_name RoomBeams
extends RoomPart
## Daylight falling through the cracked vault (js/world.js drawGlows, A.shafts2): one ready picture a beam, breathing a little, a few
## specks of dust sinking in it. Drawn after the darkness and the flames, lightened the way screen/area_glow.gd does it.

const DUST := Color("#e6eef6")

var _on := Node2D.new()
var _pic: Texture2D
var _b: Dictionary


func begin() -> void:
	_b = info.beams
	_pic = load("res://assets/%s/beams.png" % home.world.area_id)
	var pre := CanvasItemMaterial.new()
	pre.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	_on.material = pre
	_on.draw.connect(_draw_all)
	keep(_on, home.world, home.world.flames.get_index() + 1)


func warm(on: Node2D) -> void:
	warm_bit(on, _pic, _on.material)


func tick(_dt: float) -> void:
	_on.visible = false
	for s: Array in _b.at:
		_on.visible = _on.visible or home.view.intersects(_box(s))
	if _on.visible:
		_on.queue_redraw()


func _box(s: Array) -> Rect2:
	return Rect2(s[0] - _b.land[0] + origin.x, s[1] - _b.land[1] + origin.y, _b.size[0], _b.size[1])


func _draw_all() -> void:
	var white := Rect2(0, _b.size[1], 1, 1)
	for s: Array in _b.at:
		var k := 0.93 + 0.07 * sin(home.time * 0.7 + s[3])
		_on.draw_texture_rect_region(_pic, _box(s), Rect2(s[2] * _b.size[0], 0, _b.size[0], _b.size[1]), Color(k, k, k, k))
		for i in 8:
			var p := fposmod(home.time * 0.035 + i / 8.0 + s[3], 1.0)
			var h: float = (1.0 - p) * _b.land[1] * 0.8
			var a := 0.7 * sin(p * PI) * (0.6 + 0.4 * sin(home.time * 1.6 + i * 1.7))
			var at := Vector2(s[0] - h * _b.slant + (i * 5) % 11 - 6 + sin(home.time * 0.5 + i * 2) * 2.0, s[1] - h) + origin
			_on.draw_texture_rect_region(_pic, Rect2(FxSheet.rv(at), Vector2.ONE), white, AreaGlow._screen(DUST, a))
