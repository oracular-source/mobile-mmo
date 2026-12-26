extends Node
## The buttons under the thumbs, played with real touches (not exported). Own save file.
##   xvfb-run -s "-screen 0 720x1540x24" godot --path godot --rendering-driver opengl3 --resolution 720x1363 res://screen/tests/bar_shots.tscn -- --out /tmp/bar

const FILE := "user://bar_shots_save.json"
var slice: Node
var s: GameState
var bar: ActionBar
var out := "/tmp/bar"
var fails := 0


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[1] if a.size() > 1 else out
	DirAccess.make_dir_recursive_absolute(out)
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	slice.keeper.set_setting("class", "magician")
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
	e.position = at * slice.hud.ui
	e.pressed = down
	Input.parse_input_event(e)
	await get_tree().process_frame


func _slide(i: int, from: Vector2, to: Vector2) -> void:
	for k in range(1, 9):
		var e := InputEventScreenDrag.new()
		e.index = i
		e.position = from.lerp(to, k / 8.0) * slice.hud.ui
		e.relative = (to - from) / 8.0 * slice.hud.ui
		Input.parse_input_event(e)
		await get_tree().process_frame


func _tap(at: Vector2, i := 0) -> void:
	await _touch(i, at, true)
	await _touch(i, at, false)
	await _wait(0.12)


func _on(what: StringName, n := 0) -> Vector2:
	var r := bar.spot(what, n)
	_check(r.has_area(), "%s %d is there" % [what, n]) if not r.has_area() else null
	return r.get_center()


func _key(k: Key, shift := false) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = k
		e.keycode = k
		e.shift_pressed = shift
		e.pressed = down
		Input.parse_input_event(e)
		await get_tree().process_frame
	await _wait(0.12)


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))


func me() -> PlayerModel:
	return s.player(slice.me)


## A fresh fight: this many tough rats that stand still, close by.
func _rats(n: int) -> Array[MobModel]:
	for m in s.mobs.duplicate():
		if m.dist_to(me()) < 200.0:
			s.mobs.erase(m)
	var got: Array[MobModel] = []
	for i in n:
		var sp := SpawnPoint.new()
		sp.type = &"rat"
		sp.lv = Vector2i(1, 1)
		sp.x = me().x + 26.0 + 16.0 * i
		sp.y = me().y - 12.0
		sp.no_respawn = true
		s.spawns.append(sp)
		s.spawn(sp)
		got.append(s.mobs[-1])
		s.mobs[-1].maxhp = 50000.0
		s.mobs[-1].hp = 50000.0
	return got


func _run() -> void:
	await _wait(1.5)
	s = slice.state
	bar = slice.hud.bar
	bar.show_keys = false
	var p := me()
	p.lvl = 12
	p.rebuild_abilities()
	p.sync_bar()
	p.hp = p.max_hp()
	p.mp = p.max_mp()
	p.tut.s = "done"
	Travel.place(s, p, Vector2(30, 24) * 16.0)
	await _wait(0.4)
	await _shot("1_play")
	_check(p.next_tgt == &"pick" and p.auto_attack and p.auto_root, "the rules know the settings")
	_check(bar.spot(&"slot").is_equal_approx(Rect2(526.875, get_viewport().get_visible_rect().size.y / slice.hud.ui - 537.0, 82.5, 71.25)) or bar.spot(&"slot").position.distance_to(Vector2(526.9, 825)) < 2.0,
		"slot 1 stands where the web has it: %s" % bar.spot(&"slot"))
	var rats := _rats(3)
	p.auto_attack = false
	await _tap(_on(&"next"))
	_check(p.target_id == rats[0].id, "Next picks the nearest")
	await _tap(_on(&"next"))
	_check(p.target_id == rats[1].id, "and the one after it")
	await _tap(_on(&"back"))
	_check(p.target_id == rats[0].id, "Back goes back")
	await _key(KEY_TAB)
	_check(p.target_id == rats[1].id, "Tab does it on a keyboard")
	await _key(KEY_ESCAPE)
	_check(p.target_id == -1, "Esc lets go of it")
	await _tap(_on(&"sit"))
	_check(p.sit and not p.has_goal(), "Sit sits, and you don't walk")
	await _shot("2_sitting")
	await _tap(_on(&"sit"))
	_check(not p.sit, "and stands up")
	# A spell while another finger walks.
	p.target_id = rats[0].id
	await _touch(0, Vector2(200, 700), true)
	await _slide(0, Vector2(200, 700), Vector2(200, 640))
	var at := p.pos()
	await _tap(_on(&"slot", 6), 1)
	await _wait(0.2)
	_check(p.pos().distance_to(at) > 3.0, "still walking")
	await _touch(0, Vector2(200, 640), false)
	p.mp = p.max_mp()
	await _tap(_on(&"slot", 1))
	_check(p.casting() and p.cast.a.id == p.loadout[1], "a tap casts the spell on it")
	await _tap(_on(&"slot", 4))
	_check(not p.queued.is_empty(), "a tap during a cast waits its turn")
	await _wait(0.2)
	await _shot("3_queued")
	await _tap(_on(&"slot", 4))
	_check(p.queued.is_empty(), "a second tap takes it back")
	await _wait(5.0)
	_check(p.pets.size() == 1 and bar.spot(&"pet_attack").has_area() and not bar.spot(&"pet_all").has_area(), "a pet brings Attack and Back off")
	await _tap(_on(&"pet_back"))
	_check(p.pets[0].hold, "Back off holds it")
	var second := Pets._make(s, p, p.ability(&"fire").params.pet)
	p.pets.append(second)
	second.hp = second.maxhp * 0.6
	p.cds[p.loadout[4]] = 7.4
	p.cds[p.loadout[6]] = 23.0
	p.gcd = 1.0
	await _wait(0.15)
	await _tap(_on(&"pet", second.id))
	await _tap(_on(&"pet_attack"))
	_check(second.target_id == rats[0].id and p.pets[0].hold, "with one pet picked, only that one goes")
	p.mp = 12.0
	await _wait(0.1)
	await _shot("4_pets_cooldowns_no_mana")
	await _tap(_on(&"pet_all"))
	await _tap(_on(&"pet_back"))
	_check(second.hold and p.pets[0].hold, "All means all")
	p.pets[0].charmed = rats[2]
	p.pets[0].charm_t = 20.0
	p.pets[0].charm_max = 40.0
	await _wait(0.1)
	await _tap(_on(&"pet", p.pets[0].id))
	_check(bar.spot(&"pet_break").has_area(), "a charmed one's picture shows Break charm")
	await _shot("5_break_charm")
	p.pets[0].charmed = null
	# The sword's panel.
	await _tap(_on(&"sword"))
	_check(bar.panel.visible, "the sword opens its panel")
	await _shot("6_sword")
	await _tap(bar.panel.position + bar.panel.row(0).get_center())
	await _tap(bar.panel.position + bar.panel.row(1).get_center())
	_check(p.next_tgt == &"hit" and not p.auto_attack and slice.keeper.data.settings.nextTgt == "hit", "its rows change the rules and are kept")
	await _shot("7_sword_changed")
	await _tap(Vector2(200, 600))
	_check(not bar.panel.visible, "a tap elsewhere folds it")
	p.goal = Vector2.INF
	# Arranging.
	bar.arrange(true)
	var was := p.loadout.duplicate()
	var from := _on(&"slot", 1)
	var to := _on(&"slot", 4)
	await _touch(0, from, true)
	await _slide(0, from, to + Vector2(-60, -8))
	await _wait(0.1)
	await _shot("8_arrange")
	await _slide(0, to + Vector2(-60, -8), to)
	await _touch(0, to, false)
	await _wait(0.1)
	_check(p.loadout[1] == was[4] and p.loadout[4] == was[1], "dragging one onto another swaps them")
	await _tap(from)
	await _shot("9_arrange_picked")
	await _tap(to)
	_check(p.loadout == was, "tapping two swaps them back")
	_check(p.cast.is_empty() and p.queued.is_empty(), "and nothing is cast meanwhile")
	await _tap(_on(&"menu"))
	_check(not bar.arranging, "Done")
	# A new spell, a horse.
	p.horse.own = 1
	p.mp = p.max_mp()
	s.events.emit(&"level_up", {"player": p.id, "lv": 12, "learned": [p.loadout[7]] as Array[StringName]})
	await _wait(0.4)
	await _shot("10_new_and_mount")
	_check(bar._new.has(p.loadout[7]), "a new spell glows")
	await _tap(_on(&"slot", 7))
	_check(bar._new.is_empty(), "until you press it")
	await _wait(1.0)
	s.mobs.clear()
	await _wait(1.5)
	var rode := p.riding
	await _tap(_on(&"mount"))
	_check(p.riding != rode, "Mount calls the horse, or sends it off")
	# Sizes, hands, the round pad.
	slice.settings.put(&"gridSize", "L")
	slice.settings.put(&"left", true)
	await _wait(0.2)
	_check(bar.spot(&"slot").position.x < 30.0 and bar.spot(&"sit").position.x > 550.0, "left-handed: everything changes sides")
	await _shot("11_large_left")
	slice.settings.put(&"gridSize", "S")
	slice.settings.put(&"left", false)
	slice.settings.put(&"scheme", "pad")
	p.target_id = -1
	await _wait(0.2)
	await _shot("12_round_pad")
	var asked: Array[int] = []
	bar.asked.connect(func(i: Intent) -> void:
		if i.kind == Intent.Kind.CAST_SLOT:
			asked.append(i.slot))
	var mid := bar._lay.pad.get_center()
	await _tap(mid)
	await _touch(0, mid, true)
	await _slide(0, mid, mid + Vector2(90, -30))
	await _touch(0, mid + Vector2(90, -30), false)
	await _tap(_on(&"slot", 4))
	await _tap(_on(&"slot", 6))
	_check(str(asked) == "[0, 2, 4, 6]", "the round pad: tap the middle, flick up-right, tap one of the ring, the side: %s" % str(asked))
	slice.settings.put(&"scheme", "grid")
	# Another class.
	PlayerSwitch.switch(slice, &"warrior")
	await _wait(1.2)
	p = me()
	_check(p.cls.id == &"warrior" and p.next_tgt == &"hit" and not p.auto_attack, "another class gets the settings too")
	p.lvl = 12
	p.rebuild_abilities()
	p.sync_bar()
	p.tut.s = "done"
	await _wait(0.3)
	bar._due = true                              # as if a skill choice waits (Loadout.fork_due says so in play)
	bar._due_at = Time.get_ticks_msec() + 60000
	await _wait(0.6)
	await _shot("13_warrior")
	_draws()
	SaveFile.new(FILE).erase()
	print("bar screen checks: %d failed" % fails)
	slice.keeper.state = null
	get_tree().quit(1 if fails else 0)


func _draws() -> void:
	print("draw calls with the bar: %d" % Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
