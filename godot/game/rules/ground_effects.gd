class_name GroundEffects
extends RefCounted
## Things lying on the ground that work by themselves (update.js:98-123): circles (Consecrate, Venom Totem, Volley, Flame
## Wall) that tick on whoever stands in them, and traps that wait for the first monster to step in. Their state is
## GameState.grounds, plain dictionaries with an id, so the screen can draw each from its events:
##   ground_on  {ground, player, ability, shape, x, y, r, secs}     ground_tick {ground}
##   ground_off {ground, why: "ended" | "replaced" | "sprung"}

const TRAP_LASTS := 60.0
const TRAPS_MAX := 2


## A circle: one per player, a new one takes the old one's place. mult: the caster's power.
static func lay(s: GameState, p: PlayerModel, a: AbilityDef, at: Vector2, mult: float) -> Dictionary:
	remove_all(s, p.id, &"circle")
	var every := float(a.params.get("tick", 1.0))
	return _add(s, p, a, &"circle", at, {
		"r": a.radius, "t": Rules.at(a, a.duration, p.lvl) + Tricks.ground_longer(p, a), "next": every, "every": every,
		"heal": Rules.ab_val(a, &"heal", p.lvl) * mult, "dmg": Rules.ab_val(a, &"damage", p.lvl) * mult,
		"all": a.params.has("all"),                          # hurts any monster, not just the undead
		"team": float(a.params.get("team", 0.0)),            # the share of the heal friends get
		"sanct": float(a.params.get("sanct", 0.0)),          # Sanctuary: you take this share of a hit inside it
		"pin": float(a.params.get("pin", 0.0)), "pinned": [],   # Pinning Volley: roots each monster once
		"one": a.params.has("one")})                         # Mending Totem poisons only the nearest


static func set_trap(s: GameState, p: PlayerModel, a: AbilityDef, mult: float) -> Dictionary:
	var mine := s.grounds.filter(func(g: Dictionary) -> bool: return g.by == p.id and g.shape == &"trap")
	if mine.size() >= TRAPS_MAX:
		_remove(s, mine[0], &"replaced")
	return _add(s, p, a, &"trap", p.pos(), {
		"r": 0.0, "t": TRAP_LASTS, "dmg": Rules.ab_val(a, &"damage", p.lvl) * mult, "sanct": 0.0,
		"bleed": Rules.extra(a, "bleed", p.lvl) * mult, "bleed_t": float(a.params.get("bleedT", 12.0)),
		"blast": float(a.params.get("blast", 0.0)), "knock": float(a.params.get("knock", 0.0))})


static func _add(s: GameState, p: PlayerModel, a: AbilityDef, shape: StringName, at: Vector2, g: Dictionary) -> Dictionary:
	g.merge({"id": s.new_id(), "by": p.id, "ability": a.id, "name": a.display_name, "shape": shape, "x": at.x, "y": at.y})
	s.grounds.append(g)
	s.events.emit(&"ground_on", {"ground": g.id, "player": p.id, "ability": a.id, "shape": shape, "x": at.x, "y": at.y,
		"r": g.r, "secs": g.t})
	return g


static func _remove(s: GameState, g: Dictionary, why: StringName) -> void:
	s.grounds.erase(g)
	s.events.emit(&"ground_off", {"ground": g.id, "why": why})


## Everything this player laid (of one shape, or all of it: they died).
static func remove_all(s: GameState, pid: int, shape: StringName = &"") -> void:
	for g: Dictionary in s.grounds.duplicate():
		if g.by == pid and (shape == &"" or g.shape == shape):
			_remove(s, g, &"replaced")


static func circle_of(s: GameState, pid: int) -> Dictionary:
	for g in s.grounds:
		if g.by == pid and g.shape == &"circle":
			return g
	return {}


static func tick(s: GameState, dt: float) -> void:
	for g: Dictionary in s.grounds.duplicate():
		var p := s.player(g.by)
		if p == null:
			_remove(s, g, &"ended")
			continue
		g.t -= dt
		if g.shape == &"trap":
			_tick_trap(s, p, g)
		else:
			_tick_circle(s, p, g, dt)
		if g.t <= 0.0 and s.grounds.has(g):
			_remove(s, g, &"ended")


static func _tick_circle(s: GameState, p: PlayerModel, g: Dictionary, dt: float) -> void:
	g.next -= dt
	if g.next > 0.0:
		return
	g.next += g.every
	var at := Vector2(g.x, g.y)
	s.events.emit(&"ground_tick", {"ground": g.id})
	if g.heal > 0.0:
		for pid: int in s.players:
			var q: PlayerModel = s.players[pid]
			var part: float = 1.0 if pid == g.by else g.team
			if part > 0.0 and not q.dead and q.pos().distance_to(at) <= g.r:
				Combat.heal(s, q, maxi(1, Rules.js_round(g.heal * part)), g.name, false, g.by)
	# Only monsters already in a fight: a circle never pulls.
	var inside := s.mobs_within(at, g.r).filter(func(m: MobModel) -> bool: return m.state == &"chase")
	inside.sort_custom(func(m: MobModel, o: MobModel) -> bool: return m.pos().distance_to(at) < o.pos().distance_to(at))
	for m: MobModel in inside.slice(0, 1) if g.one else inside:
		if g.pin > 0.0 and not g.pinned.has(m.id):
			g.pinned.append(m.id)
			m.root_brk = 0.0
			m.root = maxf(m.root, g.pin * Rules.dur_x(m.lv - p.lvl))
			s.events.emit(&"rooted", {"mob": m.id, "secs": m.root})
		var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
		if g.all:
			Combat.hit_mob(s, m, g.dmg * roll * (1.0 - m.def.armor), &"dot", g.name, p)
		elif m.def.undead:
			Combat.hit_mob(s, m, g.dmg * roll, &"holy", g.name, p)


## The first monster to step in sets it off. Monsters stop their reach away from you, so a trap at your feet still catches them.
static func _tick_trap(s: GameState, p: PlayerModel, g: Dictionary) -> void:
	var at := Vector2(g.x, g.y)
	var first: MobModel = null
	for m in s.mobs:
		if not m.dead and m.pos().distance_to(at) <= m.reach() + 1.0:
			first = m
			break
	if first == null:
		return
	_remove(s, g, &"sprung")
	var hit: Array[MobModel] = [first]
	if g.blast > 0.0:
		hit = s.mobs_within(at, g.blast)
	for m in hit:
		var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
		Combat.hit_mob(s, m, g.dmg * roll * (1.0 - m.def.armor), &"direct", g.name, p)
		if g.has("again"):                              # a Ranger's purple: a second, smaller spike
			var small := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
			Combat.hit_mob(s, m, g.dmg * g.again * small * (1.0 - m.def.armor), &"direct", g.name, p)
		if not m.dead and g.knock > 0.0 and m.def.rank != MonsterDef.Rank.BOSS:
			MoveKinds.knock_back(s, m, g.knock, at)
	if not first.dead:
		DotKinds.put(first, {"id": &"bleed", "name": "Bleed", "t": g.bleed_t, "next": s.tuning.dot_tick, "dmg": g.bleed, "by": p.id})
