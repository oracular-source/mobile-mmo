class_name Mounts
extends RefCounted
## STUB (helper "horse"): your horse and the stable master who sells it (js/mount.js).


static func tick(_s: GameState, _p: PlayerModel, _dt: float) -> void:
	pass


static func toggle(_s: GameState, _p: PlayerModel) -> void:
	pass


static func greeting(_s: GameState, _p: PlayerModel) -> String:
	return ""


static func act(_s: GameState, _p: PlayerModel, _what: StringName, _coat: StringName) -> void:
	pass


## Any spell or attack gets you off first (combat.js:643).
static func cast_started(_s: GameState, _p: PlayerModel) -> void:
	pass
