class_name Services
extends RefCounted
## STUB (helper "services"): what the townsfolk do for you: sell, buy orbs, enchant, smelt, break down, bank (js/ui.js:636-900).


static func act(_s: GameState, _p: PlayerModel, _what: StringName, _square: int, _slot: StringName) -> void:
	pass


## The gem cutter's and the smith's own first words, "" = one of their usual lines.
static func greeting(_s: GameState, _p: PlayerModel, _kind: StringName) -> String:
	return ""


## An item just picked up: true = the Seeing Stone broke it into dust (combat.js autoBreaks), so it never reaches the bags.
static func breaks_on_pickup(_s: GameState, _p: PlayerModel, _id: StringName, _n: int) -> bool:
	return false
