class_name Flood
extends RefCounted
## Water that rises over a room's floor and goes again (world.js riseStep, drainFlood, drainTick, finaleDrain, finaleDrainSlow).
## One per area (AreaRooms.flood). It changes wading ground through GameMap.set_slow and nothing else: walls, doors and walk
## grids are not its business. How it looks is the screen's: it reads the fields below.
##
## For the screen: state, t, rising / wet / draining ({x, y, at, pool}: tile, seconds on `t` when it turns, pool = it was water
## from the start), center (px, where it drains to), drained. Tiles turn in steps, as on the web; draw the edge smoothly
## from `at` and `t`. A drained pool tile stays grimy wet stone; every other tile gets its own floor back (PRIOR4).
## Events: flood_rises {n}, flood_full, flood_drains {x, y, n}, flood_gone {pool}, flood_sank.

const RISE_STEP := 0.4               # world.js:735 RISE.step: how often the rising water takes its next tiles
const DRAIN_STEP := 0.25             # world.js:716 DRAIN.step
const DRAIN_SECS := 4.0              # DRAIN.dur

enum State { DRY, RISING, FULL, DRAINING }

var map: GameMap
var state: State = State.DRY
var t: float = 0.0                   # seconds since it began to rise or drain
var rising: Array[Dictionary] = []   # still to come, soonest first
var wet: Array[Dictionary] = []      # risen: wading ground now
var draining: Array[Dictionary] = [] # still wet, soonest dry first
var center := Vector2.ZERO
var drained: bool = false            # the pool that was there from the start is gone too
var _secs: float = 0.0
var _last: float = 0.0


func _init(m: GameMap) -> void:
	map = m


## Every open, dry floor tile of a room (tiles, both corners in). Things standing on the floor keep their tile dry.
static func dry_floor(m: GameMap, room: Rect2i) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for y in range(room.position.y, room.end.y):
		for x in range(room.position.x, room.end.x):
			if m.is_open(x, y) and m.slow_tile[y * m.w + x] == 0:
				out.append(Vector2i(x, y))
	return out


## The water starts to rise. tiles: [{x, y, at}], `at` = seconds from now when that tile turns to wading water.
func start_rise(s: GameState, tiles: Array[Dictionary]) -> void:
	rising = tiles.duplicate()
	rising.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.at < b.at)
	wet = []
	draining = []
	state = State.RISING
	t = 0.0
	_last = 0.0
	s.events.emit(&"flood_rises", {"n": rising.size()})


## What is still to come arrives evenly within `secs` (the finale won mid-rise, world.js finishFinale).
func hurry(secs: float) -> void:
	for i in rising.size():
		rising[i].at = minf(rising[i].at, t + secs * (i + 1) / rising.size())


## Gone at once, back to how it was before it rose (you died in it).
func sink_now(s: GameState) -> void:
	if state == State.DRY:
		return
	for q in wet + draining:
		map.set_slow(q.x, q.y, map.slow_as_built(q.x, q.y) and not drained)
	_dry()
	s.events.emit(&"flood_sank")


## Runs out over `secs` toward `to` (px): the edges dry first, the middle last. with_pool: the water that was there from the
## start goes too (the Drowned Prior's death), otherwise only what rose. False = there was nothing to drain.
func drain(s: GameState, to: Vector2, secs := DRAIN_SECS, with_pool := false) -> bool:
	var list: Array[Dictionary] = []
	if with_pool:
		for y in map.h:
			for x in map.w:
				if map.slow_tile[y * map.w + x] == 1:
					list.append({"x": x, "y": y, "pool": map.slow_as_built(x, y)})
	else:
		for q in wet:
			list.append({"x": q.x, "y": q.y, "pool": false})
	if list.is_empty():
		if not with_pool:
			_dry()
		return false
	var far := 0.01
	for q in list:
		q.d = Vector2(q.x + 0.5, q.y + 0.5).distance_to(to / GameMap.T)
		far = maxf(far, q.d)
	for q in list:
		q.at = secs * (1.0 - q.d / far) * 0.9        # the last tenth is the pool in the middle going down
	list.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.at < b.at)
	rising = []
	wet = []
	draining = list
	center = to
	state = State.DRAINING
	t = 0.0
	_last = 0.0
	_secs = secs
	s.events.emit(&"flood_drains", {"x": to.x, "y": to.y, "n": list.size()})
	return true


## Once per game tick while its area is the one being played.
func tick(s: GameState, dt: float) -> void:
	if state == State.RISING:
		t += dt
		if t - _last < RISE_STEP and not rising.is_empty() and rising[-1].at > t:
			return
		_last = t
		while not rising.is_empty() and rising[0].at <= t:
			var q: Dictionary = rising.pop_front()
			map.set_slow(q.x, q.y, true)
			wet.append(q)
		if rising.is_empty():
			state = State.FULL
			s.events.emit(&"flood_full")
	elif state == State.DRAINING:
		t += dt
		if t - _last < DRAIN_STEP and not draining.is_empty():
			return
		_last = t
		while not draining.is_empty() and draining[0].at <= t:
			var q: Dictionary = draining.pop_front()
			map.set_slow(q.x, q.y, false)
			drained = drained or q.pool
		if draining.is_empty() and t >= _secs:
			_dry()
			s.events.emit(&"flood_gone", {"pool": drained})


## A drain that nobody is there to watch is simply over.
func finish_drain() -> void:
	for q in draining:
		map.set_slow(q.x, q.y, false)
		drained = drained or q.pool
	if state == State.DRAINING:
		_dry()


func _dry() -> void:
	rising = []
	wet = []
	draining = []
	state = State.DRY
