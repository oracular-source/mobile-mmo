class_name SoundAmbience
extends RefCounted
## Scenery sounds (web js/ambience.js ambStep, ambFire): each spot of the area fires now and then from one of its sources you
## can see (birds in the trees, the campfire, the creek), or from the rat nearest you, or from nowhere (one far squeak).
## Also the splash when anyone steps into the creek (web render.js wading). Left out until Godot draws them: moths, frogs,
## crows, songbirds, sparks, falling drips and dirt.

const EVERY := 0.25                  # s between looks, like the web
const WADE_NEAR := 80.0              # the splash carries 5 tiles

var state: GameState
var voices: SoundVoices
var _spots: Array = []
var _next := PackedFloat32Array()
var _look := 0.0
var _wet := {}                       # actor id -> standing in water
var _later: Array[Shot] = []         # the rest of a burst
var _splashes := PackedFloat32Array([-9, -9, -9, -9])


class Shot:
	extends RefCounted
	var at := -1.0
	var id := ""
	var x := 0.0
	var y := 0.0
	var vol := 0.0
	var far := false


func setup(s: GameState, v: SoundVoices) -> void:
	state = s
	voices = v
	for i in 16:
		_later.append(Shot.new())


func enter(area: String) -> void:
	_spots = voices.board.areas.get(area, {}).get("spots", [])
	_next.resize(_spots.size())
	for i in _spots.size():
		_next[i] = voices.now + float(_spots[i].every[0]) * randf() + float(_spots[i].first)
	_wet.clear()
	for l in _later:
		l.at = -1.0


## view: how much of the map is on screen (game px).
func tick(me: int, view: Vector2) -> void:
	for l in _later:
		if l.at >= 0.0 and voices.now >= l.at:
			l.at = -1.0
			voices.at(l.id, l.x, l.y, l.vol)
	if voices.now < _look:
		return
	_look = voices.now + EVERY
	for i in _spots.size():
		if voices.now >= _next[i]:
			_next[i] = voices.now + randf_range(_spots[i].every[0], _spots[i].every[1])
			_fire(_spots[i], view)
	_wade(state.player(me))
	for m in state.mobs:
		if not m.dead and m.pos().distance_squared_to(voices.ear) < WADE_NEAR * WADE_NEAR:
			_wade(m)


func _fire(s: Dictionary, view: Vector2) -> void:
	var vol := randf_range(s.roll[0], s.roll[1])
	if s.get("far", false):
		voices.far_off(s.s, vol, randf_range(-1.0, 1.0) / 0.6)
		return
	var from := _nearest(s.mobs) if s.has("mobs") else _one_in_view(s.src, s.s, view)
	if from == Vector2.INF:
		return
	var n := randi_range(int(s.burst[0]), int(s.burst[1]))
	var wait := 0.0
	for i in n:
		if i == 0:
			voices.at(s.s, from.x, from.y, vol)
		else:
			for l in _later:
				if l.at < 0.0:
					l.at = voices.now + wait
					l.id = s.s
					l.x = from.x
					l.y = from.y
					l.vol = vol
					break
		wait += randf_range(s.burst_gap[0], s.burst_gap[1])


## A random source within hearing that is on screen (a little past its edge counts, so a fire fades out instead of cutting).
func _one_in_view(src: Array, id: String, view: Vector2) -> Vector2:
	var tile: float = voices.board.tile
	var reach := float(voices.board.sounds[id].reach.range) * tile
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


func _nearest(types: Array) -> Vector2:
	var best := Vector2.INF
	var bd := INF
	for m in state.mobs:
		var d := m.pos().distance_squared_to(voices.ear)
		if d < bd and not m.dead and types.has(String(m.type)):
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
