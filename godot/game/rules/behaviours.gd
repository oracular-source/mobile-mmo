class_name MonsterBehaviours
extends RefCounted
## What monsters do, decided only by the Authority (AI is never run on a guest). A monster's fight steps come from its
## MonsterDef.behaviours, in order (update.js:183-197's ladder of flags, as data); the first step that takes the tick ends
## it. Idle (stroll, notice) and walking home are the same for every monster and live here too.
##
## To add a behaviour: a class below with think(), one line in _build(), and its row in the converter's BEHAVIOUR_CHAIN.

const POSE_HOLD := 0.5               # a swing or a flinch plays this long before walk/idle takes over


class Behaviour:
	extends RefCounted

	## v: who it's after, d: how far. Return true to end its tick here.
	func think(_s: GameState, _m: MobModel, _v: PlayerModel, _d: float, _spd: float, _dt: float, _b: BehaviourDef) -> bool:
		return false


## update.js:198-201: walk at it (round trees and walls), stop just short, swing when the clock comes round.
class ChaseAndSwing:
	extends Behaviour

	func think(s: GameState, m: MobModel, v: PlayerModel, d: float, spd: float, dt: float, _b: BehaviourDef) -> bool:
		if d > m.reach():
			if spd > 0.0:
				s.paths.path_to(m, v.x, v.y, spd, dt)
			return true
		m.dir = 1 if v.x > m.x else -1
		m.face = (v.pos() - m.pos()).normalized() if d > 0.0 else m.face
		m.atk -= dt
		if m.atk <= 0.0:
			m.atk = s.tuning.mob_swing * (m.aslow_x if m.aslow > 0.0 and m.aslow_x > 0.0 else 1.0)
			m.set_pose(&"swing", s.time)
			s.events.emit(&"mob_swing", {"mob": m.id, "player": v.id})
			Combat.hurt_player(s, m, v)
		return true


## world.js:446 wolfFlee: at its share of health it turns tail for a few seconds and runs for open ground; anything idle it
## runs past joins in. (No crossroads monster flees; this is here so the list shows a step that takes the tick.)
class Flee:
	extends Behaviour
	const FLEE_TIME := 4.0

	func think(s: GameState, m: MobModel, v: PlayerModel, _d: float, spd: float, dt: float, b: BehaviourDef) -> bool:
		if not m.fled and m.hp <= m.maxhp * float(b.params.get("at", 0.2)):
			m.fled = true
			m.flee_t = FLEE_TIME
			s.events.emit(&"flees", {"mob": m.id})
		if m.flee_t <= 0.0:
			return false
		m.flee_t -= dt
		if m.flee_to == Vector2.INF or m.pos().distance_to(m.flee_to) < 4.0:
			m.flee_to = m.pos() + (m.pos() - v.pos()).normalized() * (4.0 + s.rng.next() * 4.0) * 16.0
		if spd > 0.0:
			s.paths.path_to(m, m.flee_to.x, m.flee_to.y, spd * 1.05, dt)
		for o in s.mobs:
			if o != m and not o.dead and o.state == &"idle" and o.dist_to(m) < 40.0:
				Combat.engage(s, o, v)
		return true


static var _kinds: Dictionary = {}


static func _build() -> void:
	_kinds = {
		&"chase_and_swing": ChaseAndSwing.new(),
		&"flee": Flee.new(),
	}


static func of(kind: StringName) -> Behaviour:
	if _kinds.is_empty():
		_build()
	if not _kinds.has(kind):
		push_error("monster behaviour %s has no rules in behaviours.gd" % kind)
		_kinds[kind] = Behaviour.new()
	return _kinds[kind]


## One monster's tick (update.js:163-207), in the web game's order.
static func tick_mob(s: GameState, m: MobModel, dt: float) -> void:
	m.moved = false
	if _tick_dots(s, m, dt):
		return
	m.root = maxf(0.0, m.root - dt) if m.root > 0.0 else 0.0
	m.snare = maxf(0.0, m.snare - dt) if m.snare > 0.0 else 0.0
	if m.aslow > 0.0:
		m.aslow -= dt
	if m.calm > 0.0:
		m.calm -= dt
	if m.crack > 0.0:
		m.crack -= dt
	if m.mez > 0.0:
		m.mez -= dt
		return
	if m.stun > 0.0:
		m.stun -= dt
		return
	var spd := m.def.speed * (s.tuning.snare_keep if m.snare > 0.0 else 1.0) * (0.0 if m.root > 0.0 else 1.0)
	match m.state:
		&"idle":
			_stroll(s, m, dt)
			_notice(s, m)
		&"chase":
			var v := Combat.victim(s, m)
			if v == null:
				m.state = &"return"
			else:
				var d := m.dist_to(v)
				for b in m.def.behaviours:
					if of(b.kind).think(s, m, v, d, spd, dt, b) and b.can_end_tick:
						break
		&"return":
			_go_home(s, m, dt)
	m.settle_pose(s.time, POSE_HOLD)


## update.js:155 noticing: in range for your level, in sight, not 3+ levels below you, not calm after your arrival.
static func _notice(s: GameState, m: MobModel) -> void:
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if p.dead or m.calm > 0.0 or m.lv <= p.lvl - 3:
			continue
		if m.dist_to(p) < Rules.notice_range(s.tuning, m, p.lvl, s.map.zone) and not Combat.arrive_hold(s, m, p) \
				and (s.map.zone == "arena" or s.map.sight_clear(m.x, m.y, p.x, p.y)):
			Combat.engage(s, m, p)
			return


## update.js:211 mobStroll: wander round home now and then, slowly.
static func _stroll(s: GameState, m: MobModel, dt: float) -> void:
	if m.arr_calm:
		for pid: int in s.players:
			if Combat.arrive_hold(s, m, s.players[pid]):
				return
	m.wt -= dt
	if m.wt <= 0.0:
		m.wt = s.rng.rr(2, 6)
		m.wx = m.hx + s.rng.rr(-20, 20)
		m.wy = m.hy + s.rng.rr(-14, 14)
		if s.map.blocked(m.wx, m.wy):
			m.wx = m.hx
			m.wy = m.hy
	s.paths.step_toward(m, m.wx, m.wy, m.def.speed * 0.35, dt)


## update.js:218 mobGoHome: back home fast, then full health and a clean slate.
static func _go_home(s: GameState, m: MobModel, dt: float) -> void:
	if s.paths.path_to(m, m.hx, m.hy, m.def.speed * 1.6, dt) or Vector2(m.x - m.hx, m.y - m.hy).length() < 3.0:
		m.state = &"idle"
		m.hp = m.maxhp
		m.root = 0.0
		m.snare = 0.0
		m.aslow = 0.0
		m.crack = 0.0
		m.fled = false
		m.flee_t = 0.0
		m.flee_to = Vector2.INF


## update.js:223 tickDots: damage over time ticks every DOT_TICK seconds. True if it died.
static func _tick_dots(s: GameState, m: MobModel, dt: float) -> bool:
	var i := m.dots.size() - 1
	while i >= 0:
		var d: Dictionary = m.dots[i]
		d.t -= dt
		d.next -= dt
		if d.next <= 0.0:
			d.next += s.tuning.dot_tick
			var p := s.player(d.by)
			if p:
				var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
				Combat.hit_mob(s, m, d.dmg * roll, &"dot", d.name, p)
				if m.dead:
					return true
		if d.t <= 0.0 and i < m.dots.size():
			m.dots.remove_at(i)
		i -= 1
	return false
