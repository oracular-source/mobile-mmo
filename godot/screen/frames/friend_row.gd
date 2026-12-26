class_name FriendRow
extends Control
## A friend's thin row under your frame while you play together: their class and level, and their health. The look of the pet's row.

const HIGH := 58.0
const FONT := 19

var _drawn := []


func _init() -> void:
	size = Vector2(PetRow.SIZE.x, HIGH)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false


## Whoever else is in the game; null = nobody.
func show_friend(p: PlayerModel) -> void:
	visible = p != null
	if p == null:
		return
	var now := [p.cls.display_name, "down" if p.dead else "Lv %d" % p.lvl, roundi((size.x - 26.0) * clampf(p.hp / maxf(1.0, p.max_hp()), 0.0, 1.0)) if not p.dead else 0]
	if now != _drawn:
		_drawn = now
		queue_redraw()


func _draw() -> void:
	if _drawn.is_empty():
		return
	draw_style_box(UiTheme.box(Color(0.067, 0.067, 0.082, 0.8), UiTheme.IRON), Rect2(Vector2.ZERO, size))
	var font := get_theme_default_font()
	draw_string(font, Vector2(11, 25), _drawn[0], HORIZONTAL_ALIGNMENT_LEFT, -1, FONT, Color("#9fd8ff"))
	draw_string(font, Vector2(size.x - 11.0 - UiTheme.text_width(self, _drawn[1], FONT), 25), _drawn[1], HORIZONTAL_ALIGNMENT_LEFT, -1, FONT, UiTheme.DIM)
	draw_rect(Rect2(11, 34, size.x - 22, 15), Color("#2a2433"))
	draw_rect(Rect2(13, 36, size.x - 26, 11), Color("#0b0a0f"))
	draw_rect(Rect2(13, 36, _drawn[2], 11), UnitFrame.HP[0])
