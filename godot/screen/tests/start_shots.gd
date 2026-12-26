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
	return slice.hud.start.maker._tiles.filter(func(t: Control) -> bool: return t.id == id)[0]


## A finger on someone at the fire.
func _touch_at(p: Vector2) -> void:
	for down in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = p
		e.pressed = down
		Input.parse_input_event(e)
		await get_tree().process_frame
	await _wait(0.3)


func _make(st: StartScreen, id: StringName, words: String) -> void:
	await _tap(st._go if st._picked == &"" else st._new)
	await _tap(_tile(id))
	st.maker._field.put(words)
	await _tap(st.maker._go)
	await _wait(0.8)


func _run() -> void:
	await _wait(1.5)
	var st: StartScreen = slice.hud.start
	var t0: float = slice.state.time
	await _shot("1_empty")
	_check(st.is_open() and slice.state.time == t0 and st._go.text == "New character", "it opens first, the world stands still, nobody at the fire")
	slice.keeper.save_now()
	_check(slice.keeper.file.read().characters.is_empty(), "nothing is saved before Play")
	await _tap(st._news_button)
	await _shot("2_news")
	await _tap(st._news_shut)
	await _tap(st._settings)
	await _wait(0.3)
	await _shot("3_settings")
	_check(slice.hud.menu.is_open() and st.visible and not slice.hud.menu._back.visible, "Settings open over it, with no way further into the Menu")
	await _tap(slice.hud.menu._shut)
	_check(not slice.hud.menu.is_open() and slice.hud.menu.get_index() < st.get_index(), "and go back to their place")
	await _tap(st._go)
	await _tap(_tile(&"shadowknight"))
	await _shot("4_new")
	await _tap(st.maker._go)
	_check(st.visible and st.maker._note.text != "", "no name, no character: it says so")
	await _tap(st.maker._dice)
	_check(CharName.clean(st.maker._field.text()) != "", "Random makes one up: " + st.maker._field.text())
	st.maker._field.put("  dread  9lord<b>\n ")
	await _tap(st.maker._go)
	await _wait(1.0)
	var p: PlayerModel = slice.state.player(slice.me)
	_check(not st.is_open() and p.cls.id == &"shadowknight" and slice.state.time > t0, "Create starts the game as that class")
	_check(p.char_name == "Dread lord", "the name is tidied: '%s'" % p.char_name)
	_check(Tutorial.on(p), "a new character meets the wizard")
	await _wait(0.5)
	await _shot("5_in_game")
	_check(slice.hud.frames.you.title == p.char_name, "your frame says it")
	slice.hud.open_start()
	await _wait(0.2)
	_check(st._go.text == "Back to game", "from the game the button says Back to game")
	await _make(st, &"bard", "Wilmotherington")
	_check(slice.state.player(slice.me).cls.id == &"bard" and slice.state.player(slice.me).char_name.length() == 14, "another character swaps in")
	var d: Dictionary = slice.keeper.data.characters
	d["warrior"] = d.bard.duplicate(true)
	d.warrior.merge({"name": "", "name_asked": false, "level": 12, "tut": {}, "area": "wolfwood", "x": 500.0, "y": 400.0, "loadout": [], "worn": {"weapon": {"id": "rsword", "n": 1, "lv": 12}}}, true)
	d["magician"] = d.warrior.duplicate(true)
	d.magician.merge({"name": "Ember", "level": 9, "area": "graveyard", "worn": {}}, true)
	slice.hud.open_start()
	await _wait(0.4)
	await _shot("6_fire")
	_check(st.fire._who.size() == 4 and st.fire._pick == &"bard", "four at the fire, the one you play stands")
	var w: Dictionary = st.fire._who.filter(func(q: Dictionary) -> bool: return q.id == &"warrior")[0]
	await _touch_at(st.get_global_transform_with_canvas() * (w.fig.position - Vector2(0, 50)))
	_check(st._picked == &"warrior" and st._go.text == "Play", "a tap on the Warrior picks him")
	await _shot("7_warrior")
	await _tap(st._go)
	_check(st.maker.visible and st.maker.naming, "he has no name yet: it asks")
	await _shot("8_name")
	await _tap(st.maker._later)
	await _wait(1.0)
	p = slice.state.player(slice.me)
	_check(p.cls.id == &"warrior" and p.char_name == "" and slice.state.map.id == "wolfwood", "Not now plays him anyway")
	slice.hud.open_start()
	await _wait(0.3)
	await _tap(st._go)
	_check(not st.visible, "and it asks only once")
	slice.hud.open_start()
	await _tap(st._new)
	await _tap(_tile(&"bard"))
	await _shot("9_have")
	_check(st.maker._go.text.begins_with("Play your"), "a class you have offers to play it")
	await _tap(st.maker._back)
	st.fire.picked.emit(&"shadowknight")
	await _tap(st._delete)
	await _shot("10_delete")
	_check(slice.keeper.data.characters.has("shadowknight"), "one tap on Delete only asks")
	await _tap(st._delete)
	_check(not slice.keeper.data.characters.has("shadowknight") and slice.keeper.data.characters.has("bard"), "the second deletes that one only")
	slice.keeper.save_now()
	_check(slice.keeper.file.read().characters.has("bard"), "and the others still save")
	for id in NewCharacter.ORDER:
		if not d.has(String(id)):
			d[String(id)] = d.magician.duplicate(true)
			d[String(id)].merge({"name": CharName.made_up(), "level": randi_range(1, 14)}, true)
	st.set_characters(slice._characters())
	await _wait(0.3)
	await _shot("11_all_fourteen")
	print("start screen checks: %d failed" % fails)
	slice.keeper.state = null
	SaveFile.new(FILE).erase()
	get_tree().quit(1 if fails else 0)
