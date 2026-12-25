class_name KingPics
extends RefCounted
## The Skeleton King's sheet beyond his ordinary pictures (assets/boss1/king_moves.*, tools/godot_export_king.py), loaded once
## and shared by him and his bats. Pictures by name; each knows where its top-left goes from the pixel his feet stand on.

const DIR := "res://assets/boss1/"
const CYCLE := ["up", "mid", "flat", "down", "flat", "mid"]    # a wing beat (king8.js K8_CYCLE)
const FLAP := 0.06
const EYE := Color("#d8b8ff")

static var tex: Texture2D
static var info := {}
static var ends := {}             # move -> seconds in at which each of its pictures ends
static var _made := {}


static func ready() -> void:
	if tex:
		return
	tex = load(DIR + "king_moves.png")
	info = JSON.parse_string(FileAccess.get_file_as_string(DIR + "king_moves.json"))
	for mv: String in info.ms:
		var t := 0.0
		var e := PackedFloat32Array()
		for s: float in info.ms[mv]:
			t += s
			e.append(t)
		ends[mv] = e


## Which picture of a move is on, t seconds in; the last one holds (boss8.js b8At).
static func at(mv: String, t: float) -> int:
	var e: PackedFloat32Array = ends[mv]
	for i in e.size():
		if t < e[i]:
			return i
	return e.size() - 1


## The same, round and round.
static func loop(mv: String, t: float) -> int:
	return at(mv, fmod(t, ends[mv][-1]))


static func spot(table: String, d: String) -> Vector2:
	var p: Array = info[table][d]
	return Vector2(p[0], p[1])


## A picture as a texture of its own, for a Sprite2D. Its anchor (ActorView._show) is anchor(n).
static func piece(n: String) -> AtlasTexture:
	if not _made.has(n):
		var r: Array = info.rects[n]
		var a := AtlasTexture.new()
		a.atlas = tex
		a.region = Rect2(r[0], r[1], r[2], r[3])
		_made[n] = a
	return _made[n]


static func anchor(n: String) -> Vector2:
	var r: Array = info.rects[n]
	return -Vector2(r[4], r[5])


## Straight into one of the shared layers.
static func put(on: CanvasItem, n: String, feet: Vector2, alpha := 1.0) -> void:
	var r: Array = info.rects[n]
	on.draw_texture_rect_region(tex, Rect2(feet + Vector2(r[4], r[5]), Vector2(r[2], r[3])), Rect2(r[0], r[1], r[2], r[3]), Color(1, 1, 1, alpha))


static func px(on: CanvasItem, x: float, y: float, w: float, h: float, c: Color) -> void:
	on.draw_texture_rect_region(tex, Rect2(x, y, w, h), Rect2(0, 0, 1, 1), c)


static func flap(t: float, i := 0) -> String:
	return "bat_" + CYCLE[posmod(int(t / FLAP) + i, 6)]


static func eyes(on: CanvasItem, at_skull: Vector2) -> void:
	for e: Array in info.eyes:
		px(on, at_skull.x + e[0], at_skull.y + e[1], 1, 1, EYE)
