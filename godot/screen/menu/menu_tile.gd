class_name MenuTile
extends UiTheme.TouchButton
## One of the Menu's big buttons (js/ui.js menuTile): its picture, its name, a small line under it. slim: a low row with the
## small words at the right (Group). due: pulses gold, something waits behind it.

const FONT := 28
const SMALL := 22
const PIC := 78.0                        # room for the picture (web 42 px)
const HIGH := 142.0
const SLIM := 82.0

var small := ""
var slim := false
var off := false                         # nothing behind it now
var _icon := ""
var _tint := Color.WHITE


func _init(label: String, icon := "", tint := Color.WHITE, sub := "") -> void:
	text = label
	small = sub
	slim = icon == ""
	_icon = icon
	_tint = tint
	size.y = SLIM if slim else HIGH


## The gold of something waiting, beating like the web's (css skpulse).
static func pulse() -> Color:
	return UiTheme.FRESH.darkened(0.25 - 0.25 * sin(Time.get_ticks_msec() / 190.0))


func _process(_d: float) -> void:
	if due and is_visible_in_tree():
		queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if off:
		accept_event()
	else:
		super(e)


func _draw() -> void:
	modulate.a = 0.45 if off else 1.0
	var font := get_theme_default_font()
	draw_style_box(UiTheme.box(UiTheme.BUTTON_DOWN if _down else UiTheme.BUTTON, pulse() if due else UiTheme.IRON), Rect2(Vector2.ZERO, size))
	var ink := UiTheme.FRESH if due else UiTheme.INK
	if slim:
		var y := (size.y + font.get_ascent(FONT) - font.get_descent(FONT)) / 2.0
		draw_string(font, Vector2(24, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, FONT, ink)
		draw_string(font, Vector2(size.x - 24 - UiTheme.text_width(self, small, SMALL), y), small, HORIZONTAL_ALIGNMENT_LEFT, -1, SMALL, UiTheme.DIM)
		return
	UiIcons.draw(self, _icon, _tint, Vector2(18 + PIC / 2.0, size.y / 2.0), PIC)
	var x := 110.0
	var w := size.x - x - 10.0
	var h1 := font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, w, FONT).y
	var h2 := minf(2.0, ceilf(font.get_string_size(small, HORIZONTAL_ALIGNMENT_LEFT, -1, SMALL).x / w)) * font.get_height(SMALL) if small != "" else 0.0
	var top := (size.y - h1 - h2) / 2.0
	draw_multiline_string(font, Vector2(x, top + font.get_ascent(FONT)), text, HORIZONTAL_ALIGNMENT_LEFT, w, FONT, 2, ink)
	if small != "":
		draw_multiline_string(font, Vector2(x, top + h1 + font.get_ascent(SMALL)), small, HORIZONTAL_ALIGNMENT_LEFT, w, SMALL, 2, UiTheme.DIM)
