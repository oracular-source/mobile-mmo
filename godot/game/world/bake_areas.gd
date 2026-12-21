extends SceneTree
## Works out every imported area's walk grid once (area_store.gd):  godot --headless --path godot -s res://game/world/bake_areas.gd


func _initialize() -> void:
	var t := RulesTuning.load_default()
	var bad := 0
	for id in DirAccess.get_directories_at("res://game/areas/generated"):
		var ok := AreaStore.bake(id, t)
		print("%s: %s" % [id, "baked" if ok else "FAILED"])
		bad += 0 if ok else 1
	quit(bad)
