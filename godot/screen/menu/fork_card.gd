class_name ForkCard
extends UiTheme.TouchButton
## One side of a skill choice (css .fork): its name, what it does, "details". On = the one you took.

signal details

const NAME := 26
const BODY_SIZE := 22
const PAD_X := 18.0
const DETAILS := Vector2(108, 48)

var on := false
var _words := ""


func _init(o: ForkOptionDef, taken: bool, locked: bool, width: float) -> void:
	text = o.display_name
	_words = o.description
	on = taken
	modulate.a = 0.45 if locked else 1.0
	var h := ThemeDB.fallback_font.get_multiline_string_size(_words, HORIZONTAL_ALIGNMENT_LEFT, width - PAD_X * 2.0, BODY_SIZE).y
	size = Vector2(width, 14.0 + 38.0 + h + 12.0 + DETAILS.y + 16.0)
	var b := UiTheme.TouchButton.new()
	b.text = "details"
	b.font_size = 21
	b.size = DETAILS
	b.position = Vector2(PAD_X, 14.0 + 38.0 + h + 12.0)
	b.pressed.connect(details.emit)
	add_child(b)


func _draw() -> void:
	var font := get_theme_default_font()
	draw_style_box(UiTheme.box(Color("#303037") if on else UiTheme.BUTTON_DOWN if _down else UiTheme.WELL_FULL, UiTheme.BONE if on else UiTheme.IRON_DIM),
		Rect2(Vector2.ZERO, size))
	draw_string(font, Vector2(PAD_X, 14.0 + font.get_ascent(NAME)), text, HORIZONTAL_ALIGNMENT_LEFT, size.x - PAD_X * 2.0, NAME, Color.WHITE if on else UiTheme.INK)
	draw_multiline_string(font, Vector2(PAD_X, 52.0 + font.get_ascent(BODY_SIZE)), _words, HORIZONTAL_ALIGNMENT_LEFT, size.x - PAD_X * 2.0, BODY_SIZE, -1,
		UiTheme.INK if on else UiTheme.DIM)
