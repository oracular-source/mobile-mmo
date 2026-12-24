class_name Feign
extends RefCounted
## Lying down so they let you be. Two ways (combat.js, kind "feign"):
## - the Monk's Feign Death: everything on you walks home except your target, so a pack becomes a single. With only one on
##   you it lets go too.
## - the Necromancer's Grave Shroud: they all turn on your pet for a while, but nothing forgets you: their old hate is kept
##   aside and comes back when you get up.

static func start(s: GameState, p: PlayerModel, a: AbilityDef) -> void:
	p.cast = {}
	p.goal = Vector2.INF
	p.sit = false
	p.feign_still = float(a.params.get("still", 0.0))
	p.feign_stun = float(a.params.get("standStun", 0.0))
	p.feign_keep = -1
	p.shroud = a.params.has("shroud")
	var n := 0
	if p.shroud:
		p.feign_t = float(a.params.shroud)
		n = _hand_over(s, p)
	else:
		var f: Dictionary = s.tuning.raw.FEIGN
		var on := s.mobs.filter(func(m: MobModel) -> bool: return not m.dead and m.state == &"chase" and Combat.hates(s, m, p))
		var t := s.mob(p.target_id)
		if a.params.has("split") and on.size() > 1 and on.has(t):
			p.feign_keep = t.id
		p.feign_t = float(f.split) if p.feign_keep >= 0 else float(f.still) if p.feign_still > 0.0 else float(f.dur)
		for m: MobModel in on:
			if m.id == p.feign_keep:
				continue
			n += 1
			m.threat.erase(p.id)
			if a.params.has("split"):
				m.pet_threat.erase(p.id)
				if not Combat.hated(m):               # with friends it turns to them instead
					m.state = &"return"
					m.calm = float(f.calm)
	p.lying = true
	p.set_pose(&"feign", s.time)
	s.events.emit(&"feign_on", {"player": p.id, "secs": p.feign_t, "shroud": p.shroud, "keep": p.feign_keep, "fooled": n})


static func _hand_over(s: GameState, p: PlayerModel) -> int:
	var on := Combat.fighting(s, p)
	for m in on:
		var hate: float = m.threat.get(p.id, 0.0)
		m.parked[p.id] = {"you": hate, "pet": m.pet_threat.get(p.id, 0.0)}
		m.pet_threat[p.id] = m.pet_threat.get(p.id, 0.0) + hate + 1.0
		m.threat[p.id] = 0.0
		if Pets.by_id(p, m.pet_id) == null:
			m.pet_id = p.pets[0].id
	return on.size()


## A Feign Death it falls for: it loses interest. (Not the one a split keeps, and nobody is fooled by the Shroud.)
static func fools(p: PlayerModel, m: MobModel) -> bool:
	return p.lying and not p.shroud and m.id != p.feign_keep


## The player's half of the tick. walking: they asked to move, which gets them up.
static func tick(s: GameState, p: PlayerModel, dt: float, walking: bool) -> void:
	if not p.lying:
		return
	p.feign_t -= dt
	if p.shroud:
		for m in s.mobs:                              # hate you still earn (a poison ticking) is kept aside too
			var hate: float = m.threat.get(p.id, 0.0)
			if m.parked.has(p.id) and not m.dead and hate > 0.0:
				m.parked[p.id].you += hate
				m.pet_threat[p.id] = m.pet_threat.get(p.id, 0.0) + hate
				m.threat[p.id] = 0.0
	elif p.feign_still > 0.0:
		p.hp = minf(p.max_hp(), p.hp + p.max_hp() * p.feign_still * dt)
		p.mp = minf(p.max_mp(), p.mp + p.max_mp() * p.feign_still * dt)
	if walking or p.feign_t <= 0.0 or (p.shroud and p.pets.is_empty()):
		stand(s, p)


## Up again, for whatever reason: time, moving, a cast, the pet gone, or you died under it.
static func stand(s: GameState, p: PlayerModel) -> void:
	if not p.lying:
		return
	p.lying = false
	var kept := s.mob(p.feign_keep)
	if p.feign_stun > 0.0 and kept and not kept.dead and not p.dead:
		kept.stun = p.feign_stun * Rules.dur_x(kept.lv - p.lvl)
		kept.mez = 0.0
		s.events.emit(&"stunned", {"mob": kept.id, "secs": kept.stun})
	if p.shroud:
		for m in s.mobs:
			if m.parked.has(p.id):
				if not m.dead and not p.dead:
					m.threat[p.id] = m.threat.get(p.id, 0.0) + m.parked[p.id].you
					m.pet_threat[p.id] = m.parked[p.id].pet if not p.pets.is_empty() else 0.0
				m.parked.erase(p.id)
	p.feign_t = 0.0
	p.feign_keep = -1
	p.feign_stun = 0.0
	p.feign_still = 0.0
	p.shroud = false
	if not p.dead:
		p.set_pose(&"idle", s.time)
	s.events.emit(&"feign_off", {"player": p.id})
