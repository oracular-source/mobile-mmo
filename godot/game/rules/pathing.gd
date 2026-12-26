class_name Pathing
extends RefCounted
## Walking: the straight step with sliding (fx.js moveToward) and the way round things (path.js walkPath on the monsters'
## PF1 grid). One of these per map; it caches the walk grid and the distance maps and rebuilds them if collision changes.
## Pilot: players use the monsters' grid too (the web game's own tap grid also keeps you off exit tiles: to do).

const T := 16
const BAKE_VERSION := 1              # raise when the walk grid is worked out differently (area_store.gd)
const FAR := 0xffff
const LOOK := 4                      # path.js PATH_LOOK: tiles ahead it looks to cut corners
const CACHE := 24
const DIRS: Array[Vector2i] = [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1),
	Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)]
const FORWARD: Array[Vector2i] = [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(-1, 1)]   # each link once
const SPOTS: Array[Vector2i] = [Vector2i(8, 8), Vector2i(3, 8), Vector2i(13, 8), Vector2i(8, 4), Vector2i(8, 13),
	Vector2i(4, 4), Vector2i(12, 4), Vector2i(4, 13), Vector2i(12, 13)]   # path.js MOB_SPOTS

var map: GameMap
var slow_x: float = 0.6
var _built_version: int = -1
var _open := PackedByteArray()       # w*h, 1 = a body fits somewhere in the tile
var _spot := PackedByteArray()       # w*h*2, where in the tile it stands
var _no := PackedInt32Array()        # w*h, step bits a body doesn't fit through
var _fields: Dictionary = {}         # goal tile index -> PackedInt32Array distances (least recently used first)
var _nbr := PackedInt32Array()       # w*h*8, the tile index each of the 8 steps leads to, -1 = can't step (built once)


func _init(m: GameMap, wade: float) -> void:
	map = m
	slow_x = wade


## fx.js moveToward: one straight step, sliding round what it bumps, turning only on a clear sideways step.
## Returns true when it has arrived.
func step_toward(e: Actor, tx: float, ty: float, spd: float, dt: float) -> bool:
	var dx := tx - e.x
	var dy := ty - e.y
	var d := sqrt(dx * dx + dy * dy)
	if d < 0.5:
		return true
	if map.slow_at(e.x, e.y):
		spd *= e.wading(slow_x)
	var step := minf(d, spd * dt)
	var vx := dx / d * step
	var vy := dy / d * step
	var was := _wet3(e.x, e.y)
	var wd := not _wide(e.x, e.y)
	var bk := func(px: float, py: float) -> bool:
		return (_wide(px, py) if wd else map.blocked(px, py)) or (not was and _wet3(px, py))
	if not bk.call(e.x + vx, e.y):
		e.x += vx
	elif absf(vx) > 0.01:
		for n: float in _side(vy):
			if not bk.call(e.x + vx, e.y + n):
				e.y += signf(n) * absf(vx)
				break
	if not bk.call(e.x, e.y + vy):
		e.y += vy
	elif absf(vy) > 0.01:
		for n: float in _side(vx):
			if not bk.call(e.x + n, e.y + vy):
				e.x += signf(n) * absf(vy)
				break
	e.x = clampf(e.x, 4.0, map.w_px - 4.0)
	e.y = clampf(e.y, 8.0, map.h_px - 2.0)
	if absf(vx) > step * 0.4:
		e.dir = 1 if vx > 0.0 else -1
	if step > 0.0:
		var nf := (e.face * 0.5 + Vector2(dx, dy) / d).normalized()   # eased, so path corners don't snap the picture
		e.face = nf if nf != Vector2.ZERO else Vector2(dx, dy) / d
	e.walk += dt
	e.moved = true
	return d <= step + 0.01


## Blocked on one axis, which way round to try, nearest the side it leans to first (fx.js side: SLIDE1, SLIDE2). Walls are solid
## in 4 px steps, so the second reach gets feet 3 px wide each side over one step: you slide along a slanted wall instead of
## stopping dead. A flat wall still stops you.
const LEAN_ON: Array[float] = [3.0, 6.0, -3.0, -6.0]
const LEAN_BACK: Array[float] = [-3.0, -6.0, 3.0, 6.0]

static func _side(lean: float) -> Array[float]:
	return LEAN_BACK if lean < -0.01 else LEAN_ON


func _wide(px: float, py: float) -> bool:
	return map.blocked(px, py) or map.blocked(px - 3.0, py) or map.blocked(px + 3.0, py)


func _wet3(px: float, py: float) -> bool:
	return map.wet_at(px - 4.0, py) or map.wet_at(px + 4.0, py) or map.wet_at(px, py - 4.0)


## path.js bodyLine: a body's width fits all the way, checked every pixel; never newly into water.
func body_line(ax: float, ay: float, bx: float, by: float) -> bool:
	var dx := bx - ax
	var dy := by - ay
	var n := maxi(1, int(ceil(sqrt(dx * dx + dy * dy))))
	var fit := not _wide(ax, ay)
	var dry := not _wet3(ax, ay)
	for i in range(1, n + 1):
		var x := ax + dx * i / n
		var y := ay + dy * i / n
		if map.blocked(x, y):
			return false
		if _wide(x, y):
			if fit:
				return false
		else:
			fit = true
		if _wet3(x, y):
			if dry:
				return false
		else:
			dry = true
	return true


## path.js pathTo for monsters and pets (PF1 walkPath): straight when a body fits all the way, else one corner at a time
## down the distance map. Returns true when it has arrived.
func path_to(e: Actor, tx: float, ty: float, spd: float, dt: float) -> bool:
	_sync()
	var w: Dictionary = e.wp
	if not w.is_empty() and (w.tx != tx or w.ty != ty or Vector2(w.x - e.x, w.y - e.y).length() > w.d + 2.0):
		w = {}
	if w.is_empty():
		if body_line(e.x, e.y, tx, ty):
			e.wp = {}
			return step_toward(e, tx, ty, spd, dt)
		var gx := int(floor(tx / T))
		var gy := int(floor(ty / T))
		if not _ok(gx, gy):
			var best := Vector2i(-1, -1)
			var bd := 1e9
			for dd in DIRS:
				if not _ok(gx + dd.x, gy + dd.y):
					continue
				var dist := Vector2(_sx(gx + dd.x, gy + dd.y) - tx, _sy(gx + dd.x, gy + dd.y) - ty).length()
				if dist < bd:
					bd = dist
					best = Vector2i(gx + dd.x, gy + dd.y)
			if best.x >= 0:
				gx = best.x
				gy = best.y
		var f := _field(gx, gy)
		var p := _first(e, f)
		if p.x < 0:
			return step_toward(e, tx, ty, spd, dt)
		var x := p.x
		var y := p.y
		var aim := Vector2(_sx(x, y), _sy(x, y))
		if f[y * map.w + x] == 0 and (aim.distance_to(e.pos()) < 1.0 or body_line(e.x, e.y, tx, ty)):
			return step_toward(e, tx, ty, spd, dt)
		for _s in LOOK:
			var cur := f[y * map.w + x]
			if cur == 0:
				break
			var bx := -1
			var by := -1
			var bv := cur
			var bdd := 1e9
			for dd in DIRS:
				if not _step(x, y, dd.x, dd.y):
					continue
				var v := f[(y + dd.y) * map.w + x + dd.x]
				var ddd := Vector2(_sx(x + dd.x, y + dd.y) - tx, _sy(x + dd.x, y + dd.y) - ty).length()
				if v < bv or (v == bv and v < cur and ddd < bdd):
					bv = v
					bdd = ddd
					bx = x + dd.x
					by = y + dd.y
			if bx < 0:
				break
			x = bx
			y = by
			var c := Vector2(_sx(x, y), _sy(x, y))
			if body_line(e.x, e.y, c.x, c.y):
				aim = c
			else:
				break
		if aim.distance_to(e.pos()) < 0.5:
			# Within half a pixel of its own tile's spot, the straight step can't move it (moveToward's dead zone) and
			# the pixel line to the next spot can differ from the spot-to-spot line the grid was checked with, so a
			# monster could stand there for good. Stand it on the spot: next tick the grid's own line holds.
			e.x = aim.x
			e.y = aim.y
		w = {"tx": tx, "ty": ty, "x": aim.x, "y": aim.y, "d": 1e9}
		e.wp = w
	w.d = Vector2(w.x - e.x, w.y - e.y).length()
	if step_toward(e, w.x, w.y, spd, dt) or w.d < 0.6 or Vector2(w.x - e.x, w.y - e.y).length() > w.d - 0.01:
		e.wp = {}
	return false


## How many steps a tile is from the goal on the walk grid (FAR = can't get there).
func steps_between(a: Vector2, b: Vector2) -> int:
	_sync()
	var f := _field(int(floor(b.x / T)), int(floor(b.y / T)))
	var ax := int(floor(a.x / T))
	var ay := int(floor(a.y / T))
	if ax < 0 or ay < 0 or ax >= map.w or ay >= map.h:
		return FAR
	return f[ay * map.w + ax]


## Build the walk grid now (at load) instead of on the first walk or chase: on his phone that first build was a
## ~0.6 s freeze the moment a fight started (his Dec 20 17:56 report; ~0.2 s on a PC).
func warm() -> void:
	_sync()


## Small questions about the walk grid, for rules that choose where to go (fear.gd).
func open_tile(t: Vector2i) -> bool:
	_sync()
	return _ok(t.x, t.y)


func can_step(t: Vector2i, d: Vector2i) -> bool:
	return _ok(t.x, t.y) and _step(t.x, t.y, d.x, d.y)


func spot_of(t: Vector2i) -> Vector2:
	return Vector2(_sx(t.x, t.y), _sy(t.x, t.y))


## Steps from this tile to every other (y * map.w + x), FAR = can't.
func steps_from(t: Vector2i) -> PackedInt32Array:
	_sync()
	return _field(t.x, t.y)


# --- the walk grid (path.js mobWalkRows) -----------------------------------------------------------------------------

func _sync() -> void:
	if _built_version == map.version:
		return
	var behind := map.version - _built_version
	var whole := _built_version < 0 or behind > map.changes.size()
	_built_version = map.version
	_fields.clear()
	if not whole:
		# A door shut or opened in play: only the tiles round it (a whole rebuild froze his phone, see warm()).
		for r in map.changes.slice(map.changes.size() - behind):
			_redo(r)
		return
	var n := map.w * map.h
	_open.resize(n)
	_open.fill(0)
	_spot.resize(n * 2)
	_no.resize(n)
	_no.fill(0)
	_nbr.resize(n * 8)
	_nbr.fill(-1)
	var all := Rect2i(0, 0, map.w, map.h)
	_tiles(all)
	for y in map.h:
		for x in map.w:
			for dd in FORWARD:
				_edge(x, y, dd)
	_steps(all)


## The same three passes for the tiles a change can reach: a body is 3 px wide either side, so a tile's own spots and its
## links reach one tile past the change, and a diagonal step reads the tiles beside it, one further.
func _redo(r: Rect2i) -> void:
	var all := Rect2i(0, 0, map.w, map.h)
	var near := r.grow(1).intersection(all)
	_tiles(near)
	for y in range(near.position.y, near.end.y):
		for x in range(near.position.x, near.end.x):
			for dd in FORWARD:
				_edge(x, y, dd)
				if not near.has_point(Vector2i(x, y) - dd):
					_edge(x - dd.x, y - dd.y, dd)
	_steps(near.grow(1).intersection(all))


## Where in each tile a body fits, if anywhere.
func _tiles(r: Rect2i) -> void:
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			_open[y * map.w + x] = 0
			if map.is_water_tile(x, y):
				continue
			for s in SPOTS:
				var px := x * T + s.x
				var py := y * T + s.y
				if not _wide(px, py) and not _wet3(px, py):
					_open[y * map.w + x] = 1
					_spot[(y * map.w + x) * 2] = s.x
					_spot[(y * map.w + x) * 2 + 1] = s.y
					break


## Whether a body fits on the way between two neighbouring tiles.
func _edge(x: int, y: int, dd: Vector2i) -> void:
	var x2 := x + dd.x
	var y2 := y + dd.y
	if x < 0 or y < 0 or x >= map.w or x2 < 0 or x2 >= map.w or y2 >= map.h:
		return
	_no[y * map.w + x] &= ~_bit(dd.x, dd.y)
	_no[y2 * map.w + x2] &= ~_bit(-dd.x, -dd.y)
	if _ok(x, y) and _ok(x2, y2) and not body_line(_sx(x, y), _sy(x, y), _sx(x2, y2), _sy(x2, y2)):
		_no[y * map.w + x] |= _bit(dd.x, dd.y)
		_no[y2 * map.w + x2] |= _bit(-dd.x, -dd.y)


## Every step out of every tile, worked out once: a distance map is then plain array reads (was ~11 ms each on a PC,
## ~40-50 ms on his phone, every time a chased player crossed into a new tile: his Dec 20 18:02 report).
func _steps(r: Rect2i) -> void:
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			var i := y * map.w + x
			for k in DIRS.size():
				var dd: Vector2i = DIRS[k]
				_nbr[i * 8 + k] = (y + dd.y) * map.w + x + dd.x if _open[i] == 1 and _step(x, y, dd.x, dd.y) else -1


## The finished walk grid, for paths.bin.
func baked() -> Dictionary:
	return {"open": _open, "spot": _spot, "no": _no, "nbr": _nbr}


func load_baked(d: Dictionary) -> bool:
	var n := map.w * map.h
	if d.open.size() != n or d.nbr.size() != n * 8:
		return false
	_open = d.open
	_spot = d.spot
	_no = d.no
	_nbr = d.nbr
	_built_version = map.version
	_fields.clear()
	return true


## path.js walkGoal: the tapped spot if you can stand there, else the reachable ground nearest to it.
func nearest_open(e: Actor, at: Vector2) -> Vector2:
	_sync()
	var gx := int(floor(at.x / T))
	var gy := int(floor(at.y / T))
	if _ok(gx, gy):
		return at
	var from := Vector2i(int(floor(e.x / T)), int(floor(e.y / T)))
	if not _ok(from.x, from.y):
		return at
	var f := _field(from.x, from.y)                  # steps from you: anything not FAR can be reached
	var best := at
	var bd := INF
	for y in map.h:
		for x in map.w:
			if f[y * map.w + x] == FAR:
				continue
			var spot := Vector2(_sx(x, y), _sy(x, y))
			var d := spot.distance_squared_to(at)
			if d < bd:
				bd = d
				best = spot
	return best


func _ok(x: int, y: int) -> bool:
	return x >= 0 and y >= 0 and x < map.w and y < map.h and _open[y * map.w + x] == 1


func _sx(x: int, y: int) -> float:
	return x * T + _spot[(y * map.w + x) * 2]


func _sy(x: int, y: int) -> float:
	return y * T + _spot[(y * map.w + x) * 2 + 1]


## path.js stepBit: one bit per way out of a tile (the middle skipped).
static func _bit(dx: int, dy: int) -> int:
	return 1 << ((dy + 1) * 3 + dx + 1 - (1 if (dy > 0 or (dy == 0 and dx > 0)) else 0))


## path.js stepIn: a diagonal needs both side tiles open; a cut step (a body doesn't fit) is never taken.
func _step(x: int, y: int, dx: int, dy: int) -> bool:
	if not _ok(x + dx, y + dy):
		return false
	if dx != 0 and dy != 0 and not (_ok(x + dx, y) and _ok(x, y + dy)):
		return false
	return (_no[y * map.w + x] & _bit(dx, dy)) == 0


## path.js fieldIn: one breadth-first pass from the goal tile (a Dijkstra map), cached.
func _field(gx: int, gy: int) -> PackedInt32Array:
	var k := gy * map.w + gx
	if _fields.has(k):
		var hit: PackedInt32Array = _fields[k]
		_fields.erase(k)
		_fields[k] = hit
		return hit
	var n := map.w * map.h
	var f := PackedInt32Array()
	f.resize(n)
	f.fill(FAR)
	if _ok(gx, gy):
		var q := PackedInt32Array()
		q.resize(n)
		var head := 0
		var tail := 0
		f[k] = 0
		q[tail] = k
		tail += 1
		while head < tail:
			var i := q[head]
			head += 1
			var nd := f[i] + 1
			var b := i * 8
			for s in 8:
				var j := _nbr[b + s]
				if j >= 0 and f[j] == FAR:
					f[j] = nd
					q[tail] = j
					tail += 1
	_fields[k] = f
	if _fields.size() > CACHE:
		_fields.erase(_fields.keys()[0])
	return f


## The first few tile centres on the way from one spot to another, for a leap that has to go round something.
func way_to(from: Vector2, to: Vector2, n: int) -> Array[Vector2]:
	_sync()
	var out: Array[Vector2] = []
	var f := _field(int(floor(to.x / T)), int(floor(to.y / T)))
	var i := int(floor(from.y / T)) * map.w + int(floor(from.x / T))
	if i < 0 or i >= f.size() or f[i] == FAR:
		return out
	while out.size() < n and f[i] > 0:
		var best := i
		for k in 8:
			var j := _nbr[i * 8 + k]
			if j >= 0 and f[j] < f[best]:
				best = j
		if best == i:
			break
		i = best
		out.append(Vector2(i % map.w * T + T * 0.5, floori(float(i) / map.w) * T + T * 0.5))
	return out


## path.js walkFirst: of the tiles round you that you can walk straight to, the one nearest the goal.
func _first(e: Actor, f: PackedInt32Array) -> Vector2i:
	var ex := int(floor(e.x / T))
	var ey := int(floor(e.y / T))
	var best := Vector2i(-1, -1)
	var bv := 1e9
	for y in range(ey - 1, ey + 2):
		for x in range(ex - 1, ex + 2):
			if not _ok(x, y):
				continue
			var n := f[y * map.w + x]
			if n == FAR:
				continue
			var cx := _sx(x, y)
			var cy := _sy(x, y)
			var v := n * T + Vector2(cx - e.x, cy - e.y).length() * 0.5
			if v < bv and body_line(e.x, e.y, cx, cy):
				bv = v
				best = Vector2i(x, y)
	return best


## path.js randomRunSpot: open ground 4 to 8 tiles off it can really walk to, no nearer to `from`; straight away if none.
func run_spot(e: Actor, from: Vector2, rng: GameRng) -> Vector2:
	_sync()
	var ex := floori(e.x / GameMap.T)
	var ey := floori(e.y / GameMap.T)
	if _ok(ex, ey):
		for i in 20:
			var a := rng.next() * TAU
			var r := (4.0 + rng.next() * 4.0) * GameMap.T
			var to := Vector2i(floori((e.x + cos(a) * r) / GameMap.T), floori((e.y + sin(a) * r) / GameMap.T))
			var at := Vector2(to * GameMap.T) + Vector2(8, 8)
			if _ok(to.x, to.y) and at.distance_to(from) >= e.pos().distance_to(from) and steps_between(at, e.pos()) <= 12:
				return at
	return e.pos() * 2.0 - from
