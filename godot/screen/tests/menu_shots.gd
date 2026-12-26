extends Node
## The Menu played with real touches (not exported). Own save file.
##   xvfb-run -a -s "-screen 0 720x1540x24" godot --path godot --rendering-driver opengl3 --resolution 720x1363 res://screen/tests/menu_shots.tscn -- --out /tmp/menu

const FILE := "user://menu_shots_save.json"
var slice: Node
var out := "/tmp/menu"
var fails := 0
var asked: Array = []                    # [slot, id] the Spells page asked for


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[1] if a.size() > 1 else out
	DirAccess.make_dir_recursive_absolute(out)
	SaveFile.new(FILE).erase()
	PlayerSwitch.tours = false
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	_run.call_deferred()


func _wait(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	fails += 0 if ok else 1


func _touch(i: int, at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = at
	e.pressed = down
	Input.parse_input_event(e)
	await get_tree().process_frame


func _slide(i: int, from: Vector2, to: Vector2) -> void:
	for k in range(1, 9):
		var e := InputEventScreenDrag.new()
		e.index = i
		e.position = from.lerp(to, k / 8.0)
		e.relative = (to - from) / 8.0
		Input.parse_input_event(e)
		await get_tree().process_frame


func _tap(at: Vector2) -> void:
	await _touch(0, at, true)
	await _touch(0, at, false)
	await _wait(0.2)


func _on(c: Control, at := Vector2(0.5, 0.5)) -> Vector2:
	return c.get_global_transform_with_canvas() * (c.size * at)


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))


## The things of one sort on the page now, top to bottom.
func _all(kind: Variant, from: Node = null) -> Array:
	var found := []
	for c in (from if from else slice.hud.menu.scroll.content).get_children():
		if c is Control and c.visible and not c.is_queued_for_deletion() and is_instance_of(c, kind):
			found.append(c)
	return found


func _details(c: Control) -> Vector2:
	return _on(_all(UiTheme.TouchButton, c)[0])


func _run() -> void:
	await _wait(1.0)
	PlayerSwitch.switch(slice, &"magician")
	await _wait(1.0)
	var s: GameState = slice.state
	var p := s.player(slice.me)
	var hud: Control = slice.hud
	var menu: MenuWindow = hud.menu
	menu.slot_picked.connect(func(i: int, id: StringName) -> void: asked.append([i, id]))
	p.stone = {"orb": 1, "gift": 1, "seen": 1, "gem_tip": 1, "ten": 0}
	p.quest.seen = 1
	p.lvl = 11
	p.xp = s.tuning.need(11)
	Progress.level_ups(s, p)
	p.stone.ten = 0
	Quests.changed(s, p)
	Travel.place(s, p, Vector2(328, 500))
	await _wait(0.3)
	await _shot("0_level_up")
	hud.open(&"menu")
	await _wait(0.2)
	_check(menu.is_open() and menu.page == &"skills" and p.window == &"menu", "a waiting choice: the Menu opens on Skill choices")
	await _shot("1_skills")
	var forks := _all(ForkCard)
	_check(forks.size() == 6, "three choices, two sides each: %d" % forks.size())
	await _tap(_details(forks[0]))
	_check(menu.card.is_open() and menu.card.title == "Volatile" and p.fork_pick.is_empty(), "details opens the card without picking")
	await _shot("2_side_card")
	await _tap(Vector2(360, 130) * hud.ui)
	_check(not menu.card.is_open() and menu.is_open() and not p.has_goal(), "a tap beside the card closes only the card")
	await _tap(_on(forks[0], Vector2(0.5, 0.25)))
	_check(p.fork_pick.get(10) == "a", "a tap picks the side, anywhere the first time")
	forks = _all(ForkCard)
	_check(forks[0].on and not forks[1].on, "and it shows")
	await _tap(_on(forks[1], Vector2(0.5, 0.25)))
	_check(p.fork_pick[10] == "a", "no swap away from a fire")
	await _shot("3_refused")
	Travel.place(s, p, Vector2(328, 425))
	await _wait(0.3)
	await _tap(_on(_all(ForkCard)[1], Vector2(0.5, 0.25)))
	_check(p.fork_pick[10] == "b", "by the campfire it swaps")
	await _tap(_on(menu._back))
	_check(menu.page == &"home" and menu.is_open(), "Back goes to Home")
	var tiles := _all(MenuTile)
	_check(tiles.size() == 5 and tiles[0].due, "Spells pulses while level 12's choice waits")
	await _shot("4_home")
	await _tap(_on(tiles[0]))
	_check(menu.page == &"spells", "Spells")
	await _shot("5_spells")
	var chips := _all(SpellChip)
	var y0 := menu.scroll.offset()
	var bar_at := menu._bar.global_position
	await _touch(0, _on(chips[2]), true)
	await _slide(0, _on(chips[2]), _on(chips[2]) - Vector2(10, 260))
	await _touch(0, _on(chips[2]) - Vector2(10, 260), false)
	await _wait(0.6)
	_check(menu.scroll.offset() > y0 + 150.0 and menu._bar.global_position == bar_at and asked.is_empty() and menu._picked == &"", "a thumb going up slides the list; the bar stays")
	menu.scroll.to(0.0)
	await _tap(_on(chips[1]))
	chips = _all(SpellChip)
	_check(chips[1].picked and menu._hint.text == "Now tap a slot for Summon Earth.", "tapping a spell picks it")
	await _shot("6_picked")
	await _tap(_details(chips[1]))
	_check(menu.card.is_open() and menu.card.title == "Summon Earth", "Details opens its card")
	await _shot("7_card")
	await _tap(_on(menu.card._shut))
	_check(not menu.card.is_open() and menu.is_open(), "x closes the card")
	await _tap(_on(menu._bar._slots[5]))
	_check(asked == [[5, &"earth"]] and menu._picked == &"", "then a slot: it asks for that button")
	asked.clear()
	chips = _all(SpellChip)
	var from := _on(chips[0])
	var to := _on(menu._bar._slots[3])
	await _touch(0, from, true)
	await _slide(0, from, to)
	_check(menu._ghost.visible and menu._bar._slots[3].under, "sideways picks it up; the slot under it lights")
	await _shot("8_carried")
	await _touch(0, to, false)
	await _wait(0.2)
	_check(asked == [[3, &"lash"]] and not menu._ghost.visible, "let go over a slot: it asks for that button")
	asked.clear()
	chips = _all(SpellChip)
	await _touch(1, _on(chips[0]), true)
	await _touch(1, _on(chips[0]), false)
	await _wait(0.2)
	_check(menu._picked == &"lash", "a second finger works too")
	menu.card.show_spell(&"detonate")
	await _wait(0.2)
	menu.card.scroll.to(9999.0)
	await _shot("9_card_choices")
	menu.card.close()
	menu.go(&"maps")
	await _wait(0.2)
	await _shot("10_maps")
	await _tap(_on(_all(MenuTile)[0]))
	_check(hud.map.is_open() and not menu.is_open() and hud.map._back.visible, "Map opens the map, with a Back arrow")
	await _shot("11_map_back")
	await _tap(_on(hud.map._back))
	_check(menu.is_open() and menu.page == &"maps" and not hud.map.is_open(), "which returns to that page")
	await _tap(_on(_all(MenuTile)[1]))
	await _wait(0.2)
	_check(hud.stone.is_open() and not menu.is_open(), "Quests opens the Seeing Stone")
	hud.windows.close()
	hud.toggle_map()
	_check(hud.map.is_open() and not hud.map._back.visible, "the map by itself has no Back")
	hud.windows.close()
	hud.open(&"group")
	await _wait(0.2)
	await _shot("12_group")
	menu.go(&"help")
	await _wait(0.2)
	await _shot("13_help")
	await _tap(_on(menu._back))
	_check(menu.page == &"settings", "Help's Back goes to Settings")
	menu.go(&"spells")
	menu.scroll.to(9999.0)
	await _wait(0.1)
	var arranged := []
	menu.arrange_pressed.connect(func() -> void: arranged.append(1))
	await _tap(_on(_all(UiTheme.TouchButton)[-1]))
	_check(arranged.size() == 1 and not menu.is_open(), "Arrange closes the Menu and asks for it")
	hud.open(&"menu")
	await _tap(Vector2(360, 400) * hud.ui)
	_check(not menu.is_open() and not p.has_goal(), "a tap on the world closes it and doesn't walk")
	PlayerSwitch.switch(slice, &"warrior")
	await _wait(0.8)
	hud.open(&"spells")
	await _wait(0.2)
	_check(_all(SpellChip)[0].ability.id == &"strike", "another class: its own spells")
	await _shot("14_warrior_low")
	SaveFile.new(FILE).erase()
	print("menu screen checks: %d failed" % fails)
	slice.keeper.state = null
	get_tree().quit(1 if fails else 0)
