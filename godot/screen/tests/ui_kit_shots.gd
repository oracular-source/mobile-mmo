extends Node
## The shared window parts (screen/ui/) on a page of their own, used with real touches (not exported).
##   xvfb-run -a -s "-screen 0 720x1540x24" godot --path godot --rendering-driver opengl3 --resolution 720x1363 res://screen/tests/ui_kit_shots.tscn -- --out /tmp/kit

var out := "/tmp/kit"
var fails := 0


class Demo:
	extends UiWindow
	var got: Array = []

	func _build() -> void:
		title = "Shared parts"

	func _fill(top: bool) -> void:
		var pg := UiPage.new(scroll)
		pg.choice("Sound", [[true, "On"], [false, "Mute"]], true, func(v: bool) -> void: got.append(v))
		pg.text("Master volume 70%", 26, UiTheme.INK)
		pg.slider(0, 100, 1, 70, func(v: float) -> void: got.append(v))
		pg.head("Controls")
		pg.choice("Movement", [["tap", "Tap to walk"], ["joy", "Joystick"], ["hold", "Hold to walk"]], "joy", func(v: String) -> void: got.append(v), true)
		for i in 9:
			pg.button("Button %d" % i, func() -> void: got.append(i), i == 0)
		pg.text("Words that are longer than one line wrap by themselves and the next thing starts under them.")
		pg.done(top)


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[1] if a.size() > 1 else out
	DirAccess.make_dir_recursive_absolute(out)
	_run.call_deferred()


func _check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	fails += 0 if ok else 1


func _touch(at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.position = at
	e.pressed = down
	Input.parse_input_event(e)
	await get_tree().process_frame


func _tap(at: Vector2) -> void:
	await _touch(at, true)
	await _touch(at, false)


func _slide(from: Vector2, to: Vector2) -> void:
	await _touch(from, true)
	for k in range(1, 11):
		var e := InputEventScreenDrag.new()
		e.position = from.lerp(to, k / 10.0)
		Input.parse_input_event(e)
		await get_tree().process_frame
	await _touch(to, false)


func _mid(c: Control) -> Vector2:
	return c.get_global_transform_with_canvas() * (c.size / 2.0)


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))


func _run() -> void:
	var s := GameState.new(RulesTuning.load_default())
	var w := Demo.new()
	add_child(w)
	w.setup(s, 1)
	w.layout(Vector2(720, 1363))
	w.open()
	w.back_to(func() -> void: w.got.append("back"))
	await get_tree().process_frame
	await _shot("1_top")
	var seg: UiSeg = w.scroll.content.get_children().filter(func(c: Node) -> bool: return c is UiSeg)[0]
	await _tap(seg.get_global_transform_with_canvas() * Vector2(seg.size.x * 0.75, 30))
	_check(w.got == [false] and seg.value() == false, "a choice answers a tap")
	var bs: Array = w.scroll.content.get_children().filter(func(c: Node) -> bool: return c is UiTheme.TouchButton)
	w.got.clear()
	await _slide(_mid(bs[0]), _mid(bs[0]) + Vector2(0, -260))
	_check(w.scroll.offset() > 200.0 and w.got.is_empty(), "sliding on a button scrolls and doesn't press it")
	await get_tree().create_timer(0.8).timeout
	await _shot("2_slid")
	await _tap(_mid(bs[3]))
	_check(w.got == [3], "a tap on it still presses it")
	await _tap(_mid(w._back))
	_check(w.got == [3, "back"], "Back")
	await _tap(_mid(w._shut))
	_check(not w.is_open(), "x closes it")
	w.open()
	await _tap(Vector2(360, 100))
	_check(not w.is_open(), "so does a tap outside")
	var draw := Control.new()
	draw.size = Vector2(720, 400)
	draw.draw.connect(func() -> void:
		var i := 0
		for k: String in UiIcons._shapes if UiIcons.has("m_bag") else {}:
			UiIcons.draw(draw, k, Color("#d0783a"), Vector2(30 + i % 14 * 50, 30 + i / 14 * 50), 44)
			i += 1)
	add_child(draw)
	await _shot("3_icons")
	print("kit checks: %d failed" % fails)
	get_tree().quit(1 if fails else 0)
