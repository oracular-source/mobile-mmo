class_name IdleWays
extends RefCounted
## What a monster does before a fight, besides strolling round home: walking a route (Greyfang, the corpse on the graveyard
## path), keeping beside its leader, lying in wait until someone comes close, and chanting round the Ring of Ash.

const T := 16.0
const WAKES := 56.0                  # js/world.js LIE.r, RITE.notice: someone this close
const GET_UP := 0.9                  # LIE.up: it can be hit, but doesn't act yet
const RITE_R := 3.6 * T
const RITE_KINDS := [&"chanter", &"acolyte", &"zealot"]


## spawns.js spawn(): what its spawn line gives it.
static func placed(s: GameState, m: MobModel) -> void:
	m.lying = m.sp.lying
	if m.type in RITE_KINDS:
		for o: Dictionary in s.map.objects:
			if o.kind == "ash_circle":
				var mid := Vector2((o.tile[0] + o.size[0] / 2.0) * T, (o.tile[1] + o.size[1] / 2.0) * T + 2.0)
				if mid.distance_to(Vector2(m.sp.x, m.sp.y)) < RITE_R:
					m.rite = mid


## How close someone must come to be noticed when it isn't the usual distance (combat.js noticeRange); 0 = the usual.
static func notice(m: MobModel) -> float:
	if chanting(m):
		return WAKES
	if m.lying > 0.0:
		return m.lying * T if m.lying > 1.0 else WAKES
	return 0.0


static func chanting(m: MobModel) -> bool:
	return m.rite != Vector2.INF and m.state == &"idle" and m.stun <= 0.0 and m.mez <= 0.0


## Once a tick before it acts. True while it is still getting to its feet.
static func waking(s: GameState, m: MobModel, dt: float) -> bool:
	if m.lying > 0.0 and m.state != &"idle":         # someone came close, or it or its pack was hit
		m.lying = 0.0
		if BatWays.is_bat(m):
			BatWays.wake(s, m)
			return true
		m.get_up = GET_UP
		var at := Vector2i(int(m.x / T), int(m.y / T))
		var how := &"rise_wet" if s.map.slow_tile[at.y * s.map.w + at.x] == 1 else &"rise_grave" if _by_grave(s, m) else &"rise"
		m.play(how, s.time, GET_UP)
		s.events.emit(&"rises", {"mob": m.id, "how": how})
	if m.rite != Vector2.INF and m.state == &"chase" and not m.mem.has("rite_broken"):
		m.mem.rite_broken = true
		s.events.emit(&"rite_broken", {"mob": m.id})
	if m.get_up <= 0.0:
		return false
	m.get_up -= dt
	return true


## An open grave right above it: it climbs out of that (js/world.js graveAt).
static func _by_grave(s: GameState, m: MobModel) -> bool:
	var tx := floori(m.hx / T)
	var ty := floori(m.hy / T) - 1
	return s.map.objects.any(func(o: Dictionary) -> bool:
		return o.kind == "fresh_dig" and int(o.tile[1]) == ty and tx >= int(o.tile[0]) and tx < int(o.tile[0]) + int(o.size[0]))


## Its idle tick. False = it has no way of its own, so it strolls.
static func tick(s: GameState, m: MobModel, dt: float) -> bool:
	if m.lying > 0.0:
		return true
	if BatWays.is_bat(m):
		return BatWays.idle(s, m, dt)
	if chanting(m):
		if m.pos().distance_to(Vector2(m.hx, m.hy)) > 2.0:
			s.paths.step_toward(m, m.hx, m.hy, m.speed() * 0.35, dt)
		else:
			m.face = (m.rite - m.pos()).normalized()
			m.dir = 1 if m.rite.x > m.x else -1
		return true
	if not m.sp.route.is_empty():
		_walk_route(s, m, dt)
		return true
	var lead := m.sp.follow.mob if m.sp.follow else null
	if lead and not lead.dead:                       # Greyfang's pack keeps at his side
		s.paths.path_to(m, lead.x + m.sp.follow_at.x, lead.y + m.sp.follow_at.y, m.def.speed * 0.5, dt)
		_home_here(m)
		return true
	return false


## js/world.js walkRoute: point to point at a stroll. Blocked for a few seconds, it skips to the next.
static func _walk_route(s: GameState, m: MobModel, dt: float) -> void:
	var r := m.sp.route
	var i: int = m.mem.get("route_i", 0)
	var was := m.pos()
	if s.paths.path_to(m, r[i].x, r[i].y, m.def.speed * 0.4, dt) or m.pos().distance_to(r[i]) < 4.0:
		m.mem.route_i = (i + 1) % r.size()
		m.mem.stuck = 0.0
	elif m.pos().distance_to(was) < 0.05:
		m.mem.stuck = float(m.mem.get("stuck", 0.0)) + dt
		if m.mem.stuck > 3.0:
			m.mem.route_i = (i + 1) % r.size()
			m.mem.stuck = 0.0
	_home_here(m)


## Home is wherever it left the path, so walking back never takes it through the trees.
static func _home_here(m: MobModel) -> void:
	m.hx = m.x
	m.hy = m.y
