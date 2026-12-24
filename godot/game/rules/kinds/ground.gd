class_name GroundKinds
extends RefCounted
## Kinds that leave something on the ground; ground_effects.gd runs it from there.


## ground: at your feet (Consecrate, Venom Totem) or on your target (Volley, Flame Wall).
class GroundKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, mult: float) -> void:
		GroundEffects.lay(s, p, a, t.pos() if t else p.pos(), mult)
		if t:
			Combat.engage(s, t, p)


class TrapKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, mult: float) -> void:
		GroundEffects.set_trap(s, p, a, mult)
