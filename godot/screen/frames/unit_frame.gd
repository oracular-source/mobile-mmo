class_name UnitFrame
extends Control
## One of the two top frames (js/frames.js, css/game.css "Top frames, Grave-iron look"): portrait left, name with the level at its
## right end, thin health, mana and XP bars with small percents. Your target's has its badge, its cast bar and its trait line
## instead of the last two. Whoever owns it sets the numbers; it draws again only when one shows differently.

const SIZE := Vector2(345, 94)
const WELL := Rect2(11, 13, 68, 68)      # the portrait, inside its edge
const LEFT := 92.0                       # where name and bars start
const BAR_W := 180.0
const NAME := 24
const NAME_MIN := 19
const LEVEL := 20
const PCT := 19
const FILL := Color(0.067, 0.067, 0.082, 0.92)
const HP := [Color("#d24a40"), Color("#a82c26")]
const MP := [Color("#4f86e0"), Color("#2f5cb4")]
const CAST := [Color("#ee8a3a"), Color("#c4621e")]
const XP := Color("#c9a640")
const LOW := Color("#ff6b5b")
const BAR_BACK := Color("#09090c")

var title := ""
var level := 1
var tint := UiTheme.INK                  # the name's colour; the level's too on a target
var level_tint := UiTheme.DIM
var mob := &""                           # whose face; empty = yours (OwnFace lies on top)
var trait_line := ""
var new_loot := false                    # the bag on your portrait
var hp := 0.0
var mp := -1.0                           # below 0 = no such bar
var xp := -1.0
var warn_low := false
var face: OwnFace
var cast_name := ""
var _cast: Control                       # only a target's
var _cast_w := -1.0
var _drawn := []
var _name_px := NAME                     # a long name shrinks to fit
var _name_for := ""


func _init(own: bool) -> void:
	size = SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	if own:
		face = OwnFace.new()
		face.position = WELL.position
		face.size = WELL.size
		add_child(face)
		var over := Control.new()              # the bag mark lies over the face
		over.name = "Mark"
		over.mouse_filter = Control.MOUSE_FILTER_IGNORE
		over.draw.connect(_draw_bag.bind(over))
		add_child(over)
	else:
		_cast = Control.new()
		_cast.position = Vector2(LEFT, 58)
		_cast.size = Vector2(BAR_W, 26)
		_cast.visible = false
		_cast.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_cast.draw.connect(_draw_cast)
		add_child(_cast)


## Every frame: draws again only if something looks different.
func sync() -> void:
	var now := [title, level, tint, mob, trait_line if cast_name == "" else "", _px(hp), pct(hp), _px(mp), pct_down(mp), _px(xp)]
	if now != _drawn:
		_drawn = now
		if _name_for != title + str(level):
			_name_for = title + str(level)
			_fit_name()
		queue_redraw()


func set_loot(on: bool) -> void:
	if on != new_loot:
		new_loot = on
		(get_node(^"Mark") as Control).queue_redraw()


## What it is casting, 0 to 1; "" = nothing. As long as the health bar.
func set_cast(what: String, k: float) -> void:
	var w := roundf((BAR_W - 4.0) * clampf(k, 0.0, 1.0)) if what != "" else -1.0
	if what == cast_name and w == _cast_w:
		return
	cast_name = what
	_cast_w = w
	_cast.visible = what != ""
	_cast.queue_redraw()


static func pct(k: float) -> int:
	return maxi(0, ceili(100.0 * k - 0.0001))


static func pct_down(k: float) -> int:
	return maxi(0, floori(100.0 * k))


func _px(k: float) -> int:
	return roundi((BAR_W - 4.0) * clampf(k, 0.0, 1.0)) if k >= 0.0 else -1


func _right() -> float:
	return SIZE.x - 11.0


func _room() -> float:
	return _right() - UiTheme.text_width(self, "Lv %d" % level, LEVEL) - 8.0 - LEFT


func _fit_name() -> void:
	_name_px = NAME
	while _name_px > NAME_MIN and UiTheme.text_width(self, title, _name_px) > _room():
		_name_px -= 1


func _draw() -> void:
	draw_style_box(UiTheme.box(FILL, UiTheme.IRON, 4), Rect2(Vector2.ZERO, SIZE))
	draw_rect(Rect2(Vector2.ZERO, SIZE).grow(-5.0), UiTheme.IRON_INNER, false, 2.0)
	draw_rect(WELL.grow(2.0), Color("#3e3e45"))
	draw_rect(WELL, Color("#16161b"))
	if mob != &"":
		Portraits.draw_mob(self, mob, WELL)
		var b := Portraits.badge(mob)
		if b != "":
			Portraits.draw_badge(self, b, Vector2(6, 6), 25.0)
	var font := get_theme_default_font()
	_words(font, title, Vector2(LEFT, 29), _name_px, tint, _room())
	var lv := "Lv %d" % level
	_words(font, lv, Vector2(_right() - UiTheme.text_width(self, lv, LEVEL), 29), LEVEL, level_tint)
	_bar(39.0, 15.0, _px(hp), HP)
	_percent(font, "%d%%" % pct(hp), 53.0, LOW if warn_low and pct(hp) < 35 else Color("#f0e6dc"))
	if mp >= 0.0:
		_bar(62.0, 9.0, _px(mp), MP)
		_percent(font, "%d%%" % pct_down(mp), 73.0, Color("#c6d8f6"))
	if xp >= 0.0:
		draw_rect(Rect2(LEFT, 77, BAR_W, 4), BAR_BACK)
		draw_rect(Rect2(LEFT, 77, BAR_W * clampf(xp, 0.0, 1.0), 4), XP)
	if trait_line != "" and cast_name == "":
		_words(font, trait_line, Vector2(LEFT, 77), PCT, UiTheme.DIM)


func _words(font: Font, text: String, at: Vector2, px: int, col: Color, room := -1.0) -> void:
	draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, room, px, 3, Color(0, 0, 0, 0.8))
	draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, room, px, col)


func _percent(font: Font, text: String, y: float, col: Color) -> void:
	_words(font, text, Vector2(SIZE.x - 9.0 - UiTheme.text_width(self, text, PCT), y), PCT, col)


func _bar(y: float, h: float, w: int, cols: Array) -> void:
	draw_rect(Rect2(LEFT, y, BAR_W, h), UiTheme.IRON_DIM)
	draw_rect(Rect2(LEFT + 2, y + 2, BAR_W - 4, h - 4), BAR_BACK)
	shade(self, Rect2(LEFT + 2, y + 2, w, h - 4), cols)


## A bar's fill: lighter at the top.
static func shade(on: Control, r: Rect2, cols: Array) -> void:
	if r.size.x >= 1.0:
		on.draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]),
			PackedColorArray([cols[0], cols[0], cols[1], cols[1]]))


func _draw_cast() -> void:
	var r := Rect2(Vector2.ZERO, _cast.size)
	_cast.draw_rect(r, UiTheme.IRON_DIM)
	_cast.draw_rect(r.grow(-2.0), BAR_BACK)
	shade(_cast, Rect2(2, 2, _cast_w, r.size.y - 4.0), CAST)
	var fs := PCT
	while fs > 12 and UiTheme.text_width(self, cast_name, fs) > r.size.x - 10.0:
		fs -= 1
	UiTheme.draw_text(_cast, cast_name, Vector2((r.size.x - UiTheme.text_width(self, cast_name, fs)) / 2.0, 13.0 + fs * 0.36), fs, Color.WHITE)


## The small bag on your portrait while something new waits in your bags.
func _draw_bag(on: Control) -> void:
	if new_loot:
		var r := Rect2(60, 62, 21, 21)
		on.draw_style_box(UiTheme.box(Color("#b08a52"), Color("#0b0a0f")), r)
		on.draw_rect(Rect2(r.position + Vector2(2, 2), Vector2(17, 4)), Color("#6e5230"))
