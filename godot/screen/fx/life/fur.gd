class_name Fur
extends Critter
## Rabbits and deer (js/critters.js). They bolt for real cover: a spot where a crown, bush or building in front hides all of
## them (life.json `spots`, worked out by the web game), stay crouched there, and later wander home. With no cover in reach
## they run until they are off your screen. sit (home) > run > hide or gone > back > sit.

const RABBIT := {"near": 40.0, "look": 0.0, "calm": 84.0, "hold": 56.0, "wait": Vector2(10, 14), "run": 78.0, "top": 130.0, "beat": 0.224, "high": 4.0}
const DEER := {"near": 56.0, "look": 96.0, "calm": 116.0, "hold": 80.0, "wait": Vector2(14, 19), "run": 92.0, "top": 140.0, "beat": 0.349, "high": 6.0}
const SHADOW := Color("#050607")

var k := RABBIT
var rabbit := true
var sheet: FxSheet
var spots: Array = []
var path := PackedVector2Array()
var leg := 0
var jump := 0.0
var bound := 0.0                  # which part of its gallop
var hop := 0.0
var nibble := 0.0
var sniff := false
var head_up := 0.0
var alert := false
var rest := 0.0
var gait := -1.0                  # seconds into a hop, or px into a walk; below 0 = standing
var gait_left := 0.0
var local := false                # just a step or two round its spot
var hidden := false
var wait := 0.0
var cool := 0.0
var stared := 0.0


func setup(d: Dictionary, _i: int) -> void:
	rabbit = d.kind == "rabbit"
	k = RABBIT if rabbit else DEER
	sheet = FxSheet.of(d.kind)
	spots = d.get("spots", [])
	hop = some(1, 5)


func _go_home() -> void:
	doing = &"sit"
	t = 0.0
	at = home
	jump = 0.0
	gait = -1.0
	hop = some(2, 5)
	head_up = 0.0
	nibble = 0.0


## Off it goes: the best cover away from you, else off the screen. False when it is cornered.
func bolt() -> bool:
	var you := life.you
	var away := at.distance_to(you)
	var best := PackedVector2Array()
	hidden = false
	var tries: Array = []
	for s: Array in spots:
		var p := Vector2(s[0], s[1])
		var far := p.distance_to(at)
		var dp := p.distance_to(you)
		if far < 26.0 or far > 200.0 or dp < k.near + 16.0:
			continue
		tries.append([far + maxf(0.0, k.near + 60.0 - dp) * 1.5, p])
	tries.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for i in mini(6, tries.size()):
		var way := life.path(at, tries[i][1])
		if way.size() > 0 and _clear_of_you(way, minf(away * 0.8, k.near * 0.8)):
			best = way
			hidden = true
			break
	if best.is_empty():                              # no cover: off the edge of the screen, whichever way is open
		var base := (at - you).angle()
		for i in 9:
			var a := base + ((i + 1) >> 1) * (0.35 if i % 2 else -0.35)
			var to := at + Vector2.from_angle(a) * 200.0
			var way := life.path(at, to)
			if way.size() > 0 and not life.seen(way[-1], 30) and _clear_of_you(way, minf(away * 0.5, 16.0)):
				best = way
				break
	if best.is_empty():
		return false
	path = best
	leg = 0
	local = false
	gait = -1.0
	rest = 0.0
	nibble = 0.0
	if doing != &"run":
		doing = &"run"
		t = 0.0
		bound = 0.0
		life.sound(kind, at)
	return true


func _clear_of_you(way: PackedVector2Array, room: float) -> bool:
	var from := at
	for i in way.size():
		if Geometry2D.get_closest_point_to_segment(life.you, from, way[i]).distance_to(life.you) < room and (i > 0 or way[i].distance_to(life.you) < from.distance_to(life.you)):
			return false
		from = way[i]
	return true


## Along its path by q px; true at the end.
func _along(q: float) -> bool:
	while leg < path.size():
		var d := path[leg] - at
		var far := d.length()
		if absf(d.x) > 2.0 and absf(d.x) > absf(d.y) * 0.25:
			dir = 1 if d.x > 0.0 else -1
		if far > q:
			at += d / far * q
			return false
		at = path[leg]
		q -= far
		leg += 1
	return true


## Calmly home, or a step or two round it: hops for the rabbit, a walk for the deer, with rests between.
func _wander(dt: float) -> bool:
	jump = 0.0
	if rest > 0.0:
		rest -= dt
		return false
	if rabbit:
		if gait < 0.0:
			gait = 0.0
			gait_left = 2 + randi() % 3
		gait += dt
		if gait < 0.3:
			jump = sin(clampf((gait - 0.05) / 0.25, 0.0, 1.0) * PI) * 2.4
			if _along(36.0 * dt if gait > 0.05 else 0.0):
				gait = -1.0
				jump = 0.0
				return true
			return false
		if gait > 0.4:
			gait = 0.0
			gait_left -= 1
			if gait_left <= 0:
				gait = -1.0
				rest = some(0.9, 2.2)
				nibble = rest - 0.3
				sniff = randf() < 0.5
		return false
	if gait < 0.0:
		gait = 0.0
		gait_left = some(16, 30)
	gait += 15.0 * dt
	gait_left -= 15.0 * dt
	if _along(15.0 * dt):
		gait = -1.0
		return true
	if gait_left <= 0.0:
		gait = -1.0
		rest = some(1.2, 2.6)
	return false


func tick(dt: float, near: float, from_home: float) -> void:
	match doing:
		&"gone", &"hide":
			if doing == &"hide" and near < k.near:       # you found it
				bolt()
				return
			if t < wait:
				return
			if not life.seen(home, 24) and (doing == &"gone" or not life.seen(at, 24)):
				_go_home()
				return
			if from_home > k.calm and near > k.near + 20.0:
				if doing == &"gone":                     # it comes back from its nearest cover you can't see it in
					at = _way_in()
				path = life.path(at, home)
				if path.is_empty() or not _clear_of_you(path, k.near + 14.0):
					wait = t + 3.0                       # you are in the way: later
					return
				leg = 0
				doing = &"back"
				t = 0.0
				gait = -1.0
				rest = some(0.2, 0.6)
				stared = 0.0
		&"run":
			var v := minf(k.top, k.run + maxf(0.0, t - 0.8) * 26.0)
			bound += dt / k.beat
			var u := (fmod(bound, 1.0) - 0.17) / 0.83
			jump = sin(u * PI) * k.high if u > 0.0 else 0.0
			cool -= dt
			if leg < path.size() and near < k.near * 0.9 and cool <= 0.0 and (path[leg] - at).dot(life.you - at) > 0.0:
				cool = 0.5                               # you cut it off
				bolt()
			var there := _along(v * dt)
			if not hidden and not life.seen(at, 14):
				doing = &"gone"
				t = 0.0
				jump = 0.0
				wait = some(k.wait.x, k.wait.y)
			elif there:
				jump = 0.0
				t = 0.0
				if hidden or not life.seen(at, 0):
					doing = &"hide"
					wait = some(k.wait.x, k.wait.y)
				elif not bolt():                         # nowhere left: it stands and watches you, and tries again
					doing = &"back"
					gait = -1.0
					rest = 0.5
					path = PackedVector2Array([at])
					leg = 0
		_:
			_at_ease(dt, near, from_home)


func _at_ease(dt: float, near: float, from_home: float) -> void:
	cool -= dt
	if near < k.near and cool <= 0.0:
		if bolt():
			return
		cool = 0.4
	nibble -= dt
	head_up -= dt
	alert = k.look > 0.0 and near < k.look
	if doing == &"sit":
		if alert:
			dir = 1 if life.you.x > at.x else -1
			return
		hop -= dt
		if hop > 0.0:
			return
		hop = some(1.5, 5) if rabbit else some(2, 6)
		if randf() < (0.4 if rabbit else 0.3):
			var to := home + Vector2(some(-10, 10), some(-5, 5))
			if to.distance_to(at) > 4.0 and life.walkable(to) and life.walkable((to + at) / 2.0):
				path = PackedVector2Array([to])
				leg = 0
				doing = &"back"
				local = true
				gait = -1.0
				rest = 0.0
		elif rabbit:
			nibble = 0.6
			sniff = randf() < 0.25
		else:
			head_up = some(1, 2.5) if randf() < 0.4 else 0.0
		return
	if not local and not life.seen(at, 24) and not life.seen(home, 24):
		_go_home()
		return
	if not local and from_home < k.hold or alert and stared < 2.5:     # waits for you to go; the deer stares first
		if alert:
			stared += dt
			dir = 1 if life.you.x > at.x else -1
		gait = -1.0
		jump = 0.0
		rest = maxf(rest, 0.5)
		nibble = 0.0
		return
	if not alert:
		stared = 0.0
	if _wander(dt):
		local = false
		t = 0.0
		if at.distance_to(home) > 14.0:                  # it was cornered out here: home once you've left
			doing = &"hide"
			wait = 1.0
			return
		doing = &"sit"
		hop = some(1.5, 4)
		head_up = 0.0 if rabbit else some(0.6, 1.4)


func _way_in() -> Vector2:
	var best := at
	var bd := INF
	for s: Array in spots:
		var p := Vector2(s[0], s[1])
		var d := p.distance_to(at) * 0.5 + p.distance_to(home)
		if d < bd and p.distance_to(life.you) > k.near + 20.0:
			bd = d
			best = p
	return best


func layers() -> int:
	if doing == &"gone":
		hide()
		return 0
	stand(sheet, _picture(), jump)
	return FxKind.FLOOR if jump > 0.6 else 0


func draw(on: CanvasItem, _layer: int) -> void:           # mid-bound its shadow stays on the ground
	var w := 6 if rabbit else 9
	var x := FxSheet.r(at.x) - (w >> 1)
	FxSheet.px(on, x, FxSheet.r(at.y) - 1, w, 1, FxSheet.see(SHADOW, 0.34))
	if jump < 4.0:
		FxSheet.px(on, x + 1, FxSheet.r(at.y), w - 2, 1, FxSheet.see(SHADOW, 0.34))


## js/critters.js furFrame. Rabbit sheet: sit, nibble, up, kick, stretch, land. Deer: up, graze, gather, kick, fly, land, walk 1-4.
func _picture() -> int:
	var b := fmod(bound, 1.0)
	if rabbit:
		if doing == &"run":
			return 5 if b < 0.17 or b > 0.86 else 3 if b < 0.36 else 4
		if gait >= 0.0 and doing == &"back":
			return 3 if gait > 0.05 and gait < 0.13 else 4 if gait >= 0.13 and gait < 0.24 else 5 if gait >= 0.24 and gait < 0.32 else 0
		if nibble > 0.0 and doing != &"hide":
			return 2 if sniff else 1 if int(life.time * 8.0) % 2 else 0
		return 0
	if doing == &"run":
		return 2 if b < 0.17 else 3 if b < 0.36 else 4 if b < 0.8 else 5
	if gait >= 0.0 and doing == &"back":
		return 6 + int(gait / 3.0) % 4
	return 0 if doing != &"sit" or alert or head_up > 0.0 else 1
