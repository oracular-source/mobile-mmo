class_name Tutorial
extends RefCounted
## STUB (helper "tutorial"): the wizard meets a new character and shows them round town (js/tutorial.js).


static func on(p: PlayerModel) -> bool:
	return p.tut.s != "" and p.tut.s != "done"


## A brand-new character. again: another character on this phone has been through it, so he asks first.
static func start(_s: GameState, _p: PlayerModel, _again: bool) -> void:
	pass


static func tick(_s: GameState, _p: PlayerModel, _dt: float) -> void:
	pass


## True = the tour handled the tap.
static func folk_tapped(_s: GameState, _p: PlayerModel, _f: FolkModel) -> bool:
	return false


static func stone_tapped(_s: GameState, _p: PlayerModel) -> void:
	pass


## At the gem cutter during the tour: the two enchants are free and work anywhere by the stall.
static func free_enchant(_p: PlayerModel) -> bool:
	return false


## At the banker during the tour: the bank opens wherever you stand.
static func at_bank(_p: PlayerModel) -> bool:
	return false
