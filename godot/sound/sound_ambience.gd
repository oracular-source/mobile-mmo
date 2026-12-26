class_name SoundAmbience
extends RefCounted
## Scenery sounds (web js/ambience.js ambStep, ambFire): each spot of the area fires now and then from one of its sources you
## can see (birds in the trees, the campfire, the creek), or from the rat nearest you, or from nowhere (one far squeak).
## Also what you see happen: an animal (critter, called by the small life in screen/fx/life), townsfolk on the frame their
## hammer lands, straw under a foot, the splash when anyone steps into the creek.

const EVERY := 0.25                  # s between looks, like the web
const BREEZE := [[-95.0, 0.5], [-25.0, 1.0], [70.0, 0.55]]     # where a gust rustles as it passes you: px across from you, how loud
const WADE_NEAR := 80.0              # the splash carries 5 tiles

var bell: Callable                   # (wait, gap, strokes): the graveyard bell is about to ring, so the screen can swing it
var wind: WorldWind                  # this area's, null indoors
var _rustled := 9                    # how many of BREEZE this gust has done
var _origin_x := 0.0
var state: GameState
var voices: SoundVoices
var _spots: Array = []
var _next := PackedFloat32Array()
var _look := 0.0
var _wet := {}                       # actor id -> standing in water
var _later: Array[Shot] = []         # the rest of a burst
var _folk: Array = []                # Town 1's: [entry of board.folk, FolkModel, its own beat, where its loop was]
var _steps := {}                     # the area's straw: board.areas[area].steps
var _walked := {}                    # actor id -> [where its last step sounded, when the next may]
var _did := {}                       # critter kind -> when it was heard lately
var _splashes := PackedFloat32Array([-9, -9, -9, -9])


class Shot:
	extends RefCounted
	var at := -1.0
	var id := ""
	var x := 0.0
	var y := 0.0
	var vol := 0.0
	var pitch := 1.0
	var reach := {}


func setup(s: GameState, v: SoundVoices) -> void:
	state = s
	voices = v
	for i in 24:
		_later.append(Shot.new())


func enter(area: String) -> void:
	_spots = voices.board.areas.get(area, {}).get("spots", [])
	_next.resize(_spots.size())
	for i in _spots.size():
		_next[i] = voices.now + float(_spots[i].every[0]) * randf() + float(_spots[i].first)
	_wet.clear()
	_walked.clear()
	_did.clear()
	_steps = voices.board.areas.get(area, {}).get("steps", {})
	_folk.clear()
	for i in state.folk.size():
		var n: FolkModel = state.folk[i]
		if voices.board.folk.has(String(n.kind)):
			_folk.append([voices.board.folk[String(n.kind)], n, i * 0.37 * 7.0, -1.0])     # area_bits.gd: the same beat
	for l in _later:
		l.at = -1.0


## The area's wind (slice.gd, once it is on screen); origin: its ground picture's.
func breeze_from(w: WorldWind, origin: Vector2) -> void:
	wind = w
	_origin_x = origin.x
	_rustled = 9
	if wind:
		voices.want(["amb_leaves"])


## A gust is heard crossing: faint on one side, at its fullest as it reaches you, faint on the other (owner, Dec 25: a very
## quiet rustle that grows as it comes). The screen's own gust sets the time, so the leaves you see are the ones you hear.
func _breeze() -> void:
	if not is_instance_valid(wind) or not wind.blowing():
		_rustled = 0
		return
	var front := wind.front() - _origin_x - voices.ear.x
	while _rustled < BREEZE.size() and front >= BREEZE[_rustled][0]:
		if front < BREEZE[_rustled][0] + 40.0:       # walked into it halfway: only what is still to come
			voices.at("amb_leaves", voices.ear.x + BREEZE[_rustled][0], voices.ear.y, BREEZE[_rustled][1] * wind.strength)
		_rustled += 1


## view: how much of the map is on screen (game px).
func tick(me: int, view: Vector2) -> void:
	for l in _later:
		if l.at >= 0.0 and voices.now >= l.at:
			l.at = -1.0
			voices.at(l.id, l.x, l.y, l.vol, l.pitch, l.reach)
	_people()
	_breeze()
	if not _steps.is_empty():
		_step(state.player(me))
		for m in state.mobs:
			if not m.dead:
				_step(m)
	if voices.now < _look:
		return
	_look = voices.now + EVERY
	for i in _spots.size():
		var lead: float = _spots[i].get("lead", 0.0)     # booked this early: what makes the sound starts to move first
		if voices.now + lead >= _next[i]:
			_next[i] = voices.now + lead + randf_range(_spots[i].every[0], _spots[i].every[1])
			_fire(_spots[i], view, lead)
	_wade(state.player(me))
	for m in state.mobs:
		if not m.dead and m.pos().distance_squared_to(voices.ear) < WADE_NEAR * WADE_NEAR:
			_wade(m)


func _fire(s: Dictionary, view: Vector2, lead: float) -> void:
	var vol := randf_range(s.roll[0], s.roll[1])
	if s.get("far", false):
		voices.far_off(s.s, vol, randf_range(-1.0, 1.0) / 0.6)
		return
	var from := Vector2.INF
	if s.has("mobs"):
		from = _nearest(s.mobs, s.get("rest", false))
	elif s.has("room"):                      # anywhere close by
		from = voices.ear + Vector2.from_angle(randf() * TAU) * randf_range(2, 6) * float(voices.board.tile)
	else:
		from = _one_in_view(s.src, _reach(s), Vector2.INF if s.has("anywhere") else view)
	if from == Vector2.INF:
		return
	if s.s == "orb_hum":
		voices.hum(s.s, from.x, from.y)
		return
	var n := randi_range(int(s.burst[0]), int(s.burst[1]))
	var gap := randf_range(s.burst_gap[0], s.burst_gap[1])
	if lead > 0.0 and bell.is_valid() and from.distance_to(voices.ear) < _reach(s):
		bell.call(lead, gap, n)
	var wait := lead
	for i in n:
		_book(wait, s.s, from, vol, s.get("pitch", 1.0), s.get("reach", {}))
		wait += gap
		gap = randf_range(s.burst_gap[0], s.burst_gap[1])


func _reach(s: Dictionary) -> float:
	return float(s.get("reach", voices.board.sounds[s.s].reach).range) * float(voices.board.tile)


## Now, or in a moment.
func _book(wait: float, id: String, from: Vector2, vol: float, pitch := 1.0, reach := {}) -> void:
	if wait <= 0.0:
		voices.at(id, from.x, from.y, vol, pitch, reach)
		return
	for l in _later:
		if l.at < 0.0:
			l.at = voices.now + wait
			l.id = id
			l.x = from.x
			l.y = from.y
			l.vol = vol
			l.pitch = pitch
			l.reach = reach
			return


## Something small did something (js/ambience.js ambCritter): its sounds, from where it is. A flock is held to a few at once.
func critter(what: String, from: Vector2) -> void:
	var c: Dictionary = voices.board.critters.get(what, {})
	if c.is_empty() or not voices.awake:
		return
	var lately: Array = _did.get_or_add(what, [])
	while not lately.is_empty() and voices.now - float(lately[0]) >= float(c.window):
		lately.pop_front()
	if lately.size() >= int(c.max):
		return
	lately.append(voices.now)
	var wait := randf_range(c.delay[0], c.delay[1])
	for i in c.s.size():
		if randf() < float(c.chance[i]):
			_book(wait + float(c.at[i]), c.s[i], from, randf_range(c.roll[0], c.roll[1]), c.pitch[i], voices.board.sounds[c.s[0]].reach)


## Townsfolk: the hammer rings, the coin is flipped, on the frame you see it (js/ambience.js ambFolk).
func _people() -> void:
	for f: Array in _folk:
		var now := fmod(Time.get_ticks_msec() / 1000.0 + float(f[2]), float(f[0].loop))
		var last: float = f[3]
		f[3] = now
		if last < 0.0 or f[1].walking():        # on a walk they aren't at their work
			continue
		for e: Dictionary in f[0].at:
			var t: float = e.t
			if (t > last and t <= now if last <= now else t > last or t <= now) and randf() < float(e.chance):
				voices.at(e.s, f[1].x, f[1].y, e.vol)


## Straw under a foot: one rustle a step, from whoever walks across it (js/ambience.js ambSteps). A shove or a sway doesn't count.
func _step(a: Actor) -> void:
	if a == null:
		return
	var at := a.pos()
	if not _walked.has(a.id):
		_walked[a.id] = [at, 0.0]
	var w: Array = _walked[a.id]
	if at.distance_to(w[0]) < float(_steps.stride):
		return
	var on := false
	for b: Array in _steps.boxes:
		on = on or at.x >= b[0] and at.x <= b[2] and at.y >= b[1] and at.y <= b[3]
	if not on:
		w[0] = at
	elif voices.now >= w[1]:
		w[0] = at
		w[1] = voices.now + float(_steps.every)
		voices.at(_steps.s, at.x, at.y, randf_range(_steps.roll[0], _steps.roll[1]))


## A random source within hearing that is on screen (a little past its edge counts, so a fire fades out instead of cutting).
func _one_in_view(src: Array, reach: float, view: Vector2) -> Vector2:
	var tile: float = voices.board.tile
	var half := view / 2.0 + Vector2.ONE * tile * float(voices.board.dist.edge)
	var pick := Vector2.INF
	var seen := 0
	for i in range(0, src.size(), 2):
		var dx := absf(src[i] - voices.ear.x)
		var dy := absf(src[i + 1] - voices.ear.y)
		if dx < half.x and dy < half.y and dx * dx + dy * dy < reach * reach:
			seen += 1
			if randi() % seen == 0:
				pick = Vector2(src[i], src[i + 1])
	return pick


## The nearest live monster of these types. rest: only one that isn't fighting.
func _nearest(types: Array, rest: bool) -> Vector2:
	var best := Vector2.INF
	var bd := INF
	for m in state.mobs:
		var d := m.pos().distance_squared_to(voices.ear)
		if d < bd and not m.dead and types.has(String(m.type)) and not (rest and m.state == &"chase"):
			bd = d
			best = m.pos()
	return best


func _wade(a: Actor) -> void:
	if a == null:
		return
	var wet := state.map.slow_at(a.x, a.y)
	if wet and not _wet.get(a.id, false):
		var b: Dictionary = voices.board.sounds.splash_in
		for i in _splashes.size():           # at most 4 within 0.6 s
			if voices.now - _splashes[i] > float(b.window):
				_splashes[i] = voices.now
				voices.at("splash_in", a.x, a.y, randf_range(b.roll[0], b.roll[1]))
				break
	_wet[a.id] = wet
