class_name HitKinds
extends RefCounted
## Kinds that hit one target: nuke and stun (with every extra an ability or fork can carry), Backstab, Hunter's Mark, and
## the later punches of a flurry (combat.js:785-850, :909).

const NOT_FROZEN := 0.35           # Shatter on something that isn't frozen
const BOMB_SECS := 9.0
const KIDNEY_SECS := 15.0
const DAGGER_REACH := 18.0


## One hit of an ability on one monster. x: what this hit is worth next to a full one.
static func strike(s: GameState, p: PlayerModel, a: AbilityDef, m: MobModel, x: float, bonus := false, kind: StringName = &"direct") -> void:
	var roll := s.rng.rr(s.tuning.roll_hit.x, s.tuning.roll_hit.y)
	Combat.hit_mob(s, m, Rules.ab_val(a, &"damage", p.lvl) * roll * (1.0 - m.def.armor) * x, kind, a.display_name, p, a.melee, bonus)


## A flurry rolls each of its hits by itself (Cast.land rolls the single ones). combat.js:725 hitLands.
static func lands(s: GameState, p: PlayerModel, a: AbilityDef, m: MobModel) -> bool:
	if int(a.params.get("hits", 1)) <= 1 or a.params.has("sure") or s.rng.next() >= Rules.resist_at(m.lv - p.lvl):
		return true
	s.events.emit(&"miss", {"mob": m.id, "player": p.id, "label": a.display_name})
	Combat.engage(s, m, p)
	return false


class HitKind:
	extends AbilityKinds.Kind
	var stuns := false

	func _init(do_stun: bool) -> void:
		stuns = do_stun

	func target_gate(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel) -> StringName:
		if a.params.has("dash") and MoveKinds.dash_spot(s, p, t) == Vector2.INF:
			return &"no_way"
		return &""

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, mult: float) -> void:
		var in_stance := p.buff(&"stance") > 0.0
		var bonus := false                               # the number shows orange: your setup paid off
		var held := _held_bonus(a, t)
		if held > 1.0:
			if a.params.has("vsRoot") and t.root > 0.0:
				s.events.emit(&"root_bites", {"mob": t.id, "player": p.id})
			mult *= held
			bonus = true
		if a.params.has("battleX") and not in_stance:
			mult *= float(a.params.battleX)   # WAR2: Shield Bash hits harder in Battle Stance
			bonus = true
		var pass_x := Passives.mult(p, a, t)
		mult *= pass_x
		bonus = bonus or pass_x > 1.001
		if a.params.has("dash"):
			MoveKinds.dash_to(s, p, t)
		if a.params.has("crane"):                        # Crane Kick: the landing stuns everything around you
			for m in s.mobs_within(p.pos(), float(a.params.craneR), true):
				AbilityKinds.stun(s, m, maxf(m.stun, float(a.params.crane) * AbilityKinds.boss_half(m) * Rules.dur_x(m.lv - p.lvl)))
		if a.params.has("tiger"):                        # Tiger Leap: ready again if this one dies soon
			t.on_death = {"t": float(a.params.tiger), "by": p.id, "ability": a.id}
		if a.params.has("hitSlow"):
			_light_slow(p, t, a.params.hitSlow)
		_hits(s, p, a, t, mult, bonus)
		if a.melee:
			Songs.bladesong(s, p, t)
		if a.params.has("petHeal") and Pets.main_summon(p):   # Elemental Lash mends your elemental
			Pets.heal(s, Pets.main_summon(p), Rules.js_round(Rules.extra(a, "petHeal", p.lvl) * mult), a.display_name)
		if a.params.has("bounce"):
			_bounce(s, p, a, t, mult, bonus)
		if not t.dead:
			_after(s, p, a, t, mult, in_stance)
		if a.params.has("kidney"):
			p.kidney = int(a.params.kidney)
			p.kidney_t = KIDNEY_SECS
		if a.params.has("sweep"):                        # Shield Sweep: everything in front of you, a shorter stun
			for m in s.mobs_within(p.pos(), float(a.params.sweep), true, t):
				if (m.x - p.x) * p.dir >= -4.0:
					HitKinds.strike(s, p, a, m, mult)
					if not m.dead:
						AbilityKinds.stun(s, m, Rules.secs_on(a, p, m) * float(a.params.sweepX))
		if a.params.has("burstR"):                       # Shatter Burst: splashes and chills round the target
			for m in s.mobs_within(t.pos(), float(a.params.burstR), false, t):
				HitKinds.strike(s, p, a, m, mult * float(a.params.burstX))
				if not m.dead:
					AbilityKinds.chill(s, m)

	## Druid: harder on something you hold. Rooted beats snared; they don't add up.
	func _held_bonus(a: AbilityDef, t: MobModel) -> float:
		if a.params.has("vsRoot") and t.root > 0.0:
			return float(a.params.vsRoot)
		if a.params.has("vsSnare") and (t.snare > 0.0 or t.aslow > 0.0 or t.chill > 0):
			return float(a.params.vsSnare)
		return 1.0

	## Mind Lash: a light attack slow that never waters down a stronger one.
	func _light_slow(p: PlayerModel, t: MobModel, slow: Dictionary) -> void:
		if t.aslow > 0.0 and t.aslow_x > float(slow.x):
			return
		t.aslow = maxf(t.aslow, float(slow.dur) * Rules.dur_x(t.lv - p.lvl))
		t.aslow_x = float(slow.x)
		t.slow_cast = false                  # its swings only (combat.js:880)

	func _hits(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, mult: float, bonus: bool) -> void:
		var x := mult * (float(a.params.undead) if a.params.has("undead") and t.def.undead else 1.0)
		var kind := &"direct"
		if a.params.has("shatter"):                      # huge on a frozen target, and the ice breaks
			kind = &"shatter"
			if t.root > 0.0:
				t.root = 0.0
				s.events.emit(&"shattered", {"mob": t.id})
			else:
				x *= NOT_FROZEN
		var n := int(a.params.get("hits", 1))
		if a.params.has("beat"):                         # each punch or dagger lands on its own frame of the move
			var round_you: Array = []
			if a.params.has("spread"):
				round_you = [t.id] + s.mobs_within(p.pos(), float(a.params.spread), false, t).map(func(m: MobModel) -> int: return m.id)
			for i in n:
				p.late_hits.append({"wait": float(a.params.beat[i]), "a": a, "mob": t.id, "mult": x, "bonus": bonus, "i": i,
					"swap": a.params.has("swap2") and i == n - 1, "round_you": round_you})
			return
		for i in n:
			if not t.dead and HitKinds.lands(s, p, a, t):
				HitKinds.strike(s, p, a, t, x, bonus, kind)

	## Throwing Knife: it skips on to others already fighting you (never pulls).
	func _bounce(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, mult: float, bonus: bool) -> void:
		var b: Dictionary = a.params.bounce
		var near := s.mobs_within(t.pos(), float(b.r), false, t).filter(func(m: MobModel) -> bool: return m.threat.get(p.id, 0.0) > 0.0)
		var from := t
		for m: MobModel in AbilityKinds.nearest_first(near, t.pos()).slice(0, int(b.n)):
			s.events.emit(&"bounce", {"player": p.id, "from": from.id, "mob": m.id, "ability": a.id})
			from = m
			HitKinds.strike(s, p, a, m, mult * float(b.x), bonus)

	## What stays on a target that lived.
	func _after(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, mult: float, in_stance: bool) -> void:
		if a.params.has("weak"):
			AbilityKinds.weaken(s, t, float(a.params.weak), float(a.params.get("weakT", 0.0)))
		if a.params.has("bombDot"):                      # Living Bomb: burns, then goes off (early if it dies)
			DotKinds.put(t, {"id": &"bomb", "name": "Living Bomb", "t": BOMB_SECS, "next": s.tuning.dot_tick, "by": p.id,
				"dmg": Rules.extra(a, "bombDot", p.lvl) * mult, "boom": Rules.extra(a, "bombBoom", p.lvl) * mult, "r": float(a.params.bombR)})
		if a.params.has("knock") and t.def.rank != MonsterDef.Rank.BOSS:
			MoveKinds.knock_back(s, t, float(a.params.knock), p.pos())
		if a.params.has("chill"):
			AbilityKinds.chill(s, t)
		if not stuns:
			return
		# Blind: with another monster on you, a long sleep that any damage breaks; alone or on a boss, the usual stun.
		if a.params.has("blind") and t.def.rank != MonsterDef.Rank.BOSS and s.mobs.any(func(m: MobModel) -> bool:
				return m != t and not m.dead and m.state == &"chase" and m.mez <= 0.0):
			t.mez = Rules.secs_on(a, p, t)
			t.stun = 0.0
			s.events.emit(&"blinded", {"mob": t.id, "secs": t.mez})
			return
		var secs := Rules.secs_on(a, p, t)
		if a.params.has("blind"):                        # the plain Gouge's length
			secs = Rules.at(a, p.cls.ability(a.id).duration, p.lvl) * Rules.dur_x(t.lv - p.lvl)
		if in_stance:
			secs *= float(a.params.get("defStun", 1.0))
		t.stun = secs
		s.events.emit(&"stunned", {"mob": t.id, "secs": t.stun})


## Backstab: x3 from Hide, x2 from behind or on a target that isn't watching. From the front it can't start.
class BackstabKind:
	extends AbilityKinds.Kind

	func target_gate(_s: GameState, p: PlayerModel, _a: AbilityDef, t: MobModel) -> StringName:
		return &"" if p.hidden() or p.kidney > 0 or HitKinds.open_to(p, t) else &"not_behind"

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, mult: float) -> void:
		var unseen := p.from_hide or t.lost > 0.0
		var open := unseen or HitKinds.open_to(p, t)
		if not open and p.kidney > 0:                    # a Kidney Shot charge: works from any side
			p.kidney -= 1
			open = true
		var x := 3.0 if unseen else 2.0 if open else 1.0
		var sure := p.ambush_x > 0.0
		if sure:
			x *= p.ambush_x
			p.ambush_x = 0.0
		s.events.emit(&"backstab", {"player": p.id, "mob": t.id, "from_hide": unseen})
		var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
		Combat.hit_mob(s, t, Rules.ab_val(a, &"damage", p.lvl) * x * roll * (1.0 - t.def.armor) * mult, &"direct", a.display_name, p, a.melee, false, null, sure)


## Is its back to you, or is it stunned or confused by Evade? (combat.js:73 behind, openTo)
static func open_to(p: PlayerModel, t: MobModel) -> bool:
	return (p.x - t.x) * t.dir < -2.0 or t.stun > 0.0 or t.lost > 0.0


## Hunter's Mark: your hits on it do more until it dies or gets home.
class MarkKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, _mult: float) -> void:
		t.mark = float(a.params.get("mark", 1.2))
		s.events.emit(&"marked", {"mob": t.id, "player": p.id})
		Combat.engage(s, t, p)


## combat.js:730 tickLateHits: the punches and daggers still on their way land when their moment comes.
static func tick_late(s: GameState, p: PlayerModel, dt: float) -> void:
	if p.late_hits.is_empty():
		return
	var due: Array[Dictionary] = []
	var keep: Array[Dictionary] = []
	for h in p.late_hits:
		h.wait -= dt
		(due if h.wait <= 0.0 else keep).append(h)
	p.late_hits = keep
	for h in due:
		var a: AbilityDef = h.a
		var t := s.mob(h.mob)
		if not h.round_you.is_empty():                   # Whirling Flurry: round whoever is still standing
			var left: Array = h.round_you.map(func(id: int) -> MobModel: return s.mob(id)).filter(func(m: MobModel) -> bool: return m != null and not m.dead)
			t = left[h.i % left.size()] if not left.is_empty() else null
		elif h.swap and t and not t.dead:
			t = _weaker_beside(s, p, t)
		if t and not t.dead and lands(s, p, a, t):
			strike(s, p, a, t, h.mult, h.bonus)


## Stab's second dagger goes to another enemy at arm's length with less health left than your target.
static func _weaker_beside(s: GameState, p: PlayerModel, t: MobModel) -> MobModel:
	var near := s.mobs_within(p.pos(), DAGGER_REACH, true, t).filter(func(m: MobModel) -> bool: return m.state == &"chase" and m.hp < t.hp)
	return AbilityKinds.nearest_first(near, p.pos())[0] if not near.is_empty() else t
