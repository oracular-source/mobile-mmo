class_name Pond
## Things that live in and on the water (js/world.js): frogs, a fish that leaps, marsh gas, pale cave fish.


## sit > leap > wet (afloat, eyes out) > swim > crawl > sit. One on a rock sits `UP` px over its foot line.
class Frog:
	extends Critter
	const UP := 9.0
	const EDGE := Color("#7fa4a8")
	const DROP := Color("#b9cbbf")
	enum { SIT, JUMP, CLIMB, CLIMB2 }
	var sheet := FxSheet.of("frog")
	var rock := false
	var up := 0.0
	var croak := 0.0
	var puff := 0.0
	var drip := 0.0
	var hop := 0.0
	var jumping := 0.0
	var from := Vector2.ZERO
	var from_up := 0.0
	var to := Vector2.ZERO
	var steps := 5

	func setup(d: Dictionary, _i: int) -> void:
		rock = d.has("rock")
		croak = some(0.5, 3)
		hop = some(1, 5)
		if rock:
			home.y += UP
			at = home
			up = UP

	## The wettest spot on a ring round its seat, leaning away from you when it flees.
	func _water(r: float, flee: bool) -> Vector2:
		var best := Vector2.INF
		var bs := 0.06
		for i in 16:
			var a := i / 16.0 * 6.283
			var p := home + Vector2(cos(a) * r, sin(a) * r * 0.6)
			var v := life.wet(p)
			if v < 0.06:
				continue
			var s := v + (p.distance_to(life.you) / r * 0.12 if flee else 0.0)
			if s > bs:
				bs = s
				best = p
		if best != Vector2.INF:
			return best
		for ring in range(8, 49, 4):               # none so close: the nearest drawn water within three tiles
			for i in 16:
				var p := home + Vector2.from_angle(i / 16.0 * TAU) * ring
				if life.wet(p) > 0.2:
					return p
		return Vector2.INF

	func tick(dt: float, near: float, from_home: float) -> void:
		puff -= dt
		drip -= dt
		match doing:
			&"sit":
				if near < 90.0 and near >= 28.0:
					croak -= dt
					if croak <= 0.0:
						croak = some(2.5, 6)
						puff = 0.5
						life.sound("frog", at)
				if not rock:                       # a bank frog shuffles about
					hop -= dt
					jumping -= dt
					if hop <= 0.0:
						hop = some(2, 6)
						var p := home + Vector2(some(-6, 6), some(-4, 4))
						if life.open(p) and life.wet(p) <= 0.03:
							dir = 1 if p.x > at.x else -1
							at = p
							jumping = 0.2
				if near < 28.0:
					_leap()
			&"leap":
				var k := minf(1.0, t / 0.42)
				at = from.lerp(to, k)
				up = from_up * (1.0 - k) + sin(k * PI) * 7.0
				if k >= 1.0:
					doing = &"wet"
					t = 0.0
					up = 0.0
					life.ring(to, 0.0, true)
					life.sound("frog_plop", at)
			&"wet":
				if t > 5.0 and from_home > 72.0:   # you've backed off: home
					var w := _water(12.0, false)
					if w != Vector2.INF:
						doing = &"swim"
						t = 0.0
						to = w
						dir = 1 if to.x > at.x else -1
			&"swim":
				if from_home < 48.0:
					doing = &"wet"
					t = 2.0
					return
				at = at.move_toward(to, 9.0 * dt)
				if at == to:
					doing = &"crawl"
					t = 0.0
					from = at
					steps = maxi(5, ceili(home.distance_to(at) / 5.0))
					dir = 1 if home.x > at.x else -1
			&"crawl":
				if near < 28.0:
					_leap()
					return
				var k := minf(1.0, floorf(t / 0.28) / steps)     # in heaves, not a glide
				at = from.lerp(home, k)
				up = (UP if rock else 0.0) * k
				if k >= 1.0:
					doing = &"sit"
					t = 0.0
					drip = 4.0
					croak = some(2, 4)

	func _leap() -> void:
		var w := _water(24.0, true)
		if w == Vector2.INF:
			return
		doing = &"leap"
		t = 0.0
		puff = 0.0
		from = at
		from_up = up
		to = w
		dir = 1 if to.x > at.x else -1

	func layers() -> int:
		if rock:                                   # sorted by the foot of its rock
			if bit == null:
				bit = SortBit.new()
				bit.picture = func(on: SortBit) -> void: _paint(on, FxSheet.rv(Vector2(at.x, at.y - up)) - on.position)
				life.world.sorted.add_child(bit)
			bit.look = -1
			bit.place(FxSheet.rv(at), home.y + 0.5, 0)
			return 0
		return FxKind.FLOOR

	func draw(on: CanvasItem, _layer: int) -> void:
		_paint(on, FxSheet.rv(Vector2(at.x, at.y - up)))

	func _paint(on: CanvasItem, p: Vector2) -> void:
		var x := p.x
		var y := p.y
		if doing == &"wet" or doing == &"swim":
			if doing == &"wet" and t < 0.9:
				return                             # under for a moment after the plop
			var rise := 3 if doing == &"swim" or t > 1.15 else 1
			var bob := 1 if doing == &"wet" and int(t * 1.2) % 4 == 3 else 0
			var lit := FxSheet.see(EDGE, 0.6)
			var dim := FxSheet.see(life.water[1], 0.6)
			if doing == &"swim":
				for i in range(1, 4):
					FxSheet.px(on, x - dir * (3 + i * 2), y - 1 - i % 2, 2, 1, dim)
					FxSheet.px(on, x - dir * (3 + i * 2), y + i, 2, 1, lit)
			else:
				FxSheet.px(on, x - 5, y, 2, 1, lit)
				FxSheet.px(on, x + 4, y, 2, 1, lit)
				FxSheet.px(on, x - 3, y + 1, 7, 1, dim)
			sheet.put(on, Vector2(x, y + bob), SIT, dir < 0, Color.WHITE, rise)
			return
		if doing == &"crawl":
			var n := int(t / 0.28)
			var showing := 3 if n == 0 else 4 if n == 1 else 5
			sheet.put(on, p, CLIMB2 if n % 2 else CLIMB, dir < 0, Color.WHITE, mini(showing, 4) if showing < 5 else 0)
			FxSheet.px(on, x - 1, y - showing + 2, 2, 1, DROP)
			if n < 2:
				FxSheet.px(on, x - 5, y, 10, 1, FxSheet.see(EDGE, 0.6))
			else:
				FxSheet.px(on, x - 2 * dir, y + n % 2, 1, 1, EDGE)
			return
		sheet.put(on, p - Vector2(0, 2 if jumping > 0.0 else 0), JUMP if doing == &"leap" or jumping > 0.0 else SIT, dir < 0)
		if puff > 0.0:                             # "rib-bit": its mouth opens twice, with the two beats of the croak
			var q := 0.5 - puff
			if q > 0.05 and q < 0.19 or q > 0.29 and q < 0.43:
				FxSheet.px(on, x - 1, y - 3, 3, 1, Color("#7a1a20"))
				FxSheet.px(on, x - 1, y - 2, 3, 1, Color("#d04a42"))
			elif not (q > 0.22 and q < 0.26):
				FxSheet.px(on, x - 1, y - 2, 3, 1, Color("#a8302e"))
		if drip > 0.0:
			FxSheet.px(on, x - 1, y - 3, 1, 1, DROP)
			FxSheet.px(on, x + 1, y - 2, 1, 1, DROP)


## Every 18-35 s a small silver fish leaps out in a short arc, a splash where it leaves and where it lands. The dark takes only
## half its light (moonlight on a wet fish is what makes it read), so it is drawn over the darkness, dimmed.
class FishJump:
	extends Critter
	const TIME := 0.5
	var next := 0.0
	var up_t := -1.0
	var a := Vector2.ZERO
	var b := Vector2.ZERO
	var high := 6.0
	var rings: Array[Vector3] = [Vector3(0, 0, 9), Vector3(0, 0, 9)]     # x, y, seconds: where it left, where it landed

	func setup(_d: Dictionary, _i: int) -> void:
		next = some(4, 12)

	func tick(dt: float, near: float, _from_home: float) -> void:
		rings[0].z += dt
		rings[1].z += dt
		if up_t >= 0.0:
			up_t += dt
			if up_t >= TIME:
				up_t = -1.0
				rings[1] = Vector3(b.x, b.y, 0)
				life.sound("fish", b)
			return
		if near > 200.0:
			return
		next -= dt
		if next > 0.0:
			return
		next = some(18, 35)
		for i in 8:
			a = home + Vector2(some(-10, 10), some(-5, 5))
			dir = 1 if randf() < 0.5 else -1
			b = a + Vector2(dir * some(4, 6), 0)
			if life.wet(a) > 0.15 and life.wet(b) > 0.15:
				high = some(5, 7)
				up_t = 0.0
				rings[0] = Vector3(a.x, a.y, 0)
				life.sound("fish_out", a)
				return

	func layers() -> int:
		return FxKind.LIT if up_t >= 0.0 or rings[0].z < 0.6 or rings[1].z < 0.6 else 0

	func draw(on: CanvasItem, _layer: int) -> void:
		var half := life.half_dark()
		for r in rings:
			FxSheet.of("fish_splash").play(on, FxSheet.rv(Vector2(r.x, r.y)), r.z, false, half)
		if up_t >= 0.0:
			var k := up_t / TIME
			var p := a.lerp(b, k) - Vector2(0, sin(k * PI) * high)
			FxSheet.of("fish").put(on, FxSheet.rv(p), 0 if k < 0.36 else 1 if k < 0.64 else 2, dir < 0, half)


## A bubble of marsh gas swells and pops: a tiny ring. Only near you, so every pop you see is one you can hear.
class Bubbles:
	extends Critter
	const EVERY := Vector2(7, 14)
	const GREET := 2                  # this many ponds send one up quickly as you arrive
	var next := 0.0
	var came := false
	var greet := false
	var which := 0
	var bub: Array[Vector4] = []      # x, y, seconds, life

	func setup(_d: Dictionary, i: int) -> void:
		next = some(1, 6)
		which = i

	func tick(dt: float, near: float, _from_home: float) -> void:
		var here := near < 160.0
		if here and not came:
			greet = which < GREET
			next = some(0.5, 1.4) * (which + 1) if greet else some(EVERY.x, EVERY.y)
		came = here
		var i := 0
		while i < bub.size():
			bub[i].z += dt
			if bub[i].z >= bub[i].w:
				life.ring(Vector2(bub[i].x, bub[i].y), 0.4)
				life.sound("bubble_pop", Vector2(bub[i].x, bub[i].y))
				bub.remove_at(i)
				continue
			i += 1
		if not here:
			return
		next -= dt
		if next > 0.0:
			return
		next = 0.5 if greet else some(EVERY.x, EVERY.y)
		for n in 24:
			var p := home + Vector2(some(-44, 44), some(-20, 20))
			if life.wet(p) <= 0.2 or p.distance_to(life.you) > 72.0:
				continue
			bub.append(Vector4(p.x, p.y, 0, some(0.5, 0.9)))
			greet = false
			next = some(EVERY.x, EVERY.y)
			var q := p + Vector2(some(-6, 6), some(-3, 3))
			if randf() < 0.2 and life.wet(q) > 0.2:
				bub.append(Vector4(q.x, q.y, -some(0.25, 0.6), some(0.4, 0.7)))
			return

	func layers() -> int:
		return 0 if bub.is_empty() else FxKind.FLOOR

	func draw(on: CanvasItem, _layer: int) -> void:
		for b in bub:
			if b.z >= 0.0:
				var k := b.z / b.w
				FxSheet.of("bubble").put(on, FxSheet.rv(Vector2(b.x, b.y)), 0 if k < 0.35 else 1 if k < 0.7 else 2)


## Pale fish circling under the water of a tunnel pool; they dart when you come close.
class CaveFish:
	extends Critter
	const BODY := Color(200 / 255.0, 216 / 255.0, 212 / 255.0, 0.42)
	const HEAD := Color(232 / 255.0, 240 / 255.0, 236 / 255.0, 0.42)
	const TAIL := Color(168 / 255.0, 188 / 255.0, 184 / 255.0, 0.42)
	var a := randf() * TAU
	var r := Vector2(some(16, 30), some(5, 9))
	var pace := some(0.25, 0.4) * (1.0 if randf() < 0.5 else -1.0)
	var dart := 0.0
	var swirl := -99.0

	func tick(dt: float, near: float, _from_home: float) -> void:
		if dart > 0.0:
			dart -= dt
		elif near < 30.0 and randf() < dt * 3.0:
			dart = 0.6
			if life.time - swirl > 5.0:
				swirl = life.time
				life.sound("fish_swirl", at)
		a += pace * dt * (5.0 if dart > 0.0 else 1.0)
		var p := home + Vector2(cos(a) * r.x, sin(a) * r.y)
		if life.wet(p) > 0.12:
			at = p
		else:
			pace = -pace                           # it turns back before the bank

	func layers() -> int:
		return FxKind.FLOOR

	func draw(on: CanvasItem, _layer: int) -> void:
		var d := 1 if cos(a) >= 0.0 else -1
		var wag := -1.0 if int(life.time * (16.0 if dart > 0.0 else 5.0) + beat) % 2 else 1.0
		var y := FxSheet.r(at.y)
		FxSheet.px(on, FxSheet.r(at.x - d * 2), y, 4, 1, BODY)
		FxSheet.px(on, FxSheet.r(at.x + d * 2), y, 1, 1, HEAD)
		FxSheet.px(on, FxSheet.r(at.x - d * 3), FxSheet.r(at.y + wag * 0.6), 1, 1, TAIL)
