class_name SpellBolts
extends SpellLook
## Spells that fly (js/anim.js spellBolt, boltDraw): the bolt leaves the head of the staff as he lets go, follows its target and
## always lands; the sparks and your number wait for it. Bigger with the spell's mana cost; a crit flies one size up, with a
## white tail and a full star where it lands. The damage itself is done the moment you cast, as before.

const SPEED := 300.0
const FLY := [0.07, 0.32]          # seconds, shortest and longest
const LAND := 0.22
const CORE: Array[int] = [1, 1, 2]
const GLOWS := [3.0, 4.0, 6.0]
const TAIL: Array[int] = [3, 4, 6]
const LIGHT := [10.0, 14.0, 20.0]


class Bolt:
	extends RefCounted
	var by: PlayerModel
	var to: Actor
	var cast_at := 0.0             # game time of the cast: the hit it belongs to comes on the same tick
	var col := Color.WHITE
	var size := 0.0
	var crit := false
	var taps := false              # a life tap: its heal waits too
	var t := 0.0                   # below 0: still in his hand
	var flies := 0.0               # 0 until it leaves
	var from := Vector2.ZERO
	var landed := false


var _bolts: Array[Bolt] = []


func new_area() -> void:
	_bolts.clear()


func heard(kind: StringName, d: Dictionary) -> void:
	match kind:
		&"cast":
			var p := state.player(d.player)
			var a := p.ability(d.ability)
			var m := state.mob(int(d.target))
			if a and m and is_bolt(a):
				var b := Bolt.new()
				b.by = p
				b.to = m
				b.cast_at = state.time
				b.col = a.beam_color
				b.size = size(p, a)
				b.taps = a.kind.id == &"lifetap"
				b.t = -release(p, a)
				_bolts.append(b)
		&"miss":                                 # resisted: nothing flies
			var b := _just_cast(d)
			if b:
				_bolts.erase(b)
		&"hit":
			var b := _just_cast(d)
			if b and d.crit:
				b.crit = true


## The bolt this event belongs to: cast this same tick, by him, at it.
func _just_cast(d: Dictionary) -> Bolt:
	for b in _bolts:
		if b.cast_at == state.time and b.flies == 0.0 and b.by.id == d.get("player", -1) and (not d.has("mob") or b.to.id == d.mob):
			return b
	return null


func number_wait(kind: StringName, d: Dictionary) -> float:
	if kind == &"miss" or kind == &"hit" and d.kind == &"dot":
		return -1.0
	var b := _just_cast(d)
	if b == null or kind == &"healed" and not b.taps:
		return -1.0
	return -b.t + _flight(home._drawn_at(b.by) + Vector2(0, -12), middle(b.to))


static func _flight(a: Vector2, z: Vector2) -> float:
	return clampf(a.distance_to(z) / SPEED, FLY[0], FLY[1])


func tick(dt: float) -> void:
	for b in _bolts.duplicate():
		b.t += dt
		if b.flies == 0.0:
			if b.t < 0.0:
				continue
			var v: ActorView = home.actors.view(b.by.id)
			b.from = v.tip() if v else home.spot(b.by) + Vector2(0, -10)
			b.flies = _flight(b.from, middle(b.to))
			b.t = 0.0
		if not b.landed and b.t >= b.flies:
			b.landed = true
			home.specks.burst(home._drawn_at(b.to) + Vector2(0, -6), b.col, 6)
		if b.t >= b.flies + LAND:
			_bolts.erase(b)


func _at(b: Bolt, t: float) -> Vector2:
	return b.from.lerp(middle(b.to), clampf(t / b.flies, 0.0, 1.0))


func busy(layer: int) -> bool:
	if layer & (FxKind.GLOW | FxKind.LIT):
		for b in _bolts:
			if b.flies > 0.0:
				return true
	return false


func draw(on: CanvasItem, layer: int) -> void:
	for b in _bolts:
		if b.flies > 0.0:
			_draw_bolt(on, layer, b)


func _draw_bolt(on: CanvasItem, layer: int, b: Bolt) -> void:
	var c := 1 if b.crit else 0
	var tier := mini(2, int(b.size) + c)
	var big := 1 if b.crit and b.size >= 2.0 else 0
	var r := roundi(GLOWS[tier] if b.crit else at_size(GLOWS, b.size)) + c * 2
	if not b.landed:
		var at := _at(b, b.t)
		if layer == FxKind.GLOW:
			glow(on, at, r, b.col, 1.0 if b.crit else 0.75)
			return
		var n := TAIL[tier] + c * 2
		for i in range(n, 0, -1):               # a fading tail
			dot(on, _at(b, b.t - i * 0.012), 2 if i <= 1 + c and tier == 2 else 1, FxSheet.see(b.col, 0.85 * (1.0 - i / (n + 1.0))))
		if b.crit:
			dot(on, _at(b, b.t - 0.012), 1, FxSheet.see(WHITE_HOT, 0.8))
		dot(on, at, CORE[tier] + 2 + big, b.col)
		dot(on, at, CORE[tier] + big, WHITE_HOT)
		return
	# It lands: a flash, and a small star of the spell's colour opening out.
	var e := (b.t - b.flies) / LAND
	if e >= 1.0:
		return
	var at := middle(b.to)
	if layer == FxKind.GLOW:
		glow(on, at, r + 1, b.col, (1.0 if b.crit else 0.8) * (1.0 - e))
		return
	var out := 1.0 + e * (2.0 + tier * 1.5 + c)
	for i in range(0, 8, 2 if tier == 0 else 1):
		dot(on, at + Vector2(cos(i / 8.0 * TAU), sin(i / 8.0 * TAU) * 0.8) * out, 1, FxSheet.see(b.col, 1.0 - e))
	if e < 0.4 + c * 0.2:
		dot(on, at, (2 if tier else 1) + c, FxSheet.see(WHITE_HOT, 1.0 - e / (0.4 + c * 0.2)))


func lights(on: DarkLights) -> void:
	for b in _bolts:
		if b.flies > 0.0 and b.t <= b.flies + 0.08:
			on.add(_at(b, b.t), at_size(LIGHT, b.size) + (6.0 if b.crit else 0.0), 0, 0)
