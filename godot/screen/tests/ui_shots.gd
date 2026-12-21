extends Node
## Screenshots and touch checks of the HUD windows with fake data (not part of the game): bag window, loot card, death
## panel, over a still picture of the crossroads with grey blocks where the bars and action bar are.
##   xvfb-run -s "-screen 0 720x1280x24" godot --path godot --rendering-driver opengl3 res://screen/tests/ui_shots.tscn -- --out /tmp/ui_shots

const W := 720.0

var out := "/tmp/ui_shots"
var state: GameState
var p: PlayerModel
var page: Control
var bag: BagWindow
var loot: LootCard
var death: DeathPanel
var bad := 0
var respawns := 0


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() >= 2 and a[0] == "--out":
		out = a[1]
	DirAccess.make_dir_recursive_absolute(out)
	state = GameState.new(RulesTuning.load_default())
	p = PlayerModel.new()
	p.id = 1
	p.cls = load("res://game/data/generated/classes/warrior.tres")
	p.lvl = 6
	state.players[p.id] = p
	_page()
	await _run()
	print("ui_shots: ", "all good" if bad == 0 else "%d FAILED" % bad)
	get_tree().quit(0 if bad == 0 else 1)


func _page() -> void:
	if page:
		page.get_parent().free()
	state.events.listeners.clear()
	var layer := CanvasLayer.new()
	add_child(layer)
	var view := get_viewport().get_visible_rect().size
	var ground := TextureRect.new()
	ground.texture = load("res://assets/crossroads/ground.png")
	ground.scale = Vector2(3, 3)
	ground.position = Vector2(-300, -300)
	ground.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(ground)
	page = Control.new()
	page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(page)
	page.scale = Vector2.ONE * view.x / W
	var ps := view / page.scale.x
	for r: Rect2 in [Rect2(12, 64, 300, 24), Rect2(W - 312, 64, 300, 24), Rect2(11, ps.y - 138, 698, 18), Rect2(11, ps.y - 110, 698, 82)]:
		var b := ColorRect.new()
		b.color = Color(0.2, 0.2, 0.22)
		b.position = r.position
		b.size = r.size
		b.mouse_filter = Control.MOUSE_FILTER_IGNORE
		page.add_child(b)
	bag = BagWindow.new()
	loot = LootCard.new()
	death = DeathPanel.new()
	for c: Control in [bag, loot, death]:
		page.add_child(c)
		c.call(&"setup", state, p.id)
		c.call(&"layout", ps)
	death.respawn_pressed.connect(func() -> void: respawns += 1)


func _run() -> void:
	await _shot("1_closed")
	await _tap(_center(bag._button))
	_check("the button opens the bags", bag.is_open())
	await _shot("2_bag_empty")
	_check("an open window covers its squares", bag.covers(bag._panel.position + Vector2(50, 200)))
	_check("and not the world above it", not bag.covers(Vector2(360, 400)))
	await _tap(_center(bag._close))
	_check("Close closes it", not bag.is_open())
	p.copper = 137
	for g: Array in [[&"whisker", 12, 2], [&"shell", 3, 3], [&"rsword", 1, 2], [&"cap", 1, 1], [&"mosscap", 1, 4], [&"gravemail", 1, 6], [&"orb1", 2, 0]]:
		Bags.give(state, p, g[0], g[1], g[2])
	_check("loot marks the button", bag._button.fresh)
	await _shot("3_loot_card_and_dot")
	await _tap(_center(bag._button))
	_check("opening clears the mark", not bag._button.fresh)
	await _tap(_square(5))
	await _shot("4_bag_rare_mail")
	await _tap(_square(0))
	await _shot("5_bag_whiskers")
	await _tap(_square(6))
	await _shot("6_bag_orb")
	for g: Array in [[&"gnawring", 1, 5], [&"severed_paw", 1, 0], [&"gwhelm", 1, 5], [&"kite", 1, 4], [&"tunnelboots", 1, 5], [&"ringmail", 1, 14],
			[&"ironbracers", 1, 5], [&"gwblade", 1, 6], [&"axe", 1, 3], [&"wolfgloves", 1, 7], [&"legs", 1, 2]]:
		Bags.give(state, p, g[0], g[1], g[2])
	await _settle()                          # the open window catches up at the end of the frame
	await _tap(_square(7))
	_check("a tapped square shows its item", bag._name.text == "Gnawed Ring")
	_check("two wait when the bags are full", p.over.size() == 2 and bag._waiting.text.contains("2 waiting"))
	await _shot("7_bag_full")
	await _tap(_square(13))
	await _shot("8_bag_blade")
	_check("the longest card fits without scrolling", _no_overflow())
	await _tap(Vector2(360, 400) * page.scale.x)
	_check("a tap on the world closes it", not bag.is_open())
	await _tap(_center(bag._button))
	await _tap(Vector2(360, 400) * page.scale.x, Vector2(200, 0))
	_check("steering leaves it open", bag.is_open())
	p.dead = true
	for d: Array in [["9_death_first_soul", 42, 1, true, false], ["10_death_many_souls", 42, 3, false, false], ["11_death_free", 0, 0, false, true]]:
		p.death = {"player": p.id, "by": 7, "by_name": state.monster_def(&"ironshell").display_name, "soul_xp": d[1], "souls": d[2], "first_soul": d[3], "free": d[4]}
		state.events.emit(&"died", p.death)
		_check("dying closes the bags", not bag.is_open())
		await _shot(d[0])
	await _tap(_center(death._button))
	_check("Respawn says so once", respawns == 1)
	_page()                                  # a player who loads in already dead
	_check("shows from the state alone", death._panel.visible)
	p.dead = false
	state.events.emit(&"respawned", {"player": p.id})
	_check("respawning hides it", not death._panel.visible)
	# A tall phone with an uneven page scale: the pictures must stay even.
	get_window().size = Vector2i(590, 1280)
	await _settle()
	_page()
	bag.open()
	await _tap(_square(5))
	await _shot("12_tall_phone")


func _no_overflow() -> bool:
	return (bag._card.get_child(0, true) as Control).size.y <= bag._card.size.y


func _check(what: String, ok: bool) -> void:
	print("  ", "ok   " if ok else "FAIL ", what)
	bad += 0 if ok else 1


func _center(c: Control) -> Vector2:
	return c.get_global_transform_with_canvas() * (c.size / 2.0)


func _square(i: int) -> Vector2:
	return bag._grid.get_global_transform_with_canvas() * bag._grid._rect(i).get_center()


## A real finger touch, pushed in at the window like the phone does it; `slide` drags before letting go.
func _tap(at: Vector2, slide := Vector2.ZERO) -> void:
	for down: bool in [true, false]:
		var e := InputEventScreenTouch.new()
		e.index = 0
		e.pressed = down
		e.position = at if down else at + slide
		get_viewport().push_input(e)
	await _settle()


func _settle() -> void:
	for i in 3:
		await get_tree().process_frame


func _shot(shot: String) -> void:
	await _settle()
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(shot + ".png"))
