extends Node2D
## Flames, drawn after the darkness so they stay bright (web game glowFlame / flame). Copied from pilot/flames.gd.
## Positions are ground-picture pixels (meta.json flames).

var flames: Array = []


func _process(_d: float) -> void:
	queue_redraw()


func _draw() -> void:
	var t := Time.get_ticks_msec() / 1000.0
	for f in flames:
		if f["hidden"]:
			continue
		var x: float = f["x"]
		var y: float = f["y"]
		if f["tiny"]:
			var k := int(t * 6 + x) % 3
			draw_rect(Rect2(x, y - 2 - (1 if k == 1 else 0), 1, 2), Color("#ffb347"))
			draw_rect(Rect2(x, y - 1, 1, 1), Color("#ffe9a8"))
		elif f["lamp"]:
			draw_rect(Rect2(x + 4, y - 4, 2, 3), Color("#ffd27a") if int(t * 5) % 4 else Color("#ffb347"))
		else:
			var k := int(t * 8) % 3
			draw_rect(Rect2(x - 1, y - 4 - (1 if k == 1 else 0), 3, 4), Color("#e0611f"))
			if f["big"]:
				draw_rect(Rect2(x - 2, y - 2, 5, 2), Color("#e0611f"))
			draw_rect(Rect2(x, y - 3, 1, 2), Color("#ffb347"))
			if k != 2:
				draw_rect(Rect2(x, y - 2, 1, 1), Color("#ffe9a8"))
