class_name FinaleLook
extends RefCounted
## The finale over Brother Iris's fallen robes (js/malrec_finale.js, its timings as his death sets them): two demon souls rise
## out of his hood, fly to either side and wrap into the Bellringer and the Prior; his eye slips out, grows, watches whoever is
## nearest, glances at the two, blinks, drips, and flees when both are down. Rules: rules/bosses/finale.gd. Drawn for
## sanctum_look.gd from Iris's sheet. All chance here is randf(), never the rules' dice.

const OUT := 1.45                    # seconds after he falls: the souls leave the hood ...
const FLY := 1.72                    # ... are up and set off ...
const WRAP := 2.35                   # ... reach the boss's middle and wrap into his shape ...
const SOLID := 3.0                   # ... which is whole: the boss is there
const END := 3.4
const LAG := [0.0, 0.12]             # the Bellringer's, the Prior's
const KIND := ["bell", "prior"]
const TINT := [Color("#ff9a50"), Color("#d8f0e8")]
const TRAIL := [Color("#3a0e0c"), Color("#5a1418")]
const GROW := 0.3                    # the eye coming out of the hood
const RISE := 1.6
const HOVER := 22.0
const GONE := [0.8, 0.4, 1.2, 150.0] # fleeing: it stares, shudders, then is off this far
const BLINK := 0.18
const DRIP := [0.6, 0.35, 0.5, 7.0]  # a drop forms, stretches, falls this far
const BLOOD := Color("#8a1e24")
const BLOOD_HI := Color("#c03a34")
const SMOKE := Color("#2c1420")
const HOLD := 3.0                    # after calling them it keeps its eye on you this long


class Soul:
	var m: MobModel
	var k := 0
	var from := Vector2.ZERO
	var t := 0.0


class Eye:
	var from := Vector2.ZERO
	var at := Vector2.ZERO
	var hang := Vector2.ZERO         # where it hangs, before its bob
	var t := 0.0
	var grows := false               # out of his hood (it already is its full size); else it fades in over the robes
	var popped := false
	var look := Vector2i.ZERO
	var lean := 0.0
	var blink := 0.0
	var next_blink := 0.0
	var calls: Array = []            # [side (0 = you), seconds]: the glances that call the two back
	var called := false
	var calm := 0.0
	var glance := Vector2.ZERO
	var glance_t := 0.0
	var drip_t := -1.0               # < 0: seconds to the next drop
	var drip_vein := 0
	var drip_from := Vector2.INF
	var flee_t := -1.0
	var flee_way := 1.0
	var sinks_t := -1.0              # the finale was broken off: it just fades


var home: FxHome
var state: GameState
var souls: Array[Soul] = []
var eye: Eye
var _pair: Array[MobModel] = []
var _mourned := {}


func leave() -> void:
	for s in souls:
		_show_boss(s, true)
	souls.clear()
	eye = null


## fresh: he fell only a moment ago, so the eye comes out of his hood; else it rises off the robes.
func heard(kind: StringName, d: Dictionary, fresh: bool) -> void:
	match kind:
		&"finale_starts":
			_begin(d, fresh)
		&"finale_won":
			if eye and eye.flee_t < 0.0:
				eye.flee_t = 0.0
				eye.flee_way = -1.0 if randf() < 0.5 else 1.0
		&"finale_aborted":
			leave_souls()
			if eye:
				eye.sinks_t = 0.0


func leave_souls() -> void:
	for s in souls:
		_show_boss(s, true)
	souls.clear()


func _begin(d: Dictionary, fresh: bool) -> void:
	var body := Vector2(d.body_x, d.body_y) + home.world.origin
	var hood := SanctumLook._v(IrisSheet.info.hood_out)
	leave_souls()
	_pair.clear()
	_mourned.clear()
	for k in 2:
		var s := Soul.new()
		s.m = state.mob(d.bell if k == 0 else d.prior)
		s.k = k
		s.from = body + hood
		s.t = -LAG[k]
		if s.m:
			souls.append(s)
			_pair.append(s.m)
	eye = Eye.new()
	eye.grows = fresh
	eye.from = body + (Vector2(0, 1) + SanctumLook._v(IrisSheet.info.eye_out) if fresh else Vector2(0, -6))
	eye.at = eye.from
	eye.hang = body + Vector2(0, -6.0 - HOVER)
	eye.t = -float(IrisSheet.info.eye_out_t) if fresh else -1.0
	eye.next_blink = randf_range(2.5, 6.0)
	eye.drip_t = -randf_range(2.5, 5.0)


# ---------- Every frame ----------

func tick(dt: float) -> void:
	for s: Soul in souls.duplicate():
		s.t += dt
		if s.t >= END or s.m.dead or not state.mobs.has(s.m):
			_show_boss(s, true)
			souls.erase(s)
			continue
		_show_boss(s, s.t >= SOLID)
		if s.t >= OUT and s.t <= WRAP and randf() < 0.5 * dt * 60.0:
			var at := _soul_at(s)
			home.specks.add(at.x + randf_range(-2, 2), at.y + 3 + randf_range(0, 3), randf_range(-4, 4), randf_range(-8, -2),
				randf_range(0.3, 0.6), TINT[s.k] if randf() < 0.35 else TRAIL[randi() % 2])
	if eye:
		_tick_eye(eye, dt)


func _show_boss(s: Soul, on: bool) -> void:
	var v: ActorView = home.actors.view(s.m.id) if s.m else null
	if v:
		v.visible = on


func _soul_at(s: Soul) -> Vector2:
	var way := -3.0 if s.m.x + home.world.origin.x < s.from.x else 3.0
	if s.t < FLY:
		return s.from + Vector2(way, -8.0) * Iris.ease_u((s.t - OUT) / (FLY - OUT))
	var u := Iris.ease_u((s.t - FLY) / (WRAP - FLY))
	var to := home.spot(s.m) - Vector2(0, _tall(s.m) * 0.45)
	return (s.from + Vector2(way, -8.0)).lerp(to, u) - Vector2(0, sin(PI * u) * 14.0)


func _tall(m: MobModel) -> float:
	var v: ActorView = home.actors.view(m.id)
	return v.side_height() if v else 24.0


## Who it watches: the nearest player standing.
func _watched(e: Eye) -> PlayerModel:
	var best: PlayerModel = null
	for id: int in state.players:
		var p: PlayerModel = state.players[id]
		if not p.dead and (best == null or home.spot(p).distance_to(e.at) < home.spot(best).distance_to(e.at)):
			best = p
	return best


func _tick_eye(e: Eye, dt: float) -> void:
	e.t += dt
	if e.t < 0.0:
		return
	if e.grows and not e.popped:                     # a little dark smoke as it slips out
		e.popped = true
		for i in 6:
			home.specks.add(e.from.x + randf_range(-3, 3), e.from.y + randf_range(-2, 2), randf_range(-14, 14), randf_range(-26, -6), randf_range(0.3, 0.7), SMOKE if i % 3 else Color("#c8301c"))
	var p := _watched(e)
	if e.t < RISE:
		e.at = e.from.lerp(e.hang, Iris.ease_u(e.t / RISE))
	elif e.flee_t < 0.0:
		if p:
			e.hang = e.hang.lerp((e.from + home.spot(p)) / 2.0 - Vector2(0, HOVER), minf(1.0, 0.6 * dt))
		e.at = e.hang + Vector2(0, sin(e.t * 0.7 * TAU) * 1.5)
	_look(e, p, dt)
	if e.blink > 0.0:
		e.blink -= dt
	else:
		e.next_blink -= dt
		if e.next_blink <= 0.0:
			e.blink = BLINK
			e.next_blink = BLINK + 0.12 if randf() < 0.25 else randf_range(2.5, 6.0)
	if randf() < 0.12 * dt * 60.0:
		home.specks.add(e.at.x + randf_range(-4, 4), e.at.y + 6, randf_range(-3, 3), randf_range(2, 6), randf_range(0.4, 0.8), SMOKE if randf() < 0.5 else Color("#3a1418"))
	_drip(e, dt)
	_leaves(e, dt)


## Straight ahead until the souls come out; then left, right (calling the two), you; from then on whoever is nearest, a
## fallen boss for a moment, and now and then one of the two.
func _look(e: Eye, p: PlayerModel, dt: float) -> void:
	for m in _pair:
		if m.dead and not _mourned.has(m.id):
			_mourned[m.id] = true
			e.glance = home.spot(m) + Vector2(0, -10)
			e.glance_t = 1.0
	if not e.called and e.flee_t < 0.0:
		var out := souls.filter(func(s: Soul) -> bool: return s.t >= OUT and s.t < WRAP)
		if not out.is_empty():
			var each := maxf(0.3, (WRAP - (out[-1] as Soul).t) / 2.0)
			e.called = true
			e.calls = [[-1, each], [1, each], [0, 0.4]]
		elif souls.is_empty() and not e.grows:
			e.called = true
	e.lean = 0.0
	var to := Vector2.INF
	var calling := not e.calls.is_empty()
	if calling:
		var c: Array = e.calls[0]
		to = e.at + Vector2(40.0 * c[0], 0) if c[0] != 0 else home.spot(p) + Vector2(0, -8) if p else e.at + Vector2(0, 20)
		c[1] -= dt
		if c[1] <= 0.0:
			e.calls.pop_front()
			if e.calls.is_empty():
				e.glance_t = 0.0
				e.calm = HOLD
	elif e.glance_t > 0.0:
		to = e.glance
		e.glance_t -= dt
	elif p:
		to = home.spot(p) + Vector2(0, -8)
	e.calm -= dt
	if not calling and e.glance_t <= 0.0 and e.called and e.calm <= 0.0 and randf() < 0.15 * dt:
		var up := _pair.filter(func(m: MobModel) -> bool: return not m.dead)
		if not up.is_empty():
			e.glance = home.spot(up[randi() % up.size()]) + Vector2(0, -10)
			e.glance_t = 0.6
	e.look = Vector2i.ZERO
	if to == Vector2.INF or e.grows and not e.called:
		return
	var d := to - e.at
	var far := maxf(1.0, d.length())
	e.look.x = int(FxSheet.r(d.x / far * 2.0 * minf(1.0, far / 20.0)))
	e.look.y = int(FxSheet.r(d.y / far * minf(1.0, far / 12.0)))
	if calling:                                      # the full sideways look, the whole eye tipping with it
		e.look.x = int(FxSheet.r(clampf(d.x / 20.0, -1.0, 1.0) * 3.0))
		e.lean = signf(d.x) if absf(d.x) > 8.0 else 0.0


func _drip(e: Eye, dt: float) -> void:
	if e.drip_t < 0.0 and (e.flee_t >= 0.0 or e.grows and e.t < GROW):
		return
	var was := e.drip_t
	e.drip_t += dt
	if was < 0.0 and e.drip_t >= 0.0:
		e.drip_t = 0.0
		e.drip_vein = randi() % 3
		e.drip_from = Vector2.INF
	if e.drip_t >= DRIP[0] + DRIP[1] and e.drip_from == Vector2.INF:
		e.drip_from = _vein_tip(e) + Vector2(0, 1)
	if e.drip_t >= DRIP[0] + DRIP[1] + DRIP[2]:
		e.drip_t = -randf_range(2.5, 5.0)


func _vein_tip(e: Eye) -> Vector2:
	var tip: Array = IrisSheet.info.tips[int(e.t * 2.0) % 4][e.drip_vein]
	return FxSheet.rv(e.at) + Vector2(-6 + e.lean + tip[0], -5 + 10 + tip[1] + 1)


func _leaves(e: Eye, dt: float) -> void:
	if e.sinks_t >= 0.0:
		e.sinks_t += dt
		if e.sinks_t > 0.4:
			eye = null
		return
	if e.flee_t < 0.0:
		return
	e.flee_t += dt
	var u: float = (e.flee_t - GONE[0] - GONE[1]) / GONE[2]
	if u <= 0.0:
		return
	e.at = e.hang + Vector2(e.flee_way, -0.6) * GONE[3] * u * u
	if randf() < 0.9 * dt * 60.0:
		home.specks.add(e.at.x, e.at.y, -e.flee_way * randf_range(4, 12), randf_range(2, 8), randf_range(0.2, 0.4), Color("#c8301c") if randf() < 0.4 else SMOKE)
	if u >= 1.0:
		eye = null


# ---------- Drawing ----------

func busy(layer: int) -> bool:
	if layer == FxKind.OVER:
		return souls.any(func(s: Soul) -> bool: return s.t >= WRAP)
	return layer == FxKind.LIT and (eye != null and eye.t >= 0.0 or souls.any(func(s: Soul) -> bool: return s.t >= OUT))


func draw(on: CanvasItem, layer: int) -> void:
	if layer == FxKind.OVER:                         # the boss's dark shape, in the room's own light
		for s in souls:
			if s.t >= WRAP:
				var u := _wrapped(s)
				var at := home.spot(s.m)
				if s.t < SOLID and u > 0.3:
					IrisSheet.dot(on, at.x - 17, at.y - 1, 35, 2, Color(0, 0, 0, 0.5 * minf(1.0, (u - 0.3) / 0.4)))
				IrisSheet.put(on, "shape_" + KIND[s.k], _step(s), FxSheet.rv(at), s.m.dir < 0, _left(s))
	elif layer == FxKind.LIT:
		for s in souls:
			if s.t >= OUT:
				_draw_soul(on, s)
		if eye and eye.t >= 0.0:
			_draw_eye(on, eye)


func _wrapped(s: Soul) -> float:
	return minf(1.0, (s.t - WRAP) / (SOLID - WRAP))


func _step(s: Soul) -> int:
	var last := IrisSheet.count("shape_bell") - 1
	return last if s.t >= SOLID else int(_wrapped(s) * last)


func _left(s: Soul) -> float:
	return 1.0 if s.t < SOLID else maxf(0.0, 1.0 - (s.t - SOLID) / (END - SOLID))


func _draw_soul(on: CanvasItem, s: Soul) -> void:
	var a := minf(1.0, (s.t - OUT) / 0.15)
	if s.t >= WRAP:                                  # it sinks into the shape as the shape fills from the middle out
		IrisSheet.put(on, "rim_" + KIND[s.k], _step(s), FxSheet.rv(home.spot(s.m)), s.m.dir < 0, _left(s))
		a = 1.0 - _wrapped(s)
	if a > 0.0:
		IrisSheet.put(on, "soul_" + KIND[s.k], int((s.t + s.from.x) * 8.0) % 4, FxSheet.rv(_soul_at(s)), false, a)


func _draw_eye(on: CanvasItem, e: Eye) -> void:
	var at := FxSheet.rv(e.at)
	if e.grows and e.t < GROW:                       # its veins are drawn out after it
		IrisSheet.put(on, "eye_whole", 0, at, false, 1.0, 10 + int(FxSheet.r(7.0 * Iris.ease_u(e.t / GROW))))
		return
	var a := 1.0 if e.grows else minf(1.0, e.t / 0.35)
	at.x += e.lean
	if e.sinks_t >= 0.0:
		a *= maxf(0.0, 1.0 - e.sinks_t / 0.4)
	elif e.flee_t >= 0.0:
		var off: float = e.flee_t - GONE[0]
		if off > 0.0 and off < GONE[1]:
			at.x += 1.0 if int(e.flee_t * 40.0) % 2 else -1.0
		a *= clampf(1.0 - (off - GONE[1]) / GONE[2], 0.0, 1.0)
	if e.flee_t >= 0.0 and e.sinks_t < 0.0:
		IrisSheet.put(on, "ball_stare", 0, at, false, a)
	else:
		IrisSheet.put(on, "ball", (e.look.y + 1) * 7 + e.look.x + 3, at, false, a)
	IrisSheet.put(on, "veins", int(e.t * 2.0) % 4, at, false, a)
	if e.blink > 0.0:
		var n := int(FxSheet.r((1.0 - absf(1.0 - 2.0 * e.blink / BLINK)) * 9.0))
		if n > 0:
			IrisSheet.put(on, "lid", mini(n, 9) - 1, at, false, a)
	if e.drip_t < 0.0:
		return
	var tip := _vein_tip(e)
	if e.drip_t < DRIP[0]:
		IrisSheet.dot(on, tip.x, tip.y, 1, 1, FxSheet.see(BLOOD_HI, a * minf(1.0, 0.3 + e.drip_t / DRIP[0])))
	elif e.drip_t < DRIP[0] + DRIP[1]:
		IrisSheet.dot(on, tip.x, tip.y, 1, 1, FxSheet.see(BLOOD_HI, a))
		IrisSheet.dot(on, tip.x, tip.y + 1, 1, 1, FxSheet.see(BLOOD, a))
	elif e.drip_from != Vector2.INF:
		var u: float = (e.drip_t - DRIP[0] - DRIP[1]) / DRIP[2]
		IrisSheet.dot(on, e.drip_from.x, e.drip_from.y + FxSheet.r(DRIP[3] * u * u), 1, 1, FxSheet.see(BLOOD, a * maxf(0.0, 1.0 - u)))


func lights(on: DarkLights) -> void:
	for s in souls:
		if s.t >= OUT and s.t <= SOLID:
			on.add(_soul_at(s) if s.t < WRAP else home.spot(s.m) + Vector2(0, -10), 16, 30, 0)
