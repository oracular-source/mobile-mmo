extends MonkLook
## The Bellringer (js/render.js the Toll's shockwave, js/world.js tollRing, tollSmash; js/anim.js flipWindow): the wave rolling out
## along the floor with a gap behind whatever stands in its way, stone dust off what it hits, dust off the ceiling; and his great
## bell, left standing where he fell.

const GOLD := Color("#ffd27a")
const CEILING := [Color("#8a8690"), Color("#6e6a72"), Color("#6e6a72")]
const STONE := [Color("#fff2cc"), Color("#b8ad98"), Color("#b8ad98")]
const WAVE := preload("res://screen/fx/bosses/toll_wave.gdshader")
const WAVES := 2                     # his last toll can go out while the one before still rolls
const SEE := 0.4                     # how solid the bell is in front of someone behind it
const OVAL := {"rx": 9.0, "top": 22.0, "bot": 4.0}

var _waves: Array[Wave] = []
var _warm := 4                       # frames the wave is shown unseen, so its first one doesn't stop the phone
var _smashed := {}                   # "ring start|what" already broken on
var _bell: SortBit
var _ghost := 1.0                    # eases to SEE while someone is behind the bell
var _behind: Array[Vector2] = []     # their spots, from the bell


## One wave: a flat piece of floor whose shader draws the three lines (toll_wave.gdshader), whole pixels.
class Wave:
	extends Node2D
	const BOX := Rect2(-160, -100, 320, 200)
	var ring := {}
	var mat := ShaderMaterial.new()
	var _cut := Image.create_empty(256, 1, false, Image.FORMAT_R8)
	var _cut_tex := ImageTexture.create_from_image(_cut)

	func _init(solid: Texture2D) -> void:
		mat.shader = WAVE
		mat.set_shader_parameter("solid", solid)
		mat.set_shader_parameter("cut", _cut_tex)
		material = mat

	func _draw() -> void:
		draw_rect(BOX, Color.WHITE)

	## Where it runs into something is fixed once it rolls, so it is handed over once.
	func start(r: Dictionary, origin: Vector2) -> void:
		ring = r
		for i in 256:
			_cut.set_pixel(i, 0, Color8(mini(255, int(minf(r.cut[i], 255.0))), 0, 0))
		_cut_tex.update(_cut)
		var at := Vector2(r.x, r.y)
		position = FxSheet.rv(at + origin)
		mat.set_shader_parameter("middle", FxSheet.rv(at))
		mat.set_shader_parameter("off", at - FxSheet.rv(at))


func begin() -> void:
	super()
	var solid := ImageTexture.create_from_image(Image.create_from_data(state.map.w_px, state.map.h_px, false, Image.FORMAT_R8, state.map.solid))
	for i in WAVES:
		var w := Wave.new(solid)
		home.world.add_child(w)
		home.world.move_child(w, 1)                    # on the ground, under everything standing
		w.mat.set_shader_parameter("rad", 0.0)
		_waves.append(w)


func heard(kind: StringName, d: Dictionary) -> void:
	super(kind, d)
	if d.get("mob", -1) != m.id or kind != &"toll_rings":
		return
	var w: Wave = _waves[0] if _waves[0].ring.is_empty() else _waves[1]
	w.start(d.ring, home.world.origin)
	if d.ring.last:
		return
	home.specks.burst(home.spot(m) + Vector2(0, -10), GOLD, 14, true)
	var me := home.spot(state.player(home.me))
	for k in 26:                                       # dust off the ceiling
		home.specks.add(me.x + randf_range(-110, 110), me.y + randf_range(-130, 30), randf_range(-3, 3), randf_range(30, 60),
			randf_range(0.7, 1.3), CEILING[k % 3])


func tick(dt: float) -> void:
	super(dt)
	for w in _waves:
		if w.ring.is_empty():
			w.visible = _warm > 0
			if _warm > 0:
				w.position = home.view.get_center().round()
			continue
		var r := w.ring
		w.visible = r.t < r.life
		if not w.visible:
			w.ring = {}
			_smashed.clear()
			continue
		w.mat.set_shader_parameter("rad", minf(150.0, r.t * 90.0))
		w.mat.set_shader_parameter("end", clampf(1.0 - (r.t - 150.0 / 90.0) / 0.25, 0.0, 1.0))
		_smash(r)
	_warm = maxi(0, _warm - 1)
	if _gone_at != Vector2.INF and _move.falls and _t >= _secs - float(_move.s[-1]):
		_stand_bell(dt)


## Stone dust and chips thrown back off the face the wave breaks on.
func _smash(r: Dictionary) -> void:
	for key: String in r.hits:
		var h: Dictionary = r.hits[key]
		var id := "%s|%s" % [r.t0, key]
		if _smashed.has(id) or minf(150.0, r.t * 90.0) < h.r:
			continue
		_smashed[id] = true
		var u := (Vector2(h.x, h.y) - Vector2(r.x, r.y)).normalized()
		var at := Vector2(h.x, h.y) + home.world.origin
		for i in 30:
			var sp := randf_range(20, 65)
			home.specks.add(at.x + randf_range(-5, 5), at.y - randf_range(1, 7), -u.x * sp * 0.5 + randf_range(-20, 20),
				-u.y * sp * 0.4 - randf_range(10, 30), randf_range(0.35, 0.85), STONE[i % 3])


func done() -> bool:
	return super() and _bell == null and _waves.all(func(w: Wave) -> bool: return w.ring.is_empty())


func leave() -> void:
	for n: Node2D in _waves + ([_bell] if _bell else []):
		n.queue_free()
	_waves.clear()
	_bell = null


# ---------- his bell ----------

## Once it is down it is no longer his picture but a thing standing there (_stand_bell).
func _layer_now() -> int:
	return 0 if _move.falls and _t >= _secs - float(_move.s[-1]) else FxKind.OVER


## The last picture of his death stands among the characters: you pass behind it from the north. It stays until you leave
## the floor, or he is back on his feet.
func _stand_bell(dt: float) -> void:
	if state.mobs.any(func(o: MobModel) -> bool: return o.type == m.type and not o.dead):
		if _bell:
			_bell.queue_free()
			_bell = null
		return
	if _bell == null:
		_bell = SortBit.new()
		_bell.picture = _draw_bell
		home.world.sorted.add_child(_bell)
	var p := state.player(home.me)
	var foe := state.mob(p.target_id)
	_behind.clear()
	for o: Actor in [p, foe]:
		if o and not o.dead and _is_behind(home.spot(o) - _gone_at):
			_behind.append(FxSheet.rv(home.spot(o) - _gone_at))
	_ghost = lerpf(_ghost, SEE if not _behind.is_empty() else 1.0, 1.0 - pow(0.8, dt * 60.0))
	_bell.place(_gone_at, _gone_at.y + 1.0, hash([_behind, roundi(_ghost * 50.0)]))


## render.js behindTree, with the bell's own box.
func _is_behind(q: Vector2) -> bool:
	var box := _bell_box()
	return q.y < 1.0 and q.x + 6.0 > box.position.x and q.x - 6.0 < box.end.x and q.y > box.position.y + 4.0 and q.y - 14.0 < box.end.y


func _bell_box() -> Rect2:
	var pic: AtlasTexture = pics.dead.e[-1]
	return Rect2(pic.margin.position - pics.dir("s").anchor, pic.region.size)


## Whole, or with an oval round each of them thinned out, in whole pixel rows.
func _draw_bell(on: SortBit) -> void:
	var box := _bell_box()
	var src: Rect2 = (pics.dead.e[-1] as AtlasTexture).region
	var r := -pics.dead_shadow_off.x
	FxSheet.px(on, -r, -2, r * 2 + 1, 2, Color(0, 0, 0, 0.5))
	FxSheet.px(on, -r + 1, 0, r * 2 - 1, 1, Color(0, 0, 0, 0.5))
	for j in int(box.size.y):
		var y := box.position.y + j
		var thin := Vector2.ZERO                       # from, to: the thinned part of this row
		for q in _behind:
			var k := 1.0 - pow((y - (q.y + (OVAL.bot - OVAL.top) / 2.0)) / ((OVAL.top + OVAL.bot) / 2.0), 2.0)
			if k > 0.0:
				var hw := roundf(OVAL.rx * sqrt(k))
				thin = Vector2(q.x - hw, q.x + hw + 1.0) if thin == Vector2.ZERO else Vector2(minf(thin.x, q.x - hw), maxf(thin.y, q.x + hw + 1.0))
		var a := clampf(thin.x - box.position.x, 0.0, box.size.x)
		var b := clampf(thin.y - box.position.x, a, box.size.x)
		if thin == Vector2.ZERO or _ghost > 0.99:
			a = box.size.x
			b = a
		for part: Array in [[0.0, a, 1.0], [a, b, _ghost], [b, box.size.x, 1.0]]:
			if part[1] > part[0]:
				on.draw_texture_rect_region(pics.sheet, Rect2(box.position.x + part[0], y - 1.0, part[1] - part[0], 1),
					Rect2(src.position.x + part[0], src.position.y + j, part[1] - part[0], 1), Color(1, 1, 1, part[2]))
