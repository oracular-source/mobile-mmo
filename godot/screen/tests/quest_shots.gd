extends Node
## The quest line, the Seeing Stone's window and the eye over your head, played with real touches (not exported). Own save file.
##   xvfb-run -s "-screen 0 720x1280x24" godot --path godot --rendering-driver opengl3 res://screen/tests/quest_shots.tscn -- --out /tmp/quests

const FILE := "user://quest_shots_save.json"
var slice: Node
var out := "/tmp/quests"
var fails := 0


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[1] if a.size() > 1 else out
	DirAccess.make_dir_recursive_absolute(out)
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	_run.call_deferred()


func _wait(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	fails += 0 if ok else 1


func _tap(at: Vector2) -> void:
	for down in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = at
		e.pressed = down
		Input.parse_input_event(e)
		await get_tree().process_frame
	await _wait(0.3)


func _on(c: Control, at := Vector2(0.5, 0.5)) -> Vector2:
	return c.get_global_transform_with_canvas() * (c.size * at)


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))


func _run() -> void:
	await _wait(1.5)
	var s: GameState = slice.state
	var p := s.player(slice.me)
	var hud: Control = slice.hud
	var line: QuestLine = hud.quest_line
	var win: StoneWindow = hud.stone
	_check(not line.visible, "no stone, no line")
	slice.router._send(Intent.dev("goto:town1"))
	await _wait(1.5)
	p.lvl = 6
	var wiz := Folk.here(s, &"wizard")
	Travel.place(s, p, wiz.pos() + Vector2(6, 26))
	slice.router._send(Intent.tap_folk(&"wizard"))
	await _wait(0.5)
	await _shot("1_given")
	await _wait(3.0)
	_check(line.visible and Quests.glows(p), "his gift lights the line")
	await _tap(_on(line, Vector2(0.1, 0.4)))
	_check(win.is_open() and p.window == &"stone" and p.quest.seen == 1, "tapping the stone opens its window")
	await _shot("2_first_time")
	print("window top on this page: ", win._panel.position.y)
	p.stone.gem_tip = 1
	p.quest.s = 4
	p.dust = 12
	p.auto_dust = 1
	Quests.changed(s, p)
	await _wait(0.2)
	await _shot("3_middle")
	await _tap(_on(line, Vector2(0.1, 0.4)))
	_check(not win.is_open() and p.window == &"", "tapping it again closes it")
	await _shot("4_idle")
	await _tap(_on(line, Vector2(0.6, 0.4)))
	_check(line._text == "Kill Old Gnawbone" and not win.is_open(), "tapping the words shows the other part")
	await _tap(_on(hud._dev._toggle))
	await _shot("5_dev")
	p.quest.b = 0
	p.dust = 44
	await _tap(_on(hud._dev._list[6]))
	await _tap(_on(hud._dev._toggle))
	s.events.emit(&"quest_done", {"player": p.id, "part": &"boss", "text": "Kill Old Gnawbone"})
	await _wait(0.7)
	await _shot("6_news")
	await _wait(1.0)
	await _shot("6b_news")
	await _tap(_on(line, Vector2(0.1, 0.4)))
	await _shot("7_ready")
	await _tap(_on(win._turn_in[Quests.PARTS[1]]))
	_check(p.quest.s_in == 1, "Turn in hands the side task in")
	await _wait(0.3)
	await _shot("8_one_in")
	await _tap(_on(win._turn_in[Quests.PARTS[0]]))
	_check(p.quest.step == 1 and Talk.is_open(p), "the second closes the step and he talks")
	await _shot("9_next_step")
	p.quest = {"step": 5, "b": 0, "s": 0, "b_in": 0, "s_in": 0, "seen": 0}
	p.auto_dust = 3
	Quests.changed(s, p)
	await _wait(3.5)
	await _shot("10_all_done")
	await _tap(Vector2(360, 420) * hud.ui)               # between the talk and the window
	_check(not win.is_open() and not p.has_goal(), "a tap on the world closes it and doesn't walk")
	p.stone.ten = 1
	Quests.changed(s, p)
	await _wait(1.9)
	await _shot("11_calls")
	SaveFile.new(FILE).erase()
	print("quest screen checks: %d failed" % fails)
	slice.keeper.state = null
	get_tree().quit(1 if fails else 0)
