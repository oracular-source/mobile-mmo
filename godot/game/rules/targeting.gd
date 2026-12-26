class_name Targeting
extends RefCounted
## Who you're fighting, without tapping them: Next and Back, what happens when your target dies, Auto (js/ui.js nextTarget,
## backTarget; js/update.js).


static func step(_s: GameState, _p: PlayerModel, _dir: int) -> void:
	pass


static func option(_s: GameState, _p: PlayerModel, _what: StringName, _value: String) -> void:
	pass
