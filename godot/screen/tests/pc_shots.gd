extends Node
## Pictures and mouse checks of the PC layout (pc.gd) on the real slice, with its own save file (not exported).
##   xvfb-run -s "-screen 0 1920x1080x24" godot --path godot --resolution 1920x1080 --rendering-driver opengl3 res://screen/tests/pc_shots.tscn -- --out /tmp/pc

const FILE := "user://pc_shots_save.json"
var slice: Node
var out := "/tmp/pc"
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


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))
	print("shot ", name)


func _check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	fails += 0 if ok else 1


## Page px -> screen px.
func _px(p: Vector2) -> Vector2:
	return slice.hud.get_global_transform_with_canvas() * p


func _mouse(at: Vector2) -> void:
	Input.warp_mouse(at)
	var e := InputEventMouseMotion.new()
	e.position = at
	e.global_position = at
	Input.parse_input_event(e)
	await _wait(0.1)


func _click(at: Vector2, button := MOUSE_BUTTON_LEFT, twice := false) -> void:
	await _mouse(at)
	for down: bool in [true, false]:
		var e := InputEventMouseButton.new()
		e.position = at
		e.global_position = at
		e.button_index = button
		e.pressed = down
		e.double_click = twice and down
		Input.parse_input_event(e)
		await _wait(0.06)


func _drag(from: Vector2, to: Vector2) -> void:
	await _mouse(from)
	for step in 12:
		if step == 0 or step == 11:
			var b := InputEventMouseButton.new()
			b.position = from if step == 0 else to
			b.global_position = b.position
			b.button_index = MOUSE_BUTTON_LEFT
			b.pressed = step == 0
			Input.parse_input_event(b)
		else:
			var m := InputEventMouseMotion.new()
			m.position = from.lerp(to, step / 10.0)
			m.global_position = m.position
			m.relative = (to - from) / 10.0
			m.button_mask = MOUSE_BUTTON_MASK_LEFT
			Input.parse_input_event(m)
		await get_tree().process_frame
		if step == 7:
			await _shot("bags_drag")
	await _wait(0.15)


func _key(k: Key) -> void:
	for down: bool in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = k
		e.keycode = k
		e.pressed = down
		Input.parse_input_event(e)
		await _wait(0.05)


## Where an item in your bags stands on screen.
func _item(id: StringName) -> Vector2:
	var sq: BagSquares = slice.hud.bag.gear.squares
	for i in range(Gear.SLOTS.size(), sq.items.size()):
		if sq.items[i].get("id", &"") == id:
			return sq.get_global_transform_with_canvas() * sq.rects[i].get_center()
	return Vector2.ZERO


func _slot(id: StringName) -> Vector2:
	var sq: BagSquares = slice.hud.bag.gear.squares
	return sq.get_global_transform_with_canvas() * sq.rects[Gear.SLOTS.find(id)].get_center()


## Nothing stands on anything else, and all of it is on the page.
func _tidy(when: String) -> void:
	var hud: Control = slice.hud
	var page := Rect2(Vector2.ZERO, hud.size)
	var all := {"your frame": Rect2(hud.frames.you.position, hud.frames.you.size), "target": Rect2(hud.frames.foe.position, hud.frames.foe.size),
		"minimap": Rect2(hud.minimap.position, hud.minimap.size), "quest line": Rect2(hud.quest_line.position, hud.quest_line.size),
		"cast bar": Rect2(hud.frames.casting.position + Vector2(-150, 0), Vector2(300, 91))}
	if hud.chat.visible:
		all["chat"] = Rect2(hud.chat.position, hud.chat.size)
	if hud.chat_log.is_open():
		all["log"] = Rect2(hud.chat_log.position, hud.chat_log.size)
	for b: BarButton in hud.bar._lay.buttons:
		all["%s %d" % [b.what, b.n]] = b.box
	if hud.windows.is_open():
		all["window"] = hud.windows.box()
	if hud.talk_panel.is_open():
		all["talk"] = hud.talk_panel.box()
	var bad := []
	var names := all.keys()
	for i in names.size():
		if not page.encloses(all[names[i]]):
			bad.append(names[i] + " off screen")
		for j in i:
			if (all[names[i]] as Rect2).grow(-1.0).intersects(all[names[j]]):
				bad.append("%s on %s" % [names[i], names[j]])
	_check(bad.is_empty(), "%s: nothing overlaps or leaves the screen %s" % [when, bad if not bad.is_empty() else ""])


func _run() -> void:
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	PlayerSwitch.tours = false
	add_child(slice)
	await _wait(1.5)
	PlayerSwitch.switch(slice, &"magician")
	await _wait(1.0)
	var s: GameState = slice.state
	var p := s.player(slice.me)
	var hud: Control = slice.hud
	print("page ", hud.size, " ui ", hud.ui)
	_check(Pc.on, "the PC layout is on")
	for i in 11:
		slice.auth.submit(slice.me, Intent.dev("level"))
		await _wait(0.04)
	slice.auth.submit(slice.me, Intent.dev("horse"))
	for q: Array in [[&"cap", 3], [&"mosscap", 8], [&"gwhelm", 9], [&"tunnelboots", 5], [&"wolfgloves", 7]]:
		Bags.give(s, p, q[0], 1, q[1])
	await _wait(3.0)
	await _mouse(_px(hud.size / 2.0))
	await _shot("play")
	_tidy("playing")
	# A spell under the mouse.
	await _mouse(_px(hud.bar.spot(&"slot", 0).get_center()))
	await _wait(0.4)
	_check(hud.spell_tip.visible, "the mouse on a spell shows its card")
	await _shot("spell_tip")
	# A fight.
	var m: MobModel = null
	for o in s.mobs:
		if not o.dead and (m == null or o.dist_to(p) < m.dist_to(p)):
			m = o
	p.x = m.x - 40.0
	p.y = m.y
	slice.router.pick(m)
	for i in 8:
		if p.ability(p.loadout[i]) and p.ability(p.loadout[i]).tag.to_lower().contains("pet"):
			await _key((KEY_1 + i) as Key)
	await _mouse(_px(hud.size * Vector2(0.5, 0.3)))
	await _wait(0.5)
	await _shot("fight")
	_tidy("fighting")
	await _wait(4.0)
	await _shot("pet")
	_tidy("with a pet")
	s.mobs.clear()
	# Bags.
	await _key(KEY_B)
	await _wait(0.3)
	_check(hud.bag.is_open(), "B opens the bags")
	_tidy("bags")
	await _click(_item(&"cap"), MOUSE_BUTTON_RIGHT)
	await _wait(0.6)
	_check(p.worn.get(&"head", {}).get("id") == &"cap", "right-click wears it")
	_check(not hud.bag.card.visible, "and opens no card")
	await _mouse(_item(&"mosscap"))
	await _wait(0.2)
	_check(hud.bag._tip.visible and hud.bag._worn.visible, "the mouse on a helmet shows it and the one you wear")
	await _shot("bags_hover")
	await _click(_item(&"tunnelboots"))
	_check(hud.bag.card.visible, "a click opens its card")
	await _mouse(_item(&"mosscap"))
	await _wait(0.2)
	await _shot("bags_card")
	await _wait(0.5)
	await _drag(_item(&"mosscap"), _slot(&"head"))
	await _wait(0.3)
	_check(p.worn.get(&"head", {}).get("id") == &"mosscap", "dragging it onto its slot wears it")
	await _wait(0.5)
	await _drag(_slot(&"head"), _item(&"tunnelboots"))
	await _wait(0.3)
	_check(not p.worn.has(&"head"), "dragging it off takes it off")
	await _wait(0.5)
	await _click(_item(&"cap"), MOUSE_BUTTON_LEFT)
	await _click(_item(&"cap"), MOUSE_BUTTON_LEFT, true)
	await _wait(0.4)
	_check(p.worn.get(&"head", {}).get("id") == &"cap", "a double-click wears it")
	var x0 := p.x
	Input.action_press(&"ui_right")
	await _wait(0.4)
	Input.action_release(&"ui_right")
	_check(p.x > x0 and hud.bag.is_open(), "you walk with the bags open")
	await _click(_px(hud.size * Vector2(0.45, 0.35)))
	_check(hud.bag.is_open(), "a click on the world leaves them open")
	await _key(KEY_ESCAPE)
	_check(not hud.bag.is_open(), "Esc closes them")
	# The other windows.
	hud.open(&"menu")
	await _wait(0.3)
	await _shot("menu")
	_tidy("menu")
	hud.open(&"spells")
	await _wait(0.3)
	var chips: Array = hud.menu.scroll.content.get_children().filter(func(c: Node) -> bool: return c is SpellChip and not c.is_queued_for_deletion())
	await _mouse(chips[1].get_global_transform_with_canvas() * Vector2(200, 30))
	await _wait(0.4)
	_check(hud.spell_tip.visible, "the mouse on a spell in the Menu shows its card")
	await _shot("spells")
	hud.menu.card.show_spell(chips[1].ability.id)
	await _wait(0.3)
	await _shot("spell_card")
	_check(Pc.words("Tap here, then tap it: tapped. Bone Tap, Lifetap") == "Click here, then click it: clicked. Bone Tap, Lifetap", "it says click")
	hud.open(&"help")
	await _wait(0.3)
	await _shot("help")
	hud.open(&"settings")
	await _wait(0.3)
	await _shot("settings")
	hud.windows.close()
	await _key(KEY_M)
	await _wait(0.3)
	await _shot("map")
	await _key(KEY_M)
	hud.open(&"log")
	await _wait(0.2)
	await _shot("log")
	_tidy("chat log")
	hud.chat_log.close()
	await _click(_px(hud.bar.spot(&"sword").get_center()))
	await _shot("sword")
	hud.bar.fold()
	slice.auth.submit(slice.me, Intent.dev("purples"))
	await _wait(0.4)
	hud.open(&"bags")
	await _wait(0.3)
	await _mouse(_item(&"malscepter"))
	await _wait(0.3)
	await _shot("purples")
	hud.windows.close()
	hud.banner.show_words("Seeing Stone", "The wizard can reach you now", Color.CYAN)
	Bags.give(s, p, &"gravemail", 1, 6)
	s.events.emit(&"loot", {"player": p.id, "id": &"gravemail", "n": 1, "lv": 6, "full": false})
	await _wait(0.3)
	await _shot("drops")
	hud.death.show_death({"by_name": "a grave rat", "soul_xp": 120, "souls": 1})
	await _wait(0.2)
	await _shot("death")
	hud.death.hide_panel()
	# Town: someone talks while a window is open.
	slice.auth.submit(slice.me, Intent.dev("goto:town1"))
	await _wait(2.0)
	for kind: StringName in [&"banker", &"wizard"]:
		for f in s.folk:
			if f.kind == kind:
				p.x = f.x
				p.y = f.y + 18.0
				slice.auth.submit(slice.me, Intent.tap_folk(kind))
		await _wait(0.8)
		if kind == &"wizard":
			hud.open(&"stone")
			await _wait(0.4)
		await _shot("town_" + kind)
		_tidy("town, " + kind)
		hud.windows.close()
	slice.settings.put(&"uiSize", 140)
	await _wait(0.4)
	await _shot("big")
	_tidy("UI size 140%")
	slice.settings.put(&"uiSize", 70)
	await _wait(0.4)
	_tidy("UI size 70%")
	slice.settings.put(&"uiSize", 100)
	hud.open_start()
	await _wait(0.8)
	await _shot("start")
	hud.start.maker.open({})
	await _wait(0.4)
	await _shot("new_character")
	print("pc_shots: ", "all good" if fails == 0 else "%d FAILED" % fails)
	get_tree().quit(0 if fails == 0 else 1)
