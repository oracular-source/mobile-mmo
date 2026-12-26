class_name AreaMap
extends Control
## One area drawn as a map: its flat ground picture (assets/map/<area>.png) with what you haven't seen left dark. The minimap
## and the map window each hold one and just move and size it.

const DIR := "res://assets/map/%s.png"
const FOG := Color("#0b0b0e")

var area := ""
var _tex: Texture2D
var _seen: ImageTexture
var _tiles := Vector2i.ZERO


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var m := ShaderMaterial.new()
	m.shader = preload("res://screen/map/area_map.gdshader")
	material = m


## Shows this area as this player knows it. Cheap when it's the same area: only the fog is handed over again.
func show_area(id: String, p: PlayerModel) -> void:
	var d := Places.of(id)
	if d.is_empty():
		area = ""
		_tex = null
		queue_redraw()
		return
	var img := Image.create_from_data(int(d.w), int(d.h), false, Image.FORMAT_L8, Explored.tiles(p, id))
	if id == area:
		_seen.update(img)
		return
	area = id
	_tiles = Vector2i(int(d.w), int(d.h))
	_tex = load(DIR % id)
	_seen = ImageTexture.create_from_image(img)
	(material as ShaderMaterial).set_shader_parameter(&"seen", _seen)
	queue_redraw()


func tiles() -> Vector2:
	return Vector2(_tiles)


## Page px a tile.
func set_scale_px(s: float) -> void:
	var to := Vector2(_tiles) * s
	if size != to:
		size = to
		queue_redraw()


func _draw() -> void:
	if _tex:
		draw_texture_rect(_tex, Rect2(Vector2.ZERO, size), false)
