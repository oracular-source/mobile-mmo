class_name SanctumLook
extends BossLook
## The sanctum round Brother Iris (dungeon1_f2): its candles, dark until he rises and lit in a ripple toward you; the eye on
## the altar's cloth; the six candlesticks that fly over his head at half health, burn out one by one and drop; the candles his
## wisps tear free of; the flight home when he dies. Then the finale's souls and eye (finale_look.gd).
## js/malrec_entrance.js, malrec_fight.js malCandAt / malCandFall / malCandBack, malrec.js malrecWakeDraw, world.js altarEye.
## It belongs to the area, not to him: come back after he is gone and the candles still burn.

const GOLD := Color("#ffd070")
const HOT := Color("#fff6d8")
const PALE := Color("#fff0b0")
const EMBER := Color("#ff8a3c")
const RED := Color("#c22a22")
const SMOKE := Color("#8a8690")
const WICK_SMOKE := Color("#6a6470")
const FALL := 0.42                   # a burnt-out candle: down from over his head, one bounce, then it lies there
const BOUNCE := 0.2
const SINK := 0.22                   # a wisp melting into him


## One of the six candlesticks.
class Stand:
	var corner := Vector2.ZERO       # its tile's corner, map px
	var thing: Sprite2D              # its picture in the room, hidden while he has it
	var up := false                  # in the air, or lying burnt out: not on its spot
	var at := {}                     # iris.candle_at, while up
	var fell_at := -1.0              # when it dropped
	var from := Vector2.ZERO         # ... from here
	var to := Vector2.ZERO           # ... to where it lies
	var home_t := INF                # flying home: seconds in (negative = waiting its turn)
	var home_from := Vector2.ZERO


var finale := FinaleLook.new()
var m_iris: MobModel                 # him, while he is here
var iris: Iris
var now := 0.0
var _o := Vector2.ZERO               # map px -> ground px
var _stage := -1
var _stands: Array[Stand] = []
var _lights: Array = []              # [spot, radius, warmth, ripple stage, its Stand or null]
var _dark := {}                      # candle corner -> true: its wisp is out there
var _dim_t := INF                    # the room dims as he falls
var _wakes: Array[Dictionary] = []   # {x, y, t}: a flame stretching until its wisp tears free
var _sinks: Array[Dictionary] = []   # {from, t}
var _dead := false
var _altar := Vector2.ZERO
var _altar_bit := SortBit.new()      # the altar's eye while somebody stands in front of it


## The web's fire flicker: how much wider or narrower every light is this moment (js/render.js fl).
static func beat(t: float) -> float:
	return 1.0 + 0.04 * sin(t * 9.0) + 0.02 * sin(t * 23.0)


func begin() -> void:
	IrisSheet.load_all()
	_o = home.world.origin
	finale.home = home
	finale.state = state
	_altar = _v(IrisSheet.info.altar) + _o
	for l: Dictionary in IrisSheet.info.lights:
		var s: Stand = null
		if l.stand:
			s = Stand.new()
			s.corner = Vector2(l.x - 8, l.y)
			s.thing = _thing_at(s.corner)
			_stands.append(s)
		_lights.append([Vector2(l.x, l.y) + _o, float(l.r), float(l.w), int(l.stage), s])
	_altar_bit.picture = func(on: CanvasItem) -> void: _draw_eye(on, _altar - _altar_bit.position)
	home.world.sorted.add_child(_altar_bit)
	_altar_bit.visible = false
	_find_him()
	_light_up(false)


func leave() -> void:
	if is_instance_valid(_altar_bit):
		_altar_bit.queue_free()
	for s in _stands:
		if is_instance_valid(s.thing):
			s.thing.visible = true
	finale.leave()


static func warm() -> Array[Texture2D]:
	return IrisLook.warm()


static func _v(a: Array) -> Vector2:
	return Vector2(a[0], a[1])


func _thing_at(corner: Vector2) -> Sprite2D:
	var want := corner + _o + Vector2(3, 15.5)
	for n in home.world.sorted.get_children():
		if n is Sprite2D and (n as Sprite2D).position.distance_to(want) < 3.0:
			return n
	return null


func _find_him() -> void:
	var him: MobModel = null
	for m0 in state.mobs:
		if m0.boss is Iris:
			him = m0
	if him == null and m_iris and m_iris.dead:       # the rules have let his body go; it still lies here
		return
	m_iris = him
	iris = m_iris.boss as Iris if m_iris else null


# ---------- What happened ----------

func heard(kind: StringName, d: Dictionary) -> void:
	match kind:
		&"iris_wake":
			_wakes.append({"x": d.x, "y": d.y - 1.0, "t": 0.0})
		&"wisp_heals":
			var w := home.actors.view(d.mob) as ActorView
			if w:
				_sinks.append({"from": w.position + Vector2(0, -10), "t": 0.0})
	finale.heard(kind, d, m_iris != null and not _dead)      # he was still standing a tick ago


func tick(dt: float) -> void:
	now = state.time
	_find_him()
	if iris and home.actors.view(m_iris.id):
		now += (home.actors.view(m_iris.id).alpha - 1.0) * GameState.TICK
	_dim_t += dt
	if m_iris and m_iris.dead and not _dead:
		_he_falls()
	_dead = m_iris != null and m_iris.dead
	_light_up(true)
	for s in _stands:
		_move(s, dt)
	_wisps_out()
	for list: Array[Dictionary] in [_wakes, _sinks]:
		for q: Dictionary in list.duplicate():
			q.t += dt
			if q.t > (Iris.WAKE_FORM + 0.05 if list == _wakes else SINK):
				list.erase(q)
	_altar_covered()
	finale.tick(dt)


## Which ripple of candles burns: all of them once this run has seen him rise.
func _light_up(flare: bool) -> void:
	var now_lit := 4
	if not state.run.keep.has(&"iris_woke") and m_iris and not m_iris.dead:
		now_lit = iris.candle_stage if iris.entrance != &"" else 0 if iris.fight_t == 0.0 else 4
	if now_lit == _stage:
		return
	var was := _stage
	_stage = now_lit
	var altar := Rect2(_altar + Vector2(-2, -4), Vector2(70, 40))
	home.world.lamps(altar, _stage >= 1, _stage >= 1)
	for s in _stands:
		_lamp(s)
	for l: Array in _lights:
		if flare and l[3] > was and l[3] <= _stage:
			home.specks.burst(l[0] + (Vector2(-1, -8) if l[4] else Vector2(0, -6)), Color("#ffd27a"), 4, true)


func _lit(s: Stand) -> bool:
	for l: Array in _lights:
		if l[4] == s:
			return _stage >= int(l[3])
	return false


func _lamp(s: Stand) -> void:
	var on := _lit(s) and not s.up
	home.world.lamps(Rect2(s.corner + _o + Vector2(3, -10), Vector2(10, 14)), on and not _dark.has(s.corner), on)
	if s.thing:
		s.thing.visible = not s.up


# ---------- His candlesticks ----------

func _move(s: Stand, dt: float) -> void:
	if s.home_t < INF:
		s.home_t += dt
		if s.home_t >= 0.9:                          # back on its spot, and it burns on
			s.home_t = INF
			_set_up(s, false)
			home.specks.burst(s.corner + _o + Vector2(8, -7), Color("#ffd27a"), 5)
		return
	if _dead or iris == null:
		if iris == null and s.up:
			_set_up(s, false)
		return
	var j := iris.candles.find(s.corner)
	s.at = iris.candle_at(m_iris, j) if j >= 0 else {"what": &"stand"}
	_set_up(s, s.at.what != &"stand")
	if s.at.what != &"out":
		s.fell_at = -1.0
	elif s.fell_at < 0.0:
		var a := iris.fight_t * 0.6 + j * TAU / iris.candles.size()
		var wide := 1.25 + 0.1 * (j % 3)
		s.fell_at = now
		s.from = Vector2(s.at.x, s.at.y) + _o
		s.to = m_iris.pos() + _o + Vector2(44.0 * wide * cos(a), 16.0 + 20.0 * sin(a))


func _set_up(s: Stand, up: bool) -> void:
	if s.up != up:
		s.up = up
		s.fell_at = -1.0 if not up else s.fell_at
		_lamp(s)


## js/anim.js animDeath: what held them lets go; one after another they fly back to their places.
func _he_falls() -> void:
	_dim_t = 0.0
	for j in _stands.size():
		var s := _stands[j]
		if not s.up:
			continue
		var k := iris.candles.find(s.corner)
		s.home_t = -k * 0.07
		s.home_from = s.to + Vector2(0, 10) if s.fell_at >= 0.0 else Vector2(s.at.x, s.at.y - s.at.h + 10.0) + _o
		s.fell_at = -1.0


## A candle whose wisp is still out there stays dark, with a thread of smoke.
func _wisps_out() -> void:
	var out := {}
	if iris:
		for i in iris.wake_candles.size():
			if iris.candle_dark(state, i):
				out[iris.wake_candles[i]] = true
	if out == _dark:
		return
	var touched := out.duplicate()
	touched.merge(_dark)
	_dark = out
	for c: Vector2 in touched:
		var hers := _stands.filter(func(s: Stand) -> bool: return s.corner == c)
		if hers.is_empty():                          # one of the fat candles on the floor
			home.world.lamps(Rect2(c + _o + Vector2(1, 4), Vector2(14, 12)), not out.has(c), true)
		else:
			_lamp(hers[0])


# ---------- The altar's eye ----------

## It glows over the darkness, but not through whoever stands in front of it (js/render.js flmDraw, flmNear).
func _altar_covered() -> void:
	var box := Rect2(_altar + Vector2(30, 8), Vector2(10, 10))
	var hid := false
	for v: ActorView in home.actors.views.values():
		var who := v.model as MobModel
		if not v.visible or who and who.dead or v.position.y <= _altar.y + 22.0:
			continue
		var wide := 13.0
		var tall := 23.0
		if who:
			var big := who.def.rank >= MonsterDef.Rank.NAMED
			wide = 30.0 if who == m_iris else 24.0 if big else floorf(v.width() / 2.0) + 3.0
			tall = 64.0 if who == m_iris else 56.0 if big else v.side_height() + 4.0
		hid = hid or Rect2(v.position.x - wide, v.position.y - tall, wide * 2.0, tall + 3.0).intersects(box)
	if hid and _stage >= 1:
		_altar_bit.look = -1
		_altar_bit.place(Vector2(_altar.x, 0), _altar.y + 22.6, 0)
	else:
		_altar_bit.visible = false


func _draw_eye(on: CanvasItem, at: Vector2) -> void:
	var p := 0.5 + 0.5 * sin(now * 1.3)
	var glow := FxSheet.see(RED, 0.05 + 0.05 * p)
	IrisSheet.dot(on, at.x + 24, at.y + 10, 22, 9, glow)
	IrisSheet.dot(on, at.x + 27, at.y + 8, 16, 13, glow)
	IrisSheet.put(on, "altar_eye", 0, at, false, 0.72 + 0.28 * p)


# ---------- Drawing ----------

func busy(layer: int) -> bool:
	if finale.busy(layer):
		return true
	if not home.view.intersects(Rect2(_altar - Vector2(120, 40), Vector2(310, 220))):
		return false
	match layer:
		FxKind.FLOOR:
			return _stands.any(func(s: Stand) -> bool: return s.fell_at >= 0.0)
		FxKind.OVER:
			return _dim_t < 2.6 or _stands.any(func(s: Stand) -> bool: return s.home_t < INF)
		FxKind.LIT:
			return _stage >= 1
	return false


func draw(on: CanvasItem, layer: int) -> void:
	match layer:
		FxKind.FLOOR:
			for s in _stands:
				if s.fell_at >= 0.0 and s.home_t == INF:
					_draw_fallen(on, s)
		FxKind.OVER:
			for s in _stands:
				if s.home_t < INF and s.home_t >= 0.0:
					var q := Iris.ease_u(s.home_t / 0.9)
					var to := s.corner + _o + Vector2(8, 13)
					var at := FxSheet.rv(Vector2(lerpf(s.home_from.x, to.x, q), lerpf(s.home_from.y - 10.0, to.y, q) - 24.0 * sin(PI * q)))
					IrisSheet.put(on, "candle_up", 0, at)
					IrisSheet.dot(on, at.x, at.y - 11, 1, 2, GOLD)
			if _dim_t < 2.6:                         # the room dims as he falls
				var p := _dim_t / 2.6
				var at := FxSheet.rv(home.view.get_center())
				IrisSheet.dot(on, at.x - 400, at.y - 400, 800, 800, Color(0, 0, 0, 0.4 * minf(1.0, minf(p, 1.0 - p) / 0.25)))
		FxKind.LIT:
			if not _altar_bit.visible and _stage >= 1:
				_draw_eye(on, _altar)
			for c: Vector2 in _dark:
				_draw_smoke(on, c)
			if iris and not _dead:
				for s in _stands:
					if s.up and s.home_t == INF and s.at.what in [&"fly", &"float"]:
						_draw_floating(on, s)
				for w in _wakes:
					_draw_wake(on, w)
				for w in _sinks:
					var p: float = w.t / SINK
					var at := FxSheet.rv((w.from as Vector2).lerp(m_iris.pos() + _o + Vector2(0, -14), p))
					var r := FxSheet.r(2.0 * (1.0 - p))
					IrisSheet.dot(on, at.x - r, at.y - r, r * 2 + 1, r * 2 + 1, GOLD)
					IrisSheet.dot(on, at.x, at.y, 1, 1, HOT)
	finale.draw(on, layer)


func _draw_smoke(on: CanvasItem, corner: Vector2) -> void:
	var stand := _stands.filter(func(s: Stand) -> bool: return s.corner == corner)
	var f := corner + (Vector2(8, 8) if stand.is_empty() else Vector2(7, -6))
	if stand and (stand[0] as Stand).up or int(now * 3.0 + f.x) % 2 == 0:
		return
	f += _o
	IrisSheet.dot(on, f.x, f.y - 3, 1, 1, SMOKE)
	IrisSheet.dot(on, f.x + int(now * 1.5) % 2, f.y - 5, 1, 1, SMOKE)


## js malDrawLit's candles: on its pan of air, its flame flickering; when his health burns it out the flame flares, then runs
## in one thread into the top of his hood.
func _draw_floating(on: CanvasItem, s: Stand) -> void:
	var c := s.at
	var j := iris.candles.find(s.corner)
	var x := FxSheet.r(c.x) + _o.x
	var y := FxSheet.r(c.y - c.h) + _o.y
	if c.y < m_iris.y and c.h < 40.0 and absf(c.x - m_iris.x) < 44.0:
		IrisSheet.put_behind(on, "candle_up", 0, Vector2(x, y))
	else:
		IrisSheet.put(on, "candle_up", 0, Vector2(x, y))
	var tip := 1 if int(now * 7.0 + j) % 2 or c.hot else 0
	IrisSheet.dot(on, x, y - 11, 1, 2, GOLD)
	IrisSheet.dot(on, x, y - 12 - tip, 1, 1, HOT)
	if c.hot:
		IrisSheet.dot(on, x - 1, y - 13, 3, 3, HOT)
		IrisSheet.dot(on, x, y - 15, 1, 2, GOLD)
	if not iris.burnt.has(j):
		return
	var since: float = iris.open_t - iris.burnt[j]
	var hood := m_iris.pos() + _o + Vector2(0, -39)
	for q in 16:
		var z := Iris.ease_u((since - q * 0.018) / 0.42)
		if z > 0.0 and z < 1.0:
			var w := maxf(1.0, FxSheet.r((1.0 - q / 16.0) * 3.0 * (1.0 - z * 0.5)))
			var at := FxSheet.rv(Vector2(lerpf(x, hood.x, z) - w / 2.0, lerpf(y - 11.0, hood.y, z) - 9.0 * sin(z * PI)))
			IrisSheet.dot(on, at.x, at.y, w, w, HOT if q < 3 else GOLD if q < 9 else EMBER)


## js malCandFall: tumbling down, one bounce, then dead on the floor with a thread of smoke off its wick.
func _draw_fallen(on: CanvasItem, s: Stand) -> void:
	var t := now - s.fell_at
	var u := clampf(t / FALL, 0.0, 1.0)
	var at := s.from.lerp(s.to, u)
	var h := Iris.CANDLE_UP * (1.0 - u * u) if t < FALL else 5.0 * sin((t - FALL) / BOUNCE * PI) if t < FALL + BOUNCE else 0.0
	var x := FxSheet.r(at.x)
	var y := FxSheet.r(at.y - h)
	var left := s.to.x < s.from.x
	if h > 2.0:
		IrisSheet.shadow(on, FxSheet.rv(at), 2)
	if t > FALL or int(t * 14.0) % 2:
		IrisSheet.put(on, "candle_dead", 0, Vector2(x, y), left)
	else:
		IrisSheet.put(on, "candle_up", 0, Vector2(x, y))
	if t > FALL and t < FALL + 3.0:
		for q in 3:
			var z := fmod(t * 0.9 + q / 3.0, 1.0)
			IrisSheet.dot(on, x + (-5 if left else 5) + FxSheet.r(1.5 * sin(z * 6.0 + q)), y - 2 - FxSheet.r(z * 11.0), 1, 1, FxSheet.see(WICK_SMOKE, 0.6 * (1.0 - z)))


## js malrecWakeDraw: motes leave his sleeve for the candle, whose flame stretches and splits as the wisp tears free.
func _draw_wake(on: CanvasItem, w: Dictionary) -> void:
	var t: float = w.t
	var to := Vector2(w.x, w.y) + _o
	var cuff := m_iris.pos() + _o + Vector2(Iris.CUFF.x * (-1.0 if to.x < m_iris.x + _o.x else 1.0), Iris.CUFF.y)
	if t >= 0.26 and t < 0.72:
		for j in 3:
			var u := (t - 0.26) / 0.36 - j * 0.12
			if u >= 0.0 and u <= 1.0:
				var at := FxSheet.rv(cuff.lerp(to + Vector2(0, -6), u) - Vector2(0, sin(u * 3.1) * 10.0))
				IrisSheet.dot(on, at.x, at.y, 1, 1, PALE if j % 2 else GOLD)
	if t < 0.56:
		return
	var q := minf(1.0, (t - 0.56) / 0.38)
	var n := maxi(2, int(FxSheet.r(2.0 + q * 6.0)))
	var gap := 1 if q > 0.88 else 0
	var x := FxSheet.r(to.x)
	var y := FxSheet.r(to.y)
	for i in n + gap:
		if gap and i == n - 2:
			continue
		IrisSheet.dot(on, x, y - i, 1, 1, HOT if q > 0.5 and i < n - 1 else PALE if i < n / 2.0 else GOLD)
		if n > 3 and i > 0 and i < n - 2:
			IrisSheet.dot(on, x - 1, y - i, 1, 1, GOLD)
			IrisSheet.dot(on, x + 1, y - i, 1, 1, GOLD)


func lights(on: DarkLights) -> void:
	finale.lights(on)
	var fl := beat(now)
	for l: Array in _lights:
		var s: Stand = l[4]
		if _stage >= int(l[3]) and not (s and s.up):
			_light(on, l[0], l[1] * fl, l[2])
		elif s and s.up and not _dead and s.home_t == INF and s.at.what in [&"fly", &"float"]:
			_light(on, Vector2(s.at.x, s.at.y - s.at.h - 8.0) + _o, (38.0 if s.at.hot else 20.0) * fl, 14)


## Only those that reach the screen: every light costs the darkness a little.
func _light(on: DarkLights, at: Vector2, r: float, warmth: float) -> void:
	if home.view.grow(r - FxHome.VIEW_PAD).has_point(at):
		on.add(at, FxSheet.r(r), warmth, 0)
