extends SceneTree
## Cuts every area's big pictures into slabs (area_pics.gd); only those whose pictures changed.
##   godot --headless --path godot -s res://screen/bake_pics.gd


func _initialize() -> void:
	var bad := 0
	for id in DirAccess.get_directories_at("res://assets"):
		if not FileAccess.file_exists("res://assets/%s/meta.json" % id) or not FileAccess.file_exists("res://assets/%s/ground.png" % id):
			continue
		if _fresh(id):
			print("%s: slabs up to date" % id)
			continue
		var ok := AreaPics.bake(id)
		print("%s: %s" % [id, "cut into slabs" if ok else "FAILED"])
		bad += 0 if ok else 1
	quit(bad)


func _fresh(id: String) -> bool:
	if not FileAccess.file_exists(AreaPics.FILE % id):
		return false
	var index := AreaPics.new(id)._index
	return AreaPics.NAMES.all(func(n: String) -> bool:
		var png: String = AreaPics.PNG % [id, n]
		return FileAccess.get_md5(png) == index[n].src if index.has(n) else not FileAccess.file_exists(png))
