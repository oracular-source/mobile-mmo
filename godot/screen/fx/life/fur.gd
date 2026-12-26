class_name Fur
extends Critter
## Rabbits and deer (js/critters.js). They bolt for real cover: a spot where a crown, bush or building in front hides all of
## them (life.json `spots`, worked out by the web game), stay crouched there, and later wander home. With no cover in reach
## they run until they are off your screen. sit (home) > run > hide or gone > back > sit.
## js/critters2.js: they go round a trunk, never through it (life.path), two living close together bolt one after the other
## and take turns looking up, and at home each does one small calm thing after another in its own time (`act`).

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
var nibble := 0.0
var sniff := false
var alert := false
var rest := 0.0
var gait := -1.0                  # seconds into a hop, or px into a walk; below 0 = standing
var gait_left := 0.0
var local := false                # just a step or two round its spot
var hidden := false
var wait := 0.0
var cool := 0.0
var stared := 0.0
var pals: Array[Fur] = []         # its own kind living within 4 tiles
var met := false
var pace := some(0.75, 1.4)       # its own ways: how long it takes over things, how often it looks up, how far it roams
var wary := some(0.6, 1.5)
var roam := some(0.7, 1.7)
var scare_in := 0.0               # its friend bolted: it goes in a moment
var head := 0.0                   # a deer's head: 0 in the grass, 1 up
var ear := 0.0
var next_ear := some(1, 5)
var grazing := false              # a slow step with its nose in the grass
var act: StringName = &""         # step, up, eat, rest
var act_t := 0.0
var act_for := 0.0
var look_at_you := 0.0            # when in the act it faces out of the screen, flips its tail (0 = not this time)
var tail := 0.0
var wash := false


func setup(d: Dictionary, _i: int) -> void:
	rabbit = d.kind == "rabbit"
	k = RABBIT if rabbit else DEER
	sheet = FxSheet.of(d.kind)
	spots = d.get("spots", [])


func _go_home() -> void:
	doing = &"sit"
	t = 0.0
	at = home
	jump = 0.0
	gait = -1.0
	act = &""
	head = 0.0
	nibble = 0.0


## Off it goes: the best cover away from you, else off the screen. False when it is cornered.
func bolt(again := false) -> bool:
	var you := life.you
	var away := at.distance_to(you)
	var best := PackedVector2Array()
	hidden = false
	var tries: Array = []
	for s: Array in spots:
		var p := Vector2(s[0], s[1])
		var far := p.distance_to(at)
		var dp := p.distance_to(you)
		if far < 26.0 or far > 200.0 or dp < k.near + 16.0 or _taken(p):
			continue
		tries.append([far + maxf(0.0, k.near + 60.0 - dp) * 1.5, p])
	tries.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for i in mini(6, tries.size()):
		var way := life.path(at, tries[i][1], kind)
		if way.size() > 0 and _clear_of_you(way, minf(away * 0.8, k.near * 0.8)):
			best = way
			hidden = true
			break
	if best.is_empty():                              # no cover: off the edge of the screen, whichever way is open
		var base := (at - you).angle()
		for i in 9:
			var a := base + ((i + 1) >> 1) * (0.35 if i % 2 else -0.35)
			var to := at + Vector2.from_angle(a) * 200.0
			var way := life.path(at, to, kind)
			if way.size() > 0 and not life.seen(way[-1], 30) and _clear_of_you(way, minf(away * 0.5, 16.0)):
				best = way
				break
	if best.is_empty():                              # a wide screen: as far from you as it gets
		for i in 8:
			var to := at + Vector2.from_angle((at - you).angle() + ((i + 1) >> 1) * (0.4 if i % 2 else -0.4)) * 130.0
			if to.distance_to(you) < away + 70.0:
				continue
			var way := life.path(at, to, kind)
			if way.size() > 0 and _clear_of_you(way, minf(away * 0.5, 16.0)):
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
		for o in pals:
			if (o.doing == &"sit" or o.doing == &"back") and o.scare_in <= 0.0 and o.at.distance_to(at) < 110.0:
				o.scare_in = some(0.12, 0.4)
		if rabbit and not again:                     # only her hooves are heard when a deer goes
			life.sound("rabbit", at)
	return true


## Its friend is hiding there: two don't stand in each other.
func _taken(p: Vector2) -> bool:
	for o in pals:
		if o.doing == &"run" or o.doing == &"hide":
			var e := o.path[-1] if o.leg < o.path.size() else o.at
			if absf(e.x - p.x) < 18.0 and absf(e.y - p.y) < 9.0:
				return true
	return false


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
	if not met:
		met = true
		for c in life.critters:
			if c != self and c is Fur and c.kind == kind and not c.still and c.home.distance_to(home) < 72.0:
				pals.append(c)
	if scare_in > 0.0:
		scare_in -= dt
		if scare_in <= 0.0 and (doing == &"sit" or doing == &"back") and bolt():
			return
	if doing != &"sit" and not grazing or alert:
		head = minf(1.0, head + dt / 0.16)
	if ear > 0.0:
		ear -= dt
	else:
		next_ear -= dt
		if next_ear < 0.0:
			ear = 0.34
			next_ear = some(1.5, 6) * pace
	if doing != &"sit" and not local:
		act = &""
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
				path = life.path(at, home, kind)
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
			var was := int(bound)
			bound += dt / k.beat
			if int(bound) > was:                         # heard as each bound lands
				life.sound("rabbit_hop" if rabbit else "deer_hoof", at)
			var u := (fmod(bound, 1.0) - 0.17) / 0.83
			jump = sin(u * PI) * k.high if u > 0.0 else 0.0
			cool -= dt
			if leg < path.size() and near < k.near * 0.9 and cool <= 0.0 and (path[leg] - at).dot(life.you - at) > 0.0:
				cool = 0.5                               # you cut it off
				bolt(true)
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
					if not rabbit:
						life.sound("deer_cover", at)
				elif not bolt(true):                      # nowhere left: it stands and watches you, and tries again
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
	alert = k.look > 0.0 and near < k.look
	if doing == &"sit":
		if alert:
			dir = 1 if life.you.x > at.x else -1
			return
		_calm(dt)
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
	if _wander(dt * 0.55 if local and grazing else dt):
		local = false
		grazing = false
		t = 0.0
		if at.distance_to(home) > 14.0:                  # it was cornered out here: home once you've left
			doing = &"hide"
			wait = 1.0
			return
		doing = &"sit"


## At home, nobody near: one small thing after another.
func _calm(dt: float) -> void:
	if not rabbit:
		head = minf(1.0, head + dt / 0.2) if act == &"up" else maxf(0.0, head - dt / 0.3)
	act_t += dt
	if act != &"" and act_t < act_for:
		return
	var watch := false                                   # one of a pair keeps watch at a time
	for o in pals:
		watch = watch or o.act == &"up"
	var r := randf() * (1.0 + roam + wary)
	var up := not watch and act != &"up" and r > 1.0 + roam
	if r < roam and act != &"step":
		var to := home + Vector2(some(-10, 10), some(-5, 5))
		if to.distance_to(at) > 4.0 and life.clear_way(at, to, kind):
			_do(&"step", 0.0)
			path = PackedVector2Array([to])
			leg = 0
			doing = &"back"
			local = true
			grazing = true
			gait = -1.0
			rest = 0.0
			return
	look_at_you = 0.0
	tail = 0.0
	wash = false
	if up:
		_do(&"up", (some(1.6, 3.4) if rabbit else some(1.8, 4)) * pace)
		if rabbit:
			wash = randf() < 0.4
		else:
			look_at_you = some(0.7, 1.2) if randf() < 0.5 else 0.0
			tail = some(0.4, 1.4) if randf() < 0.5 else 0.0
	elif rabbit and randf() >= 0.6:
		_do(&"rest", some(1, 3) * pace)
	else:
		_do(&"eat", (some(1, 2.6) if rabbit else some(2.2, 5)) * pace)


func _do(what: StringName, secs: float) -> void:
	act = what
	act_t = 0.0
	act_for = secs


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


## An ear flicks twice, quick.
func _flick() -> bool:
	return ear > 0.24 or ear > 0.0 and ear < 0.1


## js/critters.js furFrame, js/critters2.js fur2Frame.
func _picture() -> int:
	return _rabbit() if rabbit else _deer()


enum { SIT, NIBBLE, UP, KICK, STRETCH, LAND, EAR, UP_EAR, WASH, WASH2 }

func _rabbit() -> int:
	var b := fmod(bound, 1.0)
	if doing == &"run":
		return LAND if b < 0.17 or b > 0.86 else KICK if b < 0.36 else STRETCH
	if doing == &"sit":
		match act:
			&"eat":
				return NIBBLE if int(act_t * 7.0) % 2 else SIT
			&"up":
				if act_t < 0.12 or act_t > act_for - 0.12:
					return EAR
				if wash and act_t > 0.6 and act_t < act_for - 0.5:
					return WASH if int(act_t * 6.0) % 2 else WASH2
				return UP_EAR if _flick() else UP
		return EAR if _flick() else SIT
	if gait >= 0.0 and doing == &"back":
		return KICK if gait > 0.05 and gait < 0.13 else STRETCH if gait >= 0.13 and gait < 0.24 else LAND if gait >= 0.24 and gait < 0.32 else SIT
	if nibble > 0.0 and doing != &"hide":
		return UP if sniff else NIBBLE if int(life.time * 8.0) % 2 else SIT
	return SIT


enum { D_UP, D_GRAZE, D_GATHER, D_KICK, D_FLY, D_LAND, D_WALK, D_EAR = 10, D_LOOK, D_TAIL, D_MID, D_TUG, D_GRAZE_EAR, D_GRAZE_WALK }

func _deer() -> int:
	var b := fmod(bound, 1.0)
	if still:
		return D_GRAZE
	if doing == &"run":
		return D_GATHER if b < 0.17 else D_KICK if b < 0.36 else D_FLY if b < 0.8 else D_LAND
	if doing == &"hide":
		return D_UP
	if doing == &"back" and gait >= 0.0:
		return (D_GRAZE_WALK if local and grazing else D_WALK) + int(gait / 3.0) % 4
	if head < 0.25:
		if act != &"eat":
			return D_GRAZE
		var u := fmod(act_t, 1.7)
		return D_GRAZE_EAR if _flick() else D_TUG if u < 0.9 and int(u / 0.18) % 2 else D_GRAZE
	if head < 0.8:
		return D_MID
	if _flick():
		return D_EAR
	if doing == &"sit" and not alert:
		if look_at_you > 0.0 and act_t > look_at_you and act_t < look_at_you + 1.0:
			return D_LOOK
		if tail > 0.0 and act_t > tail and act_t < tail + 0.6 and int((act_t - tail) * 7.0) % 2 == 0:
			return D_TAIL
	return D_UP
