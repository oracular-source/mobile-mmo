class_name RulesEvents
extends RefCounted
## The rules' one way out. Rules emit what happened ("hit", "mob_killed", "level_up", "cast_failed"); the screen,
## sound, network, saving and the HUD are listeners (layer 5). Rules never call them. In a headless sim nothing need
## listen, and emit costs one empty check.

var listeners: Array[Callable] = []


func listen(f: Callable) -> void:
	listeners.append(f)


func emit(kind: StringName, data: Dictionary = {}) -> void:
	if listeners.is_empty():
		return
	for f in listeners:
		f.call(kind, data)
