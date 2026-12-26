extends Node
## Screenshots and touch checks of the HUD windows with fake data (not part of the game): bag window, loot card, death
## panel, over a still picture of the crossroads with grey blocks where the bars and action bar are.
##   xvfb-run -s "-screen 0 720x1280x24" godot --path godot --rendering-driver opengl3 res://screen/tests/ui_shots.tscn -- --out /tmp/ui_shots

const W := 720.0

var out := "/tmp/ui_shots"
var state: GameState
var p: PlayerModel
var page: Control
var bag: BagsWindow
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
	p.hp = p.max_hp()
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
	bag = BagsWindow.new()
	loot = LootCard.new()
	death = DeathPanel.new()
	for c: Control in [bag, loot, death]:
		page.add_child(c)
		c.call(&"setup", state, p.id)
		if c == bag:
			bag.use_portrait(null)
		c.call(&"layout", ps)
	bag.wear_pressed.connect(func(i: int) -> void: Gear.wear(state, p, i))          # what the authority does with the Intent
	bag.unwear_pressed.connect(func(slot: StringName) -> void: Gear.unwear(state, p, slot))
	death.respawn_pressed.connect(func() -> void: respawns += 1)


func _run() -> void:
	await _warm_checks()
	await _shot("1_closed")
	await _tap(_center(bag._button))
	_check("the button opens the bags", bag.is_open())
	await _shot("2_empty")
	_check("an open window covers its squares, not the world above it", bag.covers(bag._panel.position + Vector2(50, 200)) and not bag.covers(Vector2(360, 150)))
	await _tap(_center(bag._shut))
	_check("Close closes it", not bag.is_open())
	p.copper = 137
	_give([[&"whisker", 12, 2], [&"shell", 3, 3], [&"rsword", 1, 2], [&"cap", 1, 1], [&"mosscap", 1, 4], [&"gravemail", 1, 6], [&"orb1", 2, 0]])
	_check("loot marks the button", bag._button.fresh)
	await _shot("3_loot_card_and_dot")
	await _tap(_center(bag._button))
	_check("opening clears the mark", not bag._button.fresh)
	await _tap(_square(5))
	_check("nothing worn there: says so", bag.card.wear.visible and _versus().contains("nothing worn"))
	await _shot("4_card_wear")
	var hp0 := p.max_hp()
	bag._acted = -BagsWindow.TWICE_MS
	await _tap(_center(bag.card.wear))
	_check("Wear puts it on, empties the square", p.worn.has(&"chest") and p.bags[5].is_empty() and p.max_hp() > hp0)
	_check("and the card follows it", bag.card.wear.text == "Take off" and bag._picked == 2)
	await _shot("5_worn_mail")
	bag._acted = -BagsWindow.TWICE_MS
	await _tap(_center(bag.card.wear))
	_check("Take off puts it back", p.worn.is_empty() and p.bags[5].id == &"gravemail" and not bag.card.is_visible_in_tree())
	await _tap(_square(6))
	_check("an orb has no Wear button", bag.card.visible and not bag.card.wear.visible)
	await _shot("6_card_orb")
	for i: int in [2, 4, 5]:
		await _tap(_square(i))
		bag._acted = -BagsWindow.TWICE_MS
		await _tap(_center(bag.card.wear))
	_give([[&"gnawring", 1, 5], [&"severed_paw", 1, 0], [&"gwhelm", 1, 5], [&"kite", 1, 4], [&"tunnelboots", 1, 5], [&"ringmail", 1, 9],
		[&"ironbracers", 1, 5], [&"gwblade", 1, 6], [&"axe", 1, 1], [&"wolfgloves", 1, 7], [&"legs", 1, 2], [&"tunic", 1, 1], [&"neckfang", 1, 5]])
	await _settle()
	_check("full bags, one waits", p.over.size() == 1 and bag.gear.waiting.text.begins_with("1 more waiting"))
	await _tap(_square(3))                    # Cloth Cap against the Mossweave Cap you wear
	_check("a worse one says so", bag.card._vs.pieces[0][0] == &"down" and _versus().begins_with("vs Mossweave Cap"))
	await _shot("7_full_worse")
	await _tap(_square(_find(&"gwhelm")))
	_check("and a better one", bag.card._vs.pieces[0][0] == &"up")
	await _shot("8_full_better")
	var at := _find(&"gwhelm")
	bag._acted = -BagsWindow.TWICE_MS
	await _tap(_center(bag.card.wear))
	_check("full bags: a swap still works", p.worn[&"head"].id == &"gwhelm" and p.bags[at].id == &"mosscap")
	bag._acted = -BagsWindow.TWICE_MS
	await _tap(_center(bag.card.wear))
	_check("full bags: Take off is refused and says why", p.worn.has(&"head") and bag.card.why.text.contains("full"))
	await _shot("9_full_take_off")
	# One thumb holds the joystick while another uses the window.
	await _touch(0, true, Vector2(200, 150) * page.scale.x)
	at = _find(&"gnawring")
	await _tap(_square(at), Vector2.ZERO, 1)
	await _shot("10_ring_trick")
	bag._acted = -BagsWindow.TWICE_MS
	await _tap(_center(bag.card.wear), Vector2.ZERO, 1)
	_check("Wear works with a finger held elsewhere", p.worn.has(&"ring") and p.bags[at].get("id") != &"gnawring")
	_check("the waiting item moved into the free square", p.over.is_empty())
	await get_tree().create_timer(0.35).timeout
	await _touch(0, false, Vector2(200, 150) * page.scale.x)
	_check("letting go of the joystick leaves it open", bag.is_open())
	var blade := UiTheme.item(&"gwblade")      # every exported item fits a Warrior, so borrow one for the other case
	var was := blade.usable_by
	blade.usable_by = PackedStringArray(["wizard"])
	await _tap(_square(_find(&"gwblade")))
	_check("another class's item says so, no Wear button", bag.card.why.text.contains("can't use") and not bag.card.wear.visible)
	await _shot("11_not_for_you")
	blade.usable_by = was
	await _tap(Vector2(360, 150) * page.scale.x)
	_check("a tap on the world closes it", not bag.is_open() and not bag.card.is_visible_in_tree())
	await _tap(_center(bag._button))
	await _tap(Vector2(360, 150) * page.scale.x, Vector2(200, 0))
	_check("steering leaves it open", bag.is_open())
	p.dead = true
	for d: Array in [["12_death_first_soul", 42, 1, true, false], ["13_death_many_souls", 42, 3, false, false], ["14_death_free", 0, 0, false, true]]:
		p.death = {"player": p.id, "by": 7, "by_name": state.monster_def(&"ironshell").display_name, "soul_xp": d[1], "souls": d[2], "first_soul": d[3], "free": d[4]}
		state.events.emit(&"died", p.death)
		_check("dying closes the bags", not bag.is_open())
		await get_tree().create_timer(DeathPanel.FALL_S + 0.1).timeout      # it waits for his fall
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
	await _tap(_square(_find(&"gwblade")))
	await _shot("15_tall_phone")


## Warming up draws the real windows but shows nothing, takes no touch, and a real death or open wins over it.
func _warm_checks() -> void:
	for c: Control in [bag, loot, death]:
		c.call(&"warm")
	await get_tree().process_frame
	_check("warming draws all three", bag._panel.visible and bag.card.visible and loot._card.visible and death._panel.visible)
	_check("but nothing counts as open", not bag.is_open() and not death.covers(death._panel.position + Vector2(50, 50)))
	var hit := [0]
	var count := func() -> void: hit[0] += 1
	death.respawn_pressed.connect(count)
	_push(0, true, _center(death._button))
	_push(0, false, _center(death._button))
	_check("and takes no touch", hit[0] == 0)
	death.respawn_pressed.disconnect(count)
	await _settle(8)
	_check("then all are gone again", not bag._panel.visible and not bag.card.is_visible_in_tree() and not loot._card.visible and not death._panel.visible)
	_check("and back to full strength", death.modulate.a == 1.0 and loot.modulate.a == 1.0 and bag.modulate.a == 1.0)
	respawns = 0
	death.warm()
	p.dead = true
	state.events.emit(&"died", {"player": p.id, "by_name": "", "soul_xp": 0, "free": true})
	await get_tree().create_timer(DeathPanel.FALL_S + 0.1).timeout
	_check("a death while warming still shows", death._panel.visible and death.modulate.a == 1.0)
	p.dead = false
	state.events.emit(&"respawned", {"player": p.id})
	bag.warm()
	bag.open()
	await _settle(8)
	_check("opening while warming still opens", bag.is_open() and bag.modulate.a == 1.0)
	bag.close()


func _give(list: Array) -> void:
	for g: Array in list:
		Bags.give(state, p, g[0], g[1], g[2])


## The comparison on the card, as one line.
func _versus() -> String:
	return "".join(bag.card._vs.pieces.filter(func(q: Array) -> bool: return q.size() > 1).map(func(q: Array) -> String: return q[0]))


func _find(id: StringName) -> int:
	for i in p.bags.size():
		if p.bags[i].get("id", &"") == id:
			return i
	return -1


func _check(what: String, ok: bool) -> void:
	print("  ", "ok   " if ok else "FAIL ", what)
	bad += 0 if ok else 1


func _center(c: Control) -> Vector2:
	return c.get_global_transform_with_canvas() * (c.size / 2.0)


func _square(i: int) -> Vector2:
	var r := bag.gear.squares.rects[Gear.SLOTS.size() + i]
	bag.scroll.show_part(r.position.y, r.size.y)
	return bag.gear.squares.get_global_transform_with_canvas() * r.get_center()


## A real finger touch, pushed in at the window like the phone does it; `slide` drags before letting go.
func _tap(at: Vector2, slide := Vector2.ZERO, finger := 0) -> void:
	_push(finger, true, at)
	_push(finger, false, at + slide)
	await _settle()


func _touch(finger: int, down: bool, at: Vector2) -> void:
	_push(finger, down, at)
	await _settle()


func _push(finger: int, down: bool, at: Vector2) -> void:
	var e := InputEventScreenTouch.new()
	e.index = finger
	e.pressed = down
	e.position = at
	get_viewport().push_input(e)


func _settle(frames := 3) -> void:
	for i in frames:
		await get_tree().process_frame


func _shot(shot: String) -> void:
	await _settle()
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(shot + ".png"))
