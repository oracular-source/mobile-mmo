class_name Places
extends RefCounted
## What the map knows about each area (data/places.json, written by tools/godot_export_map.py): its name, size, how many
## tiles around you get revealed, its levels, and the places worth a pin. Read once, never changed.

const PATH := "res://game/data/places.json"

static var _all: Dictionary = {}


static func all() -> Dictionary:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	return _all


## An area's record, {} = it has no map (the sim's arena).
static func of(area: String) -> Dictionary:
	return all().areas.get(area, {})
