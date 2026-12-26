class_name Travel
extends RefCounted
## Going from one area to another (world.js checkPortals + enterZone, path.js rimStep). The rules decide that you leave
## and where you arrive; the swap itself happens between ticks (`apply`), never while players and monsters are being
## thought for. The screen hears `area_changed` and draws the new place.
##
## One GameState is one area's live world. Solo, the state changes area with you. Playing together, the host keeps one per area
## somebody is in, and worlds.gd hands players over; nothing else has to know.

const GUARD_S := 1.0                 # the exit you arrive by sleeps this long, so you can't flicker in and out
const RIM_REACH := 6.0               # path.js RIM: px from the hole's edge
const RIM_TAP_REACH := 16.0          # the same for a walk you started by tapping the hole
const RIM_HOLD := 0.15               # seconds of pushing at it
const RIM_INTO := 0.6                # how straight at its middle you must push


## Once per player tick, after they moved: have they stepped onto a way out?
static func tick(s: GameState, p: PlayerModel, dt: float) -> void:
	if s.map.exits.is_empty() or not s.travel.is_empty():
		return
	var ex := _exit_under(s, p, dt)
	if p.exit_guard >= 0 and s.time - p.exit_guard_t >= GUARD_S:
		if ex == p.exit_guard:
			p.at_exit = -1
		p.exit_guard = -1
	if ex == p.at_exit:
		return
	p.at_exit = ex
	if ex < 0 or ex == p.exit_guard:
		return
	var e: Dictionary = s.map.exits[ex]
	if AreaStore.has(e.to):
		s.travel = {"player": p.id, "to": e.to, "at": e.get("at", "")}
		s.travel.merge(_landing(s, p, e))
	else:
		s.events.emit(&"exit_closed", {"player": p.id, "to": e.to})


## js/join.js joinCross: over a joined border you carry on at the very same spot of the shared ground. Other ways out may
## name the tile you step out on (land_tile), the far side of a gate.
static func _landing(s: GameState, p: PlayerModel, e: Dictionary) -> Dictionary:
	var out := {}
	if e.has("land_tile") and e.land_tile.size() == 2:
		out.land = Vector2(e.land_tile[0], e.land_tile[1]) * GameMap.T
	if e.has("joined"):
		for j: Dictionary in s.map.joins:
			if j.map == e.to and j.side == e.joined:
				out.shift = Vector2(j.dx, j.dy) * GameMap.T
	return out


static func _exit_under(s: GameState, p: PlayerModel, dt: float) -> int:
	var here := Vector2i(int(floor(p.x / GameMap.T)), int(floor(p.y / GameMap.T)))
	var rim := -1
	for i in s.map.exits.size():
		var e: Dictionary = s.map.exits[i]
		if e.get("rim", false):
			if _stepping_in(e, p):
				rim = i
		elif s.map.exit_tiles.get(here, -1) == i:
			return i
	# A hole wants a moment of pushing toward its middle, so brushing past the edge never drops you in.
	if rim < 0:
		p.rim_t = 0.0
		return -1
	p.rim_t += dt
	return rim if p.rim_t >= RIM_HOLD or p.exit_tap == rim else -1


static func _stepping_in(e: Dictionary, p: PlayerModel) -> bool:
	var d := pit_distance(e, p.pos())
	if p.exit_tap >= 0 and d <= RIM_TAP_REACH and (not p.has_goal() or d <= RIM_REACH):
		return true
	if p.steer == Vector2.ZERO or d > RIM_REACH:
		return false
	var to := Vector2(e.pit_center[0], e.pit_center[1]) - p.pos()
	return p.steer.normalized().dot(to.normalized()) >= RIM_INTO


## How far a spot is from a hole's edge (0 = on it).
static func pit_distance(e: Dictionary, at: Vector2) -> float:
	var best := INF
	for r: Array in e.pit_px:
		var near := Vector2(clampf(at.x, r[0], r[2]), clampf(at.y, r[1], r[3]))
		best = minf(best, near.distance_to(at))
	return best


## The hole a tap landed on, or -1: a tapped hole is walked up to and stepped into.
static func tapped_pit(m: GameMap, at: Vector2) -> int:
	for i in m.exits.size():
		var b: Array = m.exits[i].get("pit_box_px", [])
		if not b.is_empty() and Rect2(b[0], b[1], b[2] - b[0], b[3] - b[1]).has_point(at):
			return i
	return -1


## Between ticks: carry out a requested trip.
static func apply(s: GameState) -> void:
	if s.travel.is_empty():
		return
	var t := s.travel
	s.travel = {}
	var p := s.player(t.player)
	if p == null or p.dead:                          # something caught you on the doorstep: you stay
		return
	if s.worlds:                                     # playing together: maybe only you go (worlds.gd)
		s.worlds.trip(s, p, t)
	else:
		go(s, p, t.to, t.at, t)


## Puts the player into an area. `by`: the exit there you come out of ("" = the way back to where you were, or its start).
static func go(s: GameState, p: PlayerModel, to: String, by := "", how := {}) -> bool:
	var was := leaving(s, p)
	if not (how.has("shift") and NextDoor.cross(s, to)) and not s.enter_area(to):   # on foot over a joined border: who you saw is there
		return false
	land(s, p, was, to, by, how)
	return true


## What a player carries over from where they were.
static func leaving(s: GameState, p: PlayerModel) -> Dictionary:
	return {"at": p.pos(), "steer": p.steer, "goal": p.goal, "from": s.map.id if s.map else "", "chased": s.map != null and Combat.in_combat(s, p)}


## Stands a player in the area this GameState is in now, by the way in. to "": not the place they set out for (friends are
## on another floor), so at its start.
static func land(s: GameState, p: PlayerModel, was: Dictionary, to: String, by := "", how := {}) -> void:
	var from: String = was.from if to != "" else ""
	var ex := -1
	for i in s.map.exits.size():
		var e: Dictionary = s.map.exits[i]
		if (by != "" and e.name == by) or (by == "" and ex < 0 and from != "" and e.to == from):
			ex = i
	var at := s.map.start
	if ex >= 0:
		at = Vector2(s.map.exits[ex].arrive_px[0], s.map.exits[ex].arrive_px[1])
	if how.has("land"):
		at = how.land
	var joined := false
	if how.has("shift"):
		var same: Vector2 = was.at + how.shift
		joined = not s.map.blocked(same.x, same.y)       # the two maps disagree there: the exit's own landing spot
		at = same if joined else at
	place(s, p, at)
	Pets.owner_moved(s, p)
	if joined:                                       # still walking the way you were
		p.steer = was.steer
		p.goal = was.goal + how.shift if was.goal != Vector2.INF else was.goal
	p.at_exit = ex
	p.exit_guard = ex
	p.at_summon = -1
	p.exit_guard_t = s.time
	Combat.arrive_safe(s, p)
	s.events.emit(&"area_changed", {"player": p.id, "area": s.map.id, "from": was.from, "chased": was.chased, "joined": joined, "shift": how.get("shift", Vector2.ZERO)})


## Stands the player at a spot with nothing carried over from where they were: no target, walk, cast or stun.
static func place(s: GameState, p: PlayerModel, at: Vector2) -> void:
	p.x = at.x
	p.y = at.y
	p.goal = Vector2.INF
	p.steer = Vector2.ZERO
	p.wp = {}
	p.target_id = -1
	p.auto_attack = p.auto_always
	p.held_id = -1
	p.prev_id = -1
	p.cast = {}
	p.queued = {}
	p.late_hits.clear()
	p.heading = Vector2.ZERO
	p.stun_t = 0.0
	p.exit_tap = -1
	p.rim_t = 0.0
	p.set_pose(&"idle", s.time)
