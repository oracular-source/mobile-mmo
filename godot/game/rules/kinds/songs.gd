class_name SongKinds
extends RefCounted
## The Bard's ability kinds. How songs play and what a pulse does is in rules/songs.gd.


## song: starts playing. (Tapping one that already plays stops it: Cast asks is_on() first.)
class SongKind:
	extends AbilityKinds.Kind

	func is_on(p: PlayerModel, a: AbilityDef) -> bool:
		return Songs.playing(p, a.id)

	func switch_off(s: GameState, p: PlayerModel, a: AbilityDef) -> void:
		Songs.stop(s, p, a.id)

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, _mult: float) -> void:
		Songs.start(s, p, a)


## crescendo: what plays ends in one big pulse (Encore: a smaller one, and it plays on).
class CrescendoKind:
	extends AbilityKinds.Kind

	func gate(_s: GameState, p: PlayerModel, _a: AbilityDef) -> StringName:
		return &"no_song" if p.songs.is_empty() else &""

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, _mult: float) -> void:
		var all := p.songs.duplicate()
		for id: StringName in all:
			if not a.params.has("keep"):
				Songs.stop(s, p, id)
		for id: StringName in all:
			Songs.pulse(s, p, p.ability(id), float(a.params.get("power", 4.0)), true)
