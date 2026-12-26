class_name Phantasm
extends RefCounted
## The Enchanter's Phantasm (js/anim.js ghostDraw): a violet double slides out of him, in whatever pose he is in, to where the
## decoy stands; a shimmer runs up it, the violet drains away and it is a see-through copy of him until it fades.
## Looks only: the decoy is there for the monsters from the first moment (rules DecoyModel).
## Made of his own pictures (HeroSet), so it wears what he wears. One per player, kept and shown again.

const GO := 0.3                    # it slides out
const SHIM := 0.3                  # the shimmer runs up it
const SEEN := 0.45                 # how see-through it is after that
const BEHIND := 0.05
const SHADER := preload("res://screen/fx/phantasm.gdshader")
const LIGHT := Color("#d8bcff")
const FADES := Color("#c8a0ff")
const SPARK_X: Array[int] = [-7, 7, -4, 4, -1, -6, 6, 2, -2, 5, -5, 1, 3, -3, 8, -8]

var home: FxHome
var _doubles := {}                 # player id -> Double


## One picture of him, body and gear, through the violet shader.
class Figure:
	extends Node2D
	var hero: HeroSet
	var hands := {}
	var frame := -1
	var body := Sprite2D.new()
	var gear := Node2D.new()

	func _init() -> void:
		body.centered = false
		body.region_enabled = true
		add_child(body)
		add_child(gear)
		for n: CanvasItem in [body, gear]:
			var m := ShaderMaterial.new()
			m.shader = SHADER
			m.set_shader_parameter(&"numbers", n == body)
			n.material = m
		gear.draw.connect(func() -> void:
			if hero and frame >= 0:
				hero.draw_gear(gear, frame, hands))

	func pose(f: int, at: Vector2) -> void:
		position = at
		visible = true
		if f != frame:
			frame = f
			body.region_rect = hero.body_rect(f)
			body.position = hero.body_at(f)
			gear.queue_redraw()

	## seen: how much of his own colours show; violet: how much violet lies over them (0-1 each).
	func look(seen: float, violet: float) -> void:
		for n: CanvasItem in [body, gear]:
			(n.material as ShaderMaterial).set_shader_parameter(&"seen", seen)
			(n.material as ShaderMaterial).set_shader_parameter(&"violet", violet)

	## Other colours than violet, dark to light (a blink's pale blue).
	func tint(dark: Color, middle: Color, light: Color) -> void:
		for n: CanvasItem in [body, gear]:
			(n.material as ShaderMaterial).set_shader_parameter(&"dark", dark)
			(n.material as ShaderMaterial).set_shader_parameter(&"middle", middle)
			(n.material as ShaderMaterial).set_shader_parameter(&"light", light)

	## Shows only this many pixels either side of his middle.
	func narrow(px: float) -> void:
		for n: Node2D in [body, gear]:
			(n.material as ShaderMaterial).set_shader_parameter(&"mid_x", -n.position.x)
			(n.material as ShaderMaterial).set_shader_parameter(&"half_width", px)

	## Puts on what he wears and holds now.
	func wear(v: ActorView) -> void:
		if hero != v._hero:
			hero = v._hero
			body.texture = hero.body
			frame = -1
		if hands != v._hands:
			hands = v._hands
			gear.queue_redraw()
		(body.material as ShaderMaterial).set_shader_parameter(&"palette", (v._body.material as ShaderMaterial).get_shader_parameter(&"palette"))


## Stands among the characters where the decoy is; its node's spot is the decoy's feet.
class Double:
	extends Node2D
	var decoy: DecoyModel
	var born := 0.0
	var trail := Figure.new()
	var me := Figure.new()
	var spark := -1.0               # how far the shimmer is, -1 = none

	func _init() -> void:
		add_child(trail)
		add_child(me)

	func _draw() -> void:
		if spark < 0.0:
			return
		for i in 16:
			var u := spark * 1.5 - (i % 4) * 0.12
			if u >= 0.0 and u <= 1.0:
				draw_rect(Rect2(SPARK_X[i], -FxSheet.r(u * 19.0) - (i * 5) % 6, 1, 2 if i % 2 else 1), Color(LIGHT if i % 3 else Color.WHITE, 1.0 - u * 0.7))


func new_area() -> void:
	for d: Double in _doubles.values():
		d.queue_free()
	_doubles.clear()


func show(p: PlayerModel, v: ActorView) -> void:
	for id: int in _doubles.keys():                       # whoever cast it is someone else now (a class switch)
		if home.state.player(id) == null:
			_doubles[id].queue_free()
			_doubles.erase(id)
	var d: Double = _doubles.get(p.id)
	if p.decoy == null:
		if d and d.visible:
			d.visible = false
			if not p.dead:
				home.specks.burst(d.position + Vector2(0, -6), FADES, 8)
		return
	if v._hero == null:
		return
	if d == null:
		d = Double.new()
		home.world.sorted.add_child(d)
		_doubles[p.id] = d
	if d.decoy != p.decoy:
		d.decoy = p.decoy
		d.born = home.state.time
	d.visible = true
	d.position = FxSheet.rv(home.spot(p.decoy)) - Vector2(0, BEHIND)          # it comes out from behind him
	for f: Figure in [d.trail, d.me]:
		f.wear(v)
	# fx: the moment in the move the double leaves him, the end of its first beat.
	var t: float = home.state.time - d.born - v._hero.wind_up("phantasm")
	d.trail.visible = false
	d.me.visible = false
	var q := clampf((t - GO) / SHIM, 0.0, 1.0)
	var was := d.spark
	d.spark = q if t >= GO and q < 1.0 else -1.0
	if d.spark != was:
		d.queue_redraw()
	if t < 0.0:
		return
	if t < GO:
		var s := 1.0 - (1.0 - t / GO) * (1.0 - t / GO)
		var from := v.position - d.position
		var step := v._shift                                    # he steps back from it as he casts
		if t / GO > 0.2:                                    # a fainter one trailing behind it
			d.trail.pose(v._frame, FxSheet.rv(from * (1.0 - s * 0.5) + step))
			d.trail.look(0.0, 0.25)
		d.me.pose(v._frame, FxSheet.rv(from * (1.0 - s) + step))
		d.me.look(0.0, 0.75)
		return
	d.me.pose(int(v._hero.clips.stand.f[v._mode][SpriteSet.ORDER.find("se" if p.decoy.dir >= 0 else "sw")][0]), Vector2.ZERO)     # standing
	d.me.look(SEEN, 0.7 * (1.0 - q))
