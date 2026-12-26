class_name GroundLooks
extends SpellLook
## What spells leave on the ground (js/render.js gAll, tAll; js/anim.js iceDraw, holyDraw, moteDraw): the dotted ring of a circle,
## the Shaman's totem, traps, Consecrate's holy ground and Frost Nova's ice. Each appears when his drawn move lets it out; the
## rules had it there from the press. The Wizard's fire is in fire_wall.gd. Also the pet that stands until Detonate's hand opens.

const SQUASH := 0.6                # circles lie flat: this much of their width deep
const BLINKS := 3.0                # a circle blinks in its last seconds
const HOLY_OPEN := 0.4
const MOTES_AT := 0.25             # Consecrate's motes rise this long after the light starts to run
const MOTES := 0.75
const CROSS_A := [0.4, 0.45, 0.55]
const CROSS_L: Array[int] = [8, 10, 13]
const RAYS: Array[Vector2] = [Vector2(1, 1), Vector2(1, -1), Vector2(-1, 1), Vector2(-1, -1)]
const HOLY_LIGHT := Color("#fff3c4")
const HOLY := Color("#ffd27a")
const ICE: Array[Color] = [Color("#12202f"), Color("#4f86c6"), Color("#9fd4f5"), Color("#eefaff")]
const ICE_LASTS := 0.9
const DARK := Color("#0b0a0f")
const WOOD := Color("#6e4a2a")
const VENOM: Array[Color] = [Color("#9be37a"), Color("#7a9a3a")]
const SPIKE := Color("#8d8692")
const PLATE := Color("#4a3b33")
const SNAP := Color("#cfc8b2")
const LAID := 16                   # specks as a circle is laid
const LONG_AGO := 99.0


## One circle or trap, from the rules' own record of it.
class Laid:
	extends RefCounted
	var g: Dictionary              # GameState.grounds' own entry: g.t is the seconds it has left
	var at := Vector2.ZERO         # ground px
	var r := 0.0
	var col := Color.WHITE
	var kind: StringName           # &"ring", &"holy", &"fire", &"trap"
	var totem := false
	var age := 0.0                 # below 0: his move hasn't let it out yet
	var p := 0.0                   # hit_size
	var step := 0                  # look_step
	var by: PlayerModel
	var from := Vector2.INF        # Consecrate: where the mace touches, from the middle; INF = not looked up yet
	var showed := false
	var seen := 0


class Ice:
	extends RefCounted
	var at := Vector2.ZERO
	var r := 0.0
	var p := 0.0
	var t := 0.0
	var by: PlayerModel
	var col := Color.WHITE


var _laid := {}                    # ground id -> Laid
var _ice: Array[Ice] = []
var _fire := FireWall.new()
var _round := 0
var _pet: SortBit                  # the pet that has gone off, until his hand opens
var _pet_pic: Texture2D
var _pet_shade: Texture2D
var _pet_off: Array[Vector2] = [Vector2.ZERO, Vector2.ZERO]
var _pet_left := 0.0


func new_area() -> void:
	_laid.clear()
	_ice.clear()
	_fire.new_area()
	if _pet:
		_pet.queue_free()
		_pet = null
	_pet_left = 0.0


# ---------- How big it looks ----------

## js/anim.js hitSize: 0 = its plain hit at the level you learn it, 1 = its plain hit at the top level. dmg: this one's.
static func hit_size(a: AbilityDef, dmg: float) -> float:
	var lo := Rules.ab_val(a, &"damage", a.level)
	var hi := Rules.ab_val(a, &"damage", int(LEVELS))
	return clampf((dmg - lo) / (hi - lo), 0.0, 1.0) if hi > lo else 0.0


## js/anim.js lookStep: 0 just learned, 1 on the way, 2 the top.
static func look_step(p: float) -> int:
	return 0 if p < 0.4 else 1 if p < 0.85 else 2


# ---------- What happened ----------

func heard(kind: StringName, d: Dictionary) -> void:
	match kind:
		&"cast":
			var p := state.player(d.player)
			var a := p.ability(d.ability)
			if a and a.id == &"nova":
				var f := Ice.new()
				f.by = p
				f.at = home.spot(p)
				f.r = a.radius
				f.p = hit_size(a, Rules.ab_val(a, &"damage", p.lvl) * Rules.power(p, a))
				f.t = -float(move(p, a.id).get("fx", 0.0))
				f.col = a.color
				_ice.append(f)
		&"ground_on":
			for g in state.grounds:
				if g.id == d.ground:
					_lay(g, 0.0)
		&"ground_off":
			var l: Laid = _laid.get(d.ground)
			if l and d.why == &"sprung":
				home.specks.burst(l.at + Vector2(0, -2), SNAP, 10, true)
			_laid.erase(d.ground)
		&"wrath":                                  # Divine Wrath: the aura ends in a blast
			home.specks.burst(home._drawn_at(state.player(d.player)) + Vector2(0, -6), HOLY, 22, true)
		&"detonated":
			_keep_pet(d)


## age: seconds since it was laid.
func _lay(g: Dictionary, age: float) -> Laid:
	var p := state.player(g.by)
	var a := p.ability(g.ability) if p else null
	if a == null:
		return null
	var l := Laid.new()
	l.g = g
	l.by = p
	l.at = Vector2(g.x, g.y) + home.world.origin
	l.r = g.r
	l.col = a.color
	l.totem = a.params.has("totem")
	l.kind = &"trap" if g.shape == &"trap" else &"holy" if a.id == &"consec" else &"fire" if a.id == &"fwall" else &"ring"
	l.age = age - float(move(p, a.id).get("fx", 0.0))
	l.showed = age > 0.0
	if l.kind in [&"holy", &"fire"]:
		l.p = hit_size(a, g.dmg)
		l.step = look_step(l.p)
	if l.kind == &"fire":
		var way := Vector2(g.x, g.y) - p.pos()
		_fire.light(g.id, l.at, l.r, way.angle() if way != Vector2.ZERO else Vector2(p.dir, 0).angle(), l.p)
	_laid[g.id] = l
	return l


## The rules take the pet away at once; its picture stands there until the blast shows (js/anim.js moveHold 'linger').
func _keep_pet(d: Dictionary) -> void:
	var v: ActorView = home.actors.view(d.pet)
	var wait := float(move(state.player(d.player), &"detonate").get("fx", 0.0))
	if v == null or wait <= 0.0:
		return
	if _pet == null:
		_pet = SortBit.new()
		_pet.picture = _draw_pet
		home.world.sorted.add_child(_pet)
	_pet_pic = v._body.texture
	_pet_shade = v._shadow.texture if v._shadow.visible else null
	_pet_off = [v._body.position + v._body.offset, v._shadow.position + v._shadow.offset]
	_pet_left = wait
	_pet.look = -1
	_pet.place(v.position, v.position.y, 0)


func _draw_pet(on: SortBit) -> void:
	if _pet_shade:
		on.draw_texture(_pet_shade, _pet_off[1])
	on.draw_texture(_pet_pic, _pet_off[0])


# ---------- Every frame ----------

func tick(dt: float) -> void:
	if _pet_left > 0.0:
		_pet_left -= dt
		if _pet_left <= 0.0:
			_pet.visible = false
	for i in range(_ice.size() - 1, -1, -1):
		var f := _ice[i]
		var was := f.t
		f.t += dt
		if was < 0.0 and f.t >= 0.0:
			home.specks.burst(f.at + Vector2(0, -6), f.col, 14)
		if f.t > ICE_LASTS:
			_ice.remove_at(i)
	_round += 1
	for g in state.grounds:
		var l: Laid = _laid.get(g.id)
		if l == null:                              # there before we were listening
			l = _lay(g, LONG_AGO)
			if l == null:
				continue
		l.seen = _round
		l.age += dt
		if l.kind == &"holy" and l.from == Vector2.INF:
			var v: ActorView = home.actors.view(l.by.id)
			var q: Array = move(l.by, g.ability).get("at", [])
			l.from = Vector2(q[SpriteSet.ORDER.find(v.view_dir())][0], q[SpriteSet.ORDER.find(v.view_dir())][1]) if v and not q.is_empty() else Vector2.ZERO
		if not l.showed and l.age >= 0.0:
			l.showed = true
			if l.kind == &"ring":
				home.specks.burst(l.at, l.col, LAID, true)
	for id: int in _laid.keys() if _laid.size() > state.grounds.size() else []:
		if _laid[id].seen != _round:
			_laid.erase(id)
	_fire.tick(home, _laid)


func busy(layer: int) -> bool:
	match layer:
		FxKind.FLOOR:
			return not _laid.is_empty() or not _ice.is_empty()
		FxKind.OVER:
			return not _ice.is_empty()
		FxKind.LIT:
			for id: int in _laid:
				var l: Laid = _laid[id]
				if l.kind == &"holy" and l.step > 1 and l.age > MOTES_AT and l.age < MOTES_AT + MOTES:
					return true
	return false


func draw(on: CanvasItem, layer: int) -> void:
	match layer:
		FxKind.FLOOR:
			_draw_floor(on)
		FxKind.OVER:
			for f in _ice:
				_draw_ice(on, f, false)
		FxKind.LIT:
			for id: int in _laid:
				var l: Laid = _laid[id]
				if l.kind == &"holy" and l.step > 1:
					_draw_motes(on, l)


func lights(on: DarkLights) -> void:
	_fire.lights(on, home.time, _laid)


func _draw_floor(on: CanvasItem) -> void:
	for id: int in _laid:
		var l: Laid = _laid[id]
		if l.age < 0.0 or l.kind == &"trap" or not home.view.grow(l.r).has_point(l.at):
			continue
		if l.kind == &"fire":
			_fire.draw_ground(on, id, l, home.time)
		elif l.g.t < BLINKS and int(home.time * 6.0) % 2:
			pass
		elif l.kind == &"holy":
			_draw_holy(on, l)
		else:
			_ring(on, l.at, l.r, 48, true, l.col)
	for f in _ice:
		_draw_ice(on, f, true)
	for id: int in _laid:
		var l: Laid = _laid[id]
		if l.totem and l.age >= 0.0:
			_draw_totem(on, FxSheet.rv(l.at))
	for id: int in _laid:
		var l: Laid = _laid[id]
		if l.kind == &"trap" and home.view.has_point(l.at):
			_draw_trap(on, FxSheet.rv(l.at))


## n dots round a flat circle. gaps: every fourth is missing, and the gaps creep round.
func _ring(on: CanvasItem, at: Vector2, r: float, n: int, gaps: bool, c: Color) -> void:
	var turn := int(home.time * 4.0)
	for i in n:
		if gaps and (i + turn) % 4 == 0:
			continue
		var a := i * TAU / n
		FxSheet.px(on, FxSheet.r(at.x + cos(a) * r), FxSheet.r(at.y + sin(a) * r * SQUASH), 1, 1, c)


func _draw_totem(on: CanvasItem, at: Vector2) -> void:
	FxSheet.px(on, at.x - 2, at.y - 9, 4, 10, DARK)
	FxSheet.px(on, at.x - 1, at.y - 8, 2, 8, WOOD)
	FxSheet.px(on, at.x - 1, at.y - 9, 2, 2, VENOM[int(home.time * 3.0) % 2])


func _draw_trap(on: CanvasItem, at: Vector2) -> void:
	for i in range(-3, 4, 2):
		FxSheet.px(on, at.x + i, at.y - 1 - (0 if (i + 3) % 4 else 1), 1, 2, SPIKE)
	FxSheet.px(on, at.x - 4, at.y + 1, 9, 1, PLATE)


# ---------- Consecrate ----------

## The ring opens outward from where his mace touched, with the sun cross lying in it. One ring when learned; a fainter one
## behind it and a bigger cross on the way; two, rays and motes at the top.
func _draw_holy(on: CanvasItem, l: Laid) -> void:
	var k := minf(1.0, l.age / HOLY_OPEN)
	var s := 1.0 - (1.0 - k) * (1.0 - k)
	var n := l.step
	if k < 1.0:                                    # light running outward, the fainter rings behind it
		var at := l.at + l.from * (1.0 - s)
		_ring(on, at, l.r * s, 64, false, HOLY_LIGHT if n else FxSheet.see(l.col, 0.85))
		if n and s > 0.3:
			_ring(on, at, l.r * (s - 0.2), 48, false, FxSheet.see(l.col, 0.6))
		if n > 1 and s > 0.55:
			_ring(on, at, l.r * (s - 0.45), 32, false, FxSheet.see(l.col, 0.3))
	else:
		_ring(on, l.at, l.r, 48, true, FxSheet.see(l.col, 1.0 if n else 0.8))
	if l.age <= HOLY_OPEN * 0.6:
		return
	var c := FxSheet.see(HOLY, minf(1.0, (l.age - HOLY_OPEN * 0.6) / 0.5) * float(CROSS_A[n]))
	var x := FxSheet.r(l.at.x)
	var y := FxSheet.r(l.at.y)
	var far := CROSS_L[n]
	var tall := int(FxSheet.r(far * SQUASH))
	var w := 1 if n else 0
	for i in range(-far, far + 1):                 # its arms flare at the ends
		var f := 1 if absi(i) > far - 2 else 0
		FxSheet.px(on, x + i, y - f, 1, 1 + w + 2 * f, c)
	for j in range(-tall, tall + w + 1):
		if j < 0 or j > w:
			var f := 1 if j == -tall or j == tall + w else 0
			FxSheet.px(on, x - f, y + j, 1 + w + 2 * f, 1, c)
	if n > 1:
		for q in RAYS:
			for i in range(5, 9):
				FxSheet.px(on, x + q.x * i + (w if q.x > 0.0 else 0), y + FxSheet.r(q.y * i * SQUASH) + (w if q.y > 0.0 else 0), 1, 1, c)


## Motes of light rising off the edge.
func _draw_motes(on: CanvasItem, l: Laid) -> void:
	var now := l.age - MOTES_AT
	if now < 0.0 or now > MOTES:
		return
	var n := int(FxSheet.r(5.0 + 7.0 * l.p))
	for i in n:
		var t := now - (i * 5 % 4) * 0.07
		if t < 0.0 or t > 0.5:
			continue
		var a := (i + 0.35) / n * TAU
		var h := 2 if t < 0.3 else 1
		FxSheet.px(on, FxSheet.r(l.at.x + cos(a) * l.r), FxSheet.r(l.at.y + sin(a) * l.r * SQUASH - t * (12.0 + 8.0 * l.p)) - h, 1, h, HOLY_LIGHT if t < 0.22 else HOLY)


# ---------- Frost Nova ----------

## Snow puffs outward and shards of ice come out of the ground round him, the inner ring first, stand a moment, then sink. More
## and taller the harder it hits. back: the half behind him, under everyone; the near half goes over them.
func _draw_ice(on: CanvasItem, f: Ice, back: bool) -> void:
	if f.t < 0.0:
		return
	_shards(on, f, back, 0.5, int(FxSheet.r(4.0 + 3.0 * f.p)), 1.0 + 2.4 * f.p, 0.0, 0.2, 0)
	_shards(on, f, back, 0.92, int(FxSheet.r(9.0 + 4.0 * f.p)), 1.6 + 3.8 * f.p, 0.07, 0.5, 3)
	if f.t >= 0.75:
		return
	var g := minf(1.0, f.t / 0.5)                  # the snow: quick out of the staff, slow and falling at the end
	var out := 1.0 - (1.0 - g) * (1.0 - g)
	var arc := sin(PI * minf(1.0, f.t / 0.7))
	for i in int(FxSheet.r(22.0 + 14.0 * f.p)):
		if f.t > 0.45 + (i % 7) * 0.045:
			continue
		var a := i * 2.4
		var rr := f.r * (0.25 + (i * 5 % 8) / 8.0 * 0.75) * out
		var y := f.at.y + sin(a) * rr * 0.62
		if back == (y < f.at.y):
			FxSheet.px(on, FxSheet.r(f.at.x + cos(a) * rr), FxSheet.r(y - arc * (3 + i % 4)), 1, 1, ICE[3 if i % 3 else 2])


## One ring of n shards: far = its share of the spell's reach, high = px, late = seconds after the first ring.
func _shards(on: CanvasItem, f: Ice, back: bool, far: float, n: int, high: float, late: float, turn: float, mix: int) -> void:
	var stay := 0.28 + 0.2 * f.p
	for i in n:
		var a := (i + turn) / n * TAU
		var j := (i * 7 + mix) % 5
		var rr := f.r * far * (0.94 + j * 0.03)
		var x := FxSheet.r(f.at.x + cos(a) * rr)
		var y := FxSheet.r(f.at.y + sin(a) * rr * 0.62)
		var t := f.t - late - j * 0.008
		if back != (y < f.at.y) or t < 0.0:
			continue
		var h := int(FxSheet.r((high + (j % 3) * (0.7 + 0.5 * f.p)) * minf(1.0, t / 0.07) * (1.0 - clampf((t - stay) / 0.26, 0.0, 1.0))))
		if h < 1:
			continue
		var tilt := 1 if cos(a) > 0.35 else -1 if cos(a) < -0.35 else 0      # they lean outward, away from him
		for k in h + 1:
			var w := 0 if h < 4 or k > h * 0.66 else 1
			var xx := x + FxSheet.r(tilt * k / 4.0)
			var yy := y - k
			FxSheet.px(on, xx - w - 1, yy, w * 2 + 3, 1, ICE[0])
			if k == h:
				FxSheet.px(on, xx, yy - 1, 1, 1, ICE[0])
			FxSheet.px(on, xx - w, yy, w * 2 + 1, 1, ICE[2 if k == h or w else 1])
			if k == h or w:
				FxSheet.px(on, xx - w, yy, 1, 1, ICE[3])
			if w:
				FxSheet.px(on, xx + w, yy, 1, 1, ICE[1])
