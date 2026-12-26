extends Node
## Trading in Town 1 on the real slice with real touches: gem cutter, Marrow, smith, bank. Saves pictures (not exported).
##   xvfb-run -s "-screen 0 720x1280x24" godot --path godot --rendering-driver opengl3 res://screen/tests/shops_shots.tscn -- --out /tmp/shops

const FILE := "user://shops_save.json"
var slice: Node
var out := "/tmp/shops"
var fails := 0
var s: GameState
var p: PlayerModel
var bag: BagsWindow


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() >= 2:
		out = a[1]
	DirAccess.make_dir_recursive_absolute(out)
	SaveFile.new(FILE).erase()
	_run.call_deferred()


func _wait(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _check(good: bool, what: String) -> void:
	print(("ok   " if good else "FAIL ") + what)
	fails += 0 if good else 1


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))


## A finger on the middle of a page rect, then a moment for the rules to answer.
func _tap(r: Rect2) -> void:
	_check(r.has_area(), "there is something to tap")
	for down: bool in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = r.get_center() * slice.hud.ui
		e.pressed = down
		Input.parse_input_event(e)
	await _wait(0.6)


func _press(b: ActButton) -> void:
	if b.get_parent() == bag.gear:                   # it may be below the edge
		bag.scroll.show_part(b.position.y, b.size.y)
	await _tap(bag._button_spot(b))


func _go(kind: StringName) -> void:
	p.x = Folk.here(s, kind).x
	p.y = Folk.here(s, kind).y + 14.0
	p.goal = Vector2.INF
	slice.auth.submit(p.id, Intent.tap_folk(kind))
	await _wait(0.6)


func _run() -> void:
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await _wait(1.0)
	s = slice.state
	p = s.player(slice.me)
	bag = slice.hud.bag
	s.travel = {"player": p.id, "to": "town1", "at": ""}
	await _wait(2.5)
	p.tut.s = "done"
	p.lvl = 6
	p.stone.orb = 1
	p.copper = 400
	p.dust = 45
	p.worn[&"weapon"] = {"id": &"gwblade", "n": 1, "lv": 6, "e": 2}
	p.worn[&"head"] = {"id": &"cap", "n": 1, "lv": 2}
	Gear.refresh(p)
	for g: Array in [[&"orb1", 1], [&"whisker", 12], [&"shell", 3], [&"axe", 1], [&"gravemail", 1], [&"gwhelm", 1], [&"mosscap", 1], [&"severed_paw", 2]]:
		Bags.give(s, p, g[0], g[1], 6)
	p.keep[&"gwhelm"] = 1
	await _go(&"gems")
	_check(bag.is_open() and p.window == &"bags", "the gem cutter opens the bags")
	await _shot("1_gems_tip")
	await _tap(bag.spot(&"worn:weapon"))
	_check(p.window_pick == &"weapon", "the rules know the weapon is picked")
	await _shot("2_enchant_card")
	await _tap(bag.spot(&"enchant"))
	_check(p.worn[&"weapon"].e == 3 and p.copper == 320, "one tap: +3")
	await _shot("3_enchanted")
	await _tap(bag.spot(&"enchant"))
	_check(bag.card.why.text == "You need an Enchant Orb.", "no orb: the card says so")
	await _tap(bag.spot(&"bag:axe"))
	_check(p.window_pick == &"axe", "and that a bag item is")
	await _shot("4_move_card")
	await _press(bag.card.move)
	_check(p.worn[&"weapon"].id == &"axe" and p.worn[&"weapon"].e == 3, "Wear with +3 moves it over")
	await _tap(bag.spot(&"worn:weapon"))
	await _press(bag.gear.make)
	_check(p.dust == 5 and Bags.in_squares(p, &"orb1") == 1, "Make orb")
	await _press(bag.gear.mode)
	await _tap(bag.spot(&"bag:mosscap"))
	await _tap(bag.spot(&"bag:gravemail"))
	_check(p.dust == 10 and bag._news[0].begins_with("That one is kept safe"), "break down mode takes the green, not the blue")
	await _shot("5_break_mode")
	await _tap(bag.spot(&"close"))
	_check(not bag.is_open() and p.window == &"", "closed, and the rules know")
	await _go(&"marrow")
	await _shot("6_marrow")
	await _tap(bag.spot(&"bag:whisker"))
	await _shot("7_sell_card")
	await _press(bag.card.sell)
	await _press(bag.gear.junk)
	_check(bag._news[0] == "Marrow pays you 24 copper for your junk.", "Sell all junk")
	await _go(&"smith")
	await _shot("8_smith")
	await _tap(bag.spot(&"bag:gravemail"))
	await _shot("9_smelt_card")
	await _press(bag.card.scrap)
	_check(Bags.count(p, &"gravemail") == 0 and p.dust == 30, "Smelt")
	await _go(&"bank")
	_check(bag.is_open() and bag.tab == &"bank" and p.window == &"bank", "the banker opens the bank")
	await _tap(bag.spot(&"bag:gwhelm"))
	await _tap(bag.spot(&"bag:severed_paw"))
	_check(bag.spot(&"bank:gwhelm").has_area(), "a tap puts it in")
	await _shot("10_bank")
	slice.keeper.save_now()
	_check(SaveFile.new(FILE).read().bank[0].id == "gwhelm", "and it is saved")
	await _tap(bag.spot(&"close"))
	await _wait(0.3)
	await _shot("11_log")
	print("shops: %d failed" % fails)
	get_tree().quit(fails)
