class_name AreaRooms
extends RefCounted
## What an area's rooms remember: seals, locked rooms, barred gates, chests, water, and in a dungeon who is dead for good.
## One per area, made the first time you walk in and kept by DungeonRun; GameState.rooms is the one you're in.
## Everything here ticks from one line in HostAuthority.step and hears of a kill through one world reaction (killed).

var seals: Array[Seal] = []
var locks: Array[LockedRoom] = []
var bars: Array[BarredGate] = []
var chests: Array[RoomChest] = []
var flood: Flood
var dead: Dictionary = {}            # spawn index -> true: stays dead for the whole run (world.js sp.gone)
var map: GameMap


## Reads the map's rooms and shuts what starts shut.
func _init(s: GameState) -> void:
	map = s.map
	flood = Flood.new(map)
	for d: Dictionary in map.seals:
		var q := Seal.new()
		q.tiles = _rect(d)
		q.by = str(d.by)
		q.boss = _spawn_of(q.by)
		for o: Dictionary in map.objects:
			if q.boss < 0 and o.kind == q.by and not q.altar.has_area():
				q.altar = Rect2i(int(o.tile[0]), int(o.tile[1]), int(o.size[0]), int(o.size[1]))
		map.shut_tiles(q.tiles)
		seals.append(q)
	for d: Dictionary in map.lockins:
		var l := LockedRoom.new()
		l.door = _rect(d)
		l.room = _rect(d.room)
		l.boss = _spawn_of(str(d.by))
		locks.append(l)
	for d: Dictionary in map.bars:
		var b := BarredGate.new()
		b.tile = Vector2i(int(d.tx), int(d.ty))
		b.id = str(d.id)
		b.from = str(d.from)
		b.open = s.gates.has(b.id)
		if b.open:
			map.open_tiles(Rect2i(b.tile, Vector2i.ONE))
		else:
			map.shut_tiles(Rect2i(b.tile, Vector2i.ONE))
		bars.append(b)
	for d: Dictionary in map.chests:
		var c := RoomChest.new()
		c.x = d.x
		c.y = d.y
		c.small = bool(d.small)
		chests.append(c)


## An area as built has every gate and seal shut: its walk grid is baked that way (area_store.gd).
static func shut_as_built(m: GameMap) -> void:
	for d: Dictionary in m.seals:
		m.shut_tiles(_rect(d))
	for d: Dictionary in m.bars:
		m.shut_tiles(Rect2i(int(d.tx), int(d.ty), 1, 1))
	m.version = 0
	m.changes.clear()


static func _rect(d: Dictionary) -> Rect2i:
	return Rect2i(int(d.x0), int(d.y0), int(d.x1 - d.x0) + 1, int(d.y1 - d.y0) + 1)


func _spawn_of(named: String) -> int:
	for n: Dictionary in map.named:
		if n.name == named:
			return int(n.spawn)
	return -1


static func tile_of(a: Actor) -> Vector2i:
	return Vector2i(floori(a.x / GameMap.T), floori(a.y / GameMap.T))


## The live spawn point of one of the map's spawn lines, or null.
static func spawn_at(s: GameState, index: int) -> SpawnPoint:
	for sp in s.spawns:
		if sp.index == index:
			return sp
	return null


## Once per game tick, for the area being played.
static func tick(s: GameState, dt: float) -> void:
	var r := s.rooms
	if r == null:
		return
	s.run.tick(s)
	for c in r.chests:
		c.tick(s)
	for b in r.bars:
		b.tick(s)
	for q in r.seals:
		q.tick(s)
	for l in r.locks:
		l.tick(s)
	r.flood.tick(s, dt)


## The kill payout's world reaction (combat.js:193): in a dungeon it stays dead, and a boss can open the way on.
static func killed(s: GameState, m: MobModel, _p: PlayerModel) -> void:
	var r := s.rooms
	if r == null or not s.map.instance or m.sp == null or not s.spawns.has(m.sp):
		return                               # a helper someone called up has no spawn line of its own
	r.dead[m.sp.index] = true
	for l in r.locks:                        # first, so the seal can say the water is draining
		l.boss_died(s, m.sp.index)
	for q in r.seals:
		q.boss_died(s, m.sp.index)


## Walking in: the run's dead stay dead (spawns are loaded, nothing is up yet).
func entered(s: GameState) -> void:
	if not map.instance:
		return
	for sp in s.spawns:
		sp.no_respawn = true
		if dead.has(sp.index):
			sp.timer = INF
	for i: int in dead:                      # a boss counted dead as you left still opens his doors
		for l in locks:
			l.boss_died(s, i)
		for q in seals:
			q.boss_died(s, i)


## Walking out, before the monsters are cleared. A boss who fell without a payout yet (Brother Iris's finale) counts as dead.
func left(s: GameState) -> void:
	if not map.instance:
		return
	for sp in s.spawns:
		if sp.mob == null or sp.mob.dead:
			dead[sp.index] = true
	for l in locks:
		l.give_up(s)
	flood.finish_drain()
	if s.run.chest.is_empty():               # mid-finale: the water goes with you; won, it stays (world.js finaleAbort)
		flood.sink_now(s)


## world.js:907 vanishChest: a chest drops in where a boss vanished, once his animation has played. His room's own chest
## moves there if nobody has opened it, otherwise it's a new one for this run.
func boss_vanished(s: GameState, d: Dictionary) -> void:
	if not map.instance:
		return
	var at := Vector2(d.x, d.y + 8.0)
	if map.blocked(at.x, at.y):
		at = Vector2(d.x, d.y)
	if map.blocked(at.x, at.y):
		at = Vector2(d.hx, d.hy)
	var c: RoomChest = null
	for q in chests:
		if c == null and q.opened.is_empty() and q.pos().distance_to(Vector2(d.hx, d.hy)) < RoomChest.GUARD:
			c = q
	if c == null:
		c = RoomChest.new()
		chests.append(c)
	c.x = at.x
	c.y = at.y
	c.guarded = false
	c.pop_at = s.time + float(d.secs)
	c._near.clear()
	s.events.emit(&"chest_pops", {"x": c.x, "y": c.y, "at": c.pop_at})
