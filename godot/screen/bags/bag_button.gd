class_name BagButton
extends UiTheme.TouchButton
## The button that opens the bags while the HUD has no portrait to tap (`hud.frames`): the web game's little pouch, with a dot when
## something new is inside. Goes when the portraits are in.

var fresh := false:
	set(v):
		fresh = v
		queue_redraw()
var full := false:
	set(v):
		if v != full:
			full = v
			queue_redraw()


func _draw() -> void:
	super()
	var pouch := StyleBoxFlat.new()
	pouch.bg_color = Color("#b08a52")
	pouch.border_color = Color("#0b0a0f")
	pouch.set_border_width_all(3)
	pouch.corner_radius_top_left = 9
	pouch.corner_radius_top_right = 9
	pouch.corner_radius_bottom_left = 15
	pouch.corner_radius_bottom_right = 15
	var r := Rect2(size.x / 2.0 - 19, 13, 38, 38)
	draw_style_box(pouch, r)
	draw_rect(Rect2(r.position + Vector2(5, 5), Vector2(28, 7)), Color("#6e5230"))
	var word := "Full" if full else "Bags"
	var w := UiTheme.text_width(self, word, UiTheme.SMALL)
	draw_string(get_theme_default_font(), Vector2((size.x - w) / 2.0, size.y - 14), word, HORIZONTAL_ALIGNMENT_LEFT, -1,
		UiTheme.SMALL, UiTheme.WARN if full else UiTheme.INK)
	if fresh:
		draw_circle(Vector2(size.x - 14, 14), 11, Color.BLACK)
		draw_circle(Vector2(size.x - 14, 14), 8, UiTheme.FRESH)
