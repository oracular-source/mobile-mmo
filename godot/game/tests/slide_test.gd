extends SceneTree
## Sliding along walls, against the web game:  godot --headless --path godot -s res://game/tests/slide_test.gd
## slide_walks.json holds straight walks into real walls done by the web's own moveToward (tools/godot_slide_walks.js). A player
## and a monster pushed the same way here must end on the same spot.

const TICK := 1.0 / 30.0


func _initialize() -> void:
	var t := RulesTuning.load_default()
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://game/tests/slide_walks.json"))
	var bad := 0
	for id: String in all:
		var s := GameState.new(t)
		s.enter_area(id)
		var off := 0
		var stuck := 0
		var was := 0
		for q: Array in all[id]:
			for e: Actor in [PlayerModel.new(), MobModel.new()]:
				if e is MobModel:
					e.def = load("res://game/data/generated/monsters/rat.tres")
				e.x = q[0]
				e.y = q[1]
				var still := 0
				for i in 60:
					var from := Vector2(e.x, e.y)
					s.paths.step_toward(e, e.x + q[2] * 20.0, e.y + q[3] * 20.0, 62.0, TICK)
					still += 1 if from.distance_to(Vector2(e.x, e.y)) < 0.2 else 0
				if absf(e.x - q[4]) > 0.001 or absf(e.y - q[5]) > 0.001:
					off += 1
					if off < 4:
						print("  %s from %s: web (%.2f, %.2f), here (%.2f, %.2f)" % [id, [q[0], q[1]], q[4], q[5], e.x, e.y])
				if e is PlayerModel:
					stuck += still
					was += int(q[6])
		print("%s: %d walks into walls, %d end somewhere else than in the web game; stuck %d ticks (web %d)" % [id, all[id].size(), off, stuck, was])
		bad += off
	print("slide test: ", "OK" if bad == 0 else "FAILED")
	quit(1 if bad else 0)
