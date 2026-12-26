extends Node
## The start screen with real touches (not exported). Own save file.
##   xvfb-run -a -s "-screen 0 720x1540x24" godot --path godot --rendering-driver opengl3 --resolution 720x1363 res://screen/tests/start_shots.tscn -- --out /tmp/start

const FILE := "user://start_shots_save.json"
var slice: Node
var out := "/tmp/start"
var fails := 0


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[1] if a.size() > 1 else out
	DirAccess.make_dir_recursive_absolute(out)
	SaveFile.new(FILE).erase()
	PlayerSwitch.tours = true
	_load()
	_run.call_deferred()


func _load() -> void:
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)


func _wait(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	fails += 0 if ok else 1


func _tap(c: Control) -> void:
	for down in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = c.get_global_transform_with_canvas() * (c.size / 2.0)
		e.pressed = down
		Input.parse_input_event(e)
		await get_tree().process_frame
	await _wait(0.3)


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))


func _tile(id: StringName) -> Control:
	return slice.hud.start._tiles.filter(func(t: Control) -> bool: return t.id == id)[0]


func _run() -> void:
	await _wait(1.5)
	var st: StartScreen = slice.hud.start
	var t0: float = slice.state.time
	await _shot("1_first")
	_check(st.is_open() and slice.state.time == t0, "it opens first and the world stands still")
	slice.keeper.save_now()
	_check(slice.keeper.file.read().characters.is_empty(), "nothing is saved before Play")
	await _tap(_tile(&"shadowknight"))
	await _shot("2_picked")
	await _tap(st._news_button)
	await _shot("3_news")
	await _tap(st._news_button)
	await _tap(st._go)
	await _wait(1.0)
	_check(not st.is_open() and slice.state.player(slice.me).cls.id == &"shadowknight" and slice.state.time > t0, "Play starts the game as that class")
	_check(Tutorial.on(slice.state.player(slice.me)), "a new character meets the wizard")
	slice.keeper.save_now()
	slice.hud.open_start()
	await _wait(0.2)
	_check(st._go.text == "Back to game", "from the game the button says Back to game")
	await _tap(_tile(&"bard"))
	await _tap(st._go)
	await _wait(0.6)
	_check(slice.state.player(slice.me).cls.id == &"bard", "another class swaps in")
	slice.keeper.save_now()
	slice.hud.open_start()
	await _tap(_tile(&"shadowknight"))
	await _tap(st._delete)
	await _shot("4_delete")
	_check(slice.keeper.data.characters.has("shadowknight"), "one tap on Delete only asks")
	await _tap(st._delete)
	_check(not slice.keeper.data.characters.has("shadowknight") and slice.keeper.data.characters.has("bard"), "the second deletes that one only")
	slice.keeper.save_now()
	_check(slice.keeper.file.read().characters.has("bard"), "and the one you play still saves")
	print("start screen checks: %d failed" % fails)
	slice.keeper.state = null
	SaveFile.new(FILE).erase()
	get_tree().quit(1 if fails else 0)
