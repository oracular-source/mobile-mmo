class_name AreaStore
extends RefCounted
## The one door to an area's rules data: its GameMap and its walk grid, ready to use.
## The walk grid takes ~0.3 s on a PC (about a second on a phone) to work out, so it is worked out beforehand by
## tools/godot_bake_areas.sh into paths.bin next to area.json. A grid baked from an older area.json is never used: it is
## worked out on the spot instead, with a warning.

const AreaLoader := preload("res://game/world/area_loader.gd")
const JSON_PATH := "res://game/areas/generated/%s/area.json"
const BAKED := "res://game/areas/generated/%s/paths.bin"


## Is this area in the Godot build yet?
static func has(id: String) -> bool:
	return FileAccess.file_exists(JSON_PATH % id)


static func load_map(id: String, tuning: RulesTuning) -> GameMap:
	var area = AreaLoader.load_area(id)
	for e in area.errors:
		push_error(e)
	if not area.errors.is_empty():
		return null
	var m := GameMap.from_area(area, String(tuning.zone_of.get(id, id)))
	AreaRooms.shut_as_built(m)                       # part of the area as built: the walk grid is baked with its gates shut
	return m


static func load_paths(m: GameMap, tuning: RulesTuning) -> Pathing:
	var paths := Pathing.new(m, tuning.wade)
	var f := FileAccess.open_compressed(BAKED % m.id, FileAccess.READ, FileAccess.COMPRESSION_ZSTD) \
		if FileAccess.file_exists(BAKED % m.id) else null
	if f:
		var d: Variant = f.get_var()
		if typeof(d) == TYPE_DICTIONARY and d.get("src", "") == _stamp(m.id) and paths.load_baked(d):
			return paths
	push_warning("%s: no up-to-date paths.bin, working its walk grid out now (run tools/godot_bake_areas.sh)" % m.id)
	paths.warm()
	return paths


static func bake(id: String, tuning: RulesTuning) -> bool:
	var m := load_map(id, tuning)
	if m == null:
		return false
	var paths := Pathing.new(m, tuning.wade)
	paths.warm()
	var d := paths.baked()
	d["src"] = _stamp(id)
	var f := FileAccess.open_compressed(BAKED % id, FileAccess.WRITE, FileAccess.COMPRESSION_ZSTD)
	if f == null:
		return false
	f.store_var(d)
	return true


## Changes when the area's data or the walk-grid rules change.
static func _stamp(id: String) -> String:
	return "%d:%s" % [Pathing.BAKE_VERSION, FileAccess.get_md5(JSON_PATH % id)]
