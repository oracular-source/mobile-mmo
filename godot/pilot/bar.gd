extends Node2D
# A small health bar over a wolf's head.
func _draw() -> void:
	var w = get_parent()
	draw_rect(Rect2(0, 0, 16, 2), Color(0, 0, 0, 0.8))
	draw_rect(Rect2(0, 0, 16.0 * max(0.0, w.hp / w.hp_max), 2), Color("#c0392b"))
