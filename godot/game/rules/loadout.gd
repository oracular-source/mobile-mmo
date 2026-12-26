class_name Loadout
extends RefCounted
## What is on your eight buttons and which side of each skill choice you took (js/ui.js assign, swapSlots, renderForks).


static func assign(_s: GameState, _p: PlayerModel, _slot: int, _ab_id: StringName) -> void:
	pass


static func swap(_s: GameState, _p: PlayerModel, _a: int, _b: int) -> void:
	pass


static func pick_fork(_s: GameState, _p: PlayerModel, _level: int, _side: StringName) -> void:
	pass
