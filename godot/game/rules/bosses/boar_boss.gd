class_name BoarBoss
extends BossScript
## The Boar Boss (boarboss, the boar cave): js/boarboss.js, option B of docs/specs/BOAR1-fight-math.md. Every 9 s a charge:
## he trots back if you are close, paws the ground (turns with you, then LOCKED on his lane), runs straight to where you
## stood + 3 tiles. Hits you = a big hit and he stops on you; runs out = skids and stands open; meets a wall = stunned.
## (a) he charges players, never pets; (b) a stun, sleep, fear or root before he arrives spends the charge, next try in 3 s;
## (c) the cave's boars don't come back while he fights (holds_respawn).
##
## For the screen (fields): phase ("" back wind run skid open stun), t (seconds in it), locked, lane (unit Vector2 on the
##   floor), lane_len (px), ran (px), cd (seconds to the next charge); BoarBoss.front/half_width(lane) = his body on the floor.
## Events: boar_phase {mob, phase}, boar_locked {mob, lane, len}, boar_charge_hit {mob, player} (then hurt with what =
##   "charge"), boar_crash {mob, at}, boar_charge_broken {mob}.

const FIRST := 4.0                    # boarboss.js:16 BC
const EVERY := 9.0
const RETRY := 3.0
const BACK := 64.0                    # trots back to 4 tiles off you
const BACK_SPD := 42.0
const BACK_MAX := 1.6
const WIND := 1.2
const FOLLOW := 0.5                   # the part of the wind-up that still turns with you
const SPD := 120.0
const OVER := 48.0                    # runs this far past where you stood
const MIN_RUN := 24.0                 # a wall only stuns him after this much running
const SKID := 0.6
const OPEN := 2.0
const STUN := 3.0
const HALF := 14.5                    # half his 29 px front
const HIT_X := 65.0 / 35.9            # the charge: 65 at level 13, where his swing is 35.9
const HIT := {"x": HIT_X, "roll": [0.9, 1.1], "no_dodge": true, "what": "charge"}

var phase: StringName = &""
var t := 0.0
var cd := FIRST                       # runs from one charge's start to the next
var locked := false
var lane := Vector2.ZERO
var lane_len := 0.0
var ran := 0.0
var _stuck := 0.0


## boarboss.js:28: how far his snout is ahead of his feet, and half the lane he clears. The floor is drawn squashed.
static func front(a: Vector2) -> float:
	return Vector2(a.x * 26.0, a.y * 12.0).length()


static func half_width(a: Vector2) -> float:
	return Vector2(a.y * HALF, a.x * HALF * 0.6).length()


func reset(s: GameState, m: MobModel) -> void:
	super(s, m)
	phase = &""
	t = 0.0
	cd = FIRST
	locked = false
	lane = Vector2.ZERO
	lane_len = 0.0
	ran = 0.0
	_stuck = 0.0


## Rule c (boarboss.js bcHold): the boars' clock keeps running, so they come back right after.
func holds_respawn(m: MobModel, sp: SpawnPoint) -> bool:
	return sp.type == &"boar" and m.state == &"chase"


## boarboss.js:149 bcClock. Runs whatever is happening to him.
func clock(s: GameState, m: MobModel, dt: float) -> void:
	t += dt
	if phase == &"stun" and t >= STUN:
		_go(s, m, &"")
	if m.stun > 0.0 or m.mez > 0.0 or m.root > 0.0:
		held(s, m)
	elif m.state != &"chase" and phase != &"":
		_go(s, m, &"")                              # the fight ended mid-charge (the web kept the wind-up for the next pull)


## Rule b: the charge is spent.
func held(s: GameState, m: MobModel) -> void:
	if phase == &"back" or phase == &"wind" or phase == &"run":
		_go(s, m, &"")
		cd = RETRY
		s.events.emit(&"boar_charge_broken", {"mob": m.id})


func _go(s: GameState, m: MobModel, ph: StringName) -> void:
	phase = ph
	t = 0.0
	if ph == &"run":
		ran = 0.0
	if ph == &"" or ph == &"back" or ph == &"wind":
		locked = false
	if ph == &"stun":
		m.stun = STUN
		cd = maxf(cd, STUN + 2.0)                    # at least 2 s of hitting him after he wakes
	s.events.emit(&"boar_phase", {"mob": m.id, "phase": ph})


## boarboss.js:159 bcThink.
func think(s: GameState, m: MobModel, v: Actor, _d: float, spd: float, dt: float) -> bool:
	var p := Bosses.foe(s, m, v)
	cd -= dt
	match phase:
		&"":
			if cd > 0.0 or spd <= 0.0 or p == null:
				return false
			cd = EVERY
			lane = Vector2.ZERO
			_go(s, m, &"back" if m.dist_to(p) < BACK - 4.0 else &"wind")
		&"back":
			if p == null:
				_go(s, m, &"")
				return false
			_trot_back(s, m, p, dt)
		&"wind":
			if not locked:
				if p:
					var to := p.pos() - m.pos()
					lane = to / (to.length() if to.length() > 0.0 else 1.0)
					lane_len = to.length() + OVER
				m.dir = -1 if lane.x < 0.0 else 1
				m.face = lane
				if t >= FOLLOW:
					locked = true
					s.events.emit(&"boar_locked", {"mob": m.id, "lane": lane, "len": lane_len})
			if t >= WIND:
				_go(s, m, &"run")
		&"run":
			_run(s, m, dt)
			return phase != &"" or m.state != &"chase"   # stopped on you: his swing clock goes on, unless you fell
		&"skid":
			if t < 0.3:
				var n := m.pos() + lane * SPD * 0.25 * (1.0 - t / 0.3) * dt
				if not solid(s, n, lane):
					m.x = n.x
					m.y = n.y
			if t >= SKID:
				_go(s, m, &"open")
		&"open":
			if t >= OPEN:
				_go(s, m, &"")
	return true


func _trot_back(s: GameState, m: MobModel, p: PlayerModel, dt: float) -> void:
	var off := m.pos() - p.pos()
	var d := off.length()
	var was := m.pos()
	var to := p.pos() + off / (d if d > 0.0 else 1.0) * (BACK + 4.0)
	s.paths.step_toward(m, to.x, to.y, BACK_SPD, dt)
	_stuck = _stuck + dt if m.pos().distance_to(was) < BACK_SPD * dt * 0.3 else 0.0
	if d >= BACK or t >= BACK_MAX or _stuck > 0.25:
		_go(s, m, &"wind")


## Small steps, so a thin pillar or a player can't be skipped over.
func _run(s: GameState, m: MobModel, dt: float) -> void:
	m.moved = true
	var left := SPD * dt
	while left > 0.0:
		var step := minf(2.0, left)
		left -= step
		var n := m.pos() + lane * step
		if solid(s, n, lane):
			if ran >= MIN_RUN:
				s.events.emit(&"boar_crash", {"mob": m.id, "at": n + lane * front(lane)})
				_go(s, m, &"stun")
			else:
				_go(s, m, &"skid")
			return
		m.x = n.x
		m.y = n.y
		ran += step
		if _ram(s, m):
			m.atk = s.tuning.mob_swing
			_go(s, m, &"")
			return
		if ran >= lane_len:
			_go(s, m, &"skid")
			return


## Everyone standing in him right now takes the charge. True if he hit someone.
func _ram(s: GameState, m: MobModel) -> bool:
	var hit := false
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if not p.dead and in_path(m, p.pos()):
			hit = true
			s.events.emit(&"boar_charge_hit", {"mob": m.id, "player": pid})
			Combat.hurt_player(s, m, p, HIT)
	return hit


## boarboss.js:122 bcIn: inside his body, from just behind his middle to just past his snout.
func in_path(m: MobModel, at: Vector2) -> bool:
	var r := at - m.pos()
	var al := r.dot(lane)
	return al >= -10.0 and al <= front(lane) + 5.0 and absf(r.cross(lane)) <= half_width(lane) + 4.0


## boarboss.js:118 bcSolid: any of five points along his front edge, were he standing at `at`, in something solid.
static func solid(s: GameState, at: Vector2, a: Vector2) -> bool:
	var f := at + a * front(a)
	for k: float in [-1.0, -0.5, 0.0, 0.5, 1.0]:
		var o := k * HALF
		if s.map.blocked(f.x - a.y * o, f.y + a.x * o * 0.6):
			return true
	return false
