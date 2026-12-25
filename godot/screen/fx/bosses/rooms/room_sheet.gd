class_name RoomSheet
extends RefCounted
## assets/rooms/rooms.png: chests, gates, the stairs out (tools/godot_export_rooms.py). Pixel 0,0 is white.

const DIR := "res://assets/rooms/"

static var tex: Texture2D
static var info: Dictionary = {}


static func load_it() -> void:
	if tex == null:
		tex = load(DIR + "rooms.png")
		info = JSON.parse_string(FileAccess.get_file_as_string(DIR + "rooms.json"))


## Picture `frame` of `name` with its spot at `at`.
static func put(on: CanvasItem, name: String, at: Vector2, frame := 0) -> void:
	var f: Variant = info.pics[name][frame]
	if f is Array:
		on.draw_texture_rect_region(tex, Rect2(at.x + f[4], at.y + f[5], f[2], f[3]), Rect2(f[0], f[1], f[2], f[3]))


static func frames(name: String) -> int:
	return (info.pics[name] as Array).size()


static func px(on: CanvasItem, x: float, y: float, w: float, h: float, c: Color) -> void:
	on.draw_texture_rect_region(tex, Rect2(x, y, w, h), Rect2(0, 0, 1, 1), c)
