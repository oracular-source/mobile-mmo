extends Node2D
# The crossroads (GODOT1 pilot). Every picture here was captured from the web game
# (tools/godot_export_area.py), so Godot shows the same pixels; Godot just draws them on the GPU.
# Layers, as in the web game: ground -> trees/buildings/props and the player, sorted north to south
# -> darkness (light.png) -> firelight (glow.png, added) -> flicker -> flames (unlit) -> FPS readout.

const A := "res://assets/crossroads/"
var meta: Dictionary
var hit: Image                    # black = solid, one pixel per game pixel (map space)
var origin := Vector2.ZERO
var fade_cells := {}              # 64 px cell -> [ [Sprite2D, box] ] for the see-through trees
var fading: Array = []
var flick: Array = []             # [Sprite2D, light] warm flicker stamps
@onready var sorted: Node2D = $Sorted
@onready var player: Node2D = $Sorted/Player
@onready var cam: Camera2D = $Camera
@onready var flames_node: Node2D = $Flames
@onready var fps_label: Label = $HUD/FPS

func _ready() -> void:
	meta = JSON.parse_string(FileAccess.get_file_as_string(A + "meta.json"))
	origin = Vector2(meta["origin"][0], meta["origin"][1])
	hit = (load(A + meta["hit"]["img"]) as Texture2D).get_image()
	$Ground.texture = load(A + "ground.png")
	_add_things()
	_add_fog()
	$Light.texture = load(A + "light.png")
	$Glow.texture = load(A + "glow.png")
	_add_flicker()
	flames_node.flames = meta["flames"]
	player.world = self
	player.position = Vector2(meta["start"][0], meta["start"][1])

func _add_things() -> void:
	var tex_cache := {}
	for t in JSON.parse_string(FileAccess.get_file_as_string(A + "things.json")):
		var s := Sprite2D.new()
		var img: String = t["img"]
		if not tex_cache.has(img): tex_cache[img] = load(A + img)
		s.texture = tex_cache[img]
		s.centered = false
		# Sorted by sort_y; +0.5 so a player standing exactly on sort_y is drawn behind it (web game's tie rule).
		var sy: float = float(t["sort_y"]) + 0.5
		s.position = Vector2(t["x"], sy)
		s.offset = Vector2(0, float(t["y"]) - sy)
		sorted.add_child(s)
		if t.get("fades", false):
			var b: Array = t["box"]
			for cx in range(int(b[0] - 6) >> 6, (int(b[2] + 6) >> 6) + 1):
				for cy in range(int(b[1]) >> 6, (int(b[3] + 14) >> 6) + 1):
					var k := Vector2i(cx, cy)
					if not fade_cells.has(k): fade_cells[k] = []
					fade_cells[k].append([s, b, float(t["sort_y"])])

func _add_fog() -> void:
	# Live mist (web game drawAreaFog): soft white-green blobs drifting sideways on the ground.
	var g := Gradient.new()
	g.set_color(0, Color(190 / 255.0, 210 / 255.0, 205 / 255.0, 0.55))
	g.set_color(1, Color(190 / 255.0, 210 / 255.0, 205 / 255.0, 0.0))
	var tex := GradientTexture2D.new()
	tex.gradient = g; tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5); tex.fill_to = Vector2(1.0, 0.5); tex.width = 96; tex.height = 48
	for f in meta.get("fogs", []):
		var n: int = int(round(f["w"] * f["h"] / 2600.0)) + 2
		for i in n:
			var s := Sprite2D.new()
			s.texture = tex; s.modulate.a = 0.22
			var h := float(i * 37 % 100) / 100.0
			s.position = origin + Vector2(f["x"] + f["w"] * h, f["y"] + f["h"] * float(i * 61 % 100) / 100.0)
			s.set_meta("x0", s.position.x); s.set_meta("ph", i * 1.7)
			$Fog.add_child(s)

func _add_flicker() -> void:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
	g.colors = PackedColorArray([Color(1, 150 / 255.0, 60 / 255.0, 1), Color(1, 150 / 255.0, 60 / 255.0, 0.25), Color(1, 150 / 255.0, 60 / 255.0, 0)])
	var tex := GradientTexture2D.new()
	tex.gradient = g; tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5); tex.fill_to = Vector2(1.0, 0.5); tex.width = 64; tex.height = 64
	var add := CanvasItemMaterial.new(); add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	for L in meta["lights"]:
		if L["w"] <= 0: continue
		var s := Sprite2D.new()
		var rr: float = max(6.0, round(L["r"] * 0.45))
		s.texture = tex; s.material = add
		s.scale = Vector2(rr * 2 / 64.0, rr * 2 / 64.0 / 1.15)
		s.position = Vector2(L["x"], L["y"])
		$FlickerLayer.add_child(s)
		flick.append([s, float(L["w"])])

func walkable(p: Vector2) -> bool:
	var m := (p - origin).round()
	if m.x < 0 or m.y < 0 or m.x >= hit.get_width() or m.y >= hit.get_height(): return false
	return hit.get_pixel(int(m.x), int(m.y)).r > 0.5

func _process(delta: float) -> void:
	var t := Time.get_ticks_msec() / 1000.0
	# Camera: whole game pixels, the web game's zoom (screen pixels per game pixel at Normal zoom).
	var vs := get_viewport().get_visible_rect().size
	var z: int = max(2, int(ceil(min(vs.x, vs.y) / 210.0)) - 1)
	cam.zoom = Vector2(z, z)
	cam.position = player.position.round()
	# Firelight flicker, same formula as the web game.
	var fl := 1.0 + 0.04 * sin(9.0 * t) + 0.02 * sin(23.0 * t)
	var a: float = max(0.0, (fl - 0.95) * 3.0)
	for f in flick:
		f[0].visible = a > 0.0
		f[0].modulate.a = a * f[1] / 255.0
	for s in $Fog.get_children():
		s.position.x = s.get_meta("x0") + 18.0 * sin(t * 0.15 + s.get_meta("ph"))
	_fade(delta)
	fps_label.text = "%d fps" % Engine.get_frames_per_second()

func _fade(delta: float) -> void:
	# Trees and roofs go 40% see-through while you stand behind them (web game fade rule).
	var p: Vector2 = player.position
	var k := Vector2i(int(p.x) >> 6, int(p.y) >> 6)
	var want := {}
	for e in fade_cells.get(k, []):
		var b: Array = e[1]
		if p.y < e[2] and p.x >= b[0] - 6 and p.x <= b[2] + 6 and p.y > b[1] + 4 and p.y - 14 < b[3]:
			want[e[0]] = true
			if not fading.has(e[0]): fading.append(e[0])
	var ease := 1.0 - pow(0.8, delta * 60.0)
	for s in fading.duplicate():
		var goal := 0.4 if want.has(s) else 1.0
		s.modulate.a += (goal - s.modulate.a) * ease
		if goal == 1.0 and s.modulate.a > 0.99:
			s.modulate.a = 1.0; fading.erase(s)
