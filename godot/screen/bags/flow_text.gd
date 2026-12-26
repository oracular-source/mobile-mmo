class_name FlowText
extends Control
## Words in several colours that run on and wrap between pieces, never inside one ("STA +2" stays together). A piece is
## [text, colour]; a badge is [&"up" | &"down" | &"same"]. Pieces bring their own spaces.

var font_size := UiTheme.BODY
var row_gap := 2.0
var pieces: Array = []
var _spots: Array[Vector2] = []


func _init(size_of_text := UiTheme.BODY) -> void:
	font_size = size_of_text
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Plain words in one colour, cut at the spaces.
static func words(text: String, color: Color) -> Array:
	return Array(text.split(" ", false)).map(func(w: String) -> Array: return [w + " ", color])


func set_pieces(list: Array) -> void:
	pieces = list
	visible = not list.is_empty()
	queue_redraw()


## Lays it out this wide and returns how tall it came out.
func fit(width: float) -> float:
	var font := get_theme_default_font()
	var row := font.get_height(font_size) + row_gap
	var at := Vector2.ZERO
	_spots.clear()
	for q: Array in pieces:
		var w := BagSquares.BADGE_W + 8.0 if q.size() == 1 else UiTheme.text_width(self, q[0], font_size)
		var ink := w if q.size() == 1 else UiTheme.text_width(self, String(q[0]).strip_edges(false, true), font_size)
		if at.x > 0.0 and at.x + ink > width:
			at = Vector2(0, at.y + row)
		_spots.append(at)
		at.x += w
	size = Vector2(width, at.y + row if not pieces.is_empty() else 0.0)
	return size.y


func _draw() -> void:
	var font := get_theme_default_font()
	for i in mini(pieces.size(), _spots.size()):
		if pieces[i].size() == 1:
			BagSquares.draw_badge(self, pieces[i][0], _spots[i] + Vector2(BagSquares.BADGE_W / 2.0, font.get_height(font_size) / 2.0))
		else:
			draw_string(font, _spots[i] + Vector2(0, font.get_ascent(font_size)), pieces[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, pieces[i][1])
