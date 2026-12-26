extends "res://screen/tests/shops_shots.gd"
## The bags window on the real slice with real touches: your gear and the card, the bank from afar, the Journal and its cards, sliding,
## a talk over it; then the stone, the stable, and the small panels. Saves pictures (not exported).
##   xvfb-run -a -s "-screen 0 720x1540x24" godot --path godot --rendering-driver opengl3 --resolution 720x1363 res://screen/tests/bags_shots.tscn -- --out /tmp/bags --class magician

func _slide(from: Vector2, by: float) -> void:
	var e := InputEventScreenTouch.new()
	e.position = from * slice.hud.ui
	e.pressed = true
	Input.parse_input_event(e)
	for i in 10:
		var d := InputEventScreenDrag.new()
		d.position = (from + Vector2(0, by * (i + 1) / 10.0)) * slice.hud.ui
		Input.parse_input_event(d)
		await get_tree().process_frame
	await _wait(0.1)
	var u := e.duplicate()
	u.position = (from + Vector2(0, by)) * slice.hud.ui
	u.pressed = false
	Input.parse_input_event(u)
	await _wait(0.1)


func _run() -> void:
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new("user://bags_save.json"))
	var a := OS.get_cmdline_user_args()
	slice.keeper.data = SaveSchema.fresh()
	slice.keeper.data.last = a[3] if a.size() > 3 else "warrior"
	add_child(slice)
	await _wait(1.5)
	s = slice.state
	p = s.player(slice.me)
	bag = slice.hud.bag
	s.mobs.clear()
	p.lvl = 12
	p.copper = 1234
	p.stone.orb = 1
	p.tut.s = "done"
	await _tap(bag.spot(&"portrait"))
	_check(bag.is_open() and bag.tab == &"bags" and p.window == &"bags", "your portrait (or the button) opens your gear")
	await _shot("1_empty")
	await _tap(bag._square_spot(bag.gear.squares, 0))
	_check(bag._news[0].begins_with("Head is empty"), "an empty slot says so")
	for g: Array in [[&"orb1", 1], [&"whisker", 12], [&"cap", 1], [&"gravemail", 1], [&"tunnelboots", 1], [&"gnawring", 1], [&"gwhelm", 1], [&"mosscap", 1]]:
		Bags.give(s, p, g[0], g[1], 6)
	await _wait(0.3)
	_check(p.loot_mem.got.has(&"gnawring") and p.loot_mem.got.has(&"tunnelboots") and not p.loot_mem.got.has(&"cap"), "blues and pinks go in the Journal, whites don't")
	await _tap(bag.spot(&"bag:orb1"))
	await _shot("2_orb")
	await _tap(bag.spot(&"bag:gnawring"))
	await _shot("3_ring")
	await _tap(bag.spot(&"wear"))
	_check(p.worn.has(&"ring") and p.window_pick == &"ring" and not bag.card.wear.main, "Equip puts it on and the card follows")
	p.worn[&"ring"].e = 3
	Bags.give(s, p, &"gnawring", 1, 3)
	await _wait(0.3)
	await _tap(bag.spot(&"bag:gnawring"))
	await _shot("4_long_card")
	# The other tabs, from anywhere.
	await _tap(bag._on_page(bag._tabs, bag._tabs.box(1)))
	_check(bag.tab == &"bank" and p.window == &"bank", "the Bank tab, and the rules know")
	await _tap(bag.spot(&"bag:whisker"))
	_check(p.bank.all(func(b: Dictionary) -> bool: return b.is_empty()), "away from the banker nothing moves")
	await _shot("5_bank_away")
	p.kills = {&"gnaw": 2, &"ironshell": 1, &"rat": 14, &"trat": 31, &"beetle": 6, &"boss1": 1}
	p.first_kill = {&"gnaw": "2026-12-20", &"ironshell": "2026-12-19"}
	await _tap(bag._on_page(bag._tabs, bag._tabs.box(2)))
	_check(bag.tab == &"journal" and p.window == &"journal", "the Journal tab")
	await _shot("6_journal")
	await _tap(bag._on_page(bag.journal, bag.journal.spot(&"gnawring")))
	_check(bag.journal.card.visible, "tap an item for its card")
	await _shot("7_journal_card")
	await _slide(Vector2(360, 900), -400.0)
	_check(bag.scroll.offset() > 300.0, "a slide scrolls it, over the card too")
	await _slide(Vector2(360, 1200), -900.0)
	await _shot("8_journal_end")
	await _tap(bag.spot(&"portrait"))
	_check(bag.tab == &"bags" and bag.is_open(), "the tour's way back to your gear is its tab")
	var back := SaveSchema.unpack(GameState.new(RulesTuning.load_default()), p.cls, JSON.parse_string(JSON.stringify(SaveSchema.pack(s, p))))
	_check(back.loot_mem.got == p.loot_mem.got and back.first_kill == p.first_kill, "the Journal is saved")
	await _tap(bag.spot(&"close"))
	_check(not bag.is_open() and p.window == &"", "closed")
	# Someone talks: they take the top, the window starts under them.
	slice.router._send(Intent.dev("goto:town1"))
	await _wait(2.0)
	await _go(&"gems")
	_check(slice.hud.talk_panel.box().end.y <= bag.top(), "a talk stands over the window")
	await _shot("9_gem_cutter")
	bag.close()
	await _wait(0.3)
	slice.router._send(Intent.stone())
	await _wait(0.5)
	await _shot("10_stone")
	await _slide(Vector2(360, 1200), -500.0)
	await _shot("11_stone_end")
	slice.hud.windows.close()
	p.copper = 7300
	p.loot_mem.first[&"malrec"] = 1
	await _go(&"stable")
	await _shot("12_stable")
	slice.hud.windows.close()
	slice.hud.summon._ask({"type": &"gnaw", "key": &"severed_paw", "have": 2})
	slice.hud.banner.show_words("The water rises", "Somewhere below, a gate gives way and the water comes in.", UiTheme.FRESH)
	await _wait(0.2)
	await _shot("13_summon")
	slice.hud.summon.close()
	slice.hud.death.show_death({"by_name": "Old Gnawbone", "soul_xp": 42, "souls": 1, "first_soul": true})
	await _wait(0.2)
	await _shot("14_death")
	print("bags: %d failed" % fails)
	slice.keeper.state = null
	SaveFile.new("user://bags_save.json").erase()
	get_tree().quit(1 if fails else 0)
