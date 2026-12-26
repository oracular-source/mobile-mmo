extends Node
## Headless check of the input router with real input events (not exported):
##   godot --headless --path godot res://screen/tests/input_check.tscn
## 1. a quick tap on the ground walks there; 2. a drag steers; 3. a tap on a monster targets it with auto-attack on.

const FILE := "user://input_check_save.json"
var slice: Node
var t := 0.0
var step := 0
var p0 := Vector2.ZERO
var fails := 0


func _ready() -> void:
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	slice.settings.put(&"move", "tap")          # a tap on the ground walks


func _touch(at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.position = at
	e.pressed = down
	Input.parse_input_event(e)


func _drag(at: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.position = at
	Input.parse_input_event(e)


func _screen(map_pos: Vector2) -> Vector2:
	return get_viewport().get_canvas_transform() * (map_pos + slice.world.origin)


func _check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	fails += 0 if ok else 1


func _process(delta: float) -> void:
	t += delta
	var s: GameState = slice.state
	var p := s.player(slice.me)
	match step:
		0:
			if t > 0.5:
				p0 = p.pos()
				var at := _screen(p.pos() + Vector2(-30, 0))
				_touch(at, true)
				_touch(at, false)
				step = 1
		1:
			if t > 2.0:
				_check(p.x < p0.x - 10.0, "tap on the ground walks there (moved %.0f px west)" % (p0.x - p.x))
				p0 = p.pos()
				slice.settings.put(&"move", "joy")
				var c := _screen(p.pos())
				_touch(c, true)
				_drag(c + Vector2(0, -60))
				step = 2
		2:
			if t > 3.5:
				_touch(_screen(p.pos()) + Vector2(0, -60), false)
				_check(p.y < p0.y - 10.0, "drag steers (moved %.0f px north)" % (p0.y - p.y))
				step = 3
		3:
			if t > 4.0:
				var m: MobModel = null
				for o in s.mobs:
					if not o.dead and (m == null or o.dist_to(p) < m.dist_to(p)):
						m = o
				var v: ActorView = slice.actors.view(m.id)
				var at := _screen(m.pos() - Vector2(0, v.height() / 2.0))
				_touch(at, true)
				_touch(at, false)
				set_meta("m", m.id)
				step = 4
		4:
			if t > 4.5:
				_check(p.target_id == get_meta("m") and p.auto_attack, "tap on a monster targets it, auto-attack on")
				print("input check: %d failed" % fails)
				get_tree().quit(1 if fails else 0)
