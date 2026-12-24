class_name DotKinds
extends RefCounted
## Damage over time: putting it on, ticking it, and what happens to it when its monster dies (combat.js:879, :1124;
## update.js:223). A DoT is a dictionary in MobModel.dots: {id, name, t, next, dmg, by} plus what a few carry:
##   cnt (counts as this many for the Shaman), weak (it hits softer), walk (ticks only while it walks),
##   leap (jumps on when its monster dies), boom + r (goes off at the end).

const LEAPS := 90.0                  # combat.js XR.leap
const SPREADS := 40.0                # XR.spores
const GARROTE_PUSH := 3.0


## One of its kind at a time: a new one replaces the old.
static func put(m: MobModel, dot: Dictionary) -> void:
	m.dots = m.dots.filter(func(d: Dictionary) -> bool: return d.id != dot.id or d.by != dot.by)
	m.dots.append(dot)


class DotKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, mult: float) -> void:
		# Twin Plague, Lacerate: a new cast replaces the oldest copy only once the stack is full.
		var same := t.dots.filter(func(d: Dictionary) -> bool: return d.id == a.id and d.by == p.id)
		if not same.is_empty() and same.size() >= int(a.params.get("stack", 1)):
			t.dots.erase(same[0])
		var garrote: bool = a.params.has("garrote") and p.from_hide
		t.dots.append(_dot(s, p, a, t, mult * (float(a.params.garrote) if garrote else 1.0)))
		if garrote:                                      # from Hide it also stops a spell and pushes the next one back
			AbilityKinds.break_cast(s, t, GARROTE_PUSH)
		if a.params.has("spores"):                       # Blight Spores, Plague Cloud: weaker on those beside it
			for m in s.mobs_within(t.pos(), SPREADS, false, t).slice(0, int(a.params.spores)):
				DotKinds.put(m, _dot(s, p, a, m, mult * float(a.params.sporeX)))
				s.events.emit(&"dot_on", {"mob": m.id, "player": p.id, "dot": a.id, "secs": m.dots[-1].t})
				Combat.engage(s, m, p)
		s.events.emit(&"dot_on", {"mob": t.id, "player": p.id, "dot": a.id, "secs": t.dots[-1].t})
		Combat.engage(s, t, p)

	func _dot(s: GameState, p: PlayerModel, a: AbilityDef, m: MobModel, x: float) -> Dictionary:
		var d := {"id": a.id, "name": a.display_name, "t": Rules.secs_on(a, p, m), "next": s.tuning.dot_tick,
			"dmg": Rules.ab_val(a, &"damage", p.lvl) * x, "by": p.id}
		for key: String in ["leap", "cnt", "weak", "wither"]:
			if a.params.has(key):
				d[key] = a.params[key]
		return d


## Ticks everything on one monster. True if it died.
static func tick(s: GameState, m: MobModel, dt: float) -> bool:
	for i in range(m.dots.size() - 1, -1, -1):
		var d: Dictionary = m.dots[i]
		d.t -= dt
		d.next -= dt
		if d.next <= 0.0:
			d.next += s.tuning.dot_tick
			var p := s.player(d.by)
			if p and not (d.has("walk") and _stands(s, m)):
				var x := Passives.dot_stack(p, m, d)
				if d.id == &"mrot" and m.aslow > 0.0 and m.deep_slow > 0.0:
					x *= m.deep_slow                         # Deep Slow: Mind Rot bites harder on a slowed one
				var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
				Combat.hit_mob(s, m, d.dmg * x * roll, &"dot", d.name, p, false, false, Pets.by_id(p, d.get("pet", -1)))
				if m.dead:
					return true
		if d.t <= 0.0:
			m.dots.erase(d)
			if d.has("boom"):
				_go_off(s, m, d)
				if m.dead:
					return true
	return false


## Thornsnare's test: held, or standing in reach of who it's after.
static func _stands(s: GameState, m: MobModel) -> bool:
	if m.root > 0.0 or m.stun > 0.0 or m.mez > 0.0 or m.state != &"chase":
		return true
	var v := Combat.victim(s, m)
	return v == null or m.dist_to(v) <= m.reach() + 1.0


## combat.js:1124 forkOnDeath: what was on it moves on, goes off, or gives an ability back.
static func on_death(s: GameState, m: MobModel) -> void:
	var left := m.dots
	m.dots = []
	for d in left:
		if d.has("leap") and d.t > 1.0:
			var near := s.mobs_within(m.pos(), LEAPS, false, m).filter(func(o: MobModel) -> bool:
				return o.state == &"chase" and not o.dots.any(func(x: Dictionary) -> bool: return x.id == d.id))
			if not near.is_empty():
				var to: MobModel = AbilityKinds.nearest_first(near, m.pos())[0]
				to.dots.append(d.duplicate())
				s.events.emit(&"dot_leaps", {"from": m.id, "mob": to.id, "dot": d.id, "secs": d.t})
		if d.has("boom"):
			_go_off(s, m, d)
	if not m.on_death.is_empty():
		var p := s.player(m.on_death.by)
		if p and p.cds.get(m.on_death.ability, 0.0) > 0.0:
			p.cds[m.on_death.ability] = 0.0
			s.events.emit(&"ready_again", {"player": p.id, "ability": m.on_death.ability})


## Living Bomb goes off onto everything near it.
static func _go_off(s: GameState, m: MobModel, d: Dictionary) -> void:
	var p := s.player(d.by)
	if p == null:
		return
	s.events.emit(&"explosion", {"mob": m.id, "x": m.x, "y": m.y, "r": d.r})
	for o in s.mobs_within(m.pos(), d.r):
		var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
		Combat.hit_mob(s, o, d.boom * roll * (1.0 - o.def.armor), &"direct", "Living Bomb", p)
