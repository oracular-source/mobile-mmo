class_name GameMap
extends RefCounted
## The one map API the rules use for collision, water, slow ground and sight. Built from an area's data
## (world/area_loader.gd, area.json) or as the web game's testing-grounds arena (js/map.js:104). Only map code changes
## collision: a seal, a gate or a portcullis calls shut_tiles / open_tiles, rising water calls set_slow (rules/dungeon/).

const HEAVY := {"fallen_bell": &"fallen bell", "bell_mold": &"bell mould"}   # world.js TOLL_COVER
const T := 16                        # px per tile (core.js T)

var id: String = ""
var zone: String = ""                # the web zone id (AGGRO.zone, areaXP): "cross", "arena"
var xp_area: String = ""             # the area name areaXP reads ("crossroads")
var w: int = 0                       # tiles
var h: int = 0
var w_px: int = 0
var h_px: int = 0
var start: Vector2 = Vector2.ZERO
var solid := PackedByteArray()       # w_px * h_px, 1 = blocked (map.js blocked)
var wet := PackedByteArray()         # wet_w * wet_h cells of wet_cell px, 1 = unwadeable water (map.js wetAt)
var wet_cell: int = 4
var wet_w: int = 0
var water_tile := PackedByteArray()  # w * h, 1 = a water tile (walk code 2): never on a monster's path grid
var wall_tile := PackedByteArray()   # w * h, 1 = blocks sight (tile tag "wall", path.js sightClear)
var slow_tile := PackedByteArray()   # w * h, 1 = wading ground (fx.js moveToward)
var pillar_tile := PackedByteArray()  # w * h, 1 = a wall tile that is a single pillar (heavy_at names it)
var covers: Array[Dictionary] = []   # {rect, name}: heavy things that stop the Bellringer's toll (heavy_at)
var display_name: String = ""
var enter_text: String = ""          # what the log says when you walk in...
var text_color := Color("#9fd8c0")   # ...in the area's own colour (js/area.js AREA_TINT text)
var holes: Array[Vector2] = []       # rat holes in the walls: the open floor just below each
var exits: Array = []                # the ways out (area.json exits: to, at, trigger_tiles or pit_px, arrive_px)
var exit_tiles: Dictionary = {}      # Vector2i tile -> index in exits
var npcs: Array = []                 # townsfolk where they stand (area.json npcs_px), looks only for now
var joins: Array = []                # borders that meet the next area tile for tile (area.json join)
var fence_tile := PackedByteArray()  # w * h, 1 = a wall or fence: a shout does not carry past
var spawns: Array = []               # the area's spawn lines (area.json), read by GameState.load_spawns
var version: int = 0                 # bumps when collision changes, so path grids follow
var changes: Array[Rect2i] = []      # the tiles of the last changes, one per version step: pathing redoes only those
var open_tile := PackedByteArray()   # w * h, 1 = open floor as built (walk code 0): what a flood can cover
# What the rooms are made of (area.json), read by rules/dungeon/.
var instance: bool = false           # Dungeon 1's floors: a fresh run every time you walk in
var start_exit: String = ""          # the exit you come in by when nothing else says so
var objects: Array = []              # {kind, tile, size, blocks...}
var named: Array = []                # {name, type, spawn (index in spawns)}
var chests: Array = []
var seals: Array = []
var lockins: Array = []
var bars: Array = []
var finale: Dictionary = {}          # {x0, y0, x1, y1, ring} in tiles; empty = no finale here
var out_stairs: Dictionary = {}      # {tx, ty}; empty = none
var fires: Array[Vector3] = []       # campfires and shrines: x, y, how near counts as beside it (loadout.gd near_fire)
var _under: Dictionary = {}          # shut tile -> its pixels as built, put back when it opens
var _slow0 := PackedByteArray()      # wading ground as built
var summons: Array[Dictionary] = []  # where a key calls a named back (summon.gd): {type, spawn, key, object, tiles: Rect2i}


## A Zone 1 area from its imported data. `area` is world/area_loader.gd's object.
static func from_area(area: RefCounted, zone_id: String) -> GameMap:
	var m := GameMap.new()
	m.id = area.id
	m.zone = zone_id
	m.xp_area = area.id
	m.w = area.w
	m.h = area.h
	m.w_px = area.w_px
	m.h_px = area.h_px
	var sp: Array = area.info.get("start_px", [0, 0])
	m.start = Vector2(sp[0], sp[1])
	m.solid.resize(m.w_px * m.h_px)
	if area.has_fine:
		m.solid = area.fine.duplicate()
	else:
		for y in m.h_px:
			for x in m.w_px:
				m.solid[y * m.w_px + x] = area.coarse[floori(float(y) / area.coarse_cell) * area.coarse_w + floori(float(x) / area.coarse_cell)]
	m.wet = area.wet.duplicate()
	m.wet_cell = area.coarse_cell
	m.wet_w = area.coarse_w
	m.water_tile.resize(m.w * m.h)
	m.wall_tile.resize(m.w * m.h)
	m.fence_tile.resize(m.w * m.h)
	m.pillar_tile.resize(m.w * m.h)
	m.slow_tile = area.slow.duplicate()
	m._slow0 = area.slow.duplicate()
	m.open_tile.resize(m.w * m.h)
	for ty in m.h:
		var row: String = area.tiles[ty]
		for tx in m.w:
			m.water_tile[ty * m.w + tx] = 1 if area.walk[ty * m.w + tx] == 2 else 0
			var lg: Dictionary = area.legend.get(row[tx], {})
			var tags: Array = lg.get("tags", [])
			m.wall_tile[ty * m.w + tx] = 1 if tags.has("wall") else 0
			m.fence_tile[ty * m.w + tx] = 1 if tags.has("wall") or tags.has("border") else 0
			m.open_tile[ty * m.w + tx] = 1 if area.walk[ty * m.w + tx] == 0 and lg.get("walk", false) else 0
			m.pillar_tile[ty * m.w + tx] = 1 if lg.get("name", "") == "pillar" else 0
	for o: Dictionary in area.objects:
		if HEAVY.has(o.kind):                        # its box, a little inside its tiles (world.js:822)
			m.covers.append({"name": HEAVY[o.kind], "rect": Rect2(o.tile[0] * T + 3, o.tile[1] * T + 4, o.size[0] * T - 6, o.size[1] * T - 4)})
		elif o.kind == "shrine":                     # js/area.js:243 A.rests
			m.fires.append(Vector3(o.tile[0] * T + 16, o.tile[1] * T + 8, 44.0))
	for f: Dictionary in area.flames:
		if int(f.get("camp", 0)) > 0:
			m.fires.append(Vector3(f.x, f.y, 48.0))
	m.spawns = area.spawns
	for n: Dictionary in area.named:
		if n.summon == "" or n.key == "":
			continue
		for o: Dictionary in area.objects:           # the first object of that kind (js/area.js:187)
			if o.kind == n.summon:
				m.summons.append({"type": StringName(n.type), "spawn": int(n.spawn), "key": StringName(n.key), "object": StringName(n.summon),
					"tiles": Rect2i(int(o.tile[0]), int(o.tile[1]), int(o.size[0]), int(o.size[1]))})
				break
	m.npcs = area.npcs
	m.joins = area.joins
	m.display_name = area.name
	var enter: Variant = area.info.get("enter")
	m.enter_text = enter if enter is String else ""
	m.text_color = Color(str(area.info.get("tint_def", {}).get("text", "#9fd8c0")))
	for h: Dictionary in area.rat_holes:
		m.holes.append(Vector2(h.x, h.y))
	m.exits = area.exits
	m.instance = bool(area.info.get("instance"))
	m.start_exit = str(area.info.get("start_exit"))
	m.objects = area.objects
	m.named = area.named
	m.chests = area.chests
	m.seals = area.seals
	m.lockins = area.lockins
	m.bars = area.bars
	m.finale = area.finale if area.finale is Dictionary else {}
	m.out_stairs = area.out_stairs if area.out_stairs is Dictionary else {}
	for i in m.exits.size():
		for t: Array in m.exits[i].get("trigger_tiles", []):
			m.exit_tiles[Vector2i(int(t[0]), int(t[1]))] = i
	return m


## The testing-grounds room the web sim fights in (js/map.js:104-111): 26x20 tiles, walled, six braziers. Whole tiles
## are solid there (no fine grid), and nothing blocks sight (it isn't an area: sightClear returns true).
static func arena() -> GameMap:
	var m := GameMap.new()
	m.id = "arena"
	m.zone = "arena"
	m.xp_area = "arena"
	m.w = 26
	m.h = 20
	m.w_px = m.w * T
	m.h_px = m.h * T
	m.start = Vector2(7 * T + 8, 10 * T + 8)
	m.solid.resize(m.w_px * m.h_px)
	m.water_tile.resize(m.w * m.h)
	m.wall_tile.resize(m.w * m.h)
	m.slow_tile.resize(m.w * m.h)
	for ty in m.h:
		for tx in m.w:
			if tx < 1 or ty < 1 or tx >= m.w - 1 or ty >= m.h - 1:
				m.set_solid_rect(tx * T, ty * T, T, T, 1)
	for b: Vector2i in [Vector2i(1, 1), Vector2i(24, 1), Vector2i(1, 18), Vector2i(24, 18), Vector2i(13, 1), Vector2i(13, 18)]:
		m.set_solid_rect(b.x * T, b.y * T, T, T, 1)
	m.version = 0
	m.changes.clear()
	return m


## The only writer of collision.
func set_solid_rect(x0: int, y0: int, rw: int, rh: int, v: int) -> void:
	for y in range(maxi(0, y0), mini(h_px, y0 + rh)):
		for x in range(maxi(0, x0), mini(w_px, x0 + rw)):
			solid[y * w_px + x] = v
	_changed(Rect2i(floori(x0 / float(T)), floori(y0 / float(T)), ceili(rw / float(T)) + 1, ceili(rh / float(T)) + 1))


## Tiles shut whole: a slab, a gate, a portcullis (world.js setDoor). Sight still goes over them, as on the web.
func shut_tiles(r: Rect2i) -> void:
	var any := false
	for ty in range(maxi(0, r.position.y), mini(h, r.end.y)):
		for tx in range(maxi(0, r.position.x), mini(w, r.end.x)):
			var t := Vector2i(tx, ty)
			if _under.has(t):
				continue
			any = true
			var was := PackedByteArray()
			was.resize(T * T)
			for j in T:
				for i in T:
					var k := (ty * T + j) * w_px + tx * T + i
					was[j * T + i] = solid[k]
					solid[k] = 1
			_under[t] = was
	if any:
		_changed(r)


## Shut tiles open again, exactly as they were built.
func open_tiles(r: Rect2i) -> void:
	var any := false
	for ty in range(maxi(0, r.position.y), mini(h, r.end.y)):
		for tx in range(maxi(0, r.position.x), mini(w, r.end.x)):
			var t := Vector2i(tx, ty)
			if not _under.has(t):
				continue
			any = true
			var was: PackedByteArray = _under[t]
			for j in T:
				for i in T:
					solid[(ty * T + j) * w_px + tx * T + i] = was[j * T + i]
			_under.erase(t)
	if any:
		_changed(r)


## Something solid comes to stand here (px): the Bellringer's fallen bell. Hands back what was there, for take_away.
func stand_here(r: Rect2i) -> PackedByteArray:
	var was := PackedByteArray()
	for y in range(r.position.y, r.end.y):
		was.append_array(solid.slice(y * w_px + r.position.x, y * w_px + r.end.x))
	set_solid_rect(r.position.x, r.position.y, r.size.x, r.size.y, 1)
	return was


func take_away(r: Rect2i, was: PackedByteArray) -> void:
	for y in r.size.y:
		for x in r.size.x:
			solid[(r.position.y + y) * w_px + r.position.x + x] = was[y * r.size.x + x]
	_changed(Rect2i(r.position / T, r.size / T + Vector2i(2, 2)))


func is_shut(tx: int, ty: int) -> bool:
	return _under.has(Vector2i(tx, ty))


## Open floor right now: built open, nothing shut on it.
func is_open(tx: int, ty: int) -> bool:
	return tx >= 0 and ty >= 0 and tx < w and ty < h and open_tile[ty * w + tx] == 1 and not is_shut(tx, ty)


## Wading ground on or off. Walk grids don't care (slow ground is still walked over), so nothing is worked out again.
func set_slow(tx: int, ty: int, on: bool) -> void:
	slow_tile[ty * w + tx] = 1 if on else 0


## Water that was there from the start (the Prior's pool), as opposed to a flood.
func slow_as_built(tx: int, ty: int) -> bool:
	return _slow0[ty * w + tx] == 1


## Everything as built again: every shut tile open, every flood gone. A dungeon run that is over ends here, so walking in
## again needs no reload.
func restore() -> void:
	for t: Vector2i in _under.keys():
		open_tiles(Rect2i(t, Vector2i.ONE))
	slow_tile = _slow0.duplicate()


## What is shut and flooded now, against as built (a friend's phone copies it: net/).
func shut_now() -> Array:
	return _under.keys()


func slow_now() -> PackedInt32Array:
	var out := PackedInt32Array()
	if slow_tile != _slow0:
		for i in slow_tile.size():
			if slow_tile[i] != _slow0[i]:
				out.append(i)
	return out


func be_shut(tiles: Array) -> void:
	for t: Vector2i in _under.keys():
		if not tiles.has(t):
			open_tiles(Rect2i(t, Vector2i.ONE))
	for t: Vector2i in tiles:
		shut_tiles(Rect2i(t, Vector2i.ONE))


func be_slow(differ: PackedInt32Array) -> void:
	slow_tile = _slow0.duplicate()
	for i in differ:
		if i >= 0 and i < slow_tile.size():
			slow_tile[i] = 1 - slow_tile[i]


func _changed(r: Rect2i) -> void:
	version += 1
	changes.append(r)
	if changes.size() > 64:              # a grid further behind than this is simply built again
		changes.pop_front()


## map.js blocked(): off the map counts as solid.
func blocked(px: float, py: float) -> bool:
	var x := int(floor(px))
	var y := int(floor(py))
	if x < 0 or y < 0 or x >= w_px or y >= h_px:
		return true
	return solid[y * w_px + x] == 1


## map.js wetAt(): water you can't wade into.
func wet_at(px: float, py: float) -> bool:
	if wet.is_empty():
		return false
	var x := int(floor(px))
	var y := int(floor(py))
	if x < 0 or y < 0 or x >= w_px or y >= h_px:
		return false
	return wet[floori(float(y) / wet_cell) * wet_w + floori(float(x) / wet_cell)] == 1


## fx.js wadeDepth > 0 (simplified: a slow tile slows fully; the creek's drawn banks aren't read yet).
func slow_at(px: float, py: float) -> bool:
	var tx := int(floor(px / T))
	var ty := int(floor(py / T))
	if tx < 0 or ty < 0 or tx >= w or ty >= h:
		return false
	return slow_tile[ty * w + tx] == 1


## Something heavy standing here that stops a wave rolling along the floor: "wall", "pillar", a cover's name, or "".
func heavy_at(px: float, py: float) -> StringName:
	var i := floori(py / T) * w + floori(px / T)
	if px < 0.0 or py < 0.0 or px >= w_px or py >= h_px:
		return &""
	if wall_tile[i] == 1:
		return &"pillar" if not pillar_tile.is_empty() and pillar_tile[i] == 1 else &"wall"
	for c in covers:
		if (c.rect as Rect2).has_point(Vector2(px, py)):
			return c.name
	return &""


func is_water_tile(tx: int, ty: int) -> bool:
	return tx >= 0 and ty >= 0 and tx < w and ty < h and water_tile[ty * w + tx] == 1


## path.js sightClear(a, b): steps of 4 px from eye height (6 px up); any tile tagged "wall" blocks.
func sight_clear(ax: float, ay: float, bx: float, by: float) -> bool:
	var x0 := ax
	var y0 := ay - 6.0
	var x1 := bx
	var y1 := by - 6.0
	var n := int(ceil(Vector2(x1 - x0, y1 - y0).length() / 4.0))
	for i in range(1, n):
		var x := x0 + (x1 - x0) * i / n
		var y := y0 + (y1 - y0) * i / n
		var tx := int(floor(x / T))
		var ty := int(floor(y / T))
		if tx < 0 or ty < 0 or tx >= w or ty >= h:
			continue
		if wall_tile[ty * w + tx] == 1:
			return false
	return true


## js/world.js wallBetween: a wall or fence stands on the line between two spots.
func wall_between(a: Vector2, b: Vector2) -> bool:
	if fence_tile.is_empty():
		return false
	var n := ceili(a.distance_to(b) / 4.0)
	for i in range(1, n):
		var q := a.lerp(b, float(i) / n) / T
		var k := floori(q.y) * w + floori(q.x)
		if k >= 0 and k < fence_tile.size() and fence_tile[k] == 1:
			return true
	return false
