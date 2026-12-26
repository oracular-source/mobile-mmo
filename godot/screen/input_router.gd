extends Node
## The one input router: touch, mouse and keys become Intents for the Authority. Nothing else on the screen writes the
## game. Three ways to walk (Settings, Movement; js/input.js), one at a time so they can't trip each other: "joy" drag anywhere =
## an invisible joystick, "tap" a quick tap on the ground = walk there, "hold" = walk toward your finger. In all of them a tap on
## a friend = your heals go to them (friends.gd), a tap on
## a monster = target it (the one under the press as it lands; Auto then swings if it's on), a tap on a townsperson = talk to
## them, two fingers spread or squeezed (or the mouse wheel) = zoom; the buttons under the thumbs are bar/. Keys: the spell and
## pet keys (settings/key_binds.gd), Tab and Shift+Tab = next and last target, Z = sit, C or B = bags, X = your horse, M = the
## map, Esc = close, let go, WASD / arrows = walk.

const TAP_MS := 400
const TAP_SLOP := 20.0            # screen px a tap may slide
const PINCH_AT := 20.0            # screen px two fingers must spread or squeeze before it is a pinch (js/input.js)
const FOLK_R := 12.0              # map px round a townsperson's middle that count as them
const FRIEND_R := 11.0            # ...and round a friend (js/input.js peerAt)
const HOLD_MS := 180              # hold to walk: a press longer than this walks instead of tapping
const HOLD_STOP := 5.0            # map px from your finger: there
const STEER_AT := 12.0            # screen px before a drag steers (24 when the press landed on a monster)

var state: GameState
var auth: Authority
var me := -1
var actors: Node                  # actors.gd (mob_at)
var hud: Control                  # hud.gd (covers, presses)
var zoom: ViewZoom
var move := "joy"                 # Settings, Movement
var _fingers := {}                # touch index -> screen spot, fingers on the world only (not on a button)
var _spread0 := 0.0               # how far apart two fingers landed
var _pinching := false
var _joy := -1                    # touch index steering, -1 = none
var _start := Vector2.ZERO
var _at := Vector2.ZERO           # where that finger is now
var _t0 := 0
var _taps := {}                   # other fingers down: index -> [spot, when, monster, townsperson]
var _hit: MobModel = null         # the monster under the press
var _folk := &""                  # the townsperson under the press
var _friend := -1                 # the friend under the press
var _eat := false                 # a window was open: this tap only closes it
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
	h.bar.asked.connect(_send)
	h.settings.changed.connect(func(key: StringName) -> void:
		if key in GameSettings.FOR_RULES:
			_send_option(key))
	send_options()
	h.respawn_pressed.connect(func() -> void: _send(Intent.respawn()))
	h.summon_pressed.connect(func() -> void: _send(Intent.summon()))
	h.frames.friend.pressed.connect(func(id: int) -> void: _send(Intent.friend(id)))
	h.leave_run_pressed.connect(func() -> void: _send(Intent.leave_run()))
	h.bag.wear_pressed.connect(func(square: int) -> void: _send(Intent.wear(square)))
	h.bag.unwear_pressed.connect(func(slot: StringName) -> void: _send(Intent.unwear(slot)))
	h.talk_panel.tapped.connect(func() -> void: _send(Intent.talk(&"next")))
	h.talk_panel.picked.connect(func(i: int) -> void: _send(Intent.talk(&"pick", i)))
	h.windows.changed.connect(func(win: StringName, picked: StringName) -> void: _send(Intent.window(win, picked)))
	# Town life: each window's own requests (Intent.service, turn_in, stone, stable, mount) go here, a line each.
	h.bag.service_pressed.connect(func(what: StringName, square: int, slot: StringName) -> void: _send(Intent.service(what, square, slot)))
	h.stone_pressed.connect(func() -> void: _send(Intent.stone()))
	h.stone.turn_in_pressed.connect(func(part: StringName) -> void: _send(Intent.turn_in(part)))
	h.stone.make_orb_pressed.connect(func() -> void: _send(Intent.service(&"make_orb")))
	h.stone.auto_pressed.connect(func(lv: int) -> void: _send(Intent.service(&"auto_dust", lv)))
	h.stable.buy_pressed.connect(func() -> void: _send(Intent.stable(&"buy")))
	h.stable.coat_pressed.connect(func(c: StringName) -> void: _send(Intent.stable(&"coat", c)))
	h.menu.slot_picked.connect(func(slot: int, id: StringName) -> void: _send(Intent.set_slot(slot, id)))
	h.menu.fork_pressed.connect(func(level: int, side: StringName) -> void: _send(Intent.pick_fork(level, side)))
	h.dev_pressed.connect(func(what: String) -> void: _send(Intent.dev(what)))


func cast_slot(i: int) -> void:
	_send(Intent.cast_slot(i))


## Walk to a map spot (a ground tap; the screenshot driver uses it too).
func walk_to(map_pos: Vector2) -> void:
	_send(Intent.tap_ground(map_pos))


## Pick a monster. Whether you then swing at it by yourself is the Auto setting's business.
func pick(m: MobModel) -> void:
	_send(Intent.set_target(m.id))


## Tells the rules the settings they must know: at the start, and whenever another character is played (player_switch.gd).
func send_options() -> void:
	for key in GameSettings.FOR_RULES:
		_send_option(key)


func _send_option(key: StringName) -> void:
	_send(Intent.option_value(key, str(hud.settings.at(key))))


## Half the view in map px: how far the Tab key looks.
func _sees() -> Vector2:
	return get_viewport().get_visible_rect().size / get_viewport().get_canvas_transform().get_scale() / 2.0


## The Esc key, one thing at a time (js/input.js escKey): the open window, the sword's panel, arranging, your target.
func _escape() -> void:
	if hud.menu.card.is_open():
		hud.menu.card.close()
	elif hud.windows.is_open():
		hud.windows.close()
	elif Pc.on and hud.chat_log.is_open():
		hud.chat_log.close()
	elif hud.bar.fold():
		pass
	elif hud.bar.arranging:
		hud.bar.arrange(false)
	else:
		_send(Intent.set_target(-1))


## The townsperson under a map spot (js/input.js:89): within 12 px of their middle. They win over a monster standing there
## (mobAtScreen), so nobody starts a fight by greeting the gravedigger.
func folk_at(p: Vector2) -> StringName:
	for f in state.folk:
		if p.distance_to(f.pos() - Vector2(0, 9)) < FOLK_R:
			return f.kind
	return &""


func _send(i: Intent) -> void:
	auth.submit(me, i)


func _to_map(screen_pos: Vector2) -> Vector2:
	return get_viewport().get_canvas_transform().affine_inverse() * screen_pos - actors.world.origin


## The world changed under the fingers (a new area): let go of everything.
func let_go() -> void:
	_joy = -1
	_taps.clear()
	_vec = Vector2.ZERO
	_last_dir = Vector2.ZERO                     # the rules dropped the held direction too; a held key sends it afresh
	_hit = null
	_folk = &""
	_friend = -1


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
			_eat = hud.windows.is_open() and not Pc.on     # on a PC windows stand to the side and stay
			_start = e.position
			_at = e.position
			_t0 = Time.get_ticks_msec()
			_vec = Vector2.ZERO
			var under := _under(e.position)
			_hit = under[0]
			_folk = under[1]
			_friend = under[2]
		elif e.pressed and not hud.covers(e.position):     # another finger while the thumb steers: a quick tap targets or talks
			_taps[e.index] = [e.position, Time.get_ticks_msec()] + _under(e.position)
		elif not e.pressed and _taps.has(e.index):
			var tap: Array = _taps[e.index]
			_taps.erase(e.index)
			if Time.get_ticks_msec() - tap[1] < TAP_MS and e.position.distance_to(tap[0]) < TAP_SLOP:
				if tap[3] != &"":
					_send(Intent.tap_folk(tap[3]))
				elif tap[4] >= 0:
					_send(Intent.friend(tap[4]))
				elif tap[2] and not tap[2].dead:
					pick(tap[2])
		elif not e.pressed and e.index == _joy:
			var quick := Time.get_ticks_msec() - _t0 < (HOLD_MS if move == "hold" else TAP_MS)
			if _vec == Vector2.ZERO and quick and e.position.distance_to(_start) < TAP_SLOP:
				if _eat:
					pass
				elif _folk != &"":
					_send(Intent.tap_folk(_folk))
				elif _friend >= 0:
					_send(Intent.friend(_friend))
				elif _hit and not _hit.dead:
					pick(_hit)
				elif move == "tap" or Summon.over(state, state.player(me), _to_map(_start)):
					walk_to(_to_map(_start))
			_joy = -1
			_vec = Vector2.ZERO
			_hit = null
			_folk = &""
			_friend = -1
	elif e is InputEventScreenDrag and e.index == _joy:
		_at = e.position
		var v: Vector2 = e.position - _start
		if move != "tap" and v.length() > (STEER_AT * 2.0 if _hit else STEER_AT):
			_vec = v.normalized()
	elif e is InputEventKey and e.pressed and not e.echo:
		var k: int = e.physical_keycode
		var slot := KeyBinds.hit(hud.settings, KeyBinds.SPELLS, e)
		var pet := KeyBinds.hit(hud.settings, KeyBinds.PETS, e)
		if hud.settings.work.takes_key(e):          # a row on the Settings page waits for a key
			pass
		elif slot >= 0:
			cast_slot(slot)
		elif pet >= 0:
			hud.bar.pet_key(pet)
		elif e.ctrl_pressed or e.meta_pressed or e.alt_pressed:
			pass                                     # the browser's own
		elif k == KEY_TAB:
			_send(Intent.target_step(-1 if e.shift_pressed else 1, _sees()))
		elif k == KEY_ESCAPE:
			_escape()
		elif k == KEY_Z:
			hud.bar.sit()
		elif k == KEY_C or k == KEY_B:
			if hud.windows.is_open(&"bags"):
				hud.windows.close()
			else:
				hud.windows.open(&"bags")
		elif k == KEY_M:
			hud.toggle_map()
		elif k == KEY_X:
			_send(Intent.mount())


## What a finger landed on: [the monster, the townsperson, the friend]. A friend and a monster close together: the nearer one.
func _under(at: Vector2) -> Array:
	var p := state.player(me)
	if p == null or p.dead:
		return [null, &"", -1]
	var spot := _to_map(at)
	var who := folk_at(spot)
	if who != &"":
		return [null, who, -1]
	var m: MobModel = actors.mob_at(spot)
	var f := _friend_at(spot, minf(FRIEND_R, spot.distance_to(m.pos() - Vector2(0, 9)) if m else FRIEND_R))
	return [m if f < 0 else null, &"", f]


func _friend_at(spot: Vector2, within: float) -> int:
	var best := -1
	for id: int in state.players:
		var d := spot.distance_to(state.players[id].pos() - Vector2(0, 9))
		if id != me and d < within:
			within = d
			best = id
	return best


## Hold to walk: the way to where your finger is, once it has been down for more than a tap.
func _toward_finger(p: PlayerModel) -> Vector2:
	if _joy == -1 or (_vec == Vector2.ZERO and Time.get_ticks_msec() - _t0 <= HOLD_MS):
		return Vector2.ZERO
	var v := _to_map(_at) - (p.pos() - Vector2(0, 6))
	return v if v.length() > HOLD_STOP else Vector2.ZERO


## The joystick while it steers: [where the thumb landed, where it is], screen px; [] = not now (settings/drag_stick.gd).
func steering() -> Array:
	return [_start, _at] if _joy != -1 and _vec != Vector2.ZERO else []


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
		v = _toward_finger(p) if move == "hold" else _vec
	# Send only when the direction changes: the rules keep walking it every tick.
	var d := v.normalized() if v != Vector2.ZERO else Vector2.ZERO
	if d.distance_to(_last_dir) > 0.02:
		_send(Intent.steer(d))
		_last_dir = d
	_steering = d != Vector2.ZERO
