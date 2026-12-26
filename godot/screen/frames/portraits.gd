class_name Portraits
extends RefCounted
## The faces in the two top frames: monsters cut from their pictures as the web game does it, with their badge (star = named or
## rare, skull = a boss), and where each class's own face is cut (assets/ui/portraits.*, tools/godot_export_portraits.py).

const PATH := "res://assets/ui/portraits"

static var _d := {}
static var _sheet: Texture2D


static func data() -> Dictionary:
	if _d.is_empty():
		_sheet = load(PATH + ".png")
		_d = JSON.parse_string(FileAccess.get_file_as_string(PATH + ".json"))
	return _d


## "star", "skull" or "".
static func badge(type: StringName) -> String:
	return data().mobs.get(String(type), {}).get("badge", "")


static func draw_mob(on: Control, type: StringName, well: Rect2) -> void:
	var m: Dictionary = data().mobs.get(String(type), {})
	if not m.is_empty():
		draw_cut(on, _sheet, Rect2(m.at[0], m.at[1], m.at[2], m.at[2]), Rect2(m.at[0], m.at[1], m.at[2], m.at[2]), well)


static func draw_badge(on: Control, what: String, at: Vector2, room: float) -> void:
	var b: Array = data().badges[what]
	var s := maxf(0.01, on.get_global_transform_with_canvas().get_scale().x)
	var side: float = roundf(room * s / b[2]) * b[2] / s
	on.draw_texture_rect_region(_sheet, Rect2(at, Vector2(side, side)), Rect2(b[0], b[1], b[2], b[2]))


## Draws the square `cut` of a sheet so it fills `well`, a whole number of screen pixels per picture pixel, whatever sticks out
## left off. have: the part of the sheet that belongs to this picture (a cut may reach past it into nothing).
static func draw_cut(on: Control, tex: Texture2D, cut: Rect2, have: Rect2, well: Rect2) -> void:
	var to := on.get_global_transform_with_canvas()
	var s := maxf(0.01, to.get_scale().x)
	var px := maxf(1.0, roundf(well.size.x * s / cut.size.x)) / s           # page px per picture pixel
	var from := to.affine_inverse() * (to * (well.get_center() - cut.size * px / 2.0)).round()
	var seen := Rect2(cut.position + (well.position - from) / px, well.size / px).intersection(have).intersection(cut)
	if seen.has_area():
		on.draw_texture_rect_region(tex, Rect2(from + (seen.position - cut.position) * px, seen.size * px), seen)
