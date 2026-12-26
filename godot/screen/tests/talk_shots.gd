extends Node
## Talking on the real slice with real touches, and pictures of it (not exported). Uses its own save file. Headless: checks only.
##   xvfb-run -s "-screen 0 720x1280x24" godot --path godot --rendering-driver opengl3 res://screen/tests/talk_shots.tscn -- --out /tmp/talk

const FILE := "user://talk_shots_save.json"
var slice: Node
var out := "/tmp/talk"
var fails := 0


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() >= 2:
		out = a[1]
	DirAccess.make_dir_recursive_absolute(out)
	SaveFile.new(FILE).erase()
	_run.call_deferred()


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	fails += 0 if ok else 1


func _touch(i: int, at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = at
	e.pressed = down
	Input.parse_input_event(e)


func _tap(at: Vector2, finger := 0) -> void:
	_touch(finger, at, true)
	_touch(finger, at, false)


func _shot(shot: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(shot + ".png"))


func _spot(map_pos: Vector2) -> Vector2:
	return get_viewport().get_canvas_transform() * (map_pos + slice.world.origin)


## A page spot as a screen spot.
func _page(at: Vector2) -> Vector2:
	return at * slice.hud.ui


func _go(area: String) -> void:
	slice.router._send(Intent.dev("goto:" + area))
	await _wait(1.6)


func _run() -> void:
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await _wait(1.2)
	var s: GameState = slice.state
	var p := s.player(slice.me)
	var talk: TalkPanel = slice.hud.talk_panel
	var win: HudWindows = slice.hud.windows
	p.tut.s = "done"
	Talk.close(s, p)
	await _go("town1")
	# The banker, by a tap on him.
	var bank := Folk.here(s, &"bank")
	p.x = bank.x + 24.0
	p.y = bank.y + 18.0
	await _wait(0.4)
	_tap(_spot(bank.pos() - Vector2(0, 9)))
	await _wait(0.12)
	_check(talk.is_open() and Talk.line(p).who == bank, "a tap on the banker and he talks")
	_check(slice.sound.voices._defs["talk_bank"].last >= 0 or not slice.sound.web.awake, "in his own voice")
	await _wait(0.4)
	await _shot("1_banker")
	var inside := _page(talk.box().get_center())
	var at0 := p.pos()
	if win.is_open():
		win.close()
	else:
		_tap(inside)
	await _wait(0.3)
	_check(not talk.is_open() and p.pos() == at0, "it closes, and he hasn't moved")
	# A long line, a line they do, two buttons; a second finger while the thumb steers.
	var wiz := Folk.here(s, &"wizard")
	p.x = wiz.x + 22.0
	p.y = wiz.y + 14.0
	var got := []
	Talk.open(s, p, wiz, [TownData.folk(&"fisher").lines[1], {"text": "The gem cutter eyes you up and down.", "who": &"gems", "act": true}, TownData.tut().ask if TownData.tut().ask is String else "Are you familiar with how things work around here?"],
		{"buttons": ["I know", "Show me"], "then": func(_s: GameState, _p: PlayerModel, done: bool, pick: int) -> void: got.append([done, pick])})
	await _wait(0.5)
	await _shot("2_long_line")
	_touch(0, _page(Vector2(200, 900)), true)
	var e := InputEventScreenDrag.new()
	e.index = 0
	e.position = _page(Vector2(240, 900))
	Input.parse_input_event(e)
	await _wait(0.2)
	at0 = p.pos()
	_tap(inside, 1)
	await _wait(0.2)
	_check(p.talk.i == 1 and p.pos().x > at0.x + 2.0 and p.steer.x > 0.9, "a second finger goes on while the thumb steers")
	_touch(0, _page(Vector2(240, 900)), false)
	await _shot("3_what_they_do")
	_tap(inside)
	await _wait(0.2)
	_tap(_page(talk.box().position + Vector2(50, 50)))
	await _wait(0.2)
	_check(p.talk.get("i", -1) == 2, "a line with buttons waits for one")
	Bags.give(s, p, &"gravemail", 1, 6)            # its card slides down under the talk
	slice.hud.banner.show_words("The water rises", "Somewhere below, a gate gives way.", UiTheme.FRESH)
	await _wait(0.4)
	_check(slice.hud.loot_card.position.y + LootCard.TOP >= talk.box().end.y, "the loot card is under it")
	await _shot("4_buttons")
	at0 = p.pos()
	var b: UiTheme.TouchButton = talk._buttons[1]
	_tap(_page(talk.box().position + b.position + b.size / 2.0))
	await _wait(0.3)
	_check(got == [[true, 1]] and not talk.is_open() and p.pos() == at0, "\"Show me\" answers, and nobody walks")
	# With the bags open.
	var gems := Folk.here(s, &"gems")
	p.x = gems.x + 20.0
	p.y = gems.y + 14.0
	await _wait(0.4)
	_tap(_spot(gems.pos() - Vector2(0, 9)))
	await _wait(0.5)
	_check(talk.is_open() and win.is_open(&"bags") and p.window == &"bags", "the gem cutter opens your bags and talks over them")
	slice.hud.bag._pick(Gear.SLOTS.size())
	await _wait(0.2)
	_check(not talk.box().intersects(win.box()), "window and talk both in sight")
	await _shot("5_bags_open")
	win.close()
	await _wait(0.2)
	_check(not talk.is_open() and p.window == &"", "closing the bags ends the talk")
	# A tall window makes room.
	slice.hud.bag.open_tab(&"journal")
	Talk.open(s, p, &"wizard", ["A voice from the stone."])
	await _wait(0.2)
	_check(talk.box().position.y >= BagsWindow.TOP and talk.box().end.y <= slice.hud.bag.top(), "a tall window starts lower under a talk")
	await _shot("6_tall_window")
	Talk.close(s, p)
	win.close()
	slice.hud.layout(get_viewport().get_visible_rect().size)
	# The wizard walks: along the street and up it.
	p.x = wiz.x + 30.0
	p.y = wiz.y + 34.0
	await _wait(0.4)
	Folk.walk(wiz, [wiz.pos() + Vector2(60, 0), wiz.pos() + Vector2(60, 40)])
	await _wait(0.7)
	_check(wiz.view == &"e", "the wizard walks east")
	await _shot("6_wizard_east")
	await _wait(1.6)
	_check(wiz.view == &"s", "then south")
	await _shot("7_wizard_south")
	var n0 := _bodies()
	var guest := Folk.add(s, &"digger", p.pos() + Vector2(20, 0), true)
	await _wait(0.1)
	var n1 := _bodies()
	s.folk.erase(guest)
	await _wait(0.1)
	_check(n1 == n0 + 1 and _bodies() == n0, "a visitor comes and goes")
	# The two who live out there, then back to a kept area.
	for q: Array in [["crossroads", &"fisher", "8_old_wick"], ["graveyard", &"digger", "9_gravedigger"], ["crossroads", &"fisher", ""]]:
		await _go(q[0])
		var f := Folk.here(s, q[1])
		s.mobs.clear()
		p.x = f.x + 22.0
		p.y = f.y + 12.0
		await _wait(0.4)
		_tap(_spot(f.pos() - Vector2(0, 9)))
		await _wait(0.4)
		_check(talk.is_open() and Talk.line(p).who == f and _bodies() == s.folk.size(), "%s talks in %s" % [f.name, q[0]])
		if q[2] != "":
			await _shot(q[2])
		Talk.close(s, p)
	SaveFile.new(FILE).erase()
	print("talk screen checks: %d failed" % fails)
	slice.keeper.state = null
	get_tree().quit(1 if fails else 0)


## Townsfolk drawn in the area on screen.
func _bodies() -> int:
	for c in slice.world.get_children():
		if c is AreaBits:
			return c._folk.size()
	return -1
