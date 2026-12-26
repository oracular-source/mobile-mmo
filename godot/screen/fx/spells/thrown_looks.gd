class_name ThrownLooks
extends SpellLook
## What a weapon move sends through the air (js/anim.js arrowFly, rockToss, stoneToss, knifeToss, arrowVolley, rockVolley) and the
## plain line of js/render.js `beams`. The hit is done on the tap; its mark and your number wait until this arrives (number_wait).
## Never a glow: these are physical. A stone in the air is an Fx (fx_kinds.gd StoneKind), because the hit sizes its chips.

const ARROW_FLY := 0.12            # seconds in the air
const ROCK_FLY := 0.16
const STONE_FLY := 0.18            # thrown harder, from a drawn throw
const KNIFE_FLY := 0.18
const KNIFE_HOP := 0.11
const LINE := 0.15
const UP: Array[float] = [0.13, 0.28, 0.43]    # when Volley's three arrows leave the bow
const UP_FLY := 0.34
const UP_HIGH := 78.0
const RAIN := 6                    # arrows a tick
const RAIN_FALL := 0.2
const RAIN_STICK := 0.4
const RAIN_HIGH := 46.0
const ROCKS := 4                   # Volley with no bow
const ROCK_GAP := 0.04
const ROCK_ARC_FLY := 0.24

const STEEL := Color("#d8dde4")
const SHAFT := Color("#9a7448")
const FEATHER := Color("#e8e2cf")
const EDGE := Color("#0b0a0f")
const ROCK_EDGE := Color("#14121a")
const ROCK := Color("#a8a6b0")
const SHADE := Color(0, 0, 0, 0.35)
const BLADE: Array[Color] = [Color("#8a5c38"), Color("#8a5c38"), Color("#8d8692"), Color("#d8d4e2"), Color("#d8d4e2"), Color("#ffffff")]
const LEAP := Color("#9be37a")
const RECOIL := Color("#9fd0d0")

enum { ARROW, KNIFE, BEAM }


class Flight:
	extends RefCounted
	var what := ARROW
	var by := -1
	var to: Actor                  # a knife follows it; an arrow flies to where it stood
	var cast_at := 0.0
	var t := 0.0                   # below 0: not let go yet
	var life := 0.0
	var from := Vector2.ZERO
	var goal := Vector2.ZERO       # for a knife: from `to`'s feet
	var col := Color.WHITE
	var dir := 1.0


## One Volley: where each arrow or rock comes down, and when.
class Volley:
	extends RefCounted
	var ground := -1
	var rocks := false
	var over := false              # its circle is gone: the rain stops
	var t := 0.0
	var life := 0.0
	var from := Vector2.ZERO
	var feet_y := 0.0
	var lean := 0.0                # px sideways for each px the arrows climb
	var spots := PackedVector2Array()
	var when := PackedFloat32Array()
	var arc := PackedFloat32Array()


var _flying: Array[Flight] = []
var _volleys: Array[Volley] = []
var _due := {}                     # (player, monster) -> seconds until it arrives, for the hits of this same tick
var _due_at := -1.0
var _aim := {}                     # player -> who the cast of this tick was at


func new_area() -> void:
	_flying.clear()
	_volleys.clear()
	_due.clear()
	_aim.clear()


func heard(kind: StringName, d: Dictionary) -> void:
	match kind:
		&"cast":
			_aim[d.player] = d.target
			var p := state.player(d.player)
			var a := p.ability(d.ability)
			var m := state.mob(int(d.target))
			if a and m:
				_let_go(p, a, m)
		&"miss":                                 # the web throws nothing on a miss
			for i in range(_flying.size() - 1, -1, -1):
				if _flying[i].cast_at == state.time and _flying[i].by == d.player and _flying[i].to.id == d.mob:
					_flying.remove_at(i)
			if home.stone and home.stone.who.id == d.mob and home.stone.by == home.actors.view(d.player):
				home.stone.t = home.stone.life
				home.stone = null
		&"bounce":
			_hop(d)
		&"hit":
			_line_of(d)
		&"dot_leaps":
			var a := state.mob(d.from)
			var b := state.mob(d.mob)
			if a and b:
				_line(home.spot(a) + Vector2(0, -6), b, LEAP)
		&"ground_on":
			var p := state.player(d.player)
			var a := p.ability(d.ability) if p else null
			if a and a.params.has("bow"):
				_volley(p, a, d)
		&"ground_off":
			for v in _volleys:
				v.over = v.over or v.ground == d.ground


func number_wait(kind: StringName, d: Dictionary) -> float:
	if kind != &"hit" or d.kind != &"direct" or _due_at != state.time:
		return -1.0
	return _due.get(Vector2i(d.player, d.mob), -1.0)


func _arrives(p: PlayerModel, m: Actor, secs: float) -> void:
	if _due_at != state.time:
		_due.clear()
		_due_at = state.time
	_due[Vector2i(p.id, m.id)] = secs


# ---------- One target ----------

func _let_go(p: PlayerModel, a: AbilityDef, m: MobModel) -> void:
	var q := move(p, a.id)
	if a.id == &"throw":
		_stone(p, m, q.first, STONE_FLY, home.spot(p) + Vector2(0, -11) + _toward(p, m, 7))
	elif a.id == &"knife":
		# Bare hands have no `rel` of their own: it leaves on the first beat.
		var f := _fly(KNIFE, p, m, q.rel if armed(p) else q.first, KNIFE_FLY)
		f.from = home.spot(p) + Vector2(0, -9) + _toward(p, m, 9)
		f.goal = Vector2(0, -_chest(m))
		f.dir = -1.0 if m.x < p.x else 1.0
	elif a.params.has("shot") or a.params.has("bow") and a.kind.id == &"snare":
		if armed(p):
			var f := _fly(ARROW, p, m, home.actors.view(p.id).first_beat(a.id), ARROW_FLY)
			f.from = _muzzle(p, m) + Vector2(0, float(q.get("low", 0.0)))
			f.goal = home.spot(m) + Vector2(0, -6)
			f.col = STEEL if a.params.has("shot") else a.beam_color
		elif q.has("out"):
			_stone(p, m, q.rel, STONE_FLY, home.spot(p) + _of_view(q.out, m.pos() - p.pos()))
		else:
			_stone(p, m, 0.0, ROCK_FLY, _muzzle(p, m))


func _fly(what: int, p: PlayerModel, m: Actor, wait: float, secs: float) -> Flight:
	var f := Flight.new()
	f.what = what
	f.by = p.id
	f.to = m
	f.cast_at = state.time
	f.t = -wait
	f.life = secs
	_flying.append(f)
	_arrives(p, m, wait + secs)
	return f


func _stone(p: PlayerModel, m: MobModel, wait: float, secs: float, from: Vector2) -> void:
	var f := home.play(&"stone", -wait, secs + FxSheet.of("chips_0_r").life)
	f.who = m
	f.by = home.actors.view(p.id)
	f.from = from
	f.fly = secs
	f.flip = m.x < p.x
	f.off = Vector2((1.0 if f.flip else -1.0) * maxf(0.0, home.half_width(m) - 3.0), -_chest(m))
	home.stone = f
	_arrives(p, m, wait + secs)


## The knife skips on to the next one, after its last landing.
func _hop(d: Dictionary) -> void:
	var p := state.player(d.player)
	var a := state.mob(d.from)
	var b := state.mob(d.mob)
	var before: float = _due.get(Vector2i(d.player, d.from), -1.0) if _due_at == state.time else -1.0
	if p == null or a == null or b == null or before < 0.0:
		return
	var f := _fly(KNIFE, p, b, before, KNIFE_HOP)
	f.from = home.spot(a) + Vector2(0, -_chest(a))
	f.goal = Vector2(0, -_chest(b))
	f.dir = -1.0 if b.x < a.x else 1.0


## Two hits show as a plain line: Twin Tap's second one, and the shot Recoil Shot fires as you hop away.
func _line_of(d: Dictionary) -> void:
	var p := state.player(d.player)
	if p == null or p.pose_at != state.time or d.kind != &"direct":
		return
	var a := p.ability(p.pose_ability)
	var m := state.mob(d.mob)
	if a == null or m == null:
		return
	var first := state.mob(int(_aim.get(p.id, -1)))
	if a.params.has("twin") and first and first != m:
		_line(home.spot(first) + Vector2(0, -6), m, a.beam_color)
	elif a.params.has("recoil") and d.label == p.main_attack().display_name:
		_line(home.spot(p) + Vector2(0, -8), m, RECOIL)


func _line(from: Vector2, to: Actor, c: Color) -> void:
	var f := Flight.new()
	f.what = BEAM
	f.to = to
	f.from = from
	f.goal = home.spot(to) + Vector2(0, -6)
	f.col = c
	f.life = LINE
	_flying.append(f)


## Where a shot leaves him, a little way out toward it (js/render.js p8Muzzle).
func _muzzle(p: PlayerModel, m: Actor) -> Vector2:
	return home.spot(p) + Vector2(0, -9) + _toward(p, m, 8)


static func _toward(p: PlayerModel, m: Actor, far: float) -> Vector2:
	return (m.pos() - p.pos()).normalized() * Vector2(far, 7)


func _chest(m: Actor) -> float:
	return FxSheet.r(home.body_height(m) * 0.5)


## A spot read off his drawing, one for each of the 8 views: where the hand is.
static func _of_view(per_view: Array, way: Vector2) -> Vector2:
	var at: Array = per_view[posmod(roundi(way.angle() / (PI / 4.0)), 8)]
	return Vector2(at[0], at[1])


# ---------- Volley ----------

func _volley(p: PlayerModel, a: AbilityDef, d: Dictionary) -> void:
	var q := move(p, a.id)
	var v := Volley.new()
	var at := Vector2(d.x, d.y) + home.world.origin
	var way := Vector2(d.x, d.y) - p.pos()
	v.ground = d.ground
	v.rocks = not armed(p)
	v.feet_y = home.spot(p).y
	v.from = home.spot(p) + _of_view(q.out if v.rocks else q.up, way)
	if v.rocks:
		v.t = -float(q.rel)
		v.life = ROCKS * ROCK_GAP + ROCK_ARC_FLY + FxSheet.of("chips_0_r").life
		for i in ROCKS:
			var an := float(i) / ROCKS * TAU + randf() * 0.9
			_spot(v, at, an, d.r * (randf_range(0.3, 0.7) if i else 0.1), i * ROCK_GAP)
			v.arc.append(randf_range(7, 11))
	else:
		v.lean = way.normalized().x * 0.35
		v.life = floorf(d.secs) + 0.1 + RAIN_STICK
		for k in range(1, int(d.secs) + 1):       # they land on the damage tick, once a second
			for i in RAIN:
				_spot(v, at, (i + randf() * 0.8) / RAIN * TAU, d.r * (randf_range(0.55, 0.85) if i % 2 else randf_range(0.1, 0.45)), k + (i % 3) * 0.05)
	_volleys.append(v)


static func _spot(v: Volley, at: Vector2, an: float, far: float, when: float) -> void:
	v.spots.append(at + Vector2(cos(an), sin(an) * 0.6) * far)
	v.when.append(when)


# ---------- Every frame ----------

func tick(dt: float) -> void:
	for i in range(_flying.size() - 1, -1, -1):
		_flying[i].t += dt
		if _flying[i].t >= _flying[i].life:
			_flying.remove_at(i)
	for i in range(_volleys.size() - 1, -1, -1):
		_volleys[i].t += dt
		if _volleys[i].t >= _volleys[i].life:
			_volleys.remove_at(i)


func busy(layer: int) -> bool:
	if layer == FxKind.LIT and not _volleys.is_empty():
		return true
	if layer & (FxKind.LIT | FxKind.OVER):
		for f in _flying:
			if f.t >= 0.0 and (f.what == BEAM) == (layer == FxKind.OVER):
				return true
	return false


func draw(on: CanvasItem, layer: int) -> void:
	if not layer & (FxKind.LIT | FxKind.OVER):
		return
	for f in _flying:
		if f.t < 0.0 or (f.what == BEAM) != (layer == FxKind.OVER):
			continue
		match f.what:
			ARROW: _draw_arrow(on, f)
			KNIFE: _draw_knife(on, f)
			BEAM: _draw_line(on, f)
	if layer == FxKind.LIT:
		for v in _volleys:
			if v.rocks:
				_draw_rocks(on, v)
			else:
				_draw_rain(on, v)


static func _bit(on: CanvasItem, x: float, y: float, c: Color) -> void:
	FxSheet.px(on, FxSheet.r(x), FxSheet.r(y), 1, 1, c)


func _draw_arrow(on: CanvasItem, f: Flight) -> void:
	var at := f.from.lerp(f.goal, f.t / f.life)
	var u := (f.goal - f.from).normalized()
	for i in range(1, 4):
		_bit(on, at.x - u.x * i, at.y - u.y * i, SHAFT)
	_bit(on, at.x, at.y, f.col)
	_bit(on, at.x - u.x * 4, at.y - u.y * 4, FEATHER)


func _draw_knife(on: CanvasItem, f: Flight) -> void:
	var p := f.t / f.life
	var at := f.from.lerp(home._drawn_at(f.to) + f.goal, p) - Vector2(0, sin(PI * p) * 2.0)
	var a := floorf(f.t / 0.03) * PI / 4.0 * f.dir       # an eighth of a turn at a time, so it stays crisp
	var u := Vector2(FxSheet.r(cos(a)), FxSheet.r(sin(a)))
	for i in range(-2, 4):
		var b := at + u * i
		_bit(on, b.x - 1, b.y, EDGE)
		_bit(on, b.x + 1, b.y, EDGE)
		_bit(on, b.x, b.y - 1, EDGE)
		_bit(on, b.x, b.y + 1, EDGE)
	for i in range(-2, 4):
		_bit(on, at.x + u.x * i, at.y + u.y * i, BLADE[i + 2])


## js/render.js line: whole pixels, corner to corner.
func _draw_line(on: CanvasItem, f: Flight) -> void:
	var at := Vector2i(FxSheet.rv(f.from))
	var to := Vector2i(FxSheet.rv(f.goal))
	var d := Vector2i(absi(to.x - at.x), -absi(to.y - at.y))
	var go := Vector2i(1 if at.x < to.x else -1, 1 if at.y < to.y else -1)
	var err := d.x + d.y
	for i in 400:
		FxSheet.px(on, at.x, at.y, 1, 1, f.col)
		if at == to:
			return
		var e := 2 * err
		if e >= d.y:
			err += d.y
			at.x += go.x
		if e <= d.x:
			err += d.x
			at.y += go.y


## Three arrows climb out of sight, then a handful comes down on every tick and sticks for a moment.
func _draw_rain(on: CanvasItem, v: Volley) -> void:
	for w in UP:
		var p := (v.t - w) / UP_FLY
		if p < 0.0 or p > 1.0:
			continue
		var a := (1.0 - p) / 0.3 if p > 0.7 else 1.0
		var x := v.from.x + v.lean * UP_HIGH * p
		var y := v.from.y - UP_HIGH * p
		_bit(on, x, y, FxSheet.see(STEEL, a))
		for i in range(1, 5):
			_bit(on, x - v.lean * i, y + i, FxSheet.see(SHAFT, a))
		_bit(on, x - v.lean * 5, y + 5, FxSheet.see(FEATHER, a))
	if v.over and v.t < v.life - 0.6:
		return
	for i in v.spots.size():
		var e := v.t - v.when[i] + RAIN_FALL
		if e < 0.0 or e > RAIN_FALL + RAIN_STICK:
			continue
		var s := v.spots[i]
		var up := maxf(0.0, 1.0 - e / RAIN_FALL) * RAIN_HIGH
		var a := 0.5 if e > RAIN_FALL + RAIN_STICK * 0.6 else 1.0
		if up > 0.0:
			_bit(on, s.x, s.y, SHADE)
			_bit(on, s.x, s.y - up, STEEL)
		for j in range(1, 4):
			_bit(on, s.x, s.y - up - j, FxSheet.see(SHAFT, a))
		_bit(on, s.x, s.y - up - 4, FxSheet.see(FEATHER, a))


## No bow: small stones, a beat apart, each cracking where it lands.
func _draw_rocks(on: CanvasItem, v: Volley) -> void:
	for i in v.spots.size():
		var e := v.t - v.when[i]
		if e < 0.0:
			continue
		var s := v.spots[i]
		if e >= ROCK_ARC_FLY:
			FxSheet.of("chips_0_r" if i % 2 else "chips_0_l").play(on, FxSheet.rv(s) - Vector2(0, 1), e - ROCK_ARC_FLY)
			continue
		var p := e / ROCK_ARC_FLY
		var x := FxSheet.r(lerpf(v.from.x, s.x, p))
		var y := FxSheet.r(lerpf(v.from.y, s.y, p) - sin(PI * p) * v.arc[i])
		FxSheet.px(on, x, FxSheet.r(lerpf(v.feet_y, s.y, p)), 2, 1, SHADE)
		FxSheet.px(on, x - 1, y - 1, 3, 3, ROCK_EDGE)
		FxSheet.px(on, x, y, 1, 1, ROCK)
