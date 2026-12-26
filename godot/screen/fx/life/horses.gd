class_name Horses
## Town 1's horses (js/world.js, js/town3.js): the ones in the paddock and the heads looking out of the stable's stalls. Tame:
## they never run. Which colours stand in the paddock changes from one time you play to the next.

static var _first := randi() % 4       # the first horse's colour


## Grazes, looks up, swishes its tail, ambles a few steps, tosses its head with a snort. Come close and it looks at you.
class Paddock:
	extends Critter

	const NEAR := 52.0               # you're close: it lifts its head and turns to you
	const HEAR := 150.0
	const HALF := 16.0               # nose and tail reach this far: neither may go through the fence
	const ROAM := 20.0

	var coat := ""
	var tied := false
	var pose := &"graze"
	var hop := 0.0
	var walk := 0.0
	var go := Vector2.ZERO
	var gait := 0.0                  # px walked: the legs go by the ground covered, not the clock
	var hoof := -1
	var view := ""                   # "" side-on, or s n se ne while it walks that way
	var look := false
	var swish := false
	var snort := 0.0
	var toss := -1.0                 # seconds into a head toss, -1 = none
	var _ms: Array                   # how long each toss picture lasts
	var _face := 0                   # which of the 8 ways it last walked

	func setup(d: Dictionary, i: int) -> void:
		HorsePics.ready_up()
		coat = HorsePics.info.coats[(Horses._first + i) % 4][0]
		tied = d.get("tied", 0) == 1
		_ms = HorsePics.info.toss
		hop = some(1, 4)
		snort = some(1, 12)

	func tick(dt: float, near: float, _from_home: float) -> void:
		hop -= dt
		if walk > 0.0:
			walk -= dt
			_step(dt)
		_toss(dt, near < HEAR and walk <= 0.0 and pose != &"graze" and view == "")
		look = near < NEAR
		if look:
			pose = &"stand"
			dir = 1 if life.you.x > at.x else -1
			walk = 0.0
		elif hop <= 0.0 and toss < 0.0:
			hop = some(2, 6)
			var r := randf()
			pose = &"graze" if r < 0.45 else &"stand"
			if r >= 0.75 and not tied:
				_set_off()
		swish = sin(life.time * 1.7 + beat * 3.0) > 0.92
		if walk > 0.0:
			_turn()
			var n := int(gait / float(HorsePics.info.step))
			if n != hoof and n % 2 == 0:
				life.sound("horse_clop", at)
			hoof = n
		elif pose == &"graze" or swish or look:
			view = ""

	func _set_off() -> void:
		for k in 6:                      # a way with room to walk
			var a := randf() * TAU
			go = Vector2(cos(a) * 13.0, sin(a) * 8.0)
			var to := at + go
			if life.open(to + Vector2(signf(go.x) * HALF, 0)) and life.open(to) and to.distance_to(home) < ROAM:
				break
		dir = 1 if go.x > 0.0 else -1
		walk = some(1.2, 2.4)

	func _step(dt: float) -> void:
		var to := at + go * dt
		var tail := Vector2(dir * HALF, 0)
		if not life.open(to + tail) or not life.open(to) or not life.open(to - tail) and life.open(at - tail) \
				or to.distance_to(home) > ROAM or _in_the_way(to):
			walk = 0.0
			return
		at = to
		gait += Vector2(go.x, go.y * 1.4).length() * dt

	## Another horse there? Stepping apart is always fine.
	func _in_the_way(to: Vector2) -> bool:
		for c in life.critters:
			if c != self and c is Paddock and absf(c.at.x - to.x) < 36.0 and absf(c.at.y - to.y) < 22.0 \
					and ((c.at - to) * Vector2(1, 2)).length() < ((c.at - at) * Vector2(1, 2)).length():
				return true
		return false

	## The view for the way it walks, a little past the line before it changes (js/render.js mobDir8).
	func _turn() -> void:
		var a := go.angle()
		if absf(wrapf(a - _face * PI / 4.0, -PI, PI)) > PI / 8.0 + deg_to_rad(6.0):
			_face = posmod(roundi(a / (PI / 4.0)), 8)
		var v: String = HorsePics.VIEW[SpriteSet.ORDER[_face]][0]
		view = "" if v == "e" else v

	func _toss(dt: float, ready: bool) -> void:
		if toss >= 0.0:
			var up := float(_ms[0]) / 1000.0
			if toss < up and toss + dt >= up:
				life.sound("horse", at)          # the snort, as the head is flung up
			toss += dt
			if toss * 1000.0 >= SpriteSet._sum(_ms):
				toss = -1.0
			return
		snort -= dt
		if snort <= 0.0:
			snort = some(8, 15) if ready else some(1, 3)
			toss = 0.0 if ready else -1.0

	func layers() -> int:
		var ms := life.time * 1000.0 + beat * 997.0
		var st := "stand"
		var i := 0
		if walk > 0.0:
			st = view + "_walk" if view != "" else "walk"
			i = int(gait / float(HorsePics.info.step))
		elif view != "":
			st = view + "_stand"
		elif toss >= 0.0:
			st = "toss"
			i = SpriteSet.frame_at(_ms, toss * 1000.0, false)
		elif pose == &"graze":
			st = "graze"
			i = int(ms / float(HorsePics.info.t.graze))
		elif swish:
			st = "swish"
			i = int(ms / float(HorsePics.info.t.swish))
		elif look:
			st = "alert"
			i = 1 if int(ms / 1400.0) % 4 == 3 else 0
		var sheet := HorsePics.of("pad_%s_%s" % [coat, st])
		if sheet != _sheet and bit:
			bit.look = -1                    # another set of pictures: its numbers start over
		stand(sheet, i % sheet.size())
		return 0


## A head over a half door: an ear, a snort with a shake. The one that stands back in its stall swishes, shifts a hip, looks round.
class Stall:
	extends Critter

	var sheet: FxSheet
	var back := false
	var now := 0
	var moves: Array = []            # [picture, ms] still to come, the first one showing
	var ear := some(1, 5)
	var snort := some(2, 12)
	var idle := some(2, 5)

	func setup(d: Dictionary, _i: int) -> void:
		sheet = HorsePics.of("stall_" + str(d.look))
		back = d.look == "back"
		bit = SortBit.new()
		bit.picture = func(on: SortBit) -> void: sheet.put(on, Vector2.ZERO, now)
		var barn := life.world.thing_at(Vector2(d.on[0], d.on[1]))
		(barn if barn else life.world.sorted).add_child(bit)      # drawn right after the stable, and as see-through as it is
		bit.position = at - (barn.position if barn else Vector2.ZERO)

	func tick(dt: float, near: float, _from_home: float) -> void:
		var how: Dictionary = HorsePics.info.stall
		if not moves.is_empty():
			t += dt * 1000.0
			while not moves.is_empty() and t >= float(moves[0][1]):
				t -= float(moves[0][1])
				moves.pop_front()
				if not moves.is_empty():
					now = int(moves[0][0])
					if not back and now == int(how.blow):
						life.sound("horse", at)
			return
		if back:
			idle -= dt
			if idle <= 0.0:
				idle = some(4, 9)
				_play(how.backs[2 if randf() < 0.4 else 0 if randf() < 0.6 else 1])
			return
		ear -= dt
		snort -= dt
		if snort <= 0.0:
			snort = some(8, 15) if near < Paddock.HEAR else some(1, 3)
			if near < Paddock.HEAR:
				ear = maxf(ear, 2.5)
				_play(how.snort)
		elif ear <= 0.0:
			ear = some(3, 8)
			_play(how.ear[randi() % 2])

	func _play(m: Array) -> void:
		moves = m.duplicate()
		now = int(m[0][0])
		t = 0.0

	func layers() -> int:
		if now != bit.look:
			bit.look = now
			bit.queue_redraw()
		bit.visible = true
		return 0
