extends Node2D
## The target ring under the picked monster: a flat dotted ellipse, like the web game's. Reads the player's target.

var state: GameState
var actors: Node
var me := -1


func follow() -> void:
	var p := state.player(me)
	var m := state.mob(p.target_id) if p else null
	visible = m != null and not m.dead
	if visible:
		var v: ActorView = actors.view(m.id)
		position = v.feet() if v else Vector2(m.x, m.y)
		var r := clampf((v.height() if v else 10.0) * 0.6, 7.0, 16.0)
		if r != get_meta("r", 0.0):
			set_meta("r", r)
			queue_redraw()


func _draw() -> void:
	var r: float = get_meta("r", 9.0)
	for i in 16:
		var a := TAU * i / 16.0
		draw_rect(Rect2(round(cos(a) * r) - 0.5, round(sin(a) * r * 0.45) - 0.5, 1, 1), Color("#e05a4a"))
