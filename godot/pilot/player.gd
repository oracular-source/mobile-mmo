extends Node2D
# The Warrior (GODOT1 pilot): 8-direction stand and walk frames exported from the web game
# (tools/godot_export_warrior.py), so he looks pixel for pixel the same.
# Moves with: drag anywhere (invisible joystick, like the web game), tap a spot to walk there, WASD/arrows on PC.

const ASSET := "res://assets/warrior/armed/"   # his first sword and shield, as he looks in play
var data: Dictionary
var frames := {}          # dir -> {"stand": [Texture2D], "walk": [Texture2D]}
var dir := "se"            # a new spawn faces south-east, like the web game
var vel_s := Vector2.ZERO  # smoothed movement, so facing doesn't flicker (web game: v = v*0.7 + d*0.3)
const ORDER := ["e", "se", "s", "sw", "w", "nw", "n", "ne"]
var walk_t := 0.0
var moving := false
var target = null         # Vector2 or null: where a tap sent him
var world                 # the crossroads (for walls)
@onready var spr: Sprite2D = $Sprite
@onready var shadow: Sprite2D = $Shadow

# Invisible joystick
var joy_id := -1
var joy_start := Vector2.ZERO
var joy_vec := Vector2.ZERO
var joy_t0 := 0

func _ready() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string(ASSET + "warrior.json"))
	for d in data["dirs"]:
		var D: Dictionary = data["dirs"][d]
		frames[d] = {"stand": D["stand"].map(func(f): return load(ASSET + f)),
			"walk": D["walk"].map(func(f): return load(ASSET + f))}
	spr.centered = false
	shadow.centered = false
	shadow.texture = load(ASSET + "shadow.png")
	_show()

func speed() -> float:
	return float(data.get("speed_px_per_s", 40.0))

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed and joy_id == -1:
			joy_id = e.index; joy_start = e.position; joy_vec = Vector2.ZERO; joy_t0 = Time.get_ticks_msec()
		elif not e.pressed and e.index == joy_id:
			# A short press that never dragged is a tap: walk to that spot.
			if joy_vec == Vector2.ZERO and Time.get_ticks_msec() - joy_t0 < 300:
				target = get_canvas_transform().affine_inverse() * e.position
			joy_id = -1; joy_vec = Vector2.ZERO
	elif e is InputEventScreenDrag and e.index == joy_id:
		var v: Vector2 = e.position - joy_start
		if v.length() > 12.0:
			joy_vec = v.normalized(); target = null

func _process(delta: float) -> void:
	var v := Vector2(Input.get_axis("ui_left", "ui_right"), Input.get_axis("ui_up", "ui_down"))
	for k in [[KEY_A, Vector2.LEFT], [KEY_D, Vector2.RIGHT], [KEY_W, Vector2.UP], [KEY_S, Vector2.DOWN]]:
		if Input.is_physical_key_pressed(k[0]): v += k[1]
	if v != Vector2.ZERO: target = null
	elif joy_vec != Vector2.ZERO: v = joy_vec
	elif target != null:
		var to: Vector2 = target - position
		if to.length() < 1.5: target = null
		else: v = to
	moving = v != Vector2.ZERO
	var before := position
	if moving:
		v = v.normalized()
		var step := v * speed() * delta
		# Slide along walls: try both axes, then each alone.
		if world.walkable(position + step): position += step
		elif world.walkable(position + Vector2(step.x, 0)): position.x += step.x
		elif world.walkable(position + Vector2(0, step.y)): position.y += step.y
		else: target = null
		walk_t += delta   # the walk clock only runs while moving and is never reset (as in the web game)
	vel_s = vel_s * 0.7 + (position - before) / max(delta, 0.001) * 0.3
	if moving and vel_s.length() > 4.0:
		dir = ORDER[posmod(roundi(atan2(vel_s.y, vel_s.x) / (PI / 4)), 8)]
	_show()

func _show() -> void:
	var F: Dictionary = frames.get(dir, frames.get("s"))
	var D: Dictionary = data["dirs"].get(dir, data["dirs"]["s"])
	var list: Array = F["walk"] if moving and F["walk"].size() > 0 else F["stand"]
	var dur: float = float(data.get("walk_frame_s", 0.1667))
	spr.texture = list[int(walk_t / dur) % list.size()] if list.size() > 0 else null
	spr.offset = -Vector2(D["anchor"][0], D["anchor"][1])
	shadow.offset = Vector2(D["shadow_offset"][0], D["shadow_offset"][1])
	# Draw on whole pixels like the web game (round(x), round(y)); he still moves smoothly underneath.
	var snap := position.round() - position
	spr.position = snap
	shadow.position = snap
