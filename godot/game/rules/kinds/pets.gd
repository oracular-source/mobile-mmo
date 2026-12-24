class_name PetKinds
extends RefCounted
## The ability kinds that call a pet or work on one. What a pet then does is in rules/pets.gd.


## pet: raise a skeleton, an elemental, a floating sword.
class PetKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, _mult: float) -> void:
		Pets.summon(s, p, a.params.get("pet", {}))


## petheal: mends your most hurt summon (a sword can't be mended).
class PetHealKind:
	extends AbilityKinds.Kind

	func gate(_s: GameState, p: PlayerModel, _a: AbilityDef) -> StringName:
		return &"" if _patient(p) else &"no_pet"

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, mult: float) -> void:
		var q := _patient(p)
		if q == null:                                 # it died while you were casting: the spell fizzles
			return
		var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
		Pets.heal(s, q, Rules.js_round(Rules.ab_val(a, &"heal", p.lvl) * roll * mult), a.display_name)

	static func _patient(p: PlayerModel) -> PetModel:
		var best: PetModel = null
		for q in p.pets:
			if q.is_summon() and q.look != &"blade" and (best == null or q.hp / q.maxhp < best.hp / best.maxhp):
				best = q
		return best


## petbuff: Burnout. The pet swings faster; the forks add a drain or a splash.
class PetBuffKind:
	extends AbilityKinds.Kind

	func gate(_s: GameState, p: PlayerModel, _a: AbilityDef) -> StringName:
		return &"" if Pets.main_summon(p) else &"no_pet"

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, _mult: float) -> void:
		p.buffs[a.buff] = Rules.at(a, a.duration, p.lvl)
		p.pet_haste = float(a.params.get("petHaste", 0.0))
		p.pet_drain = float(a.params.get("petDrain", 0.0))
		p.pet_splash = float(a.params.get("petSplash", 0.0))
		s.events.emit(&"buff_on", {"player": p.id, "buff": a.buff, "secs": p.buffs[a.buff], "pet": Pets.main(p).id})


## detonate: the pet blows up. Fire hits hardest, Earth less but it stuns. Rebirth: the same one re-forms from the blast.
class DetonateKind:
	extends AbilityKinds.Kind

	func gate(_s: GameState, p: PlayerModel, _a: AbilityDef) -> StringName:
		return &"" if Pets.main_summon(p) else &"no_pet"

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, mult: float) -> void:
		var q := Pets.main_summon(p)
		if q == null:
			return
		var at := q.pos()
		Pets.dismiss(s, p, q, &"exploded")
		s.events.emit(&"detonated", {"player": p.id, "pet": q.id, "x": at.x, "y": at.y, "radius": a.radius})
		if a.params.has("rebirth"):
			_reform(s, p, a, q.name, at)
		for m in s.mobs_within(at, a.radius):
			var roll := s.rng.rr(s.tuning.roll_hit.x, s.tuning.roll_hit.y)
			Combat.hit_mob(s, m, Rules.ab_val(a, &"damage", p.lvl) * q.boom * roll * (1.0 - m.def.armor) * mult, &"direct", a.display_name, p)
			if not m.dead and q.boom_stun > 0.0:
				AbilityKinds.stun(s, m, q.boom_stun * Rules.dur_x(m.lv - p.lvl))

	func _reform(s: GameState, p: PlayerModel, a: AbilityDef, pet_name: String, at: Vector2) -> void:
		for b: AbilityDef in p.abilities.values():
			if b.kind.id == &"pet" and b.params.get("pet", {}).get("name", "") == pet_name:
				Pets.summon(s, p, b.params.pet)
				var q := Pets.main(p)
				q.x = at.x
				q.y = at.y
				for m in s.mobs:                      # what the blast reached turns back on it
					if not m.dead and m.dist_to(q) <= a.radius + 10.0:
						m.pet_threat[p.id] = m.threat.get(p.id, 0.0) + 30.0
				return
