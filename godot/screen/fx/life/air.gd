class_name Air
## Things in the air and up in the trees (js/world.js drawCritterGlows, drawAreaCritters): moths round a light, fireflies, an
## owl on its branch, bats round a tower, a wolf's eyes at the treeline.


class Moth:
	extends Critter
	const BODY := Color("#efe3c4")
	const WING := Color("#b8ad90")
	var r := 0.0
	var pace := some(0.8, 1.6)

	func setup(_d: Dictionary, i: int) -> void:
		r = some(5, 9) + i * 2

	func layers() -> int:
		return FxKind.LIT

	func draw(on: CanvasItem, _layer: int) -> void:
		var x := FxSheet.r(home.x + cos(life.time * pace * 2.0 + beat) * r)
		var y := FxSheet.r(home.y - 6 + sin(life.time * pace * 3.1 + beat) * r * 0.6)
		FxSheet.px(on, x, y, 1, 1, BODY)
		if int(life.time * 14.0 + beat * 3.0) % 2:
			FxSheet.px(on, x - 1, y, 1, 1, WING)
			FxSheet.px(on, x + 1, y, 1, 1, WING)


class Firefly:
	extends Critter
	const SOFT := Color("#c8e070")
	const CORE := Color("#f0ff9a")
	var r := some(10, 26)
	var pace := some(0.15, 0.35)

	func setup(_d: Dictionary, _i: int) -> void:
		home += Vector2(some(-12, 12), some(-8, 8))

	func layers() -> int:
		return FxKind.LIT

	func draw(on: CanvasItem, _layer: int) -> void:
		var t0 := life.time
		var lit := 0.5 + 0.5 * sin(t0 * (1.3 + pace * 3.0) + beat * 5.0)
		if lit <= 0.35:
			return
		var x := FxSheet.r(home.x + cos(t0 * pace + beat) * r + sin(t0 * pace * 2.7 + beat) * 6.0)
		var y := FxSheet.r(home.y + sin(t0 * pace * 1.3 + beat) * r * 0.5)
		var soft := FxSheet.see(SOFT, (lit - 0.35) * 0.5)
		FxSheet.px(on, x - 1, y, 3, 1, soft)
		FxSheet.px(on, x, y - 1, 1, 3, soft)
		FxSheet.px(on, x, y, 1, 1, FxSheet.see(CORE, minf(1.0, (lit - 0.35) * 2.2)))


## It blinks, hoots, and turns its head after you. Its eyes catch the light even in the dark.
class Owl:
	extends Critter
	const EYES := Color("#ffcf5a")
	var blink := some(2, 6)
	var hoot := some(3, 12)
	var look := 0

	func tick(dt: float, near: float, _from_home: float) -> void:
		if near < 230.0:
			hoot -= dt
			if hoot <= 0.0:
				hoot = some(12, 26)
				life.sound("owl", at)
		blink -= dt
		if blink < -0.15:
			blink = some(2, 6)
		var dx := life.you.x - at.x
		look = 0 if absf(dx) < 20.0 else -1 if dx < 0.0 else 1

	func layers() -> int:
		return FxKind.OVER | (FxKind.LIT if blink >= 0.0 else 0)

	func draw(on: CanvasItem, layer: int) -> void:
		var p := FxSheet.rv(at)
		if layer == FxKind.OVER:
			FxSheet.of("owl").put(on, p, (look + 1) * 2 + (0 if blink >= 0.0 else 1))
			return
		FxSheet.px(on, p.x - 1 + look, p.y - 6, 1, 1, EYES)
		FxSheet.px(on, p.x + 1 + look, p.y - 6, 1, 1, EYES)


class Bat:
	extends Critter
	const DARK := Color("#120e16")
	var r := 0.0
	var pace := some(0.9, 1.4)
	var squeak := some(1, 6)

	func setup(_d: Dictionary, i: int) -> void:
		r = some(13, 19) + i * 4

	func tick(dt: float, near: float, _from_home: float) -> void:
		if near < 130.0:
			squeak -= dt
			if squeak <= 0.0:
				squeak = some(3, 9)
				life.sound("bat", home)

	func layers() -> int:
		return FxKind.OVER

	func draw(on: CanvasItem, _layer: int) -> void:
		var x := FxSheet.r(home.x + cos(life.time * pace + beat) * r * 1.4)
		var y := FxSheet.r(home.y + sin(life.time * pace * 2.0 + beat) * r * 0.5)
		var wing := y - 1 if int(life.time * 12.0 + beat) % 2 else y + 1
		FxSheet.px(on, x - 1, y, 3, 1, DARK)
		FxSheet.px(on, x - 3, wing, 2, 1, DARK)
		FxSheet.px(on, x + 2, wing, 2, 1, DARK)


## A low dark shape at the treeline with two eyes that shine. Walk toward it and it slinks back into the trees.
class Eyes:
	extends Critter
	const SHAPE := Color("#050607")
	const HALO := Color("#d8c860")
	const GOLD := Color("#e8d870")
	const CORE := Color("#fffbd0")
	var blink := some(2, 6)
	var tilt := 0
	var away := 1

	func tick(dt: float, near: float, from_home: float) -> void:
		blink -= dt
		if blink < -0.18:
			blink = some(1.8, 5)
		tilt = 1 if sin(life.time * 0.4 + beat) > 0.7 else 0
		if doing == &"sit" and near < 84.0:
			doing = &"slink"
			t = 0.0
			away = 1 if life.you.x < at.x else -1
		elif doing == &"slink":
			at += Vector2(away * 22.0, -10.0) * dt
			if t > 0.9:
				doing = &"gone"
				t = 0.0
		elif doing == &"gone" and t > 14.0 and from_home > 140.0:
			doing = &"sit"
			at = home
			t = 0.0

	func layers() -> int:
		if doing == &"gone":
			return 0
		return FxKind.OVER | (FxKind.LIT if blink >= 0.0 and (doing == &"sit" or t < 0.25) else 0)

	func draw(on: CanvasItem, layer: int) -> void:
		var x := FxSheet.r(at.x)
		var y := FxSheet.r(at.y)
		if layer == FxKind.OVER:
			var c := FxSheet.see(SHAPE, 0.85 * (maxf(0.0, 1.0 - t / 0.9) if doing == &"slink" else 1.0))
			FxSheet.px(on, x - 5, y - 3, 11, 6, c)
			FxSheet.px(on, x - 4, y - 5, 2, 2, c)
			FxSheet.px(on, x + 3, y - 5, 2, 2, c)
			FxSheet.px(on, x - 7, y + 2, 15, 4, c)
			FxSheet.px(on, x - 3, y + 3, 7, 2, c)
			return
		x += away * 2 if doing == &"slink" else 0
		y += tilt - 1
		var halo := FxSheet.see(HALO, 0.35)
		FxSheet.px(on, x - 5, y - 1, 4, 3, halo)
		FxSheet.px(on, x + 2, y - 1 + tilt, 4, 3, halo)
		FxSheet.px(on, x - 4, y, 3, 1, GOLD)
		FxSheet.px(on, x + 2, y + tilt, 3, 1, GOLD)
		FxSheet.px(on, x - 2, y, 1, 1, CORE)
		FxSheet.px(on, x + 2, y + tilt, 1, 1, CORE)
