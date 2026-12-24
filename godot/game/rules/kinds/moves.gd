class_name MoveKinds
extends RefCounted
## Getting about and slipping away: Blink, Disengage, Hide, Evade, and the shoves and leaps other kinds use
## (combat.js:892-908, :941-951, :1066-1112).

const DASH_ROUND := 6                # tiles of travel a leap may go round things
const FEINT_REACH := 30.0            # combat.js XR.feint


## blink: a short jump the way you last moved. back: Disengage hops away from the nearest thing on you.
class BlinkKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, mult: float) -> void:
		var on := AbilityKinds.nearest_first(Combat.fighting(s, p), p.pos())
		var from: MobModel = on[0] if not on.is_empty() else s.mob(p.target_id)
		var way := p.heading if p.heading != Vector2.ZERO else Vector2(p.dir, 0)
		if a.params.has("back") and from and not from.dead and from.pos() != p.pos():
			way = p.pos() - from.pos()
		var was := p.pos()
		var to := MoveKinds.slide(s, was, way, a.cast_range)
		p.x = to.x
		p.y = to.y
		p.goal = Vector2.INF
		p.wp = {}
		s.events.emit(&"blinked", {"player": p.id, "ability": a.id, "from": was, "to": to})
		var shot := p.main_attack()
		if a.params.has("recoil") and from and not from.dead and shot:   # Recoil Shot: a free, snaring shot as you go
			HitKinds.strike(s, p, shot, from, mult)
			if not from.dead:
				from.snare = maxf(from.snare, float(a.params.recoil) * Rules.dur_x(from.lv - p.lvl))
				s.events.emit(&"snared", {"mob": from.id, "secs": from.snare})


## stealth: monsters don't notice you until you act or get hit.
class StealthKind:
	extends AbilityKinds.Kind
	const UNTIL_BROKEN := 9999.0

	func gate(s: GameState, p: PlayerModel, _a: AbilityDef) -> StringName:
		if p.hidden():
			return &"hidden"
		return &"in_fight" if not Combat.fighting(s, p).is_empty() else &""

	func apply(s: GameState, p: PlayerModel, _a: AbilityDef, _t: MobModel, _mult: float) -> void:
		p.buffs[&"hide"] = UNTIL_BROKEN
		s.events.emit(&"buff_on", {"player": p.id, "buff": &"hide", "secs": UNTIL_BROKEN})


## evade: everything on you loses track of you for a moment; two or more lash out at each other meanwhile (behaviours.gd).
class EvadeKind:
	extends AbilityKinds.Kind

	func gate(s: GameState, p: PlayerModel, _a: AbilityDef) -> StringName:
		return &"no_fight" if Combat.fighting(s, p).is_empty() else &""

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, _mult: float) -> void:
		var on := Combat.fighting(s, p)
		for m in on:
			m.threat[p.id] = 0.0
			m.lost = Rules.at(a, a.duration, p.lvl) * AbilityKinds.boss_half(m)
			m.brawl = a.params.has("brawl") and on.size() >= 2
			s.events.emit(&"lost_you", {"mob": m.id, "player": p.id, "secs": m.lost})
		var t := s.mob(p.target_id)
		if a.params.has("evStun"):                       # Ambush: your target is stunned, your next Backstab crits
			if t and not t.dead and t.dist_to(p) < 40.0:
				AbilityKinds.stun(s, t, float(a.params.evStun) * AbilityKinds.boss_half(t) * Rules.dur_x(t.lv - p.lvl))
			p.ambush_x = float(a.params.evCrit)
		if a.params.has("evDaze"):                       # Feint: everything around you is dazed
			for m in s.mobs_within(p.pos(), FEINT_REACH):
				if m.state == &"chase":
					AbilityKinds.stun(s, m, maxf(m.stun, float(a.params.evDaze) * AbilityKinds.boss_half(m) * Rules.dur_x(m.lv - p.lvl)))


## As far as `px` along a direction, stopping before a wall.
static func slide(s: GameState, from: Vector2, way: Vector2, px: float) -> Vector2:
	var step := way.normalized()
	var n := 0.0
	while n + 2.0 <= px and not s.map.blocked(from.x + step.x * (n + 2.0), from.y + step.y * (n + 2.0)):
		n += 2.0
	return from + step * n


## combat.js:1094 knockBack: shoved straight away from a spot, stopping at a wall.
static func knock_back(s: GameState, m: MobModel, px: float, from: Vector2) -> void:
	if m.pos() == from:
		return
	var to := slide(s, m.pos(), m.pos() - from, px)
	m.x = to.x
	m.y = to.y
	m.wp = {}
	s.events.emit(&"knocked", {"mob": m.id, "to": to})


static func dash_to(s: GameState, p: PlayerModel, t: MobModel) -> void:
	var to := dash_spot(s, p, t)
	if to == Vector2.INF:
		to = slide(s, p.pos(), t.pos() - p.pos(), p.dist_to(t) - 10.0)
	var was := p.pos()
	p.x = to.x
	p.y = to.y
	p.goal = Vector2.INF
	p.wp = {}
	s.events.emit(&"dashed", {"player": p.id, "mob": t.id, "from": was, "to": to})


## combat.js:1077 dashPlan: where a leap at it lands. Straight in when nothing is in the way, else round it along the
## walk grid, a few tiles at most. INF = no way through.
static func dash_spot(s: GameState, p: PlayerModel, t: MobModel) -> Vector2:
	var spot := _straight(s, p.pos(), t.pos())
	if spot != Vector2.INF:
		return spot
	var at := p.pos()
	var gone := 0.0
	for corner in s.paths.way_to(at, t.pos(), DASH_ROUND + 2):
		gone += at.distance_to(corner)
		at = corner
		if gone > DASH_ROUND * GameMap.T:
			break
		spot = _straight(s, at, t.pos())
		if spot != Vector2.INF:
			return spot
	return Vector2.INF


static func _straight(s: GameState, from: Vector2, to: Vector2) -> Vector2:
	var far := from.distance_to(to) - 10.0
	if far < 2.0:
		return from
	var spot := slide(s, from, to - from, far)
	return spot if from.distance_to(spot) > far - 2.0 else Vector2.INF
