extends Node2D
# The target ring under the picked wolf: a flat dotted ellipse, like the web game's.
func _draw() -> void:
	for i in 16:
		var a := TAU * i / 16.0
		draw_rect(Rect2(round(cos(a) * 9) - 0.5, round(sin(a) * 4) - 0.5, 1, 1), Color("#e05a4a"))
