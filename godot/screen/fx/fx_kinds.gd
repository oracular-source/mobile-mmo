class_name FxKinds
extends RefCounted
## THE LIST: every effect the screen can play, and what each ability, buff and hit shows. Screen only: the rules know nothing
## of this file. To give another class its looks:
##   1. a new picture: one rec(...) line in tools/godot_export_fx.py (the web game draws it), run the tool;
##   2. a new kind of effect, only if no kind below fits: a small class like the ones here and a line in KINDS;
##   3. an ability that shows something besides its body's move: a function here and a line in CASTS;
##   4. a buff that shows on you for as long as it lasts: a function and a line in BUFFS;
##   5. something stuck on a monster (roots, a mark): a function and a line in MARKS.
## Weapon hits need nothing: they follow the class's weapon (fx.json `weapon`) and the size of the hit.
## Physical attacks never glow (owner, Nov 28).


static func kinds() -> Dictionary:
	return {
		&"sheet": SheetKind.new(),
		&"hit": HitKind.new(),
		&"stone": StoneKind.new(),
		&"stomp": StompKind.new(),
		&"cheer": CheerKind.new(),
		&"pillar": PillarKind.new(),
		&"thud": ThudKind.new(),
		&"poof": PoofKind.new(),
	}


## ability id -> func(home, player, view, ability, target or null), called as the ability goes off.
static func casts() -> Dictionary:
	return {
		&"throw": _throw_stone,
		&"stance": _stomp,
		&"wtaunt": func(h: FxHome, _p: PlayerModel, _v: ActorView, a: AbilityDef, t: MobModel) -> void: if t: h.specks.burst(h.spot(t) + Vector2(0, -8), a.color, 8),
	}


## buff id -> func(canvas, where he stands, seconds the screen has run). Drawn over everyone, in the room's light.
static func buffs() -> Dictionary:
	return {
		&"stance": _stance_glint,
	}


## What sticks to a monster: [func(monster) -> bool, func(canvas, feet, seconds)].
static func marks() -> Array:
	return [
		[func(m: MobModel) -> bool: return m.snare > 0.0, _snared],
		[func(m: MobModel) -> bool: return m.root > 0.0, _rooted],
	]


# ---------- Abilities ----------

## Throw Stone (js/anim.js stoneToss): a real stone leaves his hand when his arm comes over, and cracks on the target.
const STONE_WAIT := 0.28
const STONE_FLY := 0.18

static func _throw_stone(h: FxHome, p: PlayerModel, v: ActorView, _a: AbilityDef, t: MobModel) -> void:
	if t == null or v == null:
		return
	var f := h.play(&"stone", -STONE_WAIT, STONE_FLY + FxSheet.of("chips_0_r").life)
	var d := (t.pos() - p.pos()).normalized()
	f.who = t
	f.from = h.spot(p) + Vector2(d.x * 7.0, -11.0 + d.y * 7.0)
	f.flip = t.x < p.x
	f.off = Vector2((1.0 if f.flip else -1.0) * maxf(0.0, h.half_width(t) - 3.0), -FxSheet.r(h.body_height(t) * 0.5))
	h.stone = f


## Defensive Stance: he stamps, dust kicks up where his boots and the shield's edge land (js/anim.js stompDust).
static func _stomp(h: FxHome, p: PlayerModel, v: ActorView, _a: AbilityDef, _t: MobModel) -> void:
	var s: Dictionary = FxSheet.info.stomp.get(String(p.cls.id), {})
	if v == null or s.is_empty():
		return
	var f := h.play(&"stomp", -float(s.wait), FxSheet.of("stomp_0").life)
	f.at = h.spot(p)
	f.by = v


# ---------- Buffs and marks (js/render.js buffLook, drawOne) ----------

const GOLD := Color("#c9a227")
const TEAL := Color("#5f9ea0")
const ROOT := Color("#5e3e24")
const LEAF := Color("#3f6b3a")

static func _stance_glint(on: CanvasItem, at: Vector2, t: float) -> void:
	if int(t * 4.0) % 2 == 0:
		FxSheet.px(on, at.x - 7, at.y - 12, 1, 1, GOLD)
		FxSheet.px(on, at.x + 7, at.y - 12, 1, 1, GOLD)


static func _snared(on: CanvasItem, at: Vector2, t: float) -> void:
	if int(t * 3.0) % 2 == 0:
		FxSheet.px(on, at.x - 3, at.y, 1, 1, TEAL)
		FxSheet.px(on, at.x + 3, at.y, 1, 1, TEAL)
		FxSheet.px(on, at.x, at.y + 1, 1, 1, TEAL)


static func _rooted(on: CanvasItem, at: Vector2, t: float) -> void:
	for i in range(-5, 6, 2):
		FxSheet.px(on, at.x + i, at.y - (2 if (i + int(t * 3.0)) % 3 == 0 else 1), 1, 2, ROOT)
	FxSheet.px(on, at.x - 4, at.y - 3, 1, 1, LEAF)
	FxSheet.px(on, at.x + 4, at.y - 2, 1, 1, LEAF)


const CHARMED := Color("#ff9de2")

## A little heart over a charmed monster (js/render.js), `top` = just above its head.
static func heart(on: CanvasItem, top: Vector2, t: float) -> void:
	if int(t * 3.0) % 2 == 0:
		FxSheet.px(on, top.x - 1, top.y, 1, 1, CHARMED)
		FxSheet.px(on, top.x + 1, top.y, 1, 1, CHARMED)
		FxSheet.px(on, top.x, top.y + 1, 1, 1, CHARMED)


# ---------- Kinds ----------

## Any one animation from the sheet (f.sheet), at a spot or riding on someone.
class SheetKind:
	extends FxKind

	func draw(f: Fx, on: CanvasItem, _layer: int) -> void:
		f.sheet.play(on, FxSheet.rv(f.at + f.off), f.t, f.flip)


## The white cloud your horse comes and goes in (js/mount.js horsePuffDraw). It stays where it popped; you ride out of it.
class PoofKind:
	extends FxKind

	func _init() -> void:
		layers = OVER

	func draw(f: Fx, on: CanvasItem, _layer: int) -> void:
		f.sheet.play(on, FxSheet.rv(f.at), f.t)


## A weapon's mark on what it hit (js/anim.js impDraw), one look per weapon, three sizes. It rides on the body it hit.
class HitKind:
	extends FxKind

	func draw(f: Fx, on: CanvasItem, _layer: int) -> void:
		f.sheet.play(on, FxSheet.rv(f.at + f.off), f.t)     # its left- and right-facing marks are drawn apart
		if f.n > 0:                   # the biggest punches kick a ring of dust off the floor
			FxSheet.of("feet_ring").play(on, FxSheet.rv(f.at), f.t)


## The stone in the air, then its chips. The hit it belongs to sets the size (fx_home.gd); a miss leaves the smallest.
class StoneKind:
	extends FxKind

	func draw(f: Fx, on: CanvasItem, _layer: int) -> void:
		var to := f.at + f.off
		var p := f.t / FxKinds.STONE_FLY
		if p < 1.0:
			FxSheet.of("stone").put(on, FxSheet.rv(f.from.lerp(to, p) - Vector2(0, sin(PI * p) * 5.0)), 0)
			return
		FxSheet.of("chips_%d_%s" % [f.tier, "l" if f.flip else "r"]).play(on, FxSheet.rv(to), f.t - FxKinds.STONE_FLY)
		if f.tier == 2:
			FxSheet.of("feet_ring").play(on, FxSheet.rv(f.at), f.t - FxKinds.STONE_FLY)


## Dust off a stamp: a low heap at each spot, the far ones behind him.
class StompKind:
	extends FxKind

	func _init() -> void:
		layers = FLOOR | OVER

	func draw(f: Fx, on: CanvasItem, layer: int) -> void:
		var view: Array = FxSheet.info.stomp[String((f.by.model as PlayerModel).cls.id)].at[SpriteSet.ORDER.find(f.by.view_dir())]
		for j in view.size():
			if view[j][2] and not f.by.holds("o"):
				continue
			if (view[j][1] < 0) == (layer == FLOOR):
				FxSheet.of("stomp_%d" % (j % 2)).play(on, FxSheet.rv(f.at) + Vector2(view[j][0], view[j][1]), f.t)


## Level up: confetti bursts over your head, flutters down swaying and turning, winks out (js/anim.js cheerDraw).
class CheerKind:
	extends FxKind
	const N := 34
	const COLS: Array[Color] = [Color("#ffd27a"), Color("#ff6a6a"), Color("#7ab8ff"), Color("#7dffa6"), Color("#fff6dc"), Color("#ff9ad5"), Color("#c9a0ff")]
	const G := 130.0
	const FALL := 10.0
	var _bits: Array[PackedFloat32Array] = []     # one roll of the dice for each piece, used by every burst

	func _init() -> void:
		layers = OVER
		for i in N:
			_bits.append(PackedFloat32Array([randf_range(-30, 30), -randf_range(34, 58), randf_range(1.5, 2.1), randf() * 6.3, randf_range(4, 10)]))

	func draw(f: Fx, on: CanvasItem, _layer: int) -> void:
		var t := f.t
		for i in N:
			var b := _bits[i]
			if t > b[2] or t > b[2] - 0.35 and sin(t * 40.0 + b[3]) > 0.0:
				continue
			var tu := minf(t, (FALL - b[1]) / G)     # up and over, then a slow flutter down
			var y := b[1] * tu + 0.5 * G * tu * tu + FALL * (t - tu)
			var x := b[0] * (1.0 - exp(-2.5 * t)) / 2.5 + sin(t * 3.0 + b[3]) * 3.0 * minf(1.0, t)
			FxSheet.px(on, FxSheet.r(f.at.x + x), FxSheet.r(f.at.y - 20.0 + y), 2 if sin(t * b[4] + b[3]) > 0.0 else 1, 1, COLS[i % COLS.size()])


## A column of light where a good drop fell, in its colour (js/render.js pillars).
class PillarKind:
	extends FxKind

	func _init() -> void:
		layers = OVER

	func draw(f: Fx, on: CanvasItem, _layer: int) -> void:
		var a := minf(1.0, f.t * 4.0) * maxf(0.0, 1.0 - f.t / f.life)
		var at := FxSheet.rv(f.at)
		var h := 44.0 + FxSheet.r(6.0 * sin(f.t * 3.0))
		FxSheet.px(on, at.x - 3, at.y - h, 7, h, FxSheet.see(f.col, 0.35 * a))
		FxSheet.px(on, at.x - 1, at.y - h - 4, 3, h + 4, FxSheet.see(f.col, 0.9 * a))


## A fallen player's body hits the ground: a puff of dust (js/anim.js deathDraw).
class ThudKind:
	extends FxKind
	const DUST := [Color("#6e6458"), Color("#8a7f70"), Color("#5a5248")]

	func _init() -> void:
		layers = 0

	func tick(f: Fx, home: FxHome) -> void:
		if f.t >= 0.0 and f.n == 0:
			f.n = 1
			home.specks.bits(f.at + Vector2(-4 if not f.flip else 4, -1), DUST, 6, 12.0, 3.0, 0.6)
