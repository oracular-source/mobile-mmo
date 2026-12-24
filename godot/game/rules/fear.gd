class_name Fear
extends RefCounted
## A frightened monster (path.js fearThink): every second or so it picks a new spot a few tiles off, usually away from you,
## never into another camp's sight; boxed in by camps it cowers. "Away" is read off a safety map (Brogue's trick: distance
## to you turned upside down, then settled), so corners and dead ends don't look like a way out.
##
## The web game settled that map for the whole area. Here only the tiles it can reach before its next pick are worked out:
## the same answer where it matters, and a few milliseconds instead of a freeze on a phone.

const RUN_SPEED := 0.7               # update.js:169
const PICK_S := Vector2(1.0, 1.5)
const REACH := Vector2(3.0, 5.0)     # tiles
const TRIES := 20
const MAX_STEPS := 8
const LEAN := 0.6                    # how strongly it prefers "away"
const KEEP_OFF := 2.5                # tiles: never picks a spot closer to you
const FLEE_K := 1.2
const WINDOW := 9                    # tiles each way round it
const T := Pathing.T


static func tick(s: GameState, m: MobModel, from: Actor, spd: float, dt: float) -> void:
	m.fear_t -= dt
	if m.fear_t <= 0.0 or (m.fear_to == Vector2.INF and not m.cower):
		m.fear_t = s.rng.rr(PICK_S.x, PICK_S.y)
		_pick(s, m, from)
	if m.fear_to != Vector2.INF:
		var was := m.pos()
		if s.paths.path_to(m, m.fear_to.x, m.fear_to.y, spd, dt):
			m.fear_t = 0.0
		for o in _camps(s, m, INF):                   # this step took it nearer a camp's edge: flinch back, pick again
			var d := m.dist_to(o)
			if d < o.def.aggro + T * 0.5 and d < was.distance_to(o.pos()):
				m.x = was.x
				m.y = was.y
				m.fear_to = Vector2.INF
				m.cower = true
				m.fear_t = 0.4
				break
	elif m.cower:
		s.paths.step_toward(m, floorf(m.x / T) * T + 8.0, floorf(m.y / T) * T + 8.0, spd, dt)
	else:
		_run(s, m, from, spd, dt)


## Monsters minding their own business that aren't its own pack.
static func _camps(s: GameState, m: MobModel, reach: float) -> Array[MobModel]:
	return s.mobs.filter(func(o: MobModel) -> bool:
		return o != m and not o.dead and o.state == &"idle" and o.dist_to(m) < reach \
			and not (m.sp and o.sp and m.sp.group != "" and o.sp.group == m.sp.group))


static func _pick(s: GameState, m: MobModel, from: Actor) -> void:
	m.fear_to = Vector2.INF
	m.cower = false
	var g := s.paths
	var at := _tile(m)
	var you := _tile(from)
	if not g.open_tile(at) or not g.open_tile(you):
		return
	var camps := _camps(s, m, (REACH.y + 6.0) * T)
	var steps := g.steps_from(at)
	var safe := _safety(g, you, at)
	var here := _safe_at(safe, at, at)
	var opts: Array[Vector2] = []
	var weights: Array[float] = []
	var sum := 0.0
	var camp_hit := false
	for _i in TRIES:
		var a := s.rng.next() * TAU
		var spot := m.pos() + Vector2.from_angle(a) * s.rng.rr(REACH.x, REACH.y) * T
		var tile := Vector2i((spot / T).floor())
		if not g.open_tile(tile) or steps[tile.y * g.map.w + tile.x] > MAX_STEPS:
			continue
		spot = Vector2(tile * T) + Vector2(8, 8)
		if spot.distance_to(from.pos()) < KEEP_OFF * T:
			continue
		if camps.any(func(o: MobModel) -> bool: return _too_close(m, o, spot)):
			camp_hit = true
			continue
		var there := _safe_at(safe, at, tile)
		var gain := 0.0 if here == INF or there == INF else here - there
		opts.append(spot)
		weights.append(exp(clampf(gain * LEAN, -8.0, 8.0)))
		sum += weights[-1]
	if opts.is_empty():
		m.cower = camp_hit
		return
	var r := s.rng.next() * sum
	for i in opts.size():
		r -= weights[i]
		if r <= 0.0 or i == opts.size() - 1:
			m.fear_to = opts[i]
			return


## Would running to `spot` bring it within a camp's sight (plus a tile)? Already inside: only never closer.
static func _too_close(m: MobModel, o: MobModel, spot: Vector2) -> bool:
	var edge := o.def.aggro + T
	var now := m.dist_to(o)
	if now < edge:
		return spot.distance_to(o.pos()) < now
	return Geometry2D.get_closest_point_to_segment(o.pos(), m.pos(), spot).distance_to(o.pos()) < edge


## path.js fleeFrom: no spot fitted and no camp is in the way, so just run down the safety map, a few tiles ahead at a time.
static func _run(s: GameState, m: MobModel, from: Actor, spd: float, dt: float) -> void:
	var g := s.paths
	var at := _tile(m)
	var away := m.pos() + (m.pos() - from.pos()).normalized() * 20.0
	if not g.open_tile(at) or not g.open_tile(_tile(from)):
		s.paths.step_toward(m, away.x, away.y, spd, dt)
		return
	var safe := _safety(g, _tile(from), at)
	var cur := at
	var aim := Vector2.INF
	for _i in Pathing.LOOK:
		var best := cur
		var bv := _safe_at(safe, at, cur)
		for d in Pathing.DIRS:
			if g.can_step(cur, d) and _safe_at(safe, at, cur + d) < bv - 1e-6:
				bv = _safe_at(safe, at, cur + d)
				best = cur + d
		if best == cur:
			break
		cur = best
		var spot := g.spot_of(cur)
		if aim != Vector2.INF and not g.body_line(m.x, m.y, spot.x, spot.y):
			break
		aim = spot
	if aim == Vector2.INF:
		aim = g.spot_of(at)                           # cornered: it cowers in the middle of its tile
	s.paths.step_toward(m, aim.x, aim.y, spd, dt)


static func _tile(a: Actor) -> Vector2i:
	return Vector2i(int(floor(a.x / T)), int(floor(a.y / T)))


static func _safe_at(safe: PackedFloat32Array, middle: Vector2i, tile: Vector2i) -> float:
	var o := tile - middle + Vector2i(WINDOW, WINDOW)
	var n := WINDOW * 2 + 1
	return safe[o.y * n + o.x] if o.x >= 0 and o.y >= 0 and o.x < n and o.y < n else INF


## The safety map round `middle`: low = safe from someone standing on `you`.
static func _safety(g: Pathing, you: Vector2i, middle: Vector2i) -> PackedFloat32Array:
	var n := WINDOW * 2 + 1
	var steps := g.steps_from(you)
	var safe := PackedFloat32Array()
	safe.resize(n * n)
	safe.fill(INF)
	for i in n * n:
		var tile := middle + Vector2i(i % n, i / n) - Vector2i(WINDOW, WINDOW)
		if g.open_tile(tile) and steps[tile.y * g.map.w + tile.x] != Pathing.FAR:
			safe[i] = -FLEE_K * steps[tile.y * g.map.w + tile.x]
	for _pass in 32:                                  # settle: no tile more than a step worse than its best neighbour
		var changed := false
		for k in n * n * 2:
			var i := k if k < n * n else n * n * 2 - 1 - k
			if safe[i] == INF:
				continue
			var tile := middle + Vector2i(i % n, i / n) - Vector2i(WINDOW, WINDOW)
			for d in Pathing.DIRS:
				var v := _safe_at(safe, middle, tile + d) + 1.0
				if v < safe[i] - 1e-4 and g.can_step(tile, d):
					safe[i] = v
					changed = true
		if not changed:
			break
	return safe
