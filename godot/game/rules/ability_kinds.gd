class_name AbilityKinds
extends RefCounted
## What each ability kind does, keyed by its AbilityKindDef id: one entry per kind, all in this file. In the web game
## the same rules sit in ~65 `a.kind==='...'` branches across combat.js, spellinfo.js, anim.js and net.js.
##
## To add a kind: write a class below (gate() if it has its own "can I cast this?" rule, apply() for what it does),
## add one line to _build(), and give it its AbilityKindDef record in the converter (KINDS). Cast calls both; nothing
## else needs to know the kind.


## The base: no extra gate, does nothing.
class Kind:
	extends RefCounted

	## "" = fine; otherwise the reason it can't be cast (shown to the player by a listener).
	func gate(_s: GameState, _p: PlayerModel, _a: AbilityDef) -> StringName:
		return &""

	## Lands the ability. t: the target (null for self and area kinds). mult: the caster's power (STR/INT, stance).
	func apply(_s: GameState, _p: PlayerModel, _a: AbilityDef, _t: MobModel, _mult: float) -> void:
		pass


## Passive bonus on the class's main attack (classes.js C.pass; combat.js:759 passMult). Warrior "open": Strike hits
## harder out of Defensive Stance. Other passive kinds come with their classes.
static func pass_mult(p: PlayerModel, a: AbilityDef) -> float:
	var pa := p.cls.passive
	if pa.is_empty() or StringName(pa.get("main", "")) != a.id:
		return 1.0
	if pa.get("kind") == "open":
		return 1.0 if p.buff(&"stance") > 0.0 else float(pa.x)
	return 1.0


## nuke and stun (combat.js:785-850): one hit on the target; stun also holds it in place.
class HitKind:
	extends Kind
	var stuns := false

	func _init(do_stun: bool) -> void:
		stuns = do_stun

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, mult: float) -> void:
		var in_stance := p.buff(&"stance") > 0.0
		if a.params.has("battleX") and not in_stance:
			mult *= float(a.params.battleX)   # WAR2: Shield Bash hits harder in Battle Stance
		mult *= AbilityKinds.pass_mult(p, a)
		var roll := s.rng.rr(s.tuning.roll_hit.x, s.tuning.roll_hit.y)
		Combat.hit_mob(s, t, Rules.ab_val(a, &"damage", p.lvl) * roll * (1.0 - t.def.armor) * mult, &"direct", a.display_name, p, a.melee)
		if stuns and not t.dead:
			var def_x := float(a.params.get("defStun", 1.0)) if in_stance else 1.0
			t.stun = Rules.at(a, a.duration, p.lvl) * Rules.dur_x(t.lv - p.lvl) * def_x
			s.events.emit(&"stunned", {"mob": t.id, "secs": t.stun})


## snare (combat.js:860): slows the target's walking; Hamstring also slows its swings and bleeds it.
class SnareKind:
	extends Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, mult: float) -> void:
		var in_stance := p.buff(&"stance") > 0.0
		if not a.damage.is_empty():
			var roll := s.rng.rr(s.tuning.roll_hit.x, s.tuning.roll_hit.y)
			Combat.hit_mob(s, t, Rules.ab_val(a, &"damage", p.lvl) * roll * (1.0 - t.def.armor) * mult, &"direct", a.display_name, p, a.melee)
			if t.dead:
				return
		t.snare = Rules.at(a, a.duration, p.lvl) * Rules.dur_x(t.lv - p.lvl)
		if a.params.has("aslow"):
			t.aslow = t.snare
			var x: float = a.params.get("defSlowX", 0.0) if in_stance else a.params.get("slowX", 0.0)
			t.aslow_x = x if x > 0.0 else s.tuning.aslow_default
			t.slow_cast = not a.params.has("swingOnly")
		Combat.engage(s, t, p)
		if a.params.has("dot"):
			t.dots = t.dots.filter(func(d: Dictionary) -> bool: return d.id != a.id)
			var def_dot := float(a.params.get("defDot", 1.0)) if in_stance else 1.0
			t.dots.append({"id": a.id, "name": a.display_name, "t": t.snare, "next": s.tuning.dot_tick,
				"dmg": Rules.ab_val(a, &"dot", p.lvl) * mult * def_dot, "by": p.id})
		s.events.emit(&"snared", {"mob": t.id, "secs": t.snare})


## heal (combat.js:851): heals you; it can crit.
class HealKind:
	extends Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, mult: float) -> void:
		var crit := s.rng.next() < Rules.crit_chance(p)
		var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
		var h := Rules.js_round(Rules.ab_val(a, &"heal", p.lvl) * roll * mult * (s.tuning.crit_x if crit else 1.0))
		p.hp = minf(p.max_hp(), p.hp + h)
		s.events.emit(&"healed", {"player": p.id, "amount": h, "crit": crit, "label": a.display_name})


## buff (combat.js:884): a lasting effect on you. A toggle (Defensive Stance) is switched off by Cast's gate.
class BuffKind:
	extends Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, _mult: float) -> void:
		p.buffs[a.buff] = Rules.at(a, a.duration, p.lvl)
		if a.buff == &"stance":
			p.stance_x = float(a.params.get("stanceX", 0.0))
			p.stance_hit = float(a.params.get("stanceHit", 0.0))
		s.events.emit(&"buff_on", {"player": p.id, "buff": a.buff, "secs": p.buffs[a.buff]})


## cleave (combat.js:975): hits every monster around you, each rolling its own miss.
class CleaveKind:
	extends Kind

	func gate(s: GameState, p: PlayerModel, a: AbilityDef) -> StringName:
		for m in s.mobs:
			if not m.dead and m.dist_to(p) <= a.radius + m.pad():
				return &""
		return &"nothing_near"

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, mult: float) -> void:
		var in_stance := p.buff(&"stance") > 0.0
		var hits: Array[MobModel] = []
		for m in s.mobs:
			if not m.dead and m.dist_to(p) <= a.radius + m.pad():
				hits.append(m)
		for m in hits:
			if s.rng.next() < Rules.resist_at(m.lv - p.lvl):
				s.events.emit(&"miss", {"mob": m.id, "player": p.id, "label": a.display_name})
				Combat.engage(s, m, p)
				continue
			if a.damage.is_empty():
				Combat.engage(s, m, p)
				continue
			var vs := float(a.params.get("vsStun", 1.0)) if m.stun > 0.0 and not in_stance else 1.0
			var roll := s.rng.rr(s.tuning.roll_hit.x, s.tuning.roll_hit.y)
			var v := maxi(1, Rules.js_round(Rules.ab_val(a, &"damage", p.lvl) * roll * (1.0 - m.def.armor) * mult * vs))
			Combat.hit_mob(s, m, v, &"direct", a.display_name, p, a.melee)
			if a.params.has("threatX") and not m.dead:
				m.threat[p.id] = m.threat.get(p.id, 0.0) + v * (float(a.params.threatX) - 1.0)


## taunt (combat.js:925): the target turns to you: your threat goes above everyone else's.
class TauntKind:
	extends Kind

	func apply(s: GameState, p: PlayerModel, _a: AbilityDef, t: MobModel, _mult: float) -> void:
		var top := 0.0
		for pid: int in t.threat:
			if pid != p.id:
				top = maxf(top, t.threat[pid])
		t.threat[p.id] = maxf(t.threat.get(p.id, 0.0), top + 40.0)
		Combat.engage(s, t, p)
		s.events.emit(&"taunted", {"mob": t.id, "player": p.id})


static var _kinds: Dictionary = {}


## The registry: kind id -> its rules.
static func _build() -> void:
	_kinds = {
		&"nuke": HitKind.new(false),
		&"stun": HitKind.new(true),
		&"snare": SnareKind.new(),
		&"heal": HealKind.new(),
		&"buff": BuffKind.new(),
		&"cleave": CleaveKind.new(),
		&"taunt": TauntKind.new(),
	}


static func of(kind_id: StringName) -> Kind:
	if _kinds.is_empty():
		_build()
	if not _kinds.has(kind_id):
		push_error("ability kind %s has no rules in ability_kinds.gd" % kind_id)
		return Kind.new()
	return _kinds[kind_id]
