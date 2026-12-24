class_name MindKinds
extends RefCounted
## The ability kinds that work on a monster's mind (sleep, charm, fear), fool it (decoy, feign), or drink from it (lifetap).


## mez: asleep until the time is up or something hits it. Mass: a few more near the first one.
class MezKind:
	extends AbilityKinds.Kind
	const MASS_REACH := 40.0                          # combat.js XR.mass

	func target_gate(_s: GameState, _p: PlayerModel, _a: AbilityDef, t: MobModel) -> StringName:
		return &"immune" if t.def.rank == MonsterDef.Rank.BOSS else &""

	## Settings "Mez: nearest add": the closest awake monster coming at you that you are not fighting. Your target stays.
	func pick_target(s: GameState, p: PlayerModel, a: AbilityDef) -> MobModel:
		if not p.mez_nearest_add:
			return null
		return Pets.nearest(s, p, a.cast_range + 0.001, func(m: MobModel) -> bool:
			return Pets.awake_and_fighting(m) and m.id != p.target_id and m.def.rank != MonsterDef.Rank.BOSS)

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, _mult: float) -> void:
		_sleep(s, p, a, t)
		t.mez_deep = a.params.has("deep")
		var more := int(a.params.get("mass", 1)) - 1
		for m in s.mobs:
			if more <= 0:
				break
			if m != t and m.id != p.target_id and not m.dead and m.mez <= 0.0 and m.def.rank != MonsterDef.Rank.BOSS and m.dist_to(t) <= MASS_REACH:
				_sleep(s, p, a, m)
				Combat.engage(s, m, p)
				more -= 1

	func _sleep(s: GameState, p: PlayerModel, a: AbilityDef, m: MobModel) -> void:
		m.mez = Rules.at(a, a.duration, p.lvl) * Rules.dur_x(m.lv - p.lvl)
		m.mez_deep = false
		m.stun = 0.0
		for q in p.pets:                              # your pets let it sleep, even one you sent at it
			if q.target_id == m.id:
				q.target_id = -1
				q.ordered_id = -1
		s.events.emit(&"slept", {"mob": m.id, "player": p.id, "secs": m.mez})


## charm: an ordinary monster your level or lower fights for you until it breaks free, and then it comes for you.
class CharmKind:
	extends AbilityKinds.Kind

	func target_gate(_s: GameState, p: PlayerModel, _a: AbilityDef, t: MobModel) -> StringName:
		if t.def.rank == MonsterDef.Rank.BOSS or t.def.rank == MonsterDef.Rank.NAMED:
			return &"immune"
		if t.lv > p.lvl:
			return &"too_strong"
		return &"already_charmed" if Pets.holder_of(p, t) else &""

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, _mult: float) -> void:
		Pets.charm(s, p, t, Rules.at(a, a.duration, p.lvl), float(a.params.get("thrall", 0.0)))


## fear: it runs from you (Dread, Terror, Turn Undead). How it runs is in rules/fear.gd.
class FearKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, _mult: float) -> void:
		t.fear = Rules.at(a, a.duration, p.lvl) * Rules.dur_x(t.lv - p.lvl)
		t.fear_by = p.id
		t.fear_t = 0.0
		t.fear_to = Vector2.INF
		t.cower = false
		Combat.engage(s, t, p)
		s.events.emit(&"feared", {"mob": t.id, "player": p.id, "secs": t.fear})


## decoy: Phantasm, a see-through copy of you that monsters near it attack instead.
class DecoyKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, _mult: float) -> void:
		var d := DecoyModel.new()
		d.id = s.new_id()
		d.owner_id = p.id
		d.x = p.x + 12.0 * p.dir
		d.y = p.y
		d.dir = p.dir
		d.face = p.face
		d.t = Rules.at(a, a.duration, p.lvl)
		p.decoy = d
		s.events.emit(&"decoy_on", {"player": p.id, "decoy": d.id, "x": d.x, "y": d.y, "secs": d.t})


## feign: Feign Death and Grave Shroud (rules/feign.gd).
class FeignKind:
	extends AbilityKinds.Kind

	func gate(_s: GameState, p: PlayerModel, a: AbilityDef) -> StringName:
		return &"no_pet" if a.params.has("shroud") and p.pets.is_empty() else &""

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, _mult: float) -> void:
		Feign.start(s, p, a)


## lifetap: a hit that heals you for a share of it. The Shadow Knight's passive makes every so many Strikes ready a bigger one.
class LifetapKind:
	extends AbilityKinds.Kind
	const TWIN_REACH := 40.0                          # combat.js XR.twin

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, mult: float) -> void:
		var roll := s.rng.rr(s.tuning.roll_hit.x, s.tuning.roll_hit.y)
		var dmg := maxi(1, Rules.js_round(Rules.ab_val(a, &"damage", p.lvl) * roll * (1.0 - t.def.armor) * mult))
		var wither := 1.0                             # Withering Cloud: it heals more off that monster
		for d in t.dots:
			wither = maxf(wither, float(d.get("wither", 0.0)))
		Combat.hit_mob(s, t, dmg, &"direct", a.display_name, p)
		var share := float(a.params.get("tapHeal", s.tuning.raw.LIFETAP_HEAL))
		var h := maxi(1, Rules.js_round(dmg * share * _ready_blood(p) * wither))
		s.events.emit(&"lifetap", {"player": p.id, "mob": t.id, "amount": h})
		Combat.heal(s, p, h, a.display_name)
		if a.params.has("petTap"):
			for q in p.pets:
				if q.is_summon():
					Pets.heal(s, q, Rules.js_round(h * float(a.params.petTap)), a.display_name)
		if a.params.has("twin"):
			var o := Pets.nearest(s, t, TWIN_REACH + 0.001, func(m: MobModel) -> bool: return m != t and not m.dead)
			if o:
				Combat.hit_mob(s, o, dmg * float(a.params.twin), &"direct", a.display_name, p)

	func _ready_blood(p: PlayerModel) -> float:
		var pa := p.cls.passive
		if pa.get("kind") != "siphon" or p.build < int(pa.max):
			return 1.0
		p.build = 0
		return pa.x
