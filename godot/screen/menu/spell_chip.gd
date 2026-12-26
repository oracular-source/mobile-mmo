class_name SpellChip
extends DragTap
## One learned spell in the Menu's list (js/ui.js chipHTML): picture, name, one line about it. Picked: gold, with Details.

signal details

const NAME := 26
const SMALL := 21
const PIC := 52.0
const TEXT_X := 74.0
const LOW := 86.0

var ability: AbilityDef
var picked := false
var _name := ""
var _line := ""


func _init(a: AbilityDef, choice: String, mana: float, on: bool, width: float) -> void:
	ability = a
	picked = on
	_name = a.display_name + (": " + choice if choice != "" else "")
	_line = "%s · %s · %s" % [a.tag, "%d mana" % int(mana) if mana > 0.0 else "no cost",
		String.num(a.cast_time, 2).trim_suffix(".0") + "s cast" if a.cast_time > 0.0 else "instant"]
	var font := ThemeDB.fallback_font
	var h := font.get_multiline_string_size(_name, HORIZONTAL_ALIGNMENT_LEFT, _wide(width), NAME).y
	if not on:
		h += font.get_multiline_string_size(_line, HORIZONTAL_ALIGNMENT_LEFT, _wide(width), SMALL).y
	size = Vector2(width, maxf(LOW, h + 14.0))
	if on:
		var b := UiTheme.TouchButton.new()
		b.text = "Details"
		b.size = Vector2(112, 68)
		b.position = Vector2(width - 112 - 12, (size.y - 68) / 2.0)
		b.pressed.connect(details.emit)
		add_child(b)


func _wide(width: float) -> float:
	return width - TEXT_X - (136.0 if picked else 12.0)


func _draw() -> void:
	var font := get_theme_default_font()
	draw_style_box(UiTheme.box(Color("#2c2820") if picked else UiTheme.BUTTON_DOWN if pressed_now() else UiTheme.WELL_FULL,
		UiTheme.FRESH if picked else UiTheme.IRON_DIM), Rect2(Vector2.ZERO, size))
	spell_pic(self, ability, Vector2(12 + PIC / 2.0, size.y / 2.0), PIC)
	var w := _wide(size.x)
	var h1 := font.get_multiline_string_size(_name, HORIZONTAL_ALIGNMENT_LEFT, w, NAME).y
	var h2 := 0.0 if picked else font.get_multiline_string_size(_line, HORIZONTAL_ALIGNMENT_LEFT, w, SMALL).y
	var y := (size.y - h1 - h2) / 2.0
	draw_multiline_string(font, Vector2(TEXT_X, y + font.get_ascent(NAME)), _name, HORIZONTAL_ALIGNMENT_LEFT, w, NAME, -1, Color.WHITE)
	if not picked:
		draw_multiline_string(font, Vector2(TEXT_X, y + h1 + font.get_ascent(SMALL)), _line, HORIZONTAL_ALIGNMENT_LEFT, w, SMALL, -1, UiTheme.DIM)


## A spell's picture in its own colour; one without a picture gets a plain chip of the colour, as in the web game.
static func spell_pic(on: Control, a: AbilityDef, center: Vector2, room: float) -> void:
	if not UiIcons.draw(on, a.icon, a.color, center, room):
		on.draw_rect(Rect2(center - Vector2(11, 11), Vector2(22, 22)), a.color)
