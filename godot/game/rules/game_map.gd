class_name GameMap
extends RefCounted
## The one map API the rules use for collision, water, slow ground and sight. Built from an area's data
## (world/area_loader.gd, area.json) or as the web game's testing-grounds arena (js/map.js:104). Only map code changes
## collision: a seal or a gate would call set_solid_rect here, never write the grid from elsewhere.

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
var display_name: String = ""
var enter_text: String = ""          # what the log says when you walk in
var holes: Array[Vector2] = []       # rat holes in the walls: the open floor just below each
var exits: Array = []                # the ways out (area.json exits: to, at, trigger_tiles or pit_px, arrive_px)
var exit_tiles: Dictionary = {}      # Vector2i tile -> index in exits
var npcs: Array = []                 # townsfolk where they stand (area.json npcs_px), looks only for now
var objects: Array = []              # buildings and props (area.json objects), for rules that ask what stands where
var bars: Array = []                 # gates barred from one side (area.json bars)
var seals: Array = []                # ways shut until a named falls (area.json seals)
var joins: Array = []                # borders that meet the next area tile for tile (area.json join)
var instance: bool = false           # a dungeon: a fresh run each time you come in from outside
var fence_tile := PackedByteArray()  # w * h, 1 = a wall or fence: a shout does not carry past
var spawns: Array = []               # the area's spawn lines (area.json), read by GameState.load_spawns
var summons: Array[Dictionary] = []  # where a key calls a named back (summon.gd): {type, spawn, key, object, tiles: Rect2i}
var changed := Rect2i()              # the tiles changed since the walk grid was last worked out
var version: int = 0                 # bumps when collision changes, so path grids rebuild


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
	m.slow_tile = area.slow.duplicate()
	for ty in m.h:
		var row: String = area.tiles[ty]
		for tx in m.w:
			m.water_tile[ty * m.w + tx] = 1 if area.walk[ty * m.w + tx] == 2 else 0
			var lg: Dictionary = area.legend.get(row[tx], {})
			var tags: Array = lg.get("tags", [])
			m.wall_tile[ty * m.w + tx] = 1 if tags.has("wall") else 0
			m.fence_tile[ty * m.w + tx] = 1 if tags.has("wall") or tags.has("border") else 0
	m.spawns = area.spawns
	for n: Dictionary in area.named:
		if n.summon == "" or n.key == "":
			continue
		for o: Dictionary in area.objects:           # the first object of that kind (js/area.js:187)
			if o.kind == n.summon:
				m.summons.append({"type": StringName(n.type), "spawn": int(n.spawn), "key": StringName(n.key), "object": StringName(n.summon),
					"tiles": Rect2i(int(o.tile[0]), int(o.tile[1]), int(o.size[0]), int(o.size[1]))})
				break
	m.objects = area.objects
	m.npcs = area.npcs
	m.bars = area.bars
	m.seals = area.seals
	m.joins = area.joins
	m.instance = bool(area.info.get("instance"))
	m.display_name = area.name
	var enter: Variant = area.info.get("enter")
	m.enter_text = enter if enter is String else ""
	for h: Dictionary in area.rat_holes:
		m.holes.append(Vector2(h.x, h.y))
	m.exits = area.exits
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
	m.changed = Rect2i()
	return m


## The only writer of collision (a seal shutting, a gate opening, a bell swinging would come through here).
func set_solid_rect(x0: int, y0: int, rw: int, rh: int, v: int) -> void:
	for y in range(maxi(0, y0), mini(h_px, y0 + rh)):
		for x in range(maxi(0, x0), mini(w_px, x0 + rw)):
			solid[y * w_px + x] = v
	_changed(x0, y0, rw, rh)


## A rectangle of the grid as it is now, and putting it back (a gate that shuts and opens again).
func get_solid_rect(r: Rect2i) -> PackedByteArray:
	var out := PackedByteArray()
	for y in range(r.position.y, r.end.y):
		out.append_array(solid.slice(y * w_px + r.position.x, y * w_px + r.end.x))
	return out


func put_solid_rect(r: Rect2i, was: PackedByteArray) -> void:
	var i := 0
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			solid[y * w_px + x] = was[i]
			i += 1
	_changed(r.position.x, r.position.y, r.size.x, r.size.y)


func _changed(x0: int, y0: int, rw: int, rh: int) -> void:
	version += 1
	var t := Rect2i(floori(x0 / float(T)), floori(y0 / float(T)), 0, 0).expand(Vector2i(ceili((x0 + rw) / float(T)), ceili((y0 + rh) / float(T))))
	changed = changed.merge(t) if changed.has_area() else t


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
