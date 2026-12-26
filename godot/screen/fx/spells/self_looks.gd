class_name SelfLooks
extends SpellLook
## What stays round a player or his pet (js/anim.js selfDraw, bubbleDraw, boneRing, petFire, emberDraw, linkDraw, bloodDrawn,
## js/render.js buffLook): Mana Shield's bubble, Bone Shield's bones, Divine Aura's ring and halo, Barkskin's glint, Burnout,
## Elemental Link, Blink, Grave Shroud, Blood Draw. Small when just learned, growing in two steps to the level cap.
## The half behind him is drawn on the FLOOR, under everyone.

const LONG_AGO := 99.0             # his move let the effect out well before now
const FLARE := 0.18                # the bubble lights up this long after a hit
const BUBBLE := 12
const BLUE := Color("#7dbbff")
const PALE := Color("#e8f8ff")
const SHINE: Array[Vector2] = [Vector2(-7, -6), Vector2(-6, -7), Vector2(-5, -8), Vector2(-8, -4)]
const BARK := Color("#a07850")
const GOLD := Color("#ffd27a")
const BRONZE := Color("#c98f3a")
const BRIGHT := Color("#fff3c4")
const EDGE := Color("#a8702c")
const AURA := [[8.0, 10.0, 16], [10.0, 12.0, 48], [14.0, 17.0, 70]]      # by step: half width, half height, dots
const INK := Color("#0b0a0f")
const BONE_FAR := Color("#a89f88")
const BONE := Color("#d8d0b8")
const BONE_LIT := Color("#f6f0dc")
const FIRE: Array[Color] = [Color("#fff0b8"), Color("#ffb347"), Color("#ff7a2a"), Color("#b8401a")]
const FLICKER: Array[int] = [0, 1, 0, 2, 1]
const GRAVE: Array[Color] = [Color("#8fa384"), Color("#6c7a66"), Color("#4b5449")]
const WISP := Color("#a8bc9c")
const BLOOD: Array[Color] = [Color("#c0202c"), Color("#96141f"), Color("#640b16")]
const BLINK_TINT: Array[Color] = [Color("#1e345c"), Color("#6ea8e2"), Color("#f0faff")]
const LIFE := {&"blink": 0.3, &"shroud": 0.5, &"chip": 0.35, &"ember": 0.85, &"link": 0.95}
const LAYER := {&"blink": FxKind.LIT, &"shroud": FxKind.FLOOR | FxKind.OVER, &"chip": FxKind.OVER, &"ember": FxKind.LIT,
	&"link": FxKind.LIT, &"blood": FxKind.LIT}


## One that plays once and is over.
class Play:
	extends RefCounted
	var id: StringName
	var by: PlayerModel
	var t := 0.0                   # below 0: his move hasn't let it out yet
	var life := 0.0
	var step := 0                  # 0, 1, 2: how grown it is
	var at := Vector2.ZERO         # ground px
	var to := Vector2.ZERO         # Blink: where he went
	var angle := 0.0               # the broken bone's place in the ring
	var pet: PetModel
	var cast_at := 0.0             # Blood Draw: its hits come on this same tick
	var hits := PackedVector2Array()
	var big := 0.0                 # Blood Draw: 0-1, how hard it hits (hitSize)
	var land := 0.0
	var view := 0                  # the way he is drawn, SpriteSet.ORDER


var _plays: Array[Play] = []
var _moves := {}                   # player id -> [his last ability, seconds since]
var _flares := {}                  # player id -> seconds his bubble still flares
var _layers := 0                   # what has something to draw this frame
var _figures: Array[Phantasm.Figure] = []   # Blink's shapes, kept and shown again
static var _rings := {}            # radius -> the pixels of a true circle, each once: [x, y, angle]


func new_area() -> void:
	_plays.clear()
	_moves.clear()
	_flares.clear()
	_layers = 0
	for f in _figures:
		f.visible = false


# ---------- What happened ----------

func heard(kind: StringName, d: Dictionary) -> void:
	match kind:
		&"cast":
			_cast(state.player(d.player), d.ability)
		&"blinked":
			if d.ability == &"blink" and d.from.distance_to(d.to) >= 6.0:     # a wall right in front: he went nowhere
				var f := _play(&"blink", state.player(d.player), &"blink")
				f.at = d.from + home.world.origin
				f.to = d.to + home.world.origin
				var v: ActorView = home.actors.view(d.player)
				f.view = SpriteSet.ORDER.find(v.view_dir()) if v else 0
		&"soaked":
			if d.by == &"mshield":
				_flares[d.player] = FLARE
			elif d.by == &"bones":                     # one is used up: it breaks where it was
				var p := state.player(d.player)
				var f := _play(&"chip", p, &"bones")
				f.angle = _bone_angle(p.soak.n)
				f.at = home._drawn_at(p) + Vector2(cos(f.angle) * 11.0, sin(f.angle) * 4.0 - 7.0)
		&"hit":
			var f := _blood_now(d)
			if f and d.kind == &"direct" and f.hits.size() < 8:
				f.hits.append(FxSheet.rv(home.spot(state.mob(d.mob))))
		&"died":
			_plays = _plays.filter(func(f: Play) -> bool: return f.by.id != d.player)
			_moves.erase(d.player)
			_flares.erase(d.player)


func _cast(p: PlayerModel, ability: StringName) -> void:
	_moves[p.id] = [ability, 0.0]
	match ability:
		&"shroud":
			_play(&"shroud", p, ability, _wait(p, ability)).at = home.spot(p)
		&"burnout", &"elink":
			var q := Pets.main(p)
			if q:
				var f := _play(&"ember" if ability == &"burnout" else &"link", p, ability, _wait(p, ability))
				f.step = grow_step(p, ability)
				f.pet = q
				f.at = home.spot(q)
		&"bdraw":
			var f := _play(&"blood", p, ability)
			f.land = move(p, ability).land
			f.life = f.land + 0.3
			f.cast_at = state.time
			f.big = _hit_size(p, p.ability(ability))


func _play(id: StringName, p: PlayerModel, ability: StringName, wait := 0.0) -> Play:
	var f := Play.new()
	f.id = id
	f.by = p
	f.t = -wait
	f.life = LIFE.get(id, 0.0)
	f.step = _self_step(p, ability)
	_plays.append(f)
	return f


func _wait(p: PlayerModel, ability: StringName) -> float:
	return float(move(p, ability).get("fx", 0.0))


## The Blood Draw this event belongs to: cast this same tick, by him.
func _blood_now(d: Dictionary) -> Play:
	for f in _plays:
		if f.id == &"blood" and f.cast_at == state.time and f.by.id == d.get("player", -1):
			return f
	return null


## His heal shows as the blood reaches him.
func number_wait(kind: StringName, d: Dictionary) -> float:
	if kind != &"healed":
		return -1.0
	var f := _blood_now(d)
	return f.land if f and not f.hits.is_empty() and d.get("label", "") == f.by.ability(&"bdraw").display_name else -1.0


## js/anim.js selfStep: 0, 1 or 2; the last only at the level cap (grow_step's steps are even).
static func _self_step(p: PlayerModel, ability: StringName) -> int:
	var a := p.ability(ability)
	var lo := a.level if a else 1
	var q := (p.lvl - lo) / maxf(1.0, LEVELS - lo)
	return 2 if q >= 1.0 else 1 if q >= 0.4 else 0


## js/anim.js hitSize: 0 = its plain hit when learned, 1 = its plain hit at the level cap; good gear shows too.
static func _hit_size(p: PlayerModel, a: AbilityDef) -> float:
	var lo := Rules.ab_val(a, &"damage", a.level)
	var hi := Rules.ab_val(a, &"damage", int(LEVELS))
	return clampf((Rules.ab_val(a, &"damage", p.lvl) * Rules.power(p, a) - lo) / (hi - lo), 0.0, 1.0) if hi > lo else 0.0


## js/anim.js selfSince: seconds since his move let this effect out, below 0 while he is still winding up.
func _since(p: PlayerModel, ability: StringName) -> float:
	var m: Array = _moves.get(p.id, [])
	return m[1] - _wait(p, ability) if m and m[0] == ability else LONG_AGO


# ---------- Every frame ----------

func tick(dt: float) -> void:
	_layers = 0
	for m: Array in _moves.values():
		m[1] += dt
	for id: int in _flares:
		_flares[id] -= dt
	var i := 0
	while i < _plays.size():
		var f := _plays[i]
		f.t += dt
		if f.t >= f.life or f.id == &"blood" and f.hits.is_empty() and f.cast_at != state.time:
			_plays.remove_at(i)
			continue
		if f.pet and f.by.pets.has(f.pet):              # one that is gone: it plays out where it was
			f.at = home._drawn_at(f.pet)
		if f.t >= 0.0:
			_layers |= LAYER[f.id]
		i += 1
	for id: int in state.players:
		var p: PlayerModel = state.players[id]
		if p.dead:
			continue
		if _bones(p) > 0 or _burns(p):
			_layers |= FxKind.FLOOR | FxKind.OVER
		elif p.buff(&"mshield") > 0.0 or p.buff(&"aura") > 0.0 or p.buff(&"bark") > 0.0:
			_layers |= FxKind.OVER
	_blinks()


func busy(layer: int) -> bool:
	return _layers & layer != 0


func draw(on: CanvasItem, layer: int) -> void:
	if layer != FxKind.LIT:
		for id: int in state.players:
			var p: PlayerModel = state.players[id]
			if not p.dead:
				_draw_kept(on, p, layer == FxKind.FLOOR)
	for f in _plays:
		if f.t < 0.0 or not LAYER[f.id] & layer:
			continue
		match f.id:
			&"blink": _draw_way(on, f)
			&"shroud": _draw_shroud(on, f, layer == FxKind.FLOOR)
			&"chip": _draw_chip(on, f)
			&"ember": _draw_ember(on, f)
			&"link": _draw_link(on, f)
			&"blood": _draw_blood(on, f)


## Everything that stays for as long as its spell does. back: the half behind him.
func _draw_kept(on: CanvasItem, p: PlayerModel, back: bool) -> void:
	if _burns(p):
		for q: PetModel in p.pets:
			if q.look != &"blade":                      # a sword in the air has no feet
				_draw_pet_fire(on, p, q, back)
	var at := home._drawn_at(p)
	if not home.view.has_point(at):
		return
	if not back and p.buff(&"bark") > 0.0 and int(home.time * 4.0) % 4 == 0:
		var a := FxSheet.rv(at)
		FxSheet.px(on, a.x - 6, a.y - 10, 1, 1, BARK)
		FxSheet.px(on, a.x + 6, a.y - 6, 1, 1, BARK)
	if not back and p.buff(&"aura") > 0.0:
		_draw_aura(on, p, at)
	if _bones(p) > 0:
		_draw_bones(on, p, FxSheet.rv(at), back)
	if not back and p.buff(&"mshield") > 0.0:
		_draw_bubble(on, p, FxSheet.rv(at))


# ---------- Mana Shield ----------

static func _ring(r: int) -> PackedVector3Array:
	if not _rings.has(r):
		var seen := {}
		var out := PackedVector3Array()
		for a in r + 1:
			var b := int(FxSheet.r(sqrt(r * r - a * a)))
			if b < a:
				break
			for q: Vector2i in [Vector2i(a, b), Vector2i(b, a)]:
				for sx: int in [-1, 1]:
					for sy: int in [-1, 1]:
						var c := Vector2i(q.x * sx, q.y * sy)
						if not seen.has(c):
							seen[c] = true
							out.append(Vector3(c.x, c.y, atan2(c.y, c.x)))
		_rings[r] = out
	return _rings[r]


## A round bubble, closed from the ground up; more lines, a fill and a shine as he grows. It flares when it takes a hit.
func _draw_bubble(on: CanvasItem, p: PlayerModel, feet_at: Vector2) -> void:
	var t := _since(p, &"mshield")
	if t < 0.0:
		return
	var st := _self_step(p, &"mshield")
	var at := feet_at - Vector2(0, 8)
	var up := minf(1.0, t / 0.25)
	var hit: bool = _flares.get(p.id, 0.0) > 0.0
	if st > 0 and up == 1.0:
		var fill := FxSheet.see(BLUE, (0.17 if st > 1 else 0.08) + (0.12 if hit else 0.0))
		for b in range(1 - BUBBLE, BUBBLE):
			var w := FxSheet.r(sqrt(BUBBLE * BUBBLE - b * b)) - 1.0
			if w > 0.0:
				FxSheet.px(on, at.x - w, at.y + b, w * 2.0 + 1.0, 1, fill)
	_draw_rim(on, at, BUBBLE, up, hit, 1.0 if t < 0.35 or hit else 0.85 if st else 0.7)
	if st > 0:
		_draw_rim(on, at, BUBBLE - 1, up, hit, 0.65 if st > 1 else 0.3)
	if st > 1:
		_draw_rim(on, at, BUBBLE - 2, up, hit, 0.28)
		if up == 1.0:
			for q in SHINE:
				FxSheet.px(on, at.x + q.x, at.y + q.y, 1, 1, FxSheet.see(PALE, 0.7))


func _draw_rim(on: CanvasItem, at: Vector2, r: int, up: float, hit: bool, a: float) -> void:
	var plain := FxSheet.see(BLUE, a)
	var lit := FxSheet.see(PALE, a)
	for q in _ring(r):
		if (r - q.y) / (2.0 * r) <= up:
			FxSheet.px(on, at.x + q.x, at.y + q.y, 1, 1, lit if hit or cos(q.z - home.time * 1.4) > 0.94 else plain)


# ---------- Bone Shield ----------

## How many bones are left round him.
static func _bones(p: PlayerModel) -> int:
	return mini(3, p.soak.n) if not p.soak.is_empty() and p.soak.buff == &"bones" and p.buff(&"bones") > 0.0 else 0


func _bone_angle(i: int) -> float:
	return i * 2.094 + 0.5 + home.time * 2.2


## One slanted bone for each hit it still takes, going round him; a used one leaves its gap.
func _draw_bones(on: CanvasItem, p: PlayerModel, at: Vector2, back: bool) -> void:
	var t := _since(p, &"bones")
	if t < 0.0:
		return
	var up := minf(1.0, t / 0.16)
	var n := 3 + _self_step(p, &"bones")
	for i in _bones(p):
		var a := _bone_angle(i)
		if back != (sin(a) < 0.0):
			continue
		var m := -1 if i % 2 else 1
		var x := at.x + FxSheet.r(cos(a) * 11.0)
		var y := at.y - FxSheet.r(1.0 + 6.0 * up) + FxSheet.r(sin(a) * 4.0)
		for ink: bool in [true, false]:
			for k in n + 4:                              # the shaft, then two knuckles at each end
				var u := k if k < n else [-1, 0, n - 1, n][k - n] as int
				var v := -k if k < n else [0, 1, -n, 1 - n][k - n] as int
				var px := x + m * (u - (n >> 1))
				if ink:
					FxSheet.px(on, px - 1, y + v, 3, 1, INK)
					FxSheet.px(on, px, y + v - 1, 1, 3, INK)
				else:
					FxSheet.px(on, px, y + v, 1, 1, BONE_FAR if back else BONE_LIT if u >= n - 1 else BONE)


func _draw_chip(on: CanvasItem, f: Play) -> void:
	var p := f.t / f.life
	for i in 5:
		var a := i * 1.3 + f.angle
		FxSheet.px(on, FxSheet.r(f.at.x + cos(a) * 9.0 * p), FxSheet.r(f.at.y + sin(a) * 5.0 * p - 6.0 * p + 14.0 * p * p),
			2 if p < 0.4 and i < 2 else 1, 1, BONE_LIT if i % 2 else BONE_FAR)


# ---------- Divine Aura ----------

## The ring opens out of his hands as he spreads his arms; wider and doubled as he grows, with a halo over his hood.
func _draw_aura(on: CanvasItem, p: PlayerModel, at: Vector2) -> void:
	var u := minf(1.0, (_since(p, &"aura") + 0.08) / 0.22)
	if u <= 0.0:
		return
	var k := 0.3 + 0.7 * (1.0 - (1.0 - u) * (1.0 - u))
	var st := grow_step(p, &"aura")
	_draw_aura_ring(on, at, st, k, 1.0, GOLD, 0)
	if st > 1:
		_draw_aura_ring(on, at, st, k, 0.84, BRONZE, 2)
	if st > 0 and k > 0.9:
		var v: ActorView = home.actors.view(p.id)
		var x := FxSheet.r(at.x) + (1.0 if v.view_dir() == "e" else -1.0 if v.view_dir() == "w" else 0.0)
		var y := FxSheet.r(at.y) - 19.0 - (1.0 if sin(home.time * 2.5) > 0.6 else 0.0)
		var w := 3.0 if st > 1 else 2.0
		FxSheet.px(on, x - w, y, w * 2.0 + 1.0, 1, GOLD)
		if st > 1:
			FxSheet.px(on, x - w - 2, y - 1, 2, 1, GOLD)
			FxSheet.px(on, x + w + 1, y - 1, 2, 1, GOLD)
			FxSheet.px(on, x - w, y - 2, w * 2.0 + 1.0, 1, BRIGHT)


func _draw_aura_ring(on: CanvasItem, at: Vector2, st: int, k: float, q: float, c: Color, off: int) -> void:
	var turn := int(home.time * 8.0)
	var n: int = AURA[st][2]
	for i in n:
		if (i + off + turn) % 5 == 0 if st else (i + turn) % 2 == 1:
			continue
		var a := float(i) / n * TAU
		if q < 1.0 and sin(a) < -0.5:                    # room for the halo
			continue
		FxSheet.px(on, FxSheet.r(at.x + cos(a) * AURA[st][0] * k * q), FxSheet.r(at.y - 7.0 + sin(a) * AURA[st][1] * k * q), 1, 1, c)


# ---------- Burnout and Elemental Link ----------

func _burns(p: PlayerModel) -> bool:
	return p.buff(&"burnout") > 0.0 and not p.pets.is_empty()


## Small flames walk round the pet's feet for as long as it is fired up.
func _draw_pet_fire(on: CanvasItem, p: PlayerModel, q: PetModel, back: bool) -> void:
	var v: ActorView = home.actors.view(q.id)
	if v == null or not home.view.has_point(v.position) or _since(p, &"burnout") < 0.0:
		return
	var at := v.position + v._body.position              # with the slide of its hit
	var st := grow_step(p, &"burnout")
	var n := 4 + 2 * st
	var r := maxf(6.0, v.width() * 0.5 + 1.0)
	for i in n:
		var a := float(i) / n * TAU + home.time * 1.6
		if back != (sin(a) < 0.0):
			continue
		var f := int(home.time * 9.0 + i * 5)
		var h := 2 + st + FLICKER[(f * 3 + i) % 5]
		var x := FxSheet.r(at.x + cos(a) * r)
		var y := FxSheet.r(at.y + sin(a) * 3.0)
		for k in h:
			var w := (3 if st else 2) if k == 0 else 2 if k == 1 and st > 1 else 1
			FxSheet.px(on, x + (1 if k > 1 and (f + i) % 2 else 0) - (1 if k == 0 and st else 0), y - k, w, 1,
				FIRE[mini(3, int(FxSheet.r(k * 3.0 / (h - 1))))])


## An ember with a short tail races twice round the pet, feet to head, dim on the far side; two of them once he has grown.
func _draw_ember(on: CanvasItem, f: Play) -> void:
	var v: ActorView = home.actors.view(f.pet.id)
	var h := v.side_height() if v else 14.0
	var r := maxf(6.0, (v.width() if v else 16.0) * 0.5 + 2.0)
	for j in 2 if f.step else 1:
		for k in range(11 if f.step > 1 else 8, -1, -1):
			var u := f.t - k * 0.011
			if u < 0.0 or u > 0.75:
				continue
			var a := u / 0.75 * TAU * 2.0 + j * PI
			FxSheet.px(on, FxSheet.r(f.at.x + cos(a) * r), FxSheet.r(f.at.y - 1.0 - u / 0.75 * h * 0.9 + sin(a) * 2.5),
				1, 2 if k < 3 + f.step else 1, FxSheet.see(FIRE[mini(3, k >> 1)], (0.35 if sin(a) < -0.2 else 1.0) * (1.0 - k / 16.0)))
	if f.step > 1:                                       # and a little flame licks at its feet
		for i in 5:
			var n := int(FxSheet.r((2 + i * 2 % 3) * sin(PI * minf(1.0, f.t / 0.8)) * (0.7 + 0.3 * sin(home.time * 30.0 + i * 2))))
			for k in n:
				FxSheet.px(on, FxSheet.r(f.at.x - r + 2.0 + i * (2.0 * r - 4.0) / 4.0), FxSheet.r(f.at.y) - k + i % 2, 1, 1, FIRE[mini(3, k + 1)])


## A chain of light runs from his hands to the pet, pulls tight and fades: dots, then real links, then a ring at both their feet.
func _draw_link(on: CanvasItem, f: Play) -> void:
	var e := f.t
	var feet_at := home._drawn_at(f.by)
	var a := feet_at - Vector2(0, 5)
	var z := f.at - Vector2(0, 5)
	var d := maxf(1.0, a.distance_to(z))
	var way := (z - a) / d
	var go := minf(1.0, e / 0.22)
	var sag := (1.0 - minf(1.0, e / 0.34)) * 4.0
	var al := 1.0 - (e - 0.6) / 0.35 if e > 0.6 else 1.0
	var snap := e > 0.3 and e < 0.42
	var s0 := 6.0 + maxf(0.0, -way.y) * 8.0              # clear of his head, or the pet's
	var s1 := d - 3.0 - maxf(0.0, way.y) * 7.0
	var side := Vector2(1, 0) if absf(way.y) > absf(way.x) else Vector2(0, 1)
	for s in range(int(FxSheet.r(s0)), ceili(s0 + (s1 - s0) * go)):
		var at := FxSheet.rv(a + way * s + Vector2(0, sin(PI * s / d) * sag))
		var m := s % 4
		if f.step == 0:
			if m < 2:
				FxSheet.px(on, at.x, at.y, 1, 1, FxSheet.see(BRIGHT if snap else BRONZE if m else GOLD, al))
			continue
		var c := FxSheet.see(BRIGHT if snap else EDGE if m == 3 else GOLD, al)
		if m == 1:                                         # a link: two sides and a gap, then the thin one seen edge-on
			FxSheet.px(on, at.x - side.x, at.y - side.y, 1, 1, c)
			FxSheet.px(on, at.x + side.x, at.y + side.y, 1, 1, c)
		else:
			FxSheet.px(on, at.x, at.y, 1, 1, c)
	if f.step > 1 and e > 0.22:
		var c := FxSheet.see(BRIGHT if snap else GOLD, al)
		for at: Vector2 in [feet_at, f.at]:
			for i in 14:
				var q := i / 14.0 * TAU
				if sin(q) >= -0.3:                         # the far side is behind them
					FxSheet.px(on, FxSheet.r(at.x + cos(q) * 7.0), FxSheet.r(at.y + sin(q) * 3.0), 1, 1, c)


# ---------- Blink ----------

## Where he stood, his tucked shape in pale blue narrows to a thin line and is gone; fully grown, a fainter one half way.
## Made of his own pictures (Phantasm.Figure), so it wears what he wears.
func _blinks() -> void:
	var n := 0
	for f in _plays:
		if f.id == &"blink":
			n = _shape(f, n, f.at, f.t / 0.2, 0.5 + 0.1 * f.step)
			if f.step > 1:
				n = _shape(f, n, f.at.lerp(f.to, 0.5), (f.t - 0.04) / 0.16, 0.35)
	for i in range(n, _figures.size()):
		_figures[i].visible = false


func _shape(f: Play, n: int, at: Vector2, q: float, a: float) -> int:
	var v: ActorView = home.actors.view(f.by.id)
	if q < 0.0 or q >= 1.0 or v == null or v._hero == null or not v._hero.clips.has("blink"):
		return n
	if n >= _figures.size():
		var g := Phantasm.Figure.new()
		g.tint(BLINK_TINT[0], BLINK_TINT[1], BLINK_TINT[2])
		home._layers[2].add_child(g)                       # over the darkness
		_figures.append(g)
	var g := _figures[n]
	g.wear(v)
	g.pose(int(v._hero.clips.blink.f[v._fight_mode][f.view][0][0]), FxSheet.rv(at))
	g.look(0.0, a)
	g.narrow(FxSheet.r(9.0 * (1.0 - q * q)))
	return n + 1


## A few pixels of light along the way he went.
func _draw_way(on: CanvasItem, f: Play) -> void:
	if f.step == 0:
		return
	for i in 3 + f.step:
		var u := (i + 1.0) / (4 + f.step)
		var q := f.t - u * 0.14
		if q >= 0.0 and q <= 0.14:
			var at := FxSheet.rv(f.at.lerp(f.to, u))
			FxSheet.px(on, at.x, at.y - 8 + (2 if i % 2 else -2), 1, 1, BLINK_TINT[2] if q < 0.07 else BLUE)


# ---------- Grave Shroud ----------

## A low ring of grave dust pushed out from under him as he drops; wider as he grows, then two wisps rise out of it.
func _draw_shroud(on: CanvasItem, f: Play, back: bool) -> void:
	var p := f.t / f.life
	var out := 1.0 - (1.0 - p) * (1.0 - p)
	var n := 6 + f.step * 2
	var r := 6.0 + (4 + 2 * f.step) * out
	for i in n:
		var a := (i + 0.5) / n * TAU
		if back != (sin(a) < 0.0) or p > 0.65 + (i * 3 % 5) * 0.08:
			continue
		FxSheet.px(on, FxSheet.r(f.at.x + cos(a) * r), FxSheet.r(f.at.y + sin(a) * r * 0.4 - (i % 3) * out),
			2 if p < 0.5 else 1, 2 if p < 0.5 and i % 2 else 1, GRAVE[(1 if p > 0.45 else 0) + i % 2])
	if f.step > 1 and not back:
		for s: int in [-1, 1]:
			for k in 3:
				var q := p * 1.5 - 0.2 - k * 0.08
				if q >= 0.0 and q <= 1.0:
					FxSheet.px(on, FxSheet.r(f.at.x + s * 8 + sin(q * 5.0 + k) * 1.5), FxSheet.r(f.at.y - 2.0 - q * 13.0), 1, 2, FxSheet.see(WISP, 0.8 * (1.0 - q)))


# ---------- Blood Draw ----------

## A thin ragged stream from every enemy it hit flies into him and arrives as his fist closes on his chest, which glows a moment.
func _draw_blood(on: CanvasItem, f: Play) -> void:
	var feet_at := home._drawn_at(f.by)
	var to := feet_at - Vector2(0, 9)
	var n := 2 if f.big > 0.4 else 1
	var long := int(FxSheet.r(7.0 + 3.0 * f.big))
	var go := f.t / f.land                                # slow out of the body, fast at the end
	for i in f.hits.size():
		var from := f.hits[i] - Vector2(0, 7)
		var d := maxf(1.0, from.distance_to(to))
		var side := Vector2(from.y - to.y, to.x - from.x) / d
		for j in n:
			var bend := (-1.0 if (i + j) % 2 else 1.0) * (3.0 + 1.5 * f.big - j) + (1.0 if d < 16.0 else 0.0)
			var front := pow(maxf(0.0, go - j * 0.06), 1.6)
			for k in range(long, -1, -1):
				var u := front - k * 0.075
				if u <= 0.0 or u >= 1.0 or (k * 7 + j * 3 + i) % 5 == 3:     # gaps: ragged
					continue
				var at := FxSheet.rv(from.lerp(to, u) + side * (sin(PI * u) * bend + ((k + i) % 3 - 1) * 0.6))
				var z := 2 if k < 1.0 + 3.0 * f.big * (0.4 if j else 1.0) else 1
				FxSheet.px(on, at.x, at.y, z, z, BLOOD[0 if k < 2 else 1 if k < long * 0.6 else 2])
	var e := f.t - f.land
	var v: ActorView = home.actors.view(f.by.id)
	if e >= 0.0 and v:
		var c := FxSheet.rv(feet_at)
		for g: Array in move(f.by, &"bdraw").gl[SpriteSet.ORDER.find(v.view_dir())]:
			FxSheet.px(on, c.x + g[0], c.y + g[1], 1, 1, FxSheet.see(Color(g[2]), maxf(0.0, 1.0 - e / 0.3)))
