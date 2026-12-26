class_name WorldView
extends Node2D
## Draws one area from its exported pictures (godot/assets/<area>/, tools/godot_export_area.py), the pilot's method:
## ground -> fog -> target ring -> things and characters sorted north to south -> darkness (light.png) -> firelight
## (glow.png, added) -> flicker -> flames -> world overlay (health bars). Everything here is in ground-picture pixels;
## map pixels + origin = ground pixels. Reads nothing from the rules but where the player stands (see-through trees).

const FlamesScript := preload("res://screen/flames.gd")
const THINGS_A_STEP := 40

var meta: Dictionary
var area_id := ""
var origin := Vector2.ZERO
var sorted: Node2D                 # things + actors, y-sorted
var floor_layer: Node2D            # on the ground, under everything standing (target ring, bodies)
var light: Sprite2D                # the darkness picture (moving lights cut holes in it, fx/dark_lights.gd)
var wind: WorldWind                # gusts through the trees and the grass (wind/), null where it never blows
var overlay: Node2D                # over the darkness (health bars)
var flames := Node2D.new()
var _fog: Node2D
var _flick: Array = []             # [Sprite2D, light weight]
var _fade_cells := {}              # 64 px cell -> [[Sprite2D, box, sort_y]]
var _fading: Array = []
var _pics: AreaPics                # the big pictures, while it is being built
var _steps: Array[Callable] = []   # what is left to build
var _todo: Array = []              # things still to stand up
var _cuts := {}                    # picture name -> its Texture2D (things)


## The whole area at once, for when the screen is black anyway.
func build(id: String) -> void:
	begin(id)
	while step():
		pass


## Or in small pieces, while you walk toward it (ahead.gd): begin, then step until it says false.
func begin(id: String) -> void:
	area_id = id
	_pics = AreaPics.new(id)
	_steps = _pics.steps()
	_steps.append_array([_lay_ground, _open_wind, _read_things, _stand_things, _light_up, _set_fires])


func step() -> bool:
	(_steps.pop_front() as Callable).call()
	return not _steps.is_empty()


## One of its big pictures (AreaPics.NAMES), null if it has none. Only while it is being built.
func pic(name: String) -> Texture2D:
	return _pics.pic(name)


## How many of its big pictures are there so far, and the last of them (ahead.gd shows each once).
func made() -> int:
	return _pics._made.size() if _pics else 0


func newest() -> Texture2D:
	return _pics._made.values()[-1]


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:                  # let go half built: what has no parent yet goes too
		for n: Node in [flames, wind.over if wind else null]:
			if is_instance_valid(n) and n.get_parent() == null:
				n.free()


func _dir() -> String:
	return "res://assets/%s/" % area_id


func _lay_ground() -> void:
	meta = JSON.parse_string(FileAccess.get_file_as_string(_dir() + "meta.json"))
	origin = Vector2(meta["origin"][0], meta["origin"][1])
	AreaWater.lay(_sprite(pic("ground")), _dir(), pic("water_loops"))


func _open_wind() -> void:
	wind = WorldWind.open(self)
	_fog = Node2D.new()
	add_child(_fog)
	_add_fog()
	floor_layer = Node2D.new()
	add_child(floor_layer)
	sorted = Node2D.new()
	sorted.y_sort_enabled = true
	add_child(sorted)


func _light_up() -> void:
	if wind:
		add_child(wind.over)
	light = _sprite(pic("light"))
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_sprite(pic("glow")).material = add
	var flicker := Node2D.new()
	add_child(flicker)
	_add_flicker(flicker, add)


func _set_fires() -> void:
	flames.set_script(FlamesScript)
	add_child(flames)
	flames.setup(meta, area_id, sorted)
	flames.wind = wind
	var area_glow := AreaGlow.new()
	add_child(area_glow)
	area_glow.setup(meta, area_id)
	overlay = Node2D.new()
	add_child(overlay)
	_pics = null
	_cuts = {}


## The rat hole in the wall just above a spot (meta.json rat_holes), {} if none is close.
func hole_near(at: Vector2) -> Dictionary:
	var best := {}
	var bd := 40.0
	for h: Dictionary in meta.get("rat_holes", []):
		var d := at.distance_to(Vector2(h.x, h.y))
		if d < bd:
			bd = d
			best = h
	return best


## The standing thing whose picture starts at x and is sorted at sort_y (things.json), null if there is none.
func thing_at(spot: Vector2) -> Sprite2D:
	for n in sorted.get_children():
		if n is Sprite2D and n.position == spot + Vector2(0, 0.5):
			return n
	return null


func _sprite(tex: Texture2D) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = tex
	s.centered = false
	add_child(s)
	return s


func _read_things() -> void:
	_todo = JSON.parse_string(FileAccess.get_file_as_string(_dir() + "things.json"))
	_todo.reverse()                    # taken from the end


## THINGS_A_STEP of them; comes back for the rest.
func _stand_things() -> void:
	var dir := _dir()
	var cache := _cuts
	# One sheet for every thing picture (tools/godot_pack_atlas.py): trees next to each other then share one draw call.
	# Where the wind blows, that sheet is wind.png (it holds the resting pictures too); a thing it doesn't know uses this one.
	var sheet := pic("things_atlas")
	for i in mini(THINGS_A_STEP, _todo.size()):
		var t: Dictionary = _todo.pop_back()
		var s := Sprite2D.new()
		var img: String = t["img"]
		var dressed := wind != null and wind.dress(s, t)
		if not dressed and not cache.has(img):
			if sheet and t.has("atlas"):
				var at := AtlasTexture.new()
				at.atlas = sheet
				var r: Array = t["atlas"]
				at.region = Rect2(r[0], r[1], r[2], r[3])
				cache[img] = at
			else:
				cache[img] = load(dir + img)
		if not dressed:
			s.texture = cache[img]
		s.centered = false
		# Sorted by sort_y; +0.5 so a character standing exactly on sort_y is drawn behind it (the web game's tie rule).
		var sy: float = float(t["sort_y"]) + 0.5
		s.position = Vector2(t["x"], sy)
		s.offset = Vector2(0, float(t["y"]) - sy)
		sorted.add_child(s)
		if t.get("fades", false):
			var b: Array = t["box"]
			for cx in range(int(b[0] - 6) >> 6, (int(b[2] + 6) >> 6) + 1):
				for cy in range(int(b[1]) >> 6, (int(b[3] + 14) >> 6) + 1):
					var k := Vector2i(cx, cy)
					if not _fade_cells.has(k):
						_fade_cells[k] = []
					_fade_cells[k].append([s, b, float(t["sort_y"])])
	if not _todo.is_empty():
		_steps.push_front(_stand_things)


## Live mist (web game drawAreaFog): soft white-green blobs drifting sideways on the ground.
func _add_fog() -> void:
	var tex := _radial([0.0, 1.0], [Color(190 / 255.0, 210 / 255.0, 205 / 255.0, 0.55), Color(190 / 255.0, 210 / 255.0, 205 / 255.0, 0.0)], 96, 48)
	for f: Dictionary in meta.get("fogs", []):
		var n: int = int(round(f["w"] * f["h"] / 2600.0)) + 2
		for i in n:
			var s := Sprite2D.new()
			s.texture = tex
			s.modulate.a = 0.22
			var h := float(i * 37 % 100) / 100.0
			s.position = Vector2(f["x"] + f["w"] * h, f["y"] + f["h"] * float(i * 61 % 100) / 100.0)
			s.set_meta("x0", s.position.x)
			s.set_meta("ph", i * 1.7)
			_fog.add_child(s)


func _add_flicker(parent: Node2D, add: Material) -> void:
	var warm := Color(1, 150 / 255.0, 60 / 255.0)
	var tex := _radial([0.0, 0.5, 1.0], [Color(warm, 1), Color(warm, 0.25), Color(warm, 0)], 64, 64)
	for L: Dictionary in meta["lights"]:
		if L["w"] <= 0:
			continue
		var s := Sprite2D.new()
		var rr: float = max(6.0, round(L["r"] * 0.45))
		s.texture = tex
		s.material = add
		s.scale = Vector2(rr * 2 / 64.0, rr * 2 / 64.0 / 1.15)
		s.position = Vector2(L["x"], L["y"])
		parent.add_child(s)
		_flick.append([s, float(L["w"]), float(L["w"])])


## The candles inside this box (ground pixels): do their flames burn, does their light flicker.
func lamps(box: Rect2, burn: bool, flicker: bool) -> void:
	flames.put_out(box, not burn)
	for f: Array in _flick:
		if box.has_point(f[0].position):
			f[1] = f[2] if flicker else 0.0


static func _radial(offsets: Array, colors: Array, w: int, h: int) -> GradientTexture2D:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array(offsets)
	g.colors = PackedColorArray(colors)
	var tex := GradientTexture2D.new()
	tex.gradient = g
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	tex.width = w
	tex.height = h
	return tex


## Per frame: flicker, fog drift, see-through trees round `focus` (the player's feet, ground pixels).
## and round `target` (your target's, INF = none).
func animate(delta: float, focus: Vector2, target := Vector2.INF) -> void:
	var t := Time.get_ticks_msec() / 1000.0
	var fl := 1.0 + 0.04 * sin(9.0 * t) + 0.02 * sin(23.0 * t)
	var a: float = max(0.0, (fl - 0.95) * 3.0)
	for f in _flick:
		f[0].visible = a > 0.0
		f[0].modulate.a = a * f[1] / 255.0
	for s in _fog.get_children():
		s.position.x = s.get_meta("x0") + 18.0 * sin(t * 0.15 + s.get_meta("ph"))
	_fade(delta, focus, target)


## Trees and roofs go 40% see-through while you, or your target, stand behind them (web game fade rule).
func _fade(delta: float, you: Vector2, target: Vector2) -> void:
	var want := {}
	for p: Vector2 in [you, target]:
		if p == Vector2.INF:
			continue
		for e in _fade_cells.get(Vector2i(int(p.x) >> 6, int(p.y) >> 6), []):
			var b: Array = e[1]
			if p.y < e[2] and p.x >= b[0] - 6 and p.x <= b[2] + 6 and p.y > b[1] + 4 and p.y - 14 < b[3]:
				want[e[0]] = true
				if not _fading.has(e[0]):
					_fading.append(e[0])
	var ease := 1.0 - pow(0.8, delta * 60.0)
	for s in _fading.duplicate():
		var goal := 0.4 if want.has(s) else 1.0
		s.modulate.a += (goal - s.modulate.a) * ease
		if goal == 1.0 and s.modulate.a > 0.99:
			s.modulate.a = 1.0
			_fading.erase(s)
