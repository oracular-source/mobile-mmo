extends Control
## A plain bar with a label on it (health, XP, the target's health). Its owner sets the numbers; it only draws them.

var frac := 1.0
var color := Color("#c0392b")
var text := ""


func set_bar(f: float, c: Color, t: String) -> void:
	if f == frac and c == color and t == text:
		return
	frac = clampf(f, 0.0, 1.0)
	color = c
	text = t
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, 0.75))
	draw_rect(Rect2(Vector2(2, 2), Vector2((size.x - 4) * frac, size.y - 4)), color)
	draw_rect(Rect2(Vector2.ZERO, size), Color("#5a5e66"), false, 2.0)
	if text != "":
		var font := get_theme_default_font()
		var fs := int(size.y * 0.72)
		var w := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var at := Vector2((size.x - w) / 2, size.y * 0.5 + fs * 0.36)
		draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 4, Color.BLACK)
		draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color.WHITE)
