class_name NextDoor
extends RefCounted
## The areas over a joined border, alive while you can see them (BORDER1; the web's js/past.js, js/join.js). Each one is a GameState
## with nobody in it (GameState.next), so its monsters stroll and its townsfolk stand as always, and nothing here can reach them:
## targets, spells, pets, noticing and bars all read your own state's monsters.
##
## Walk over the border and the two states trade places: what you saw is what you meet (same spots, levels, health), and what you
## leave stays behind the line. Fights are dropped and whoever chased you walks home. The dead stay dead and come back on their usual
## clock, on both sides. Any other way in (a gate, waking after death) makes an area fresh, as always.
##
## Only when you play alone: together, a friend may stand in that area for real (worlds.gd). It costs little: nothing thinks while you
## are far from the line, and then only who is near it, on a route or walking home.

const T := GameMap.T
const SEE := 24.0 * T                # you, this near the line: they move
const LIVE := 30.0 * T               # they, this near it


static func allowed(s: GameState) -> bool:
	return s.worlds == null and not s.players.values().any(func(p: PlayerModel) -> bool: return p.visitor)


## Every neighbour's crowd, made now if it isn't there. The screen asks for this while it is black, so walking never stops for it.
static func open(s: GameState) -> void:
	if not allowed(s):
		s.next.clear()
		return
	for j: Dictionary in s.map.joins:
		if not s.next.has(j.map) and AreaStore.has(j.map):
			var w := GameState.new(s.tuning)
			w.share(s)
			w.rng.seed_to(s.map.w * 1000 + s.tick_n % 100003 + s.next.size() * 7)   # its own dice: a fight here never rolls differently for it
			w.enter_area(j.map)
			s.next[j.map] = w


## Once a rules tick, after your own area.
static func tick(s: GameState, dt: float) -> void:
	if s.map.joins.is_empty() or s.players.is_empty():
		return
	open(s)
	for j: Dictionary in s.map.joins:
		var w: GameState = s.next.get(j.map)
		if w == null or w.tick_n == s.tick_n:        # two borders to one area: once is enough
			continue
		w.time = s.time
		w.tick_n = s.tick_n
		for sp in w.spawns:
			if sp.mob == null and sp.timer < INF:
				sp.timer -= dt
				if sp.timer <= 0.0:
					w.spawn(sp)
		var line := line_of(s.map, j)
		var seen := s.players.values().any(func(p: PlayerModel) -> bool: return absf(_along(j, p.pos()) - line) < SEE)
		var there := line + _along(j, shift_of(j))   # the line in their own px
		for m in w.mobs:
			if m.state == &"return" or seen and (absf(_along(j, m.pos()) - there) < LIVE or not m.sp.route.is_empty() or m.sp.follow):
				MonsterBehaviours.tick_mob(w, m, dt)
			else:
				m.moved = false


## Over a joined border on foot: the crowd you saw is yours now, and the one you leave waits behind the line. False = nobody was there.
static func cross(s: GameState, to: String) -> bool:
	var w: GameState = s.next.get(to)
	if w == null or not allowed(s):
		return false
	var from := s.map.id
	if s.rooms:
		s.run.leaving(s)
	s.trade(w)
	s.next.erase(to)
	_settle(w)
	for id: String in s.next.keys():
		if not _meets(s.map, id):
			s.next.erase(id)
	if _meets(s.map, from):
		s.next[from] = w
	s.rooms.entered(s)
	return true


## Nobody fights across the line (js/past.js herdCalm).
static func _settle(w: GameState) -> void:
	w.timers.clear()
	w.grounds.clear()
	w.hazards.clear()
	Folk.enter(w)                                    # whoever came visiting goes too
	var stay: Array[MobModel] = w.mobs.filter(func(m: MobModel) -> bool: return not m.dead and m.sp and m.sp.mob == m and w.spawns.has(m.sp))
	w.mobs = stay
	for sp in w.spawns:
		if sp.mob and not w.mobs.has(sp.mob):
			sp.mob = null
	for m in w.mobs:
		m.threat.clear()
		m.pet_threat.clear()
		m.parked.clear()
		m.dots.clear()
		m.casting = {}
		m.pet_id = -1
		m.pet_hit = false
		m.pdmg = 0.0
		m.odmg = 0.0
		for k: StringName in [&"root", &"snare", &"stun", &"mez", &"fear", &"lost", &"aslow", &"discord", &"calm", &"mark"]:
			m.set(k, 0.0)
		m.arr_calm = false
		m.near = false
		if m.state != &"idle":
			m.state = &"return"


## Where a joined border runs, on this map's px (js/join.js: the top or left edge of the lower or right map).
static func line_of(_m: GameMap, j: Dictionary) -> float:
	return -float(j.dy) * T if j.side == "south" else -float(j.dx) * T if j.side == "east" else 0.0


## How far a spot is from a joined border, px.
static func how_far(m: GameMap, j: Dictionary, at: Vector2) -> float:
	return absf(_along(j, at) - line_of(m, j))


## This map's px to theirs.
static func shift_of(j: Dictionary) -> Vector2:
	return Vector2(j.dx, j.dy) * T


static func _along(j: Dictionary, at: Vector2) -> float:
	return at.y if j.side in ["north", "south"] else at.x


static func _meets(m: GameMap, id: String) -> bool:
	return m.joins.any(func(j: Dictionary) -> bool: return j.map == id)


## For the screen: [neighbour, how far its px are from ours], one per area.
static func seen_from(s: GameState) -> Array:
	var out := []
	var had := {}
	for j: Dictionary in s.map.joins:
		if s.next.has(j.map) and not had.has(j.map):
			had[j.map] = true
			out.append([s.next[j.map], -shift_of(j)])
	return out
