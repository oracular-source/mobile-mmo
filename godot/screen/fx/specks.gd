class_name Specks
extends RefCounted
## Loose one-pixel bits: dust, shards, sparks (web js/fx.js parts, js/world.js sparks). A fixed pool in plain arrays: nothing is
## made or thrown away while they fly, and no particle nodes. Which layer draws them is fx_home.gd's job.

const MAX := 256
const SPARK := [Color("#ffe9a8"), Color("#ff8a3c")]

var n := 0
var sparks := false               # fire sparks: they fall back, slow down, cool from gold to orange and fade
var _x := PackedFloat32Array()
var _y := PackedFloat32Array()
var _vx := PackedFloat32Array()
var _vy := PackedFloat32Array()
var _t := PackedFloat32Array()
var _life := PackedFloat32Array()
var _col := PackedColorArray()


func _init(are_sparks := false) -> void:
	sparks = are_sparks
	for a: Variant in [_x, _y, _vx, _vy, _t, _life]:
		a.resize(MAX)
	_col.resize(MAX)


func add(x: float, y: float, vx: float, vy: float, life: float, c := Color.WHITE) -> void:
	if n >= MAX:
		return
	_x[n] = x
	_y[n] = y
	_vx[n] = vx
	_vy[n] = vy
	_t[n] = 0.0
	_life[n] = life
	_col[n] = c
	n += 1


## fx.js burst: a little shower from one spot. up: it rises instead of scattering.
func burst(at: Vector2, c: Color, count: int, up := false) -> void:
	for i in count:
		add(at.x + randf_range(-4, 4), at.y + randf_range(-4, 2), randf_range(-12, 12),
			randf_range(-28, -12) if up else randf_range(-18, 8), randf_range(0.4, 0.9), c)


## anim.js fxBits: dust thrown out of a spot, its colours in turn.
func bits(at: Vector2, cols: Array, count: int, speed: float, up: float, life := 1.0) -> void:
	for i in count:
		add(at.x + randf_range(-2, 2), at.y + randf_range(-2, 2), randf_range(-1, 1) * speed,
			randf_range(-1, 1) * speed - up, randf_range(0.35, 0.75) * life, cols[i % cols.size()])


func tick(dt: float) -> void:
	var i := 0
	while i < n:
		_t[i] += dt
		if _t[i] > _life[i]:          # the last one takes its place
			n -= 1
			_x[i] = _x[n]
			_y[i] = _y[n]
			_vx[i] = _vx[n]
			_vy[i] = _vy[n]
			_t[i] = _t[n]
			_life[i] = _life[n]
			_col[i] = _col[n]
			continue
		_x[i] += _vx[i] * dt
		_y[i] += _vy[i] * dt
		if sparks:
			_vy[i] += 22.0 * dt
			_vx[i] *= pow(0.98, dt * 60.0)
		i += 1


func draw(on: CanvasItem) -> void:
	for i in n:
		var c := _col[i]
		if sparks:
			var k := _t[i] / _life[i]
			c = FxSheet.see(SPARK[0 if k < 0.4 else 1], 1.0 - k * k)
		FxSheet.px(on, FxSheet.r(_x[i]), FxSheet.r(_y[i]), 1, 1, c)
