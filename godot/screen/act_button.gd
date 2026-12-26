class_name ActButton
extends UiTheme.TouchButton
## A window button that can carry a second, smaller line (what it costs or pays), stand out as one that can't be undone, or
## be off. Used by the bag and bank windows.

const H := 84.0

var sub := "":
	set(v):
		if v != sub:
			sub = v
			queue_redraw()
var warn := false                        # can't be undone: red words, red edge
var off := false:                        # shown, but does nothing
	set(v):
		if v != off:
			off = v
			mouse_filter = MOUSE_FILTER_IGNORE if v else MOUSE_FILTER_STOP
			queue_redraw()


## How wide its words need it (page px).
func room() -> float:
	return maxf(UiTheme.text_width(self, text, UiTheme.BODY), UiTheme.text_width(self, sub, UiTheme.SMALL)) + 24.0


func _draw() -> void:
	var fill := (UiTheme.MAIN_DOWN if _down else UiTheme.MAIN) if main else (UiTheme.BUTTON_DOWN if _down else UiTheme.BUTTON)
	draw_style_box(UiTheme.box(fill, UiTheme.WARN.darkened(0.45) if warn else UiTheme.BONE if main else UiTheme.IRON), Rect2(Vector2.ZERO, size))
	var col := UiTheme.DIM.darkened(0.3) if off else UiTheme.WARN if warn else Color.WHITE if main else UiTheme.INK
	if sub == "":
		_words(text, size.y / 2.0, UiTheme.BODY, col)
	else:
		_words(text, size.y / 2.0 - 14.0, UiTheme.BODY, col)
		_words(sub, size.y / 2.0 + 15.0, UiTheme.SMALL, UiTheme.DIM)


func _words(t: String, mid: float, font_size: int, col: Color) -> void:
	var font := get_theme_default_font()
	var y := mid + (font.get_ascent(font_size) - font.get_descent(font_size)) / 2.0
	draw_string(font, Vector2((size.x - UiTheme.text_width(self, t, font_size)) / 2.0, y), t, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, col)


## Lays the visible ones out in rows `width` wide, each row filled; the ones that can't be undone go last with a gap before them.
## Returns the height used.
static func flow(buttons: Array[ActButton], at: Vector2, width: float, per_row := 5) -> float:
	const GAP := 8.0
	const APART := 26.0
	var rows: Array[Array] = [[]]
	var used := 0.0
	for b in buttons:
		if not b.visible:
			continue
		var need := b.room() + (APART if b.warn else GAP)
		if not rows[-1].is_empty() and (used + need > width or rows[-1].size() >= per_row):
			rows.append([])
			used = 0.0
		rows[-1].append(b)
		used += need
	if rows[-1].is_empty():
		rows.pop_back()
	var y := at.y
	for row: Array in rows:
		var words := 0.0
		var gaps := 0.0
		for i in row.size():
			words += row[i].room()
			gaps += 0.0 if i == 0 else APART if row[i].warn else GAP
		var spare := (width - gaps - words) / row.size()
		var x := at.x
		for i in row.size():
			x += 0.0 if i == 0 else APART if row[i].warn else GAP
			row[i].size = Vector2(floorf(row[i].room() + spare), H)
			row[i].position = Vector2(roundf(x), y)
			x += row[i].size.x
		y += H + GAP
	return maxf(0.0, y - at.y - GAP)
