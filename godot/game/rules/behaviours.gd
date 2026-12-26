class_name MonsterBehaviours
extends RefCounted
## What monsters do, decided only by the Authority (AI is never run on a guest). A monster's fight steps come from its
## MonsterDef.behaviours, in order (update.js:183-197's ladder of flags, as data); the first step that takes the tick ends
## it. Idle (stroll, notice) and walking home are the same for every monster and live here too.
##
## To add a behaviour: a class with think() in a file under behaviours/, one line in _build(), its row in the converter's
## BEHAVIOUR_CHAIN. A behaviour keeps its clocks in m.mem (emptied when the monster walks home).

const POSE_HOLD := 0.5               # a swing or a flinch plays this long before walk/idle takes over


class Behaviour:
	extends RefCounted

	## v: who it's after (a player, a pet or a decoy: Combat.victim), d: how far. Return true to end its tick here.
	func think(_s: GameState, _m: MobModel, _v: Actor, _d: float, _spd: float, _dt: float, _b: BehaviourDef) -> bool:
		return false


## update.js:198-201: walk at it (round trees and walls), stop just short, swing when the clock comes round.
class ChaseAndSwing:
	extends Behaviour

	func think(s: GameState, m: MobModel, v: Actor, d: float, spd: float, dt: float, _b: BehaviourDef) -> bool:
		if d > m.reach():
			if spd > 0.0:
				s.paths.path_to(m, v.x, v.y, spd, dt)
			return true
		m.near = true
		m.dir = 1 if v.x > m.x else -1
		m.face = (v.pos() - m.pos()).normalized() if d > 0.0 else m.face
		m.atk -= dt
		if m.atk <= 0.0:
			MonsterBehaviours.swing(s, m, v)
		return true


## One blow at whoever it is after, and the wait for the next, `slower` times a normal swing.
static func swing(s: GameState, m: MobModel, v: Actor, slower := 1.0) -> void:
	m.atk = s.tuning.mob_swing * slower * (m.aslow_x if m.aslow > 0.0 and m.aslow_x > 0.0 else 1.0) \
		* (float(s.tuning.raw.MOBX.discord) if m.discord > 0.0 else 1.0)
	m.set_pose(&"swing", s.time)
	s.events.emit(&"mob_swing", {"mob": m.id, "player": v.id})
	if v is PlayerModel:
		Combat.hurt_player(s, m, v as PlayerModel)
	elif v is PetModel:
		Pets.hit_by_mob(s, m, v as PetModel)
	else:
		s.events.emit(&"decoy_missed", {"mob": m.id, "decoy": v.id})


## world.js:446 wolfFlee: at its share of health it turns tail for a few seconds and runs for open ground; anything idle it
## runs past joins in.
class Flee:
	extends Behaviour
	const FLEE_TIME := 4.0

	func think(s: GameState, m: MobModel, v: Actor, _d: float, spd: float, dt: float, b: BehaviourDef) -> bool:
		if not m.fled and m.hp <= m.maxhp * float(b.params.get("at", 0.2)) and Tricks.worn(Combat.owner_of(s, v), "noFlee").is_empty():   # Greyfang's Ruff
			m.fled = true
			m.flee_t = FLEE_TIME
			s.events.emit(&"flees", {"mob": m.id})
		if m.flee_t <= 0.0:
			return false
		m.flee_t -= dt
		if m.flee_to == Vector2.INF or m.pos().distance_to(m.flee_to) < 4.0:
			m.flee_to = s.paths.run_spot(m, v.pos(), s.rng)
		if spd > 0.0:
			s.paths.path_to(m, m.flee_to.x, m.flee_to.y, spd * 1.05, dt)
		for o in s.mobs:
			if o != m and not o.dead and o.state == &"idle" and o.dist_to(m) < 40.0:
				Combat.engage(s, o, Combat.owner_of(s, v))
		return true


## world.js:431 namedAdds: at each share of its health it calls help: rats pour out of the nearest holes in the walls, or
## come up beside it where there are none. They're after you from the start, but each must climb out first.
class SummonAdds:
	extends Behaviour
	const HOLE_REACH := 160.0

	func think(s: GameState, m: MobModel, v: Actor, _d: float, _spd: float, _dt: float, b: BehaviourDef) -> bool:
		var waves: Array = b.params.waves
		while m.waves_done < waves.size() and m.hp <= m.maxhp * float(waves[m.waves_done].at):
			var w: Dictionary = waves[m.waves_done]
			m.waves_done += 1
			m.set_pose(&"squeal", s.time)
			s.events.emit(&"calls_adds", {"mob": m.id, "shout": w.get("shout", "SQUEAL!")})
			var holes: Array = [] if w.get("from") == "ground" else s.map.holes.filter(func(h: Vector2) -> bool: return h.distance_to(m.pos()) < HOLE_REACH)
			holes.sort_custom(func(p: Vector2, q: Vector2) -> bool: return p.distance_to(m.pos()) < q.distance_to(m.pos()))
			for i in int(w.n):
				var from_hole := not holes.is_empty()
				var at: Vector2 = holes[i % holes.size()] if from_hole else m.pos() + Vector2(16 if i > 0 else -16, 6)
				if s.map.blocked(at.x, at.y):
					at = m.pos()
				var sp := SpawnPoint.new()
				sp.type = StringName(str(w.type))
				sp.x = at.x
				sp.y = at.y
				sp.lv = Vector2i(int(w.lv), int(w.lv))
				sp.no_respawn = true
				var r := s.spawn(sp)
				r.maxhp = Rules.js_round(r.maxhp * float(w.get("hpX", 1.0)))
				r.hp = r.maxhp
				r.speed_own = float(w.get("spd", 0.0))
				r.state = &"chase"
				r.threat[Combat.owner_of(s, v).id] = 1.0
				if from_hole:
					r.climb = CLIMB_S
					r.set_pose(&"climb", s.time)
		return false


## world.js:958 rareCall: hurt badly, it runs for the nearest monster that isn't fighting and brings back everything idle
## around it. Once. Slow or root it and it can't get there.
class CallForHelp:
	extends Behaviour
	const LOOK := 220.0
	const THERE := 20.0
	const HEARS := 48.0

	func think(s: GameState, m: MobModel, v: Actor, _d: float, spd: float, dt: float, b: BehaviourDef) -> bool:
		if m.called or m.hp > m.maxhp * float(b.params.at):
			return false
		if m.friend_id < 0:
			var best: MobModel = null
			for o in s.mobs:
				if o != m and not o.dead and o.state == &"idle" and o.dist_to(m) < LOOK and (best == null or o.dist_to(m) < best.dist_to(m)):
					best = o
			if best == null:
				m.called = true
				return false
			m.friend_id = best.id
			m.set_pose(&"call", s.time)
			s.events.emit(&"flees", {"mob": m.id})
		var f := s.mob(m.friend_id)
		if f == null or f.dead or f.state != &"idle" or f.dist_to(m) < THERE:
			m.called = true
			for o in s.mobs.duplicate():
				if o != m and not o.dead and o.state == &"idle" and o.dist_to(m) < HEARS:
					Combat.engage(s, o, Combat.owner_of(s, v))
			return false
		if spd > 0.0:
			s.paths.path_to(m, f.x, f.y, spd, dt)
		return true


const CLIMB_S := 1.75                # world.js HOLE_CLIMB: 0.9 through the hole, 0.5 down the wall, 0.35 turning
static var _kinds: Dictionary = {}


static func _build() -> void:
	_kinds = {
		&"chase_and_swing": ChaseAndSwing.new(),
		&"flee": Flee.new(),
		&"summon_adds": SummonAdds.new(),
		&"call_for_help": CallForHelp.new(),
		&"cast": MobSpells.CastSpell.new(),
		&"heal_cast": MobSpells.HealSpell.new(),
		&"chant": CampWays.Chant.new(),
		&"charge": BoarCharge.new(),
		&"brand": FireWays.Brand.new(),
		&"burn": FireWays.FireRing.new(),
		&"blink": FireWays.Blink.new(),
		&"birth": FireWays.Birth.new(),
		&"flit": BatWays.Flit.new(),
	}
	# The bosses' own fights are the next job (README, "Boss scripts"): until then they walk up and swing.
	for kind: StringName in [&"boss_think", &"candle_wake", &"iris_think", &"grasp", &"toll", &"swoop"]:
		_kinds[kind] = Behaviour.new()


static func of(kind: StringName) -> Behaviour:
	if _kinds.is_empty():
		_build()
	if not _kinds.has(kind):
		push_error("monster behaviour %s has no rules in behaviours.gd" % kind)
		_kinds[kind] = Behaviour.new()              # said once; the monster still walks up and swings
	return _kinds[kind]


## One monster's tick (update.js:163-207), in the web game's order.
static func tick_mob(s: GameState, m: MobModel, dt: float) -> void:
	m.moved = false
	m.near = false
	if DotKinds.tick(s, m, dt) or IdleWays.waking(s, m, dt):
		return
	if m.boss:
		var now_held := m.stun > 0.0 or m.mez > 0.0
		if now_held and not m.was_held:
			m.boss.held(s, m)
		m.was_held = now_held
		m.boss.clock(s, m, dt)
		if m.dead:
			return
	if m.climb > 0.0:
		m.climb -= dt
		return
	m.root = maxf(0.0, m.root - dt) if m.root > 0.0 else 0.0
	m.snare = maxf(0.0, m.snare - dt) if m.snare > 0.0 else 0.0
	if m.aslow > 0.0:
		m.aslow -= dt
	if m.discord > 0.0:
		m.discord -= dt
	if m.calm > 0.0:
		m.calm -= dt
	if m.crack > 0.0:
		m.crack -= dt
	if m.weak_t > 0.0:
		m.weak_t -= dt
	if m.chill > 0:
		m.chill_t -= dt
		if m.chill_t <= 0.0:
			m.chill = 0
	if not m.on_death.is_empty():
		m.on_death.t -= dt
		if m.on_death.t <= 0.0:
			m.on_death = {}
	if m.chant_t > 0.0:
		m.chant_t -= dt
	MobSpells.check(s, m)
	if m.mez > 0.0:
		m.mez -= dt
		return
	if m.stun > 0.0:
		m.stun -= dt
		return
	var spd := m.speed() * (s.tuning.snare_keep if m.snare > 0.0 else 1.0) * (0.0 if m.root > 0.0 else 1.0) \
		* (1.0 - s.tuning.chill * m.chill)
	match m.state:
		&"idle":
			if not IdleWays.tick(s, m, dt):
				_stroll(s, m, dt)
			_notice(s, m)
		&"chase":
			var v := Combat.victim(s, m)
			if v == null:
				m.state = &"return"
			elif m.fear > 0.0:
				m.fear -= dt
				var scary := s.player(m.fear_by)
				if spd > 0.0:
					Fear.tick(s, m, scary if scary else v, spd * Fear.RUN_SPEED, dt)
			elif v is PlayerModel and Feign.fools(v as PlayerModel, m):
				m.state = &"idle"                     # it stays where it is, no heal
				m.wx = m.x
				m.wy = m.y
				m.threat.erase(v.id)
			elif m.lost > 0.0:
				_lost(s, m, v, dt)
			else:
				var d := m.dist_to(v)
				if m.boss and m.boss.think(s, m, v, d, spd, dt):
					m.settle_pose(s.time, POSE_HOLD)
					return
				var own: Array[StringName] = m.boss.owns() if m.boss else ([] as Array[StringName])
				for b in m.def.behaviours:
					if m.dead:
						return
					if not own.is_empty() and b.kind in own:
						continue
					if of(b.kind).think(s, m, v, d, spd, dt, b) and b.can_end_tick:
						break
		&"return":
			_go_home(s, m, dt)
	m.settle_pose(s.time, POSE_HOLD)


## update.js:155 noticing: in range for your level, in sight, not 3+ levels below you, not calm after your arrival.
static func _notice(s: GameState, m: MobModel) -> void:
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if p.dead or p.lying or p.hidden() or m.calm > 0.0 or m.lv <= p.lvl - 3 or Tutorial.peaceful(s, p):
			continue
		if m.dist_to(p) < Rules.notice_range(s.tuning, m, p.lvl, s.map.zone) and not Combat.arrive_hold(s, m, p) \
				and (s.map.zone == "arena" or s.map.sight_clear(m.x, m.y, p.x, p.y)):
			Combat.engage(s, m, p)
			return
	_notice_pets(s, m)


## update.js:157: it notices your pet too, from a bit less far. A calm one leaves pets alone as well.
static func _notice_pets(s: GameState, m: MobModel) -> void:
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if p.pets.is_empty() or m.calm > 0.0 or m.lv <= p.lvl - 3 or Combat.arrive_hold(s, m, p) or Tutorial.peaceful(s, p):
			continue
		for q in p.pets:
			if m.dist_to(q) < Rules.notice_range(s.tuning, m, p.lvl, s.map.zone) * Pets.NOTICED_X \
					and (s.map.zone == "arena" or s.map.sight_clear(m.x, m.y, q.x, q.y)):
				Combat.engage(s, m, p, q)
				return


## update.js:171: evaded, it stands confused. If you Hide meanwhile it gives up; with others beside it, it may lash out at them.
static func _lost(s: GameState, m: MobModel, v: Actor, dt: float) -> void:
	m.lost -= dt
	var p := Combat.owner_of(s, v)
	if p.hidden():
		m.lost = 0.0
		m.state = &"return"
		m.threat.erase(p.id)
		return
	if not m.brawl or m.def.rank != MonsterDef.Rank.NORMAL:
		return
	var by := s.mobs.filter(func(o: MobModel) -> bool:
		return o != m and not o.dead and o.def.rank == MonsterDef.Rank.NORMAL and o.state == &"chase" and o.dist_to(m) <= m.reach() + o.pad() + 6.0)
	if by.is_empty():
		return
	var o: MobModel = AbilityKinds.nearest_first(by, m.pos())[0]
	m.dir = 1 if o.x > m.x else -1
	m.atk -= dt
	if m.atk <= 0.0:
		m.atk = s.tuning.mob_swing
		m.set_pose(&"swing", s.time)
		s.events.emit(&"mob_swing", {"mob": m.id, "player": -1})
		Combat.hit_by_mob(s, o, m, p)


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
	s.paths.step_toward(m, m.wx, m.wy, m.speed() * 0.35, dt)


## update.js:218 mobGoHome: back home fast, then full health and a clean slate.
static func _go_home(s: GameState, m: MobModel, dt: float) -> void:
	if s.paths.path_to(m, m.hx, m.hy, m.speed() * 1.6, dt) or Vector2(m.x - m.hx, m.y - m.hy).length() < 3.0:
		m.state = &"idle"
		GroupSize.scale(s, m)
		m.hp = m.maxhp
		m.root = 0.0
		m.snare = 0.0
		m.aslow = 0.0
		m.crack = 0.0
		m.chill = 0
		m.mark = 0.0
		m.weak_t = 0.0
		m.fled = false
		m.flee_t = 0.0
		m.flee_to = Vector2.INF
		m.chant_t = 0.0
		m.charge = &""
		m.casting = {}
		FireWays.went_home(s, m)
		m.mem = {"route_i": m.mem.get("route_i", 0)}
		if m.boss:
			m.boss.reset(s, m)

