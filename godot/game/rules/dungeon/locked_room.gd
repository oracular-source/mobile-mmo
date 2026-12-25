class_name LockedRoom
extends RefCounted
## The Drowned Prior's chamber (world.js checkLocks, resetLocks): a couple of steps in, the portcullis drops behind you and
## his pool rises over the whole floor in 3 s. His end drains it and lifts the door. Nobody left alive in there: the water
## sinks back and the door opens, so the next try starts the same.
## For the screen: door, room (tiles), shut, shut_at, opened_at, done (his fires go out while it's shut: js/priorlights.js,
## looks only, no rule reads them). Events: lock_shut {x, y}, lock_opened {x, y, won}.
## To do when pets are in: one left outside comes in with its owner as the door drops (world.js:779).

const RISE_SECS := 3.0               # world.js:735 RISE.dur

var door: Rect2i
var room: Rect2i
var boss: int = -1                   # his spawn
var shut: bool = false
var done: bool = false
var shut_at: float = -INF
var opened_at: float = -INF


func tick(s: GameState) -> void:
	if done:
		return
	if shut:
		if not _anyone(s, func(p: PlayerModel) -> bool: return room.has_point(AreaRooms.tile_of(p))):
			_lift(s, false)
		return
	# It drops once everyone here is well inside (nobody shut out by accident), or as soon as he's pulled with anyone inside.
	if not _anyone(s, _well_inside):
		return
	var sp := AreaRooms.spawn_at(s, boss)
	var fighting := sp != null and sp.mob != null and not sp.mob.dead and sp.mob.state == &"chase"
	if not fighting and _anyone(s, func(p: PlayerModel) -> bool: return not _well_inside(p)):
		return
	_slam(s)


## In the room and off the doorstep, so the door lands behind you, not on you.
func _well_inside(p: PlayerModel) -> bool:
	var at := AreaRooms.tile_of(p)
	var mid := (door.position.x + door.end.x - 1) / 2.0
	return room.has_point(at) and not (absi(at.y - door.position.y) < 2 and absf(at.x - mid) < 2.5)


static func _anyone(s: GameState, f: Callable) -> bool:
	for pid: int in s.players:
		if not s.players[pid].dead and f.call(s.players[pid]):
			return true
	return false


func _slam(s: GameState) -> void:
	shut = true
	shut_at = s.time
	s.map.shut_tiles(door)
	# Nearest the middle first: the pool spreads to the walls.
	var mid := (Vector2(room.position) + Vector2(room.end) - Vector2.ONE) / 2.0
	var list: Array[Dictionary] = []
	var far := 0.01
	for c in Flood.dry_floor(s.map, room):
		var d := ((Vector2(c) - mid) / Vector2(room.size)).length()
		far = maxf(far, d)
		list.append({"x": c.x, "y": c.y, "at": d})
	for q in list:
		q.at = RISE_SECS * q.at / far
	_say(s, &"lock_shut", {})
	s.rooms.flood.start_rise(s, list)


## He's gone: all the water with him, his old pool too.
func boss_died(s: GameState, spawn: int) -> void:
	if spawn != boss or done:
		return
	done = true
	s.rooms.flood.drain(s, (Vector2(room.position) + Vector2(room.end)) / 2.0 * GameMap.T, Flood.DRAIN_SECS, true)
	if shut:
		_lift(s, true)


## Everyone who was in there is dead or gone.
func give_up(s: GameState) -> void:
	if shut and not done:
		_lift(s, false)


func _lift(s: GameState, won: bool) -> void:
	shut = false
	opened_at = s.time
	s.map.open_tiles(door)
	if not won:
		s.rooms.flood.sink_now(s)
	_say(s, &"lock_opened", {"won": won})


func _say(s: GameState, what: StringName, d: Dictionary) -> void:
	d["x"] = (door.position.x + door.size.x / 2.0) * GameMap.T
	d["y"] = door.position.y * GameMap.T + 8.0
	s.events.emit(what, d)
