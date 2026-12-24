class_name AreaKinds
extends RefCounted
## cleave (combat.js:975): hits every monster around you, each rolling its own miss. What else it does comes from the
## ability: stun (Color Flash), freeze (Frost Nova), heal you per hit (Dark Cleave, Holy Nova) or a share of your health
## (Blood Draw), hit only your target (Crusader Strike), knock back (Nova Blast).


class CleaveKind:
	extends AbilityKinds.Kind

	func gate(s: GameState, p: PlayerModel, a: AbilityDef) -> StringName:
		var near := s.mobs_within(p.pos(), a.radius, true).size()
		if near == 0:
			return &"nothing_near"
		if a.params.has("need2") and near < 2:
			return &"needs_two"
		if a.params.has("single") or a.params.has("needT"):
			var t := s.mob(p.target_id)
			if t == null or t.dead or t.dist_to(p) > a.radius:
				return &"needs_target_near"
		return &""

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, mult: float) -> void:
		var q := a.params
		var target := s.mob(p.target_id)
		var hits: Array[MobModel] = [target]
		if not q.has("single"):
			hits = s.mobs_within(p.pos(), a.radius, true)
		var healed := 0.0
		for m in hits:
			if s.rng.next() < Rules.resist_at(m.lv - p.lvl):
				s.events.emit(&"miss", {"mob": m.id, "player": p.id, "label": a.display_name})
				Combat.engage(s, m, p)
				continue
			if a.damage.is_empty():
				Combat.engage(s, m, p)
			else:
				var v := _damage(s, p, a, m, mult, m == target)
				if q.has("healPct"):
					healed += v * float(q.healPct)
				Combat.hit_mob(s, m, v, &"direct", a.display_name, p, a.melee)
				if q.has("threatX") and not m.dead:
					m.threat[p.id] = m.threat.get(p.id, 0.0) + v * (float(q.threatX) - 1.0)
			if m.dead:
				continue
			if q.has("crack") and m == target:               # Sunder: +20% damage taken for a while
				m.crack = float(q.crack)
				s.events.emit(&"cracked", {"mob": m.id, "secs": m.crack})
			if q.has("knock") and m.def.rank != MonsterDef.Rank.BOSS:
				MoveKinds.knock_back(s, m, float(q.knock), p.pos())
			if q.has("stun"):
				AbilityKinds.stun(s, m, Rules.extra(a, "stun", p.lvl) * Rules.dur_x(m.lv - p.lvl))
			if q.has("root"):
				m.root = Rules.extra(a, "root", p.lvl) * Rules.dur_x(m.lv - p.lvl)
				m.root_brk = 0.0
				s.events.emit(&"rooted", {"mob": m.id, "secs": m.root})
			healed += Rules.extra(a, "tapPer", p.lvl) * mult
		if q.has("drain"):                                   # Blood Draw: more the more are on you, up to a cap
			healed += p.max_hp() * minf(float(q.drain[2]), float(q.drain[0]) + float(q.drain[1]) * (hits.size() - 1))
		if healed > 0.0:
			Combat.heal(s, p, Rules.js_round(healed), a.display_name)

	func _damage(s: GameState, p: PlayerModel, a: AbilityDef, m: MobModel, mult: float, is_target: bool) -> int:
		var q := a.params
		var x := mult
		if q.has("mainX"):                                   # Sunder: heavy on your target, light beside it
			x *= float(q.mainX) if is_target else float(q.sideX)
		if q.has("undead") and m.def.undead:
			x *= float(q.undead)
		if q.has("vsStun") and m.stun > 0.0 and p.buff(&"stance") <= 0.0:
			x *= float(q.vsStun)
		var roll := s.rng.rr(s.tuning.roll_hit.x, s.tuning.roll_hit.y)
		return maxi(1, Rules.js_round(Rules.ab_val(a, &"damage", p.lvl) * roll * (1.0 - m.def.armor) * x))
