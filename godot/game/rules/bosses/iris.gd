class_name Iris
extends BossScript
## Brother Iris, the last boss of Dungeon 1 (js/malrec_fight.js, js/world.js, js/malrec_entrance.js; `malrec` in the js).
## Two fires circle him and burn whoever they touch. They breathe out across the room and back in (close, middle, far),
## and now and then he glides to the middle and sweeps the whole room with them (Ring of Fire). At half health he breaks
## open: a second pair of arms, quicker fires, and the room's candles, which burn out one by one and heal him. First half
## only: every sixth of his health a candle wisp sets off toward him. He can be hit the whole time.
## Ported as live today: two fires only, the breathing on, fires never steered at you (MFT.steer 0).
##
## What the screen reads (all in game time, set every tick):
##   entrance: "" / "pray" (the empty robe, slumped) / "rise"; entrance_t; candle_stage 0-4 (which candles have caught)
##   fire_at[2], fire_h[2]: where each fire is on the floor, and how high over it; fires_lit 0-1; ring_r; angle; spread 0-1
##   move {} or {k: "sweep"/"sweep2", t}: the Ring of Fire, its first PULL seconds drawn in; breath_k 0-1: how far out a breath is
##   open_t: seconds since he broke open, -1 = still whole; arms_up 0-1, lower_arms 0-1
##   cast {name, t, dur, boss, kind: "heal"/"bolt", ...}; bolts [{x, y, angle, foe, t}] in the air
##   wind 0-1: winding up a plain swing (SWING seconds: wind-up, strike, hit, recover)
##   candles[i]: a candlestick's spot; candle_at(m, i): where it is now; candle_dark(s, i): its wisp is still out
##   stage(m): one word for all of it
## Events: iris_wakes, iris_candles_lit {stage}, iris_risen, iris_ring {k}, iris_fires_falter, iris_opens, iris_arms_out,
##   iris_candle_lifts {candle}, iris_candle_out {candle}, iris_candle_heal {candle, amount}, iris_bolt {player},
##   iris_wake {x, y, candle}, boss_cast {name, dur}, boss_healed {by, amount}, bolt_missed {why}; hits on you are spell_hurt.
## Looks left to the screen: the puppet's poses and where his eye looks, his wince when hit, the shot drawn from a sleeve on
##   a plain swing (the hit is the swing's own), a burnt-out candle dropping, candles flying home when he dies.

const ORBIT := 30.0                  # MFT.orbit: his fires at rest, px from him
const LAP := 2.6                     # seconds a round, at rest
const LAP_OPEN := 1.6                # MFT.lap2p: once the lower arms are out
const LAP_HELD := 9.0                # stunned: they hardly turn
const FIRE_H := 9.0                  # malOrb: height over the floor at rest; 8 when spread
const REST := {"x": 0.2, "r": 7.0, "cd": 1.4}               # a circling fire that touches you
const RING := {"x": 0.55, "r": 10.0, "cd": 0.9}             # a fire out on its sweep
const BREATH := {"x": 0.35, "r": 10.0, "cd": 1.0}           # a fire out on a breath
const PULL := {&"sweep": 1.1, &"sweep2": 0.9}
const SWEEP := {
	&"sweep": {"out": 5.4, "back": 4.9, "far": 88.0, "lap": 3.4, "lap2": 2.7},
	&"sweep2": {"out": 4.0, "back": 3.6, "far": 88.0, "lap": 2.6, "lap2": 2.0},
}
const SWEEP_FIRST := [8.0, 6.0]      # seconds into each half
const SWEEP_EVERY := [22.0, 16.0]    # MFT.flow.every
const SWEEP_NEAR := 150.0            # only with someone this close
const FLOW := [                      # MFT.flow p1, p2: a breath in seconds, and how far out it goes in turn
	{"home": 1.0, "out": 1.9, "hold": 2.0, "back": 1.9, "seq": [44.0, 64.0, 84.0], "lap": 3.4},
	{"home": 0.6, "out": 1.4, "hold": 1.5, "back": 1.4, "seq": [44.0, 64.0, 84.0], "lap": 2.7},
]
const FLOW_NEAR_SQUASH := 0.85       # MFT.flow.sqF: out on a breath the near half of the ring reaches further toward you
const OPEN := {"arms": 0.9, "lift": 1.5, "gap": 0.18, "fly": 1.6, "orbs": 3.3, "end": 5.0}   # MFT.turn, seconds after half health
const CANDLE_AT := [0.44, 0.36, 0.28, 0.2, 0.12, 0.05]      # a candle burns out as his health falls to each mark
const CANDLE_ORDER := [0, 3, 1, 4, 2, 5]
const CANDLE_HEAL := 0.025
const CANDLE_GAP := 1.6              # at least this long between two
const CANDLE_RUN := 0.7              # its light takes this long to reach him
const CANDLE_UP := 58.0              # the ring they float in, over his hood
const CANDLE_RX := 35.0
const CANDLE_RY := 10.0
const ROOM := "dungeon1_f2"
const MIDDLE := Vector2(272, 99)     # MFT.home: the middle of the sanctum
const GLIDE := 95.0                  # px a second to it
const HEAL := {"name": "Rite of Mending", "first": 5.0, "every": 10.0, "dur": 2.0, "x": 0.25, "below": 0.5, "range": 130.0}
const BOLT := {"name": "Ash Bolt", "first": 4.0, "every": 6.0, "dur": 1.6, "range": 140.0, "far": 14.0}
const BOLT_SPEED := 150.0            # MBOLT
const BOLT_MAX := 1.2                # it lands by then at the latest
const CUFF := Vector2(22, -40)       # MALREC8.pts: the mouth of the sleeve he tips at you (x mirrored for the left one)
const CUFF_TOP := Vector2(24, -39)   # where the fires drop out as he rises
const WAKES := 2                     # world.js:854 candleWake
const WAKE_FORM := 0.94              # the wisp tears free of its candle this long after the call
const WAKE_REACH := 160.0            # candles this near his home
const SWING := [0.63, 0.2, 0.08, 0.22]
const NEAR := 56.0                   # MALREC_ENTRANCE.near: this close to the praying robe wakes him
const RISE := 2.43                   # malrec_ent.js: his rise, all its pictures added up
const RISE_STAGES := [1.59, 1.75, 1.91, 2.07]               # when each ring of candles catches
const RISE_ARMS := [0.3, 0.75]
const RISE_FIRES := [1.32, 1.62]

var entrance: StringName = &""
var entrance_t: float = 0.0
var candle_stage: int = 4
var fight_t: float = 0.0
var fire_at: Array[Vector2] = [Vector2.ZERO, Vector2.ZERO]
var fire_h: Array[float] = [FIRE_H, FIRE_H]
var fires_lit: float = 1.0
var ring_r: float = ORBIT
var angle: float = 0.0               # the first fire's; the second goes round the other way
var spread: float = 0.0              # 0 at rest, 1 out over the floor
var move: Dictionary = {}
var breath_t: float = 0.0
var breath_k: float = 0.0
var sweep_cd: float = SWEEP_FIRST[0]
var open_t: float = -1.0
var arms_up: float = 1.0
var lower_arms: float = 0.0
var bolts: Array[Dictionary] = []
var wind: float = 0.0
var candles: Array[Vector2] = []     # the candlesticks, by their tile's corner (px), in the map's order
var burnt: Dictionary = {}           # candle -> open_t when it burnt out
var wisps: Array[Dictionary] = []    # {mob, candle}: candle wisps he called, candle = index in wake_candles or -1
var wake_candles: Array[Vector2] = []

var _met := false
var _woke_by: int = -1
var _burn_cd: Dictionary = {}        # player id -> seconds until a fire can burn them again
var _last_burnt: float = 0.0
var _heal_cd: float = HEAL.first
var _bolt_cd: float = BOLT.first
var _wakes: int = 0
var _wake_queue: Array[Dictionary] = []


static func ease_u(u: float) -> float:   # malrec.js malEase
	u = clampf(u, 0.0, 1.0)
	return u * u * (3.0 - 2.0 * u)


## malSq: how flat the ring lies at this width.
static func squash(r: float) -> float:
	return 0.3 + 0.32 * ease_u((r - 27.0) / 40.0)


func owns() -> Array[StringName]:
	return [&"candle_wake", &"iris_think", &"heal_cast", &"cast"]


func stage(m: MobModel) -> StringName:
	if entrance != &"":
		return entrance
	if m.state != &"chase":
		return &"calm"
	if open_t >= 0.0 and open_t < OPEN.end:
		return &"breaking_open"
	if not move.is_empty():
		return &"ring_of_fire"
	return &"first_half" if open_t < 0.0 else &"second_half"


# ---------------------------------------------------------------------------------------------- every tick, held or not

## malClock (malrec_fight.js:53), then the entrance (malrec_entrance.js malrecEntTick), in the web's order.
func clock(s: GameState, m: MobModel, dt: float) -> void:
	if not _met:
		_meet(s, m)
	var held_now := m.was_held
	var calm := m.state != &"chase"
	var ent := entrance != &""
	wind = 0.0
	if not cast.is_empty() and (calm or _foe_gone(s)):
		held(s, m)                                   # update.js:153: a cast dies with the fight, too
	fight_t += dt
	for pid: int in _burn_cd:
		_burn_cd[pid] -= dt
	var lit := 1.0
	if entrance == &"pray":
		lit = 0.0
	elif ent:
		lit = ease_u((entrance_t - RISE_FIRES[0]) / (RISE_FIRES[1] - RISE_FIRES[0]))
	fires_lit += (lit - fires_lit) * minf(1.0, dt * 8.0)
	if (held_now or calm) and not move.is_empty():
		move = {}
		if held_now:
			s.events.emit(&"iris_fires_falter", {"mob": m.id})
	if open_t < 0.0 and not calm and not ent and m.hp <= m.maxhp * 0.5:
		open_t = 0.0                                 # he breaks open; a cast in hand is dropped, not interrupted
		move = {}
		cast = {}
		sweep_cd = SWEEP_FIRST[1]
		s.events.emit(&"iris_opens", {"mob": m.id})
	if open_t >= 0.0:
		_open_tick(s, m, dt, calm)
	_arms_tick(dt)
	var now_out := _fires_tick(m, dt, held_now, calm)
	if not ent and not calm and fires_lit > 0.9:
		_burn(s, m, now_out)
	_bolts_tick(s, m, dt)
	if ent:
		_entrance_tick(s, m, dt)


func _open_tick(s: GameState, m: MobModel, dt: float, calm: bool) -> void:
	var was := open_t
	open_t += dt
	if was < OPEN.arms and open_t >= OPEN.arms:
		s.events.emit(&"iris_arms_out", {"mob": m.id})
	for j in candles.size():
		var at: float = OPEN.lift + j * OPEN.gap
		if was < at and open_t >= at:
			s.events.emit(&"iris_candle_lifts", {"mob": m.id, "candle": j})
	if not calm and open_t > OPEN.orbs + 1.0:
		for i in mini(candles.size(), CANDLE_ORDER.size()):
			var j: int = CANDLE_ORDER[i]
			if burnt.has(j):
				continue
			if m.hp <= m.maxhp * CANDLE_AT[i] and open_t - _last_burnt >= CANDLE_GAP:
				_last_burnt = open_t
				burnt[j] = open_t
				s.events.emit(&"iris_candle_out", {"mob": m.id, "candle": j})
			break
	for j: int in burnt:
		var there: float = burnt[j] + CANDLE_RUN
		if was < there and open_t >= there:
			var n := Rules.js_round(m.maxhp * CANDLE_HEAL)
			m.hp = minf(m.maxhp, m.hp + n)
			s.events.emit(&"iris_candle_heal", {"mob": m.id, "candle": j, "amount": n})


func _arms_tick(dt: float) -> void:
	var want := 1.0
	if entrance == &"pray":
		want = 0.0
	elif entrance != &"":
		want = ease_u((entrance_t - RISE_ARMS[0]) / (RISE_ARMS[1] - RISE_ARMS[0]))
	elif not move.is_empty() and move.t < PULL[move.k]:
		want = 1.0 - ease_u(move.t / 0.4)
	arms_up += (want - arms_up) * minf(1.0, dt * 14.0)
	if open_t < 0.0:
		lower_arms = 0.0
	elif open_t < OPEN.arms:
		lower_arms = 0.06 if open_t > 0.3 else 0.0
	else:
		lower_arms = ease_u((open_t - OPEN.arms) / 0.25)


## Where the two fires are. True while they are out on a sweep.
func _fires_tick(m: MobModel, dt: float, held_now: bool, calm: bool) -> bool:
	var r := ORBIT
	var lap := LAP
	if open_t >= OPEN.arms:
		lap = LAP + (LAP_OPEN - LAP) * ease_u((open_t - OPEN.arms) / 0.5)
	var low := 0.0
	var moving := not move.is_empty()
	var out := false
	if moving:
		move.t += dt
		var c: Dictionary = SWEEP[move.k]
		var u: float = move.t - PULL[move.k]
		out = u > 0.0
		lap = 1.5 if u < 0.0 else c.lap + (c.lap2 - c.lap) * ease_u((u - c.out) / 0.8)   # quicker on the way back
		if u >= 0.0:
			r = ORBIT + (c.far - ORBIT) * ease_u(u / c.out) if u < c.out else c.far - (c.far - ORBIT) * ease_u((u - c.out) / c.back)
			low = ease_u(u / 1.2) * ease_u(c.out + c.back - u)
		if u > c.out + c.back:
			move = {}
	elif held_now:
		lap = LAP_HELD
	elif entrance == &"" and not calm and not (open_t >= 0.0 and open_t < OPEN.end):
		var b: Dictionary = FLOW[1 if open_t >= 0.0 else 0]
		var whole: float = b.home + b.out + b.hold + b.back
		breath_t += dt
		var u := fmod(breath_t, whole)
		var far: float = b.seq[int(floor(breath_t / whole)) % b.seq.size()]
		var k := 0.0
		if u >= b.home + b.out + b.hold:
			k = 1.0 - ease_u((u - b.home - b.out - b.hold) / b.back)
		elif u >= b.home + b.out:
			k = 1.0
		elif u >= b.home:
			k = ease_u((u - b.home) / b.out)
		r = ORBIT + (far - ORBIT) * k
		low = minf(1.0, k * 1.4)
		lap += (b.lap - lap) * k
		breath_k = k
	ring_r += (r - ring_r) * (1.0 if moving else minf(1.0, dt * 5.0))
	spread = low
	angle = fmod(angle + TAU / lap * dt, TAU)
	for i in 2:
		_place_fire(m, i, not moving or move.is_empty())
	return out


## malOrb: fire i on its flattened ring round him (its middle is 2 px below his feet).
func _place_fire(m: MobModel, i: int, breathing: bool) -> void:
	var a := PI - angle if i == 1 else angle
	var sn := sin(a)
	var sq := squash(ring_r)
	if breathing and sn > 0.0:
		sq += (FLOW_NEAR_SQUASH - sq) * breath_k
	fire_at[i] = Vector2(m.x + ring_r * cos(a), m.y + 2.0 + ring_r * sq * sn)
	fire_h[i] = FIRE_H + (8.0 - FIRE_H) * spread
	if entrance != &"" and fires_lit < 0.999:            # dropping out of his cuffs
		var side := 1.0 if i == 1 else -1.0
		fire_at[i] = fire_at[i].lerp(Vector2(m.x + side * CUFF_TOP.x, m.y + 2.0), 1.0 - fires_lit)
		fire_h[i] = lerpf(fire_h[i], 2.0 - CUFF_TOP.y, 1.0 - fires_lit)


## A fire burns whoever it touches, sweeping, breathing or circling (MALREC10).
func _burn(s: GameState, m: MobModel, out: bool) -> void:
	var h := RING if out else BREATH if breath_k > 0.25 else REST
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if p.dead or _burn_cd.get(pid, 0.0) > 0.0:
			continue
		if p.pos().distance_to(fire_at[0]) < h.r or p.pos().distance_to(fire_at[1]) < h.r:
			_burn_cd[pid] = h.cd
			Bosses.spell_hit(s, m, p, (8.0 + 2.0 * m.lv) * h.x, "Ring of Fire" if out else "Circling fire")


## malBoltsRun: his thrown Ash Bolts turn after you and land when they reach you.
func _bolts_tick(s: GameState, m: MobModel, dt: float) -> void:
	for b: Dictionary in bolts.duplicate():
		var p := s.player(b.foe)
		if p == null or p.dead:
			bolts.erase(b)
			continue
		var to := Vector2(p.x - b.x, p.y - 8.0 - b.y)
		var step := BOLT_SPEED * dt
		b.t += dt
		b.angle = to.angle()
		if to.length() > step + 2.0 and b.t <= BOLT_MAX:
			b.x += to.normalized().x * step
			b.y += to.normalized().y * step
			continue
		bolts.erase(b)
		if p.buff(&"deflect") > 0.0:
			s.events.emit(&"bolt_missed", {"mob": m.id, "player": p.id, "why": "dodged"})
		else:
			Bosses.spell_hit(s, m, p, 8.0 + 2.0 * m.lv, BOLT.name)


# ---------------------------------------------------------------------------------------------- his turn in the fight

func think(s: GameState, m: MobModel, v: Actor, d: float, _spd: float, dt: float) -> bool:
	if open_t < 0.0:
		_candle_wake(s, m, dt)                       # the wisps belong to his first half
	if _ring_think(s, m, dt):
		return true
	if _heal_think(s, m, dt):
		return true
	if _bolt_think(s, m, v as PlayerModel, dt):
		return true
	if d <= m.reach():
		wind = clampf(1.0 - m.atk / SWING[0], 0.0, 1.0)
	return false


## malThink: he stands (or glides to the middle) for the Ring of Fire, and while he breaks open.
func _ring_think(s: GameState, m: MobModel, dt: float) -> bool:
	if not move.is_empty():
		if s.map.id == ROOM:
			var at := m.pos().move_toward(MIDDLE, GLIDE * dt)
			m.moved = at != m.pos()
			m.x = at.x
			m.y = at.y
		return true
	if open_t >= 0.0 and open_t < OPEN.end:
		return true
	if not cast.is_empty():
		return false
	sweep_cd -= dt
	if sweep_cd > 0.0 or breath_k > 0.02 or _nearest(s, m) >= SWEEP_NEAR:   # only from home, never mid-breath
		return false
	var two := 1 if open_t >= 0.0 else 0
	sweep_cd = SWEEP_EVERY[two]
	breath_t = 0.0                                   # the breaths start over after it
	move = {"k": &"sweep2" if two else &"sweep", "t": 0.0}
	s.events.emit(&"iris_ring", {"mob": m.id, "k": move.k})
	return true


## world.js:594 healThink: the most hurt of his deacons, never himself.
func _heal_think(s: GameState, m: MobModel, dt: float) -> bool:
	dt = _cast_dt(m, dt)
	if not cast.is_empty():
		if cast.kind != &"heal":
			return false
		cast.t += dt
		if cast.t < cast.dur:
			return true
		var o := s.mob(cast.who)
		cast = {}
		_heal_cd = HEAL.every
		if o and not o.dead:
			var n := Rules.js_round(o.maxhp * HEAL.x)
			o.hp = minf(o.maxhp, o.hp + n)
			s.events.emit(&"boss_healed", {"mob": o.id, "by": m.id, "amount": n})
		return false
	_heal_cd -= dt
	if _heal_cd > 0.0 or m.sp == null or m.sp.group == "":
		return false
	var worst: MobModel = null
	for o in s.mobs:
		if o != m and not o.dead and o.sp and o.sp.group == m.sp.group and o.dist_to(m) < HEAL.range and o.hp < o.maxhp * HEAL.below \
				and (worst == null or o.hp / o.maxhp < worst.hp / worst.maxhp):
			worst = o
	if worst == null:
		return false
	_begin_cast(s, m, {"name": HEAL.name, "t": 0.0, "dur": HEAL.dur, "boss": true, "kind": &"heal", "who": worst.id})
	return true


## world.js:528 mobCast: the Ash Bolt, only at someone out of his reach. A plain cast that ends in a thrown fireball.
func _bolt_think(s: GameState, m: MobModel, v: PlayerModel, dt: float) -> bool:
	dt = _cast_dt(m, dt)
	if not cast.is_empty():
		cast.t += dt
		if cast.t < cast.dur:
			return true
		var p := s.player(cast.foe)
		cast = {}
		_bolt_cd = BOLT.every
		if p == null or p.dead:
			return false
		var why := "range" if m.dist_to(p) > BOLT.range else "" if s.map.sight_clear(m.x, m.y, p.x, p.y) else "wall"
		if why != "":
			s.events.emit(&"bolt_missed", {"mob": m.id, "player": p.id, "why": why})
			return false
		var side := -1.0 if p.x < m.x else 1.0
		bolts.append({"x": m.x + side * CUFF.x, "y": m.y + CUFF.y, "angle": 0.0, "foe": p.id, "t": 0.0})
		s.events.emit(&"iris_bolt", {"mob": m.id, "player": p.id})
		return false
	_bolt_cd -= dt
	if v == null or _bolt_cd > 0.0:
		return false
	var d := m.dist_to(v)
	if d >= BOLT.range or d <= m.def.reach + BOLT.far or not s.map.sight_clear(m.x, m.y, v.x, v.y):
		return false
	_begin_cast(s, m, {"name": BOLT.name, "t": 0.0, "dur": BOLT.dur, "boss": true, "kind": &"bolt", "foe": v.id})
	return true


## An attack slow that slows casting too (not Hamstring's): longer casts, longer gaps.
static func _cast_dt(m: MobModel, dt: float) -> float:
	return dt / (m.aslow_x if m.aslow_x > 0.0 else 1.6) if m.aslow > 0.0 and m.slow_cast else dt


func _begin_cast(s: GameState, m: MobModel, c: Dictionary) -> void:
	cast = c
	s.events.emit(&"boss_cast", {"mob": m.id, "name": c.name, "dur": c.dur})


## world.js:379 interruptCast.
func interrupted(_s: GameState, _m: MobModel, c: Dictionary) -> void:
	_bolt_cd = BOLT.every
	if c.kind == &"heal":
		_heal_cd = HEAL.every * 0.6


func _foe_gone(s: GameState) -> bool:
	if cast.kind != &"bolt":
		return false
	var p := s.player(cast.foe)
	return p == null or p.dead


## world.js:854 candleWake: at each sixth of his health lost (twice) a candle flares, and a wisp sets off for him.
func _candle_wake(s: GameState, m: MobModel, dt: float) -> void:
	while _wakes < WAKES and m.hp <= m.maxhp * (1.0 - (_wakes + 1) / 6.0):
		_wakes += 1
		var pool: Array[int] = []
		for i in wake_candles.size():
			if not candle_dark(s, i):
				pool.append(i)
		if pool.is_empty():
			pool.assign(range(wake_candles.size()))
		var an := s.rng.next() * 6.283
		var c := pool[(_wakes * 3) % pool.size()] if not pool.is_empty() else -1
		var at := wake_candles[c] + Vector2(8, 12) if c >= 0 else m.pos() + Vector2(cos(an) * 70.0, sin(an) * 50.0)
		_wake_queue.append({"at": at, "candle": c, "t": WAKE_FORM})
		s.events.emit(&"iris_wake", {"mob": m.id, "x": at.x, "y": at.y, "candle": c})
	for q: Dictionary in _wake_queue.duplicate():
		q.t -= dt
		if q.t > 0.0:
			continue
		_wake_queue.erase(q)
		var w := Bosses.call_up(s, &"cwisp", q.at, m.lv, null)
		w.state = &"drift"
		if w.boss is CandleWisp:
			(w.boss as CandleWisp).lord = m.id
		wisps.append({"mob": w.id, "candle": q.candle})


# ---------------------------------------------------------------------------------------------- candles, for the screen

## This candle's wisp is still out there, so it stays dark (index in wake_candles).
func candle_dark(s: GameState, i: int) -> bool:
	for w in wisps:
		if w.candle == i:
			var o := s.mob(w.mob)
			if o and not o.dead:
				return true
	return false


## malCandAt: where candlestick j is now. what: stand (on its own spot), fly, float (over his head), out (burnt, fallen).
## x, y: its spot on the floor; h: how high over it; hot: burning out this moment.
func candle_at(m: MobModel, j: int) -> Dictionary:
	var own := candles[j] + Vector2(8, 10)
	var u: float = (open_t - OPEN.lift - j * OPEN.gap) / OPEN.fly
	if open_t < 0.0 or u <= 0.0:
		return {"what": &"stand", "x": own.x, "y": own.y, "h": 0.0, "hot": false}
	var since: float = open_t - burnt[j] if burnt.has(j) else -9.0
	var a: float = fight_t * 0.6 + j * TAU / candles.size()
	var at := Vector2(m.x + CANDLE_RX * cos(a), m.y + CANDLE_RY * sin(a))
	if since > 0.55:
		return {"what": &"out", "x": at.x, "y": at.y, "h": 0.0, "hot": false}
	var q := ease_u(u)
	var p := own.lerp(at, q)
	var h := 6.0 + (CANDLE_UP + 1.5 * sin(fight_t * 2.0 + j) - 6.0) * q + 10.0 * sin(PI * clampf(u, 0.0, 1.0))
	return {"what": &"fly" if u < 1.0 else &"float", "x": p.x, "y": p.y, "h": h, "hot": since >= 0.0 and since < 0.2}


# ---------------------------------------------------------------------------------------------- the entrance, start and end

## His first tick: find the room's candles, and slump at the altar if this run hasn't woken him yet.
func _meet(s: GameState, m: MobModel) -> void:
	_met = true
	for o: Dictionary in s.map.objects:
		var at := Vector2(o.tile[0], o.tile[1]) * GameMap.T
		if o.kind == "candlestand" and s.map.id == ROOM:
			candles.append(at)
		if (o.kind == "candlestand" or o.kind == "candle") and (at + Vector2(8, 8)).distance_to(Vector2(m.hx, m.hy)) < WAKE_REACH:
			wake_candles.append(at)
	if s.map.id == ROOM and not s.map.marks.has(&"iris_woke"):
		entrance = &"pray"
		candle_stage = 0
		fires_lit = 0.0
		arms_up = 0.0


## malrecEntTick: he lies there until someone comes close or hits him or a deacon; then ~2.4 s of rising (he can be hit,
## but he and his deacons don't move or fight yet), then they turn on whoever woke him.
func _entrance_tick(s: GameState, m: MobModel, dt: float) -> void:
	var deacons := s.mobs.filter(func(o: MobModel) -> bool: return o != m and not o.dead and o.sp and m.sp and m.sp.group != "" and o.sp.group == m.sp.group)
	entrance_t += dt
	if entrance == &"pray":
		var go := m.state == &"chase" or m.hp < m.maxhp or deacons.any(func(o: MobModel) -> bool: return o.state == &"chase" or o.hp < o.maxhp)
		if not go:
			for pid: int in s.players:
				var p: PlayerModel = s.players[pid]
				if not p.dead and m.dist_to(p) < NEAR:
					go = true
					_woke_by = pid
					break
		if go:
			entrance = &"rise"
			entrance_t = 0.0
			s.events.emit(&"iris_wakes", {"mob": m.id})
	else:
		while candle_stage < RISE_STAGES.size() and entrance_t >= RISE_STAGES[candle_stage]:
			candle_stage += 1
			s.events.emit(&"iris_candles_lit", {"mob": m.id, "stage": candle_stage})
		if entrance_t >= RISE:
			entrance = &""
			entrance_t = 0.0
			s.map.marks[&"iris_woke"] = true
			for o: MobModel in deacons:
				o.climb = 0.0
			s.events.emit(&"iris_risen", {"mob": m.id})
			var p := s.player(_woke_by)
			if p == null or p.dead:
				p = Combat.victim(s, m)
			if p:
				Combat.engage(s, m, p)
			return
	m.climb = dt                                     # "can be hit, doesn't act", one tick at a time
	for o: MobModel in deacons:
		o.climb = dt * 2.0                           # they tick before or after him: enough for either


func _nearest(s: GameState, m: MobModel) -> float:
	var best := INF
	for pid: int in s.players:
		if not s.players[pid].dead:
			best = minf(best, m.dist_to(s.players[pid]))
	return best


## Back home (update.js mobGoHome, malReset): whole again, his candles on their spots. The entrance doesn't play twice.
func reset(_s: GameState, _m: MobModel) -> void:
	cast = {}
	move = {}
	bolts.clear()
	open_t = -1.0
	burnt.clear()
	_last_burnt = 0.0
	breath_t = 0.0
	breath_k = 0.0
	ring_r = ORBIT
	sweep_cd = SWEEP_FIRST[0]
	_burn_cd.clear()
	_heal_cd = HEAL.first
	_bolt_cd = BOLT.first
	_wakes = 0
	_wake_queue.clear()


## In the sanctum his death only counts once the two he calls back are down (combat.js:201). Anywhere else it's a plain kill.
func died(s: GameState, m: MobModel, p: PlayerModel) -> bool:
	bolts.clear()
	return Finale.start_after(s, m, p)
