class_name BarPaint
extends RefCounted
## How the buttons under your thumbs are drawn: plates from plain rectangles and all letters in one go, so the whole bar is a
## handful of draw calls (a style box each would be one apiece). Colours: css/spellpad.css, css/corner.css.

const FACE := Color(0.067, 0.067, 0.082, 0.92)
const FACE_DOWN := Color("#35322e")
const RIM := Color("#45454c")
const RIM_MAIN := Color("#66666e")
const RIM_DOWN := Color("#a8a296")
const RIM_LIT := Color("#c9a640")
const INNER := Color("#24242a")
const TOP_LINE := Color("#34343b")
const GOLD := Color("#ffd27a")
const DIM_INK := Color("#8d8a83")
const MANA := Color("#a9c8f8")
const NO_MANA := Color("#ff6b5b")
const EDGE := 4.0
const CUT := 2.0                     # the corners' small cut, instead of a round one


## Four sides of a frame, corners cut.
static func frame(on: CanvasItem, r: Rect2, c: Color, e := EDGE, cut := CUT) -> void:
	on.draw_rect(Rect2(r.position.x + cut, r.position.y, r.size.x - cut * 2.0, e), c)
	on.draw_rect(Rect2(r.position.x + cut, r.end.y - e, r.size.x - cut * 2.0, e), c)
	on.draw_rect(Rect2(r.position.x, r.position.y + cut, e, r.size.y - cut * 2.0), c)
	on.draw_rect(Rect2(r.end.x - e, r.position.y + cut, e, r.size.y - cut * 2.0), c)


## An iron plate: soft shadow, near-black face, rim, the thin lighter line along the inner top.
static func plate(on: CanvasItem, r: Rect2, rim: Color, face := FACE, alpha := 1.0) -> void:
	on.draw_rect(Rect2(r.position + Vector2(-1, 2), r.size + Vector2(2, 3)), Color(0, 0, 0, 0.3 * alpha))
	on.draw_rect(r.grow(-CUT), Color(face, face.a * alpha))
	frame(on, r.grow(-EDGE), Color(INNER, alpha), 2.0, 0.0)
	on.draw_rect(Rect2(r.position + Vector2(EDGE, EDGE), Vector2(r.size.x - EDGE * 2.0, 3.0)), Color(TOP_LINE, alpha))
	frame(on, r, Color(rim, alpha))


## Gold dashes round a box, `run` page px along (they march while a spell waits its turn).
static func dashes(on: CanvasItem, r: Rect2, run: float, c := GOLD, wide := 3.0) -> void:
	const DASH := 13.0
	const STEP := 22.0
	var sides := [r.size.x, r.size.y, r.size.x, r.size.y]
	var way := [Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT, Vector2.UP]
	var from := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	var gone := -run
	for i in 4:
		var d := -fposmod(-gone, STEP)
		if d + DASH <= 0.0:
			d += STEP
		while d < sides[i]:
			var a: Vector2 = from[i] + way[i] * maxf(0.0, d)
			var b: Vector2 = from[i] + way[i] * minf(sides[i], d + DASH)
			on.draw_rect(Rect2(a, Vector2.ZERO).expand(b).grow(wide / 2.0), c)
			d += STEP
		gone += sides[i]


## A round button of the pad.
static func disc(on: CanvasItem, b: BarButton, rim: Color, face: Color, alpha := 1.0) -> void:
	var c := b.box.get_center()
	var r := b.box.size.x / 2.0
	on.draw_circle(c, r + 2.0, Color(0, 0, 0, 0.8 * alpha), true, -1.0, true)
	on.draw_circle(c, r, Color(rim, alpha), true, -1.0, true)
	on.draw_circle(c, r - 3.0, Color(face, alpha), true, -1.0, true)


## The cooldown shade: it drains down, `h` page px of it left.
static func shade(on: CanvasItem, b: BarButton) -> void:
	if b.shade <= 0:
		return
	if not b.round_one:
		var r := b.box.grow(-EDGE)
		on.draw_rect(Rect2(r.position.x, r.end.y - b.shade, r.size.x, b.shade), Color(0, 0, 0, 0.45))
		return
	var rad := b.box.size.x / 2.0
	var a := asin(clampf((rad - b.shade) / rad, -1.0, 1.0))      # where the shade's top line meets the rim
	var pts := PackedVector2Array()
	for i in 17:
		var t := lerpf(a, PI - a, i / 16.0)
		pts.append(b.box.get_center() + Vector2(cos(t), sin(t)) * rad)
	if a < PI / 2.0 - 0.05:
		on.draw_colored_polygon(pts, Color(0, 0, 0, 0.6))


## Letters to be drawn together: first every dark edge, then every word, so the font's pictures change only a few times.
class Words:
	var _font: Font
	var _all: Array[Array] = []

	func _init(font: Font) -> void:
		_font = font

	## Written round a middle; `room` = it shrinks to fit. right: `at` is its right end instead.
	func put(t: String, at: Vector2, size: int, c: Color, room := INF, right := false) -> void:
		var w := _font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
		while w > room and size > 13:
			size -= 1
			w = _font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
		var y := at.y + (_font.get_ascent(size) - _font.get_descent(size)) / 2.0
		_all.append([t, Vector2(roundf(at.x - (w if right else w / 2.0)), roundf(y)), size, c])

	func draw(on: CanvasItem) -> void:
		for w in _all:
			on.draw_string_outline(_font, w[1], w[0], HORIZONTAL_ALIGNMENT_LEFT, -1, w[2], 4, Color(0, 0, 0, (w[3] as Color).a))
		for w in _all:
			on.draw_string(_font, w[1], w[0], HORIZONTAL_ALIGNMENT_LEFT, -1, w[2], w[3])
