class_name BladeSet
extends RefCounted
## What of a player's move lands on the enemy (blade, shield edge or fists), alone: drawn again over an enemy standing in front
## of him, so the hit shows (js/render.js p8Blades). assets/<class>/blades.png and .json, tools/godot_export_fx.py.

static var _cache := {}

var tex: Texture2D
var _pics: Array[Rect2] = []
var _moves := {}


## null when the class has no export yet.
static func of(cls: StringName) -> BladeSet:
	if not _cache.has(cls):
		var path := "res://assets/%s/blades.json" % cls
		_cache[cls] = BladeSet.new(path) if FileAccess.file_exists(path) else null
	return _cache[cls]


static func warm() -> Array[Texture2D]:
	var out: Array[Texture2D] = []
	for b: BladeSet in _cache.values():
		if b:
			out.append(b.tex)
	return out


func _init(path: String) -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	tex = load(path.get_basename() + ".png")
	for r: Array in d.pics:
		_pics.append(Rect2(r[0], r[1], r[2], r[3]))
	_moves = d.moves


## A move with these in his hands ("" = empty): [direction][beat] -> [picture, x, y] or -1. Empty if it has none.
func move(clip: String, weapon: String, offhand: String) -> Array:
	var m: Dictionary = _moves.get(clip, {})
	if offhand != "" and m.has("o:" + offhand):
		return m["o:" + offhand]
	return m.get("w:" + weapon, m.get(weapon + "|" + offhand, []))


func draw(on: CanvasItem, at: Vector2, pic: Array) -> void:
	var r := _pics[int(pic[0])]
	on.draw_texture_rect_region(tex, Rect2(at + Vector2(pic[1], pic[2]), r.size), r)
