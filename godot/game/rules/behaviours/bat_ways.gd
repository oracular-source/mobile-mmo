class_name BatWays
extends RefCounted
## The crypt's own bats (js/cryptbats.js): they hang asleep under a wall top, drop awake when someone comes close or their pack is
## pulled, weave in, bite (slowly, `atkX`), flit off and hang in the air round you until the next bite. Calm again, they fly
## home and hang up. No dice: which way one veers goes by its number and its bites so far.
## For the screen (m.mem): bat = "in", "off" or "hang". Event: bat_drops {mob}.

const WAKE := 0.62                    # dropping awake
const STAGGER := 0.14                 # one after another
const OFF := 0.6                      # flitting away after a bite
const RING := Vector2(18, 14)         # where it hangs round you, inside melee reach


static func is_bat(m: MobModel) -> bool:
	return m.def.behaviours.any(func(b: BehaviourDef) -> bool: return b.kind == &"flit")


## Off the wall (IdleWays.waking).
static func wake(s: GameState, m: MobModel) -> void:
	m.get_up = WAKE + (m.id % 3) * STAGGER
	m.atk = 0.15 + (m.id % 3) * 0.5
	s.events.emit(&"bat_drops", {"mob": m.id})


## Calm: back to its roost, and asleep again. One with no roost just flutters about (false: it strolls).
static func idle(s: GameState, m: MobModel, dt: float) -> bool:
	m.mem.erase("bat")
	if m.sp == null or m.sp.lying <= 0.0:
		return false
	m.walk += dt
	if s.paths.path_to(m, m.hx, m.hy, m.def.speed * 0.7, dt) or m.pos().distance_to(Vector2(m.hx, m.hy)) < 3.0:
		m.x = m.hx
		m.y = m.hy
		m.lying = m.sp.lying
	return true


class Flit:
	extends MonsterBehaviours.Behaviour

	func think(s: GameState, m: MobModel, v: Actor, d: float, spd: float, dt: float, _b: BehaviourDef) -> bool:
		var q := m.mem
		if not q.has("bat"):
			q.bat = &"in"
			q.side = 1.0 if m.id % 2 else -1.0
			q.at = 0.0
			q.left = 0.0
			q.stuck = 0.0
			q.fly = 0.0
		m.atk -= dt
		q.fly += dt
		if spd <= 0.0:                                 # rooted: it still bites whoever stands in reach
			if m.atk <= 0.0 and d <= m.reach() + 4.0:
				_bite(s, m, v)
			return true
		var was := m.pos()
		var to := v.pos() - was
		if q.bat == &"in":
			if q.stuck > 0.0 or d > 26.0 and not s.map.sight_clear(m.x, m.y, v.x, v.y):
				q.stuck -= dt                          # round a coffin or a corner like anyone else
				s.paths.path_to(m, v.x, v.y, spd, dt)
			else:                                      # the curving way in
				var u := to / maxf(d, 1.0)
				var w: float = sin(q.fly * 4.2 + m.id * 2.1) * minf(26.0, d * 0.55) * q.side if d > 14.0 else 0.0
				s.paths.step_toward(m, v.x - u.y * w, v.y + u.x * w, spd * (1.25 if d < 24.0 else 1.0), dt)
				if m.pos().distance_to(was) < spd * dt * 0.3 and d > 12.0:
					q.stuck = 0.5
			if d <= 10.0:
				if m.atk <= 0.0:
					_bite(s, m, v)
					q.bat = &"off"
					q.left = OFF
					q.side = -q.side
					q.at = atan2((m.y - v.y) / RING.y, (m.x - v.x) / RING.x) + q.side * 1.1
				elif m.atk > 0.4:
					q.bat = &"hang"
					q.at = (m.pos() - v.pos()).angle()
		else:
			q.left -= dt
			if q.bat == &"off" and q.left <= 0.0:
				q.bat = &"hang"
			if q.bat == &"hang":                       # slowly circling
				q.at += q.side * 1.5 * dt
			var r: float = 1.15 if q.bat == &"off" else 1.0 + 0.15 * sin(q.fly * 2.3 + m.id)
			s.paths.step_toward(m, v.x + cos(q.at) * RING.x * r, v.y + sin(q.at) * RING.y * r, spd * (1.2 if q.bat == &"off" else 0.8), dt)
			if m.atk <= 0.3 or d > 34.0:
				q.bat = &"in"
		if absf(v.x - m.x) > 1.0:
			m.dir = 1 if v.x > m.x else -1
		return true

	func _bite(s: GameState, m: MobModel, v: Actor) -> void:
		MonsterBehaviours.swing(s, m, v, float(m.def.params.get("atkX", 1.0)))
