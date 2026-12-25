class_name RoomFires
extends RoomPart
## The Prior's fires (js/priorlights.js): when the portcullis slams they sputter and die one by one, from the door behind you
## toward the stairs, a wisp of smoke rising from each; when it lifts they catch again the same way. The two shafts of daylight
## stay. Looks only. The darkness and the firelight wear these shaders only while a fire is less than fully lit.

const DARK := preload("res://screen/fx/bosses/rooms/dark_fires.gdshader")
const GLOW := preload("res://screen/fx/bosses/rooms/glow_fires.gdshader")
const N := 6                         # what the shaders can hold
const SMOKE := Color("#8a909c")

var _lock: LockedRoom
var _f: Dictionary
var _k := PackedFloat32Array()       # how lit each is, 0-1
var _off := PackedFloat32Array()     # when it died, state time
var _shut := false
var _t := 0.0                        # when they last started to change
var _dark := false                   # some are out or on their way
var _flames: Array = []              # [Flames' Glow, fire]
var _flick: Array = []               # [WorldView's flicker entry, fire]
var _glow: Sprite2D
var _add: Material                   # what the firelight wears otherwise
var _dim := ShaderMaterial.new()     # on the darkness
var _less := ShaderMaterial.new()    # on the firelight


func begin() -> void:
	_f = info.fires
	_lock = rooms.locks[0]
	_k.resize(N)
	_k.fill(1.0)
	_off.resize(N)
	_off.fill(-INF)
	var at := func(p: Vector2, list: Array) -> int:        # which fire this light or flame belongs to, -1 = none
		for q: Array in list:
			if p.distance_to(Vector2(q[0], q[1]) + origin) < 0.6:
				return int(q[2])
		return -1
	for g: Variant in home.world.flames._flames:
		var i: int = at.call(g.pos, _f.flames)
		if i >= 0:
			_flames.append([g, i])
	for e: Array in home.world._flick:
		var i: int = at.call(e[0].position, _f.lights)
		if i >= 0:
			_flick.append([e, i])
	for n in home.world.get_children().slice(home.world.light.get_index() + 1):
		if n is Sprite2D and _glow == null:
			_glow = n
	_add = _glow.material
	var tex: Texture2D = load("res://assets/%s/fires.png" % home.world.area_id)
	_dim.shader = DARK
	_less.shader = GLOW
	for m: ShaderMaterial in [_dim, _less]:
		m.set_shader_parameter("fires", tex)
		m.set_shader_parameter("box", Vector4(_f.at[0] + origin.x, _f.at[1] + origin.y, _f.size[0] * _f.cell, _f.size[1] * _f.cell))
		m.set_shader_parameter("lit_a", Vector3.ONE)
		m.set_shader_parameter("lit_b", Vector3.ONE)
	_dim.set_shader_parameter("night", _f.night)
	_dim.set_shader_parameter("night_col", Vector3(home.life._tint.r, home.life._tint.g, home.life._tint.b))


func warm(on: Node2D) -> void:
	warm_bit(on, home.world.light.texture, _dim)
	warm_bit(on, _glow.texture, _less)


func leave() -> void:
	super()
	if is_instance_valid(home.world):
		home.world.light.material = null
	if is_instance_valid(_glow):
		_glow.material = _add
	for q: Array in _flames:
		q[0].low = 0.0
		q[0].out = false
	for q: Array in _flick:
		q[0][1] = q[0][2]


func tick(_dt: float) -> void:
	if _lock.shut != _shut:
		_shut = _lock.shut
		_t = state.time
		_dark = true
	if not _dark:
		return
	var wait: float = _f.out0 if _shut else _f.in0
	var gap: float = _f.out_gap if _shut else _f.in_gap
	var steps: Array = _f.out_steps if _shut else _f.in_steps
	var all := true
	for i in N:
		var s: float = (state.time - _t - wait - i * gap) / _f.dur
		var was := _k[i]
		if s >= 0.0:
			_k[i] = steps[mini(steps.size() - 1, floori(s * steps.size()))]
		if _shut and was > 0.0 and _k[i] == 0.0:
			_off[i] = state.time
		all = all and _k[i] == 1.0
	if all and not _shut and state.time - _t > wait + N * gap + _f.dur:
		_dark = false
	for q: Array in _flames:
		q[0].out = _k[q[1]] <= 0.0
		if q[0].low != 1.0 - _k[q[1]]:
			q[0].low = 1.0 - _k[q[1]]
			q[0].frame = -1                                 # drawn again
	for q: Array in _flick:
		q[0][1] = q[0][2] * _k[q[1]]
	for m: ShaderMaterial in [_dim, _less]:
		m.set_shader_parameter("lit_a", Vector3(_k[0], _k[1], _k[2]))
		m.set_shader_parameter("lit_b", Vector3(_k[3], _k[4], _k[5]))
	_glow.material = _less if _dark else _add
	var moving := home.lights
	_dim.set_shader_parameter("lights", moving._at)
	_dim.set_shader_parameter("count", moving._n)
	home.world.light.material = _dim if _dark else moving._mat if moving._n > 0 else null    # after DarkLights had its say this frame


func busy(layer: int) -> bool:
	if layer != FxKind.LIT or not _dark:
		return false
	for t in _off:
		if state.time - t < _f.smoke:
			return true
	return false


## A thin wisp of smoke for a moment from each fire as it dies.
func draw(on: CanvasItem, _layer: int) -> void:
	for q: Array in _f.flames:
		var t: float = state.time - _off[int(q[2])]
		if t < 0.0 or t > _f.smoke:
			continue
		for i in 5:
			var p := fposmod(t * 0.9 + i * 0.21, 1.0)
			FxSheet.px(on, FxSheet.r(q[0] + origin.x + sin(p * 5.0 + i * 2) * 2.0), FxSheet.r(q[1] + origin.y - 3.0 - p * 15.0), 1, 2,
				FxSheet.see(SMOKE, 0.45 * (1.0 - p) * (1.0 - t / _f.smoke)))
