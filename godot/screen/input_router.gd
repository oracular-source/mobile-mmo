extends Node
## The one input router: touch, mouse and keys become Intents for the Authority. Nothing else on the screen writes the
## game. Drag anywhere = an invisible joystick; a quick tap on the ground = walk there; a tap on a monster = target it
## and switch auto-attack on (web input.js: the monster under the press is picked when the press lands); action-bar
## buttons and keys 1-8 = cast that slot; WASD / arrows walk; two fingers spread or squeezed (or the mouse wheel) = zoom.

const TAP_MS := 400
const TAP_SLOP := 20.0            # screen px a tap may slide
const PINCH_AT := 20.0            # screen px two fingers must spread or squeeze before it is a pinch (js/input.js)
const STEER_AT := 12.0            # screen px before a drag steers (24 when the press landed on a monster)

var state: GameState
var auth: Authority
var me := -1
var actors: Node                  # actors.gd (mob_at)
var hud: Control                  # hud.gd (covers, presses)
var zoom: ViewZoom
var _fingers := {}                # touch index -> screen spot, fingers on the world only (not on a button)
var _spread0 := 0.0               # how far apart two fingers landed
var _pinching := false
var _joy := -1                    # touch index steering, -1 = none
var _start := Vector2.ZERO
var _t0 := 0
var _hit: MobModel = null         # the monster under the press
var _eat := false                 # the bags were open: this tap only closes them
var _vec := Vector2.ZERO          # joystick direction, zero = not steering
var _last_dir := Vector2.ZERO     # the last steer sent
var _steering := false            # a direction was held last tick (so letting go sends one stop)


func setup(s: GameState, a: Authority, player_id: int, act: Node, h: Control, z: ViewZoom) -> void:
	state = s
	auth = a
	me = player_id
	actors = act
	hud = h
	zoom = z
	h.slot_pressed.connect(cast_slot)
	h.respawn_pressed.connect(func() -> void: _send(Intent.respawn()))
	h.summon_pressed.connect(func() -> void: _send(Intent.summon()))
	h.leave_run_pressed.connect(func() -> void: _send(Intent.leave_run()))
	h.bag.wear_pressed.connect(func(square: int) -> void: _send(Intent.wear(square)))
	h.bag.unwear_pressed.connect(func(slot: StringName) -> void: _send(Intent.unwear(slot)))
	h.dev_pressed.connect(func(what: String) -> void: _send(Intent.dev(what)))


func cast_slot(i: int) -> void:
	_send(Intent.cast_slot(i))


## Walk to a map spot (a ground tap; the screenshot driver uses it too).
func walk_to(map_pos: Vector2) -> void:
	_send(Intent.tap_ground(map_pos))


## Pick a monster: target it and swing at it automatically.
func pick(m: MobModel) -> void:
	_send(Intent.set_target(m.id))
	_send(Intent.auto_attack(true))


func _send(i: Intent) -> void:
	auth.submit(me, i)


func _to_map(screen_pos: Vector2) -> Vector2:
	return get_viewport().get_canvas_transform().affine_inverse() * screen_pos - actors.world.origin


## The world changed under the fingers (a new area): let go of everything.
func let_go() -> void:
	_joy = -1
	_vec = Vector2.ZERO
	_last_dir = Vector2.ZERO                     # the rules dropped the held direction too; a held key sends it afresh
	_hit = null


func _finger_gap() -> float:
	var f: Array = _fingers.values()
	return (f[0] as Vector2).distance_to(f[1])


## Two fingers on the world. True while the touch belongs to a pinch (it then never walks or targets).
func _pinch(e: InputEvent) -> bool:
	if e is InputEventScreenTouch:
		if e.pressed:
			if hud.covers(e.position):
				return false
			_fingers[e.index] = e.position
			if _fingers.size() == 2:
				_spread0 = _finger_gap()
			return _pinching or _fingers.size() > 2
		_fingers.erase(e.index)
		var was := _pinching
		if _pinching and _fingers.size() < 2:
			_pinching = false
			zoom.pinch_end()
			let_go()
		return was
	if e is InputEventScreenDrag and _fingers.has(e.index):
		_fingers[e.index] = e.position
		if _fingers.size() == 2 and not _pinching and absf(_finger_gap() - _spread0) >= PINCH_AT:
			_pinching = true
			let_go()
			zoom.pinch_start(_finger_gap())
		if _pinching:
			zoom.pinch_move(_finger_gap())
	return _pinching


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and not hud.covers(e.position):
		if e.button_index == MOUSE_BUTTON_WHEEL_UP:
			zoom.nudge(1)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			zoom.nudge(-1)
	if _pinch(e):
		return
	if e is InputEventScreenTouch:
		if e.pressed and _joy == -1:
			if hud.covers(e.position):
				return
			_joy = e.index
			_eat = hud.bag.is_open()
			_start = e.position
			_t0 = Time.get_ticks_msec()
			_vec = Vector2.ZERO
			var p := state.player(me)
			_hit = actors.mob_at(_to_map(e.position)) if p and not p.dead else null
		elif not e.pressed and e.index == _joy:
			var quick := Time.get_ticks_msec() - _t0 < TAP_MS
			if _vec == Vector2.ZERO and quick and e.position.distance_to(_start) < TAP_SLOP:
				if _eat:
					pass
				elif _hit and not _hit.dead:
					pick(_hit)
				else:
					walk_to(_to_map(_start))
			_joy = -1
			_vec = Vector2.ZERO
			_hit = null
	elif e is InputEventScreenDrag and e.index == _joy:
		var v: Vector2 = e.position - _start
		if v.length() > (STEER_AT * 2.0 if _hit else STEER_AT):
			_vec = v.normalized()
	elif e is InputEventKey and e.pressed and not e.echo:
		var k: int = e.physical_keycode
		if k >= KEY_1 and k <= KEY_8:
			cast_slot(k - KEY_1)


## Once per rules tick, before the step: a held direction (keys or joystick) asks to walk a little ahead.
func before_step() -> void:
	var p := state.player(me)
	if p == null or p.dead:
		return
	var v := Vector2(Input.get_axis("ui_left", "ui_right"), Input.get_axis("ui_up", "ui_down"))
	for pair in [[KEY_A, Vector2.LEFT], [KEY_D, Vector2.RIGHT], [KEY_W, Vector2.UP], [KEY_S, Vector2.DOWN]]:
		if Input.is_physical_key_pressed(pair[0]):
			v += pair[1]
	if v == Vector2.ZERO:
		v = _vec
	# Send only when the direction changes: the rules keep walking it every tick.
	var d := v.normalized() if v != Vector2.ZERO else Vector2.ZERO
	if d.distance_to(_last_dir) > 0.02:
		_send(Intent.steer(d))
		_last_dir = d
	_steering = d != Vector2.ZERO
