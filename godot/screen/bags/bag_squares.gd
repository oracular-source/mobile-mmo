class_name BagSquares
extends TapArea
## Squares with things in them (js/ui.js itemCell, slotCell): what you wear, your bags, the bank. Drawn as one control: all boxes,
## then all pictures, then all numbers, so Godot can send each lot to the screen in one go. The edge is the rarity; item level top
## left, better / worse / the same top right, star bottom left, count or +N bottom right.

signal chosen(i: int)

const COLS := 6
const GAP := 9.4
const ICON := 66.0
const BADGE_W := 26.0
const BADGES := {&"up": ["..kkk..", ".kkgkk.", "kkgggkk", "kgggggk", "kkkkkkk"], &"down": ["kkkkkkk", "kgggggk", "kkgggkk", ".kkgkk.", "..kkk.."],
	&"same": ["kkkkkkk", "kgggggk", "kkkkkkk", "kgggggk", "kkkkkkk"]}      # js/ui.js BADGE
const BADGE_COLOR := {&"up": Color("#5fdf6f"), &"down": Color("#f0564a"), &"same": Color("#a19d93")}
const GLOW := Color("#f2eee4")

static var _badges: ImageTexture

var rects: Array[Rect2] = []
var names: Array[String] = []            # the worn slots' names, shown while empty
var items: Array[Dictionary] = []
var marks: Array[String] = []            # against what's worn: up, down, same or nothing
var stars: Dictionary = {}               # item kinds with a star
var picked := -1


func _init() -> void:
	tapped.connect(func(at: Vector2) -> void:
		for i in rects.size():
			if rects[i].grow(GAP / 2.0).has_point(at):
				chosen.emit(i)
				return)


## Six in a row from `at`; returns where the next thing below may go.
static func rows(into: Array[Rect2], n: int, at: Vector2, width: float, cell_h: float) -> float:
	var w := (width - GAP * (COLS - 1)) / COLS
	for i in n:
		@warning_ignore("integer_division")
		into.append(Rect2(at + Vector2(i % COLS * (w + GAP), i / COLS * (cell_h + GAP)), Vector2(w, cell_h)))
	return into[-1].end.y


static func draw_badge(on: Control, mark: StringName, center: Vector2) -> void:
	if not BADGES.has(mark):
		return
	if _badges == null:
		var im := Image.create_empty(24, 5, false, Image.FORMAT_RGBA8)
		for k in BADGES.size():
			var kind: StringName = BADGES.keys()[k]
			for y in 5:
				for x in 7:
					var c: String = BADGES[kind][y][x]
					if c != ".":
						im.set_pixel(k * 8 + x, y, Color("#0b0a0f") if c == "k" else BADGE_COLOR[kind])
		_badges = ImageTexture.create_from_image(im)
	var to := on.get_global_transform_with_canvas()
	var s := maxf(0.01, to.get_scale().x)
	var size_px := Vector2(7, 5) * maxf(1.0, floorf(BADGE_W * s / 7.0 + 0.01)) / s
	var at := to.affine_inverse() * (to * (center - size_px / 2.0)).round()
	on.draw_texture_rect_region(_badges, Rect2(at, size_px), Rect2(BADGES.keys().find(mark) * 8, 0, 7, 5))


func _draw() -> void:
	var font := get_theme_default_font()
	for i in items.size():
		var full := not items[i].is_empty()
		var it := UiTheme.item(items[i].id) if full else null
		var edge := UiTheme.IRON_DIM if not full else UiTheme.rarity_color(it.rarity if it else &"common")
		draw_rect(rects[i], edge)
		draw_rect(rects[i].grow(-2), UiTheme.WELL_FULL if full else UiTheme.WELL)
		if i == picked:
			draw_rect(rects[i].grow(-2), UiTheme.PICKED)
			draw_rect(rects[i].grow(-6), UiTheme.WELL_PICKED)
	var bare: Array[int] = []            # an item without a picture yet
	for i in items.size():
		if not items[i].is_empty() and not UiTheme.draw_icon(self, items[i].id, rects[i].get_center(), ICON):
			bare.append(i)
	for i in items.size():
		if not items[i].is_empty() and i < marks.size():
			draw_badge(self, StringName(marks[i]), Vector2(rects[i].end.x - 17, rects[i].position.y + 13))
	for i in items.size():
		var r := rects[i]
		if items[i].is_empty():
			if i < names.size():
				draw_string(font, r.position + Vector2(0, r.size.y / 2.0 + 6), names[i], HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 19, UiTheme.DIM)
			continue
		var n: int = items[i].get("n", 1)
		var e: int = items[i].get("e", 0)
		var lv: int = items[i].get("lv", 0)
		if lv > 0:
			UiTheme.draw_text(self, str(mini(lv, Gear.CAP)), r.position + Vector2(6, 21), UiTheme.SMALL, Color("#b9b4a8"))
		if n > 1 or e > 0:
			var text := str(n) if n > 1 else "+%d" % e
			var at := r.end - Vector2(UiTheme.text_width(self, text, UiTheme.BODY) + 7, 8)
			if n == 1 and e >= 3:          # the enchant's glow: faint at +3, strong at +5
				draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.BODY, 14, Color(GLOW, 0.6 if e >= 5 else 0.3))
			UiTheme.draw_text(self, text, at, UiTheme.BODY, UiTheme.INK)
		if stars.has(items[i].id) and lv > 0 or stars.has(items[i].id) and i < names.size():
			draw_star(self, Vector2(r.position.x + 15, r.end.y - 15), 9.0, UiTheme.INK, true)
	for i in bare:
		draw_multiline_string(font, rects[i].position + Vector2(5, 34), UiTheme.item_name(items[i].id),
			HORIZONTAL_ALIGNMENT_CENTER, rects[i].size.x - 10, 18, 3, UiTheme.INK)


## A star by hand: Godot's font has none. full = filled in.
static func draw_star(on: Control, c: Vector2, r: float, color: Color, full: bool) -> void:
	var pts := PackedVector2Array()
	for k in 10:
		pts.append(c + Vector2.UP.rotated(k * PI / 5.0) * (r if k % 2 == 0 else r * 0.45))
	if full:
		var back := PackedVector2Array()
		for q in pts:
			back.append(c + (q - c) * 1.45)
		on.draw_colored_polygon(back, Color.BLACK)
		on.draw_colored_polygon(pts, color)
	else:
		pts.append(pts[0])
		on.draw_polyline(pts, color, 2.0, true)
