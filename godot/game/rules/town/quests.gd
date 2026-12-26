class_name Quests
extends RefCounted
## STUB (helper "quests"): the wizard's quest line and the Seeing Stone (js/quest.js).


static func killed(_s: GameState, _m: MobModel, _p: PlayerModel) -> void:
	pass


static func turn_in(_s: GameState, _p: PlayerModel, _part: StringName) -> void:
	pass


## What the wizard has to tell you right now, "" = nothing new.
static func news(_s: GameState, _p: PlayerModel) -> String:
	return ""


static func wizard_gift(_s: GameState, _p: PlayerModel, _f: FolkModel) -> void:
	pass


## The Seeing Stone was tapped.
static func stone_tapped(_s: GameState, _p: PlayerModel) -> void:
	pass
