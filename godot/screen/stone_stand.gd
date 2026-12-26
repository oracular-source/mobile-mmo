class_name StoneStand
extends Node2D
## The eye of the big Seeing Stone on its stand in Town 1 (js/area.js drawOrbEye): the stand is part of the area's own
## pictures with the eye looking ahead; only while it glances or blinks is the eye drawn over it, in the same place in the
## depth sort.

const TOWN := "town1"

var _now := Vector2i.ZERO                 # look, lid


static func add_to(world: WorldView) -> void:
	if world.area_id != TOWN:
		return
	for t: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://assets/%s/things.json" % TOWN)):
		if t.kind == "prop" and t.get("live", false):             # the only living prop there
			var n := StoneStand.new()
			n.position = Vector2(t.x, float(t.sort_y) + 0.6)      # just over the stand (world_view.gd sorts it at + 0.5)
			n.set_meta("up", float(t.y) - n.position.y)
			world.sorted.add_child(n)


func _process(_d: float) -> void:
	var v := Vector2i(SeeingStone.look(), SeeingStone.lid())
	if v != _now:
		_now = v
		queue_redraw()


func _draw() -> void:
	if _now != Vector2i.ZERO:
		draw_texture_rect_region(SeeingStone.sheet(), Rect2(0, get_meta("up"), SeeingStone.CELL, SeeingStone.CELL), SeeingStone.cell(_now.y, 14 + _now.x + 2))
