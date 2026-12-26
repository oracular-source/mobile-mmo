class_name SeeingStone
extends RefCounted
## The wizard's Seeing Stone as a picture (assets/stone/stone.png, tools/godot_export_stone.py) and the one eye they all
## share: it glances to a side and back now and then, and blinks (js/area.js orbLook, orbLid); while the one over your head
## looks up, the others look your way (js/anim.js questEye). Looks only: never the rules' dice.
## Used by quest_line.gd, stone_window.gd, stone_eye.gd (over your head) and stone_stand.gd (the big one in Town 1).

enum Frame { REST, LIT, RAYS, RING }

const CELL := 15.0
const GAP := Vector2(2.0, 6.0)           # seconds between looks, each glance held, each step the pupil takes
const HOLD := Vector2(0.5, 1.2)
const STEP := 0.07
const BLINK := [[0.07, 3], [0.19, 2], [0.28, 3]]     # until when, and the lid: 1 squint, 2 shut, 3 half shut
const SQUINT := 0.9
const NEWS_S := 3.8                      # over your head: up at the stone in the corner, down at you, back and forth
const GAZE := [[0.3, 0], [0.9, 1], [1.4, 2], [2.0, 1], [2.5, 2], [3.0, 1], [3.2, 0]]   # until when: 0 ahead, 1 up, 2 down
const NEWS_BLINK := 3.2

static var _sheet: Texture2D
static var _news_at := -100.0
static var _t0 := 0.0                    # this glance: when its wait began, how long, which side first, how long each side
static var _gap := -1.0
static var _side := 1
static var _a := 0.0
static var _b := 0.0
static var _lid_at := -100.0
static var _lid_squint := false


static func now() -> float:
	return Time.get_ticks_msec() / 1000.0


static func sheet() -> Texture2D:
	if _sheet == null:
		_sheet = load("res://assets/stone/stone.png")
	return _sheet


static func cell(col: int, row: int) -> Rect2:
	return Rect2(col * CELL, row * CELL, CELL, CELL)


## The stone at rest, lit, lit with rays or with its light outline, the eye as it is now (eye(): a number to redraw on).
static func draw(on: CanvasItem, frame: Frame, at_eye: int, box: Rect2) -> void:
	on.draw_texture_rect_region(sheet(), box, cell(frame, at_eye))


## Its eye right now, as a row of the sheet.
static func eye() -> int:
	return (signi(look()) + 1) * 4 + lid()


## The wizard has news, or you handed something in: the eye pops up over your head.
static func news() -> void:
	_news_at = now()


static func news_t() -> float:
	return now() - _news_at


static func gaze() -> int:
	var t := news_t()
	for g: Array in GAZE:
		if t < g[0]:
			return g[1]
	return 0


## Where the pupil is: -2 to 2 (the small stone only shows the side).
static func look() -> int:
	if gaze() == 1:
		return 1
	var t := now() - _t0 - _gap
	if _gap < 0.0 or t >= _a + _b + STEP * 5.0:
		_t0 = now()
		_gap = randf_range(GAP.x, GAP.y)
		_side = 1 if randf() < 0.5 else -1
		_a = randf_range(HOLD.x, HOLD.y)
		_b = randf_range(HOLD.x, HOLD.y)
		return 0
	if t < 0.0:
		return 0
	for part: Array in [[1, STEP], [2, _a], [1, STEP], [0, STEP], [-1, STEP], [-2, _b], [-1, STEP]]:
		if t < part[1]:
			return part[0] * _side
		t -= part[1]
	return 0


static func lid() -> int:
	var t := now() - _lid_at
	if t >= (SQUINT if _lid_squint else 0.28):
		_lid_at = now() + randf_range(5.0, 11.0)
		_lid_squint = randf() < 0.2
		return 0
	return 0 if t < 0.0 else 1 if _lid_squint else blink(t)


static func blink(t: float) -> int:
	for b: Array in BLINK:
		if t < b[0]:
			return b[1]
	return 0


## The slow pulse while there is news (css stonepulse, 0.9 s).
static func pulse() -> Frame:
	var k := fposmod(now(), 0.9) / 0.9
	return Frame.REST if k < 0.22 or k >= 0.78 else Frame.RAYS if k >= 0.33 and k < 0.67 else Frame.LIT


## "Tap this", for the wizard's tour (css stonetap, 1 s).
static func tap_me() -> Frame:
	return Frame.LIT if fposmod(now(), 1.0) < 0.5 else Frame.RING
