class_name ActButton
extends UiTheme.TouchButton
## A window button that can carry a second, smaller line (what it costs or pays), a star, stand out as one that can't be undone, or
## be off. Used by the bags.

const H := 82.0
const WORDS := 24
const RED := Color("#f09a90")            # css .acts .warn

var sub := "":
	set(v):
		if v != sub:
			sub = v
			queue_redraw()
var warn := false                        # can't be undone: red words, red edge
var star := 0                            # a star before the words: 1 hollow, 2 filled
var off := false:                        # shown, but does nothing
	set(v):
		if v != off:
			off = v
			mouse_filter = MOUSE_FILTER_IGNORE if v else MOUSE_FILTER_STOP
			queue_redraw()


## How wide its words need it (page px).
func room() -> float:
	return maxf(H, maxf(UiTheme.text_width(self, text, WORDS) + (28.0 if star else 0.0), UiTheme.text_width(self, sub, UiTheme.SMALL)) + 32.0)


func _draw() -> void:
	var fill := (UiTheme.MAIN_DOWN if _down else UiTheme.MAIN) if main else (UiTheme.BUTTON_DOWN if _down else Color("#1f1213") if warn else UiTheme.BUTTON)
	draw_style_box(UiTheme.box(fill, Color("#7a302a") if warn else UiTheme.BONE if main else UiTheme.IRON), Rect2(Vector2.ZERO, size))
	var col := UiTheme.DIM.darkened(0.3) if off else RED if warn else Color.WHITE if main else UiTheme.INK
	if sub == "":
		_words(text, size.y / 2.0, WORDS, col)
	else:
		_words(text, size.y / 2.0 - 13.0, WORDS, col)
		_words(sub, size.y / 2.0 + 16.0, UiTheme.SMALL, Color("#b8766e") if warn else UiTheme.DIM)


func _words(t: String, mid: float, font_size: int, col: Color) -> void:
	var font := get_theme_default_font()
	var y := mid + (font.get_ascent(font_size) - font.get_descent(font_size)) / 2.0
	var x := (size.x - UiTheme.text_width(self, t, font_size)) / 2.0
	if star and t == text:
		BagSquares.draw_star(self, Vector2(x - 2.0, mid - 1.0), 10.0, col, star == 2)
		x += 14.0
	draw_string(font, Vector2(x, y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, col)


## Lays the visible ones out in rows `width` wide, each as wide as its words; what is left over goes to the row's main button, else
## before the ones that can't be undone, which so stand apart on the right (css .idet .acts). Returns the height used.
static func flow(buttons: Array[ActButton], at: Vector2, width: float) -> float:
	const GAP := 11.0
	var rows: Array[Array] = [[]]
	var used := 0.0
	for b in buttons:
		if not b.visible:
			continue
		if not rows[-1].is_empty() and used + b.room() > width:
			rows.append([])
			used = 0.0
		rows[-1].append(b)
		used += b.room() + GAP
	if rows[-1].is_empty():
		return 0.0
	var y := at.y
	for row: Array in rows:
		var spare := width + GAP
		var mains := 0
		for b: ActButton in row:
			spare -= b.room() + GAP
			mains += 1 if b.main else 0
		var x := at.x
		var apart := false
		for b: ActButton in row:
			if b.warn and mains == 0 and not apart:
				x += spare
				apart = true
			b.size = Vector2(floorf(b.room() + (spare / mains if b.main else 0.0)), H)
			b.position = Vector2(roundf(x), y)
			b.queue_redraw()
			x += b.size.x + GAP
		y += H + GAP
	return y - at.y - GAP
