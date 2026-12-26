class_name TownData
extends RefCounted
## Town life's numbers and words, read once from data/town.json (tools/godot_export_town.py): quests, the wizard's
## tour, what the townsfolk say, shop prices, the horse. Nothing here is typed by hand.

const PATH := "res://game/data/town.json"

static var _d: Dictionary = {}


static func all() -> Dictionary:
	if _d.is_empty():
		_d = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	return _d


static func quests() -> Array:
	return all().quests


static func tut() -> Dictionary:
	return all().tut


static func shop() -> Dictionary:
	return all().shop


static func horse() -> Dictionary:
	return all().horse


static func folk(kind: StringName) -> Dictionary:
	return all().folk.get(String(kind), {})
