class_name WorldLife
extends RefCounted
## The small life of one area: its animals, drips off a tunnel roof, crumbs off its walls, sparks off a fire, dust out of a
## hole, chimney smoke (js/world.js, critters.js, crows.js). All of it comes from the area's life.json
## (tools/godot_export_life.py <area>), so a new area needs only that file; without it the area is still.
## Looks only: its own dice (randf), never the game's. Drawn by FxHome's three layers.

const NEAR := 420.0                  # farther than this from you, an animal waits
const DUST: Array[Color] = [Color("#6a5c4a"), Color("#8a7a62")]
const COLD: Array[Color] = [Color("#b9cbbf"), Color("#6f8fe0")]
const STEAM := Color("#d8d8d0")
const SMOKE := Color("#8a8590")
const FOX := Color("#b8ffc8")
const FOX_MOTE := Color("#9af0b0")
const FOX_AT := [Vector2(5, 8), Vector2(9, 7), Vector2(6, 11), Vector2(10, 10), Vector2(8, 12), Vector2(3, 12), Vector2(12, 12)]
const RINGS := 16
const NAV_A_STEP := 8192

var world: WorldView
var state: GameState                 # read only: who chants round the Ring of Ash
var noise: Callable                  # (what, map spot): the sound layer listens here
var map: GameMap
var critters: Array[Critter] = []
var time := 0.0
var you := Vector2.ZERO              # your feet
var screen := Rect2()                # what is really on screen
var night := 0.6                     # how dark the area is, 0-1
var water: Array[Color] = [Color.BLACK, Color.BLACK]      # the creek's colour and its light edge
var flood: Array[Color] = [Color.BLACK, Color.BLACK]
var glint := Color.WHITE
var _here: Array[Critter] = []       # those to draw this frame, and in which layers
var _in := PackedInt32Array()
var _d := {}
var _tint := Color.BLACK
var _wet: PackedByteArray
var _navs := {}                      # "rabbit", "deer" -> where it can go: each has its own size
var _covered := {}                   # and where leaves would hide part of it
var _sparks: Specks
var _under := ""
var _rings: Array[Vector4] = []      # x, y, seconds (below 0 the drop still falls), 1 = big
var _drip_in := 0.0
var _dirt: Array[Vector4] = []       # x, y, seconds, 1 = a clod
var _dirt_in := 0.0
var _fire_in: Array[float] = []
var _smoke: Array[Vector3] = []      # x, y, seconds
var _smoke_in := 0.0
var _ember_in := 0.0
var _kindled := false
var _steps: Array[Callable] = []


## The families: the map's name for an animal -> its class.
static func _make(kind: String) -> Critter:
	match kind:
		"crow": return Bird.new()
		"rabbit", "deer": return Fur.new()
		"frog": return Pond.Frog.new()
		"fishjump": return Pond.FishJump.new()
		"bubbles": return Pond.Bubbles.new()
		"cavefish": return Pond.CaveFish.new()
		"moth": return Air.Moth.new()
		"firefly": return Air.Firefly.new()
		"owl": return Air.Owl.new()
		"bat": return Air.Bat.new()
		"eyes": return Air.Eyes.new()
		"dog": return FarmDog.new()
		"horse": return Horses.Paddock.new()
		"stall": return Horses.Stall.new()
	return null


func build(w: WorldView, m: GameMap, sparks: Specks) -> void:
	begin(w, m, sparks)
	while step():
		pass


## Or in small pieces (ahead.gd): begin, then step until it says false.
func begin(w: WorldView, m: GameMap, sparks: Specks) -> void:
	world = w
	map = m
	_sparks = sparks
	_steps = [_read, _place]


func step() -> bool:
	(_steps.pop_front() as Callable).call()
	return not _steps.is_empty()


func _read() -> void:
	var w := world
	var dir := "res://assets/%s/" % w.area_id
	if not FileAccess.file_exists(dir + "life.json"):
		_steps.clear()
		return
	_d = JSON.parse_string(FileAccess.get_file_as_string(dir + "life.json"))
	_tint = Color8(int(_d.dark[0]), int(_d.dark[1]), int(_d.dark[2]))
	night = _d.dark[3]
	_under = _d.under
	for i in 2:
		water[i] = Color(_d.water[i])
		flood[i] = Color(_d.flood[i])
	glint = Color(_d.glint)
	if ResourceLoader.exists(dir + "water.png"):
		_wet = _bytes(dir + "water.png")
	if ResourceLoader.exists(dir + "nav.png"):
		_build_nav(dir + "nav.png")


func _place() -> void:
	for list: String in ["critters", "past"]:
		var count := {}
		for c: Dictionary in _d[list]:
			for i in int(c.n):
				var a := _make(c.kind)
				if a == null:
					continue
				a.life = self
				a.kind = c.kind
				a.home = Vector2(c.x, c.y)
				a.at = a.home
				a.dir = 1 if randf() < 0.5 else -1
				a.beat = randf() * 6.28
				a.still = list == "past"
				# birds and bubbling ponds count across the area (songbirds and horses take turns in colour), the rest within their group
				var nth: int = count.get(c.kind, 0) if c.kind in ["crow", "bubbles", "horse"] else i
				count[c.kind] = count.get(c.kind, 0) + 1
				a.setup(c, nth)
				critters.append(a)
	for s: Dictionary in _d.get("stalls", []):    # the stable's three, and the bell in the tower
		_fixed(_make("stall"), s)
	for b: Dictionary in _d.get("bells", []):
		_fixed(TowerBell.new(), b)
	_drip_in = randf_range(0.5, 2)
	_dirt_in = randf_range(3, 8)
	for f: Array in _d.fires:
		_fire_in.append(randf_range(1, 3))


func _fixed(c: Critter, d: Dictionary) -> void:
	c.life = self
	if d.has("x"):
		c.home = Vector2(d.x, d.y)
		c.at = c.home
	c.setup(d, 0)
	critters.append(c)


## The building picture whose ground line is at y = `sort` and that stands over x, so something in it fades with it.
func standing(sort: float, x: float) -> Sprite2D:
	for s in world.sorted.get_children():
		if s is Sprite2D and absf(s.position.y - sort - 0.5) < 0.1 and x >= s.position.x and x < s.position.x + s.texture.get_width():
			return s
	return null


## The bell starts to swing for strokes the sound layer has booked (SoundAmbience.bell).
func toll(wait: float, gap: float, strokes: int) -> void:
	for c in critters:
		if c is TowerBell:
			(c as TowerBell).toll(wait, gap, strokes)


## A picture's first channel, one byte a pixel.
static func _bytes(path: String) -> PackedByteArray:
	var im := (load(path) as Texture2D).get_image()
	im.convert(Image.FORMAT_L8)
	return im.get_data()


## nav.png: 28 x (rabbit + 3 x deer), each 0 shut, 1 open, 2 partly behind leaves (it keeps to the open where it can).
func _build_nav(path: String) -> void:
	var im := (load(path) as Texture2D).get_image()
	im.convert(Image.FORMAT_L8)
	var b := im.get_data()
	var w := im.get_width()
	for who: String in ["rabbit", "deer"]:
		if not critters_of(who):
			continue
		var g := AStarGrid2D.new()
		g.region = Rect2i(Vector2i.ZERO, im.get_size())
		g.cell_size = Vector2(4, 4)
		g.offset = world.origin + Vector2(2, 2)
		g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		g.update()
		var part := PackedByteArray()
		part.resize(b.size())
		_navs[who] = g
		_covered[who] = part
		for from in range(0, b.size(), NAV_A_STEP):
			_steps.insert(_steps.size() - 1, _nav_some.bind(who, b, w, from))


func _nav_some(who: String, b: PackedByteArray, w: int, from: int) -> void:
	var g: AStarGrid2D = _navs[who]
	var part: PackedByteArray = _covered[who]
	for i in range(from, mini(from + NAV_A_STEP, b.size())):
		var v := roundi(b[i] / 28.0)
		part[i] = v % 3 if who == "rabbit" else v / 3
		if part[i] == 0:
			g.set_point_solid(Vector2i(i % w, i / w))
		elif part[i] == 2:
			g.set_point_weight_scale(Vector2i(i % w, i / w), 2.2)
	_covered[who] = part


func critters_of(what: String) -> bool:
	return _d.critters.any(func(c: Dictionary) -> bool: return c.kind == what)


## You left: animals that ran start over next time you come.
func leave() -> void:
	_rings.clear()
	_dirt.clear()
	_smoke.clear()


# ---------- What the animals ask ----------

## Something here made a noise: what (the web's AMB_CRITTER names) and where on the ground picture. FxHome.noise passes it on.
func sound(what: String, at: Vector2) -> void:
	if noise.is_valid():
		noise.call(what, at - world.origin)


## Is it on screen, or within `pad` px of it?
func seen(p: Vector2, pad: float) -> bool:
	return screen.grow(pad).has_point(p)


## How deep the drawn water is there: 0 on land, up to 1.
func wet(p: Vector2) -> float:
	if _wet.is_empty():
		return 0.0
	var x := int(p.x - world.origin.x)
	var y := int(p.y - world.origin.y)
	if x < 0 or y < 0 or x >= map.w_px or y >= map.h_px:
		return 0.0
	return _wet[y * map.w_px + x] / 255.0


## js/fx.js wadeDepth: how deep someone stands, 0 = dry, 1 = to the knees.
func wade(p: Vector2) -> float:
	if not map.slow_at(p.x - world.origin.x, p.y - world.origin.y):
		return 0.0
	if is_flood(p):
		return 1.0
	var v := wet(p)
	return minf(1.0, (v - 0.04) / 0.22) if v > 0.04 else 0.0


## Flood water (a dungeon's) fills its tiles; a creek has drawn banks.
func is_flood(p: Vector2) -> bool:
	return _wet.is_empty() and map.slow_at(p.x - world.origin.x, p.y - world.origin.y)


func open(p: Vector2) -> bool:
	return not map.blocked(p.x - world.origin.x, p.y - world.origin.y)


func _cell(p: Vector2) -> Vector2i:
	return Vector2i(((p - world.origin) / 4.0).floor())


func walkable(p: Vector2, who: String) -> bool:
	var c := _cell(p)
	var g: AStarGrid2D = _navs.get(who)
	return g != null and g.is_in_boundsv(c) and not g.is_point_solid(c)


func _behind(p: Vector2, who: String) -> bool:
	var c := _cell(p)
	return _covered[who][c.y * _navs[who].region.size.x + c.x] == 2


## A way there as a few straight legs, empty if there is none.
func path(from: Vector2, to: Vector2, who: String) -> PackedVector2Array:
	var out := PackedVector2Array()
	if not walkable(to, who):
		return out
	var g: AStarGrid2D = _navs[who]
	var a := _cell(from)
	if not walkable(from, who):                    # it may sit a hair inside a bush: the nearest open cell within 3
		var bd := 99
		for y in range(-3, 4):
			for x in range(-3, 4):
				var q := _cell(from) + Vector2i(x, y)
				if x * x + y * y < bd and g.is_in_boundsv(q) and not g.is_point_solid(q):
					bd = x * x + y * y
					a = q
		if bd == 99:
			return out
	var p := g.get_point_path(a, _cell(to))
	var i := 0
	while i < p.size() - 1:
		var j := mini(p.size() - 1, i + 40)
		while j > i + 1 and not clear_way(p[i], p[j], who):
			j -= 1
		out.append(p[j])
		i = j
	return out


## Can it go straight from a to b? A long leg between two open spots stays in the open.
func clear_way(a: Vector2, b: Vector2, who: String) -> bool:
	var far := a.distance_to(b)
	var n := ceili(far / 2.0)
	for i in n + 1:
		if not walkable(a.lerp(b, float(i) / maxi(1, n)), who):
			return false
	if _behind(a, who) or _behind(b, who):
		return far < 24.0
	for i in range(1, n):
		if _behind(a.lerp(b, float(i) / n), who):
			return false
	return true


## The night with half its strength, as a tint for something drawn over it.
func half_dark() -> Color:
	return Color.WHITE.lerp(_tint, night * 0.5)


## A ring on the water. t: seconds in; below 0 a drop falls first.
func ring(p: Vector2, t: float, big := false) -> void:
	if _rings.size() < RINGS:
		_rings.append(Vector4(p.x, p.y, t, 1.0 if big else 0.0))


# ---------- Every frame ----------

func tick(dt: float, now: float, view: Rect2, player: Vector2, alive: bool) -> void:
	time = now
	you = player
	screen = view.grow(-FxHome.VIEW_PAD)
	_here.clear()
	_in.clear()
	for c in critters:
		var far := maxf(absf(c.at.x - you.x), absf(c.at.y - you.y))
		if far > NEAR and c.home.distance_to(you) > NEAR:
			c.hide()
			continue
		if not c.still:
			c.t += dt
			c.tick(dt, c.at.distance_to(you) if alive else 1e9, c.home.distance_to(you) if alive else 1e9)
		if not view.has_point(c.at):
			c.hide()
			continue
		var l := c.layers()
		if l:
			_here.append(c)
			_in.append(l)
	if not _d.is_empty():
		_air_and_water(dt, view)


func _air_and_water(dt: float, view: Rect2) -> void:
	# In a cave the rings come from drips off the roof: a drop falls first, and less often.
	_drip_in -= dt
	if _drip_in <= 0.0:
		_drip_in = randf_range(0.5, 1.4) + (randf_range(0.8, 2) if _under else 0.0)
		var w := _one_of(_d.drips, view)
		if w != Vector2.INF:
			ring(w + Vector2(randf_range(-6, 6), randf_range(-5, 5)), -0.4 if _under else 0.0)
	var i := 0
	while i < _rings.size():
		var was := _rings[i].z
		_rings[i].z += dt
		if was < 0.0 and _rings[i].z >= 0.0:
			sound("drip_earth" if _under == "earth" else "drip_vault", Vector2(_rings[i].x, _rings[i].y))
		if _rings[i].z >= 1.6:
			_rings.remove_at(i)
		else:
			i += 1
	# Now and then a few crumbs, or a clod, drop off a wall (or down a pillar in the boar cave) and land in a little puff.
	if not _d.dirt.is_empty():
		_dirt_in -= dt
		if _dirt_in <= 0.0:
			_dirt_in = randf_range(9, 22)
			var w := _one_of(_d.dirt, view)
			if w != Vector2.INF:
				_dirt.append(Vector4(w.x + randf_range(-5, 5), w.y, -0.45, 1.0 if randf() < 0.3 else 0.0))
	elif not _d.pillars.is_empty():
		_dirt_in -= dt
		if _dirt_in <= 0.0:
			_dirt_in = randf_range(14, 30)
			var w := _one_of(_d.pillars, view)
			if w != Vector2.INF:
				var side: float = _d.pillars.filter(func(q: Array) -> bool: return q[0] == w.x and q[1] == w.y)[0][2]
				_dirt.append(Vector4(w.x + randf_range(-side, side), w.y, -0.45, 1.0 if randf() < 0.2 else 0.0))
	if not _dirt.is_empty():
		var was := _dirt[0].z
		_dirt[0].z += dt
		if was < 0.0 and _dirt[0].z >= 0.0:
			sound("dirt_clod" if _dirt[0].w > 0.0 else "dirt_trickle", Vector2(_dirt[0].x, _dirt[0].y))
		if _dirt[0].z >= 0.5:
			_dirt.pop_front()
	# A fire throws a few sparks up every few seconds.
	for f in _fire_in.size():
		var at := Vector2(_d.fires[f][0], _d.fires[f][1])
		if not view.has_point(at):
			continue
		_fire_in[f] -= dt
		if _fire_in[f] <= 0.0:
			_fire_in[f] = randf_range(2, 5)
			for n in 1 + randi() % 3:
				_sparks.add(at.x + randf_range(-2, 2), at.y - 4, randf_range(-10, 10), -randf_range(26, 44), randf_range(0.5, 0.95))
			sound("spark", at)
	for q: Array in _d.rings:
		if view.has_point(Vector2(q[0], q[1])):
			_rite(Vector2(q[0], q[1]), dt)
	if not _d.chimneys.is_empty():
		_smoke_in -= dt
		if _smoke_in <= 0.0:
			_smoke_in = 0.4
			for c: Array in _d.chimneys:
				if view.has_point(Vector2(c[0], c[1])):
					_smoke.append(Vector3(c[0] + randf_range(-1, 1), c[1], 0))
	i = 0
	while i < _smoke.size():
		_smoke[i] += Vector3((3.0 + sin(_smoke[i].z * 2.0)) * dt, -7.0 * dt, dt)
		if _smoke[i].z >= 3.2:
			_smoke.remove_at(i)
		else:
			i += 1


## js/world.js riteEmbers: while they chant round the Ring of Ash a slow trickle of embers comes off it, and a flare when
## Brother Tallow kindles his spark (from 2.0 to 2.9 s of his 3.3 s beat).
func _rite(at: Vector2, dt: float) -> void:
	var any := false
	var kindling := false
	for m in state.mobs:
		if not m.dead and IdleWays.chanting(m) and m.rite.distance_to(at - world.origin) < 4.0:
			any = true
			var beat := fmod(time, 3.3)
			kindling = kindling or m.type == &"acolyte" and beat >= 2.0 and beat < 2.9
	if any:
		_ember_in -= dt
		if _ember_in <= 0.0:
			_ember_in = randf_range(0.21, 0.56)
			_embers(at, 1)
	if kindling and not _kindled:
		_embers(at, 5)
		sound("spark", at)
	_kindled = kindling


func _embers(at: Vector2, n: int) -> void:
	for i in n:
		_sparks.add(at.x + randf_range(-5, 5), at.y + randf_range(-2, 2), randf_range(-5, 5), -randf_range(16, 30), randf_range(0.7, 1.2))


func _one_of(list: Array, view: Rect2) -> Vector2:
	var pick := Vector2.INF
	var n := 0
	for q: Array in list:
		if view.has_point(Vector2(q[0], q[1])):
			n += 1
			if randi() % n == 0:
				pick = Vector2(q[0], q[1])
	return pick


func busy(layer: int) -> bool:
	for l in _in:
		if l & layer:
			return true
	match layer:
		FxKind.FLOOR: return not _rings.is_empty()
		FxKind.OVER: return not _dirt.is_empty() or not _smoke.is_empty()
	return not _d.is_empty() and not (_d.holes.is_empty() and _d.mouths.is_empty() and _d.pots.is_empty() and _d.foxfire.is_empty())


func draw(on: CanvasItem, layer: int) -> void:
	if _d.is_empty():
		return
	match layer:
		FxKind.FLOOR:
			for r in _rings:
				var p := FxSheet.rv(Vector2(r.x, r.y))
				if r.z < 0.0:
					FxSheet.of("drop").put(on, p - Vector2(0, FxSheet.r(-r.z * 70.0)), 0)
				else:
					FxSheet.of("ripple_big" if r.w > 0.0 else "ripple").play(on, p, r.z)
		FxKind.LIT:
			_glows(on)
	for i in _here.size():
		if _in[i] & layer:
			_here[i].draw(on, layer)
	if layer != FxKind.OVER:
		return
	for s in _smoke:
		FxSheet.px(on, FxSheet.r(s.x), FxSheet.r(s.y), 3 if s.z > 1.2 else 2, 2, FxSheet.see(SMOKE, 0.55 * (1.0 - s.z / 3.2)))
	for q in _dirt:
		var name := "clod" if q.w > 0.0 else "crumbs"
		var p := FxSheet.rv(Vector2(q.x, q.y))
		if q.z < 0.0:
			FxSheet.of(name + "_fall").play(on, p, q.z + 0.45)
		else:
			FxSheet.of(name + "_puff").play(on, p, q.z)


## Slow motes over the darkness: dust out of a sinkhole, cold light out of a crypt's mouth, steam off a pot, foxfire.
func _glows(on: CanvasItem) -> void:
	for q: Array in _d.holes:
		if seen(Vector2(q[0], q[1]), 40):
			for i in 6:
				var ph := fposmod(time * 0.35 + i / 6.0, 1.0)
				FxSheet.px(on, FxSheet.r(q[0] - 14 + i * 5 + sin(time * 0.8 + i) * 3.0), FxSheet.r(q[1] + 2 - ph * 30.0), 1, 1, DUST[i % 2])
	for q: Array in _d.mouths:
		if seen(Vector2(q[0], q[1]), 40):
			for i in 4:
				var ph := fposmod(time * 0.6 + i / 4.0, 1.0)
				FxSheet.px(on, FxSheet.r(q[0] - 8 + i * 5 + sin(time + i) * 2.0), FxSheet.r(q[1] - ph * 22.0), 1, 1, COLD[i % 2])
	for q: Array in _d.pots:
		if seen(Vector2(q[0], q[1]), 40):
			for i in 4:
				var ph := fposmod(time * 0.45 + i / 4.0, 1.0)
				FxSheet.px(on, FxSheet.r(q[0] - 2 + i * 1.5 + sin(time * 1.3 + i * 2) * 2.0), FxSheet.r(q[1] - ph * 14.0), 1 + i % 2, 1, FxSheet.see(STEAM, 0.5 * sin(ph * PI)))
	for q: Array in _d.foxfire:
		if seen(Vector2(q[0], q[1]), 40):
			var p := 0.55 + 0.45 * sin(time * 0.9 + q[2])
			for i in FOX_AT.size():
				FxSheet.px(on, q[0] + FOX_AT[i].x, q[1] + FOX_AT[i].y, 1, 1, FxSheet.see(FOX, maxf(0.0, p - (i % 3) * 0.15)))
			var ph := fposmod(time * 0.2 + q[2], 1.0)
			FxSheet.px(on, q[0] + 8 + FxSheet.r(sin(time + q[2]) * 2.0), FxSheet.r(q[1] + 8 - ph * 14.0), 1, 1, FxSheet.see(FOX_MOTE, 0.6 * sin(ph * PI)))
