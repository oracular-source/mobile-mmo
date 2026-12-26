extends Node
## The top of the screen, played with real touches: both frames, portraits, effects, the pet's row, the cast bar (not exported).
## Own save file.
##   xvfb-run -s "-screen 0 720x1540x24" godot --path godot --rendering-driver opengl3 --resolution 720x1363 res://screen/tests/frames_shots.tscn -- --out /tmp/frames

const FILE := "user://frames_shots_save.json"
var slice: Node
var out := "/tmp/frames"
var fails := 0


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[1] if a.size() > 1 else out
	DirAccess.make_dir_recursive_absolute(out)
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	_run.call_deferred()


func _wait(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	fails += 0 if ok else 1


func _tap(at: Vector2, index := 0) -> void:
	for down in [true, false]:
		var e := InputEventScreenTouch.new()
		e.index = index
		e.position = at
		e.pressed = down
		Input.parse_input_event(e)
		await get_tree().process_frame
	await _wait(0.3)


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))


func _be(cls: StringName, lv: int) -> PlayerModel:
	PlayerSwitch.switch(slice, cls)
	var p: PlayerModel = slice.state.player(slice.me)
	p.lvl = lv
	p.rebuild_abilities()
	p.sync_bar()
	p.hp = p.max_hp() * 0.84
	p.mp = p.max_mp() * 0.66
	p.xp = 40
	p.tut.s = "done"
	p.stone = {"orb": 1, "gift": 1, "seen": 1, "gem_tip": 1, "ten": 0}
	p.quest.seen = 1
	Quests.changed(slice.state, p)
	return p


func _mob(type: StringName, lv: int, p: PlayerModel) -> MobModel:
	var sp := SpawnPoint.new()
	sp.type = type
	sp.lv = Vector2i(lv, lv)
	sp.x = p.x + 60.0
	sp.y = p.y
	var m: MobModel = slice.state.spawn(sp)
	m.hp = m.maxhp * 0.6
	m.stun = 60.0                                     # stands there
	return m


func _run() -> void:
	await _wait(1.5)
	var s: GameState = slice.state
	var hud: Control = slice.hud
	var top: TopFrames = hud.frames
	var p := _be(&"magician", 12)
	await _wait(1.0)
	_check(not top.foe.visible and top.you.title == "Magician" and top.you.mp > 0.6, "your frame: class, level, health and mana")
	p.target_id = s.mobs.filter(func(m: MobModel) -> bool: return m.type == &"rat")[0].id
	s.mob(p.target_id).hp = s.mob(p.target_id).maxhp * 0.6
	await _wait(0.3)
	_check(top.foe.visible and top.foe.title == "Grave rat" and top.foe.tint == UiTheme.con(-9), "your target: its name without \"a\", in its level's colour")
	await _shot("1_magician")
	# every look of a target
	var i := 2
	for q: Array in [[&"boss1", 13, "skull", {"name": "Bone Throw", "t": 0.7, "dur": 1.0}], [&"ironshell", 12, "star", {}], [&"bellringer", 15, "skull", {}],
			[&"ashcaller", 11, "", {"name": "Ash Bolt", "t": 0.4, "dur": 1.0}], [&"dead", 5, "", {}], [&"boarboss", 13, "star", {}], [&"prior", 15, "skull", {}]]:
		var m := _mob(q[0], q[1], p)
		p.target_id = m.id
		await _wait(0.12)
		slice.set_process(false)                       # the rules would stop a made-up cast: hold them for the picture
		m.casting = q[3]
		if m.boss and not m.casting.is_empty():
			m.boss.cast = {}
		hud.refresh()
		_check(Portraits.badge(m.type) == q[2] and (top.foe.cast_name != "") == (not q[3].is_empty()), "%s: badge \"%s\", cast \"%s\"" % [top.foe.title, q[2], top.foe.cast_name])
		await _shot("%d_%s" % [i, q[0]])
		i += 1
		s.mobs.erase(m)
		slice.set_process(true)
	# effects, a pet, your own cast
	var t := _mob(&"boar", 12, p)
	p.target_id = t.id
	t.snare = 20.0
	t.weak_t = 9.0
	t.chill = 3
	t.chill_t = 99.0
	t.dots.append({"id": &"burn", "name": "Burn", "t": 2.0, "next": 9.0, "dmg": 0.0, "by": p.id})
	p.buffs[&"link"] = 95.0
	p.buffs[&"burnout"] = 22.0
	p.buffs[&"fshield"] = 41.0
	p.slow_t = 5.0
	p.slow_x = 0.35
	Pets.summon(s, p, p.ability(&"earth").params.pet)
	var a: AbilityDef = p.ability(&"earth")
	await _wait(0.25)
	slice.set_process(false)
	p.cast = {"a": a, "target": -1, "time": 0.6, "speed": 0.0, "cost": 0}
	p.queued = {"a": p.ability(&"lash"), "until": s.time + 9.0}
	hud.refresh()
	_check(top.your_fx._items[0].name == "Slowed by the water" and top.your_fx._items.size() == 4, "your effects: what hurts first, then the buffs")
	_check(top.foe_fx._items.size() == 5, "your target's: %s" % ", ".join(top.foe_fx._items.map(func(q: Dictionary) -> String: return q.name)))
	_check(top.casting.position.y >= top.left_bottom() and top.left_bottom() < Minimap.AT_Y + 60.0, "your cast bar stands under the pet's row")
	await _shot("9_effects")
	slice.set_process(true)
	p.cast = {}
	p.queued = {}
	await _tap((top.your_fx.position + top.your_fx._box(1).get_center()) * hud.ui)
	_check(top.your_fx._tip.visible and not hud.windows.is_open() and not p.has_goal(), "tapping an icon says its name: %s" % top.your_fx._tip.text)
	await _shot("10_name")
	# more than fit
	for b: StringName in [&"thornskin", &"rapid", &"bones", &"aura", &"bark", &"deflect", &"mshield", &"ward"]:
		p.buffs[b] = 30.0
	await _wait(0.25)
	_check(top.your_fx._more == 5 and top.your_fx.rows == 1, "one row, then +%d" % top.your_fx._more)
	await _shot("11_more")
	await _tap((top.your_fx.position + top.your_fx._box(7).get_center()) * hud.ui)
	_check(top.your_fx.rows == 2 and hud.quest_line.position.y > TopFrames.QUEST_Y, "+N shows them all, and the quest line makes room")
	await _shot("12_all")
	await _tap((top.your_fx.position + top.your_fx._box(1).get_center()) * hud.ui)
	hud.settings.put(&"fxRows", 2)
	await _wait(0.25)
	_check(top.your_fx._more == 0 and top.your_fx.rows == 2, "Settings: two rows")
	hud.settings.put(&"fxRows", 1)
	p.buffs.clear()
	p.slow_t = 0.0
	# someone talks, a panel asks, a banner and a drop
	Talk.open(s, p, &"wizard", ["Rats are pouring out of the big tunnel under the crossroads. Something down there is feeding them. Find it."], {})
	await _wait(0.4)
	var talk: Rect2 = hud.talk_panel.box()
	_check(talk.position.y >= top.left_bottom() and talk.end.x < hud.minimap.position.x, "a talk stands under your column, left of the minimap")
	await _shot("13_talk")
	Talk.close(s, p)
	hud.banner.show_words("Quest complete", "Kill 10 tunnel rats: turn it in at the Seeing Stone", UiTheme.FRESH)
	s.events.emit(&"loot", {"player": p.id, "id": &"gravemail", "n": 1, "full": false})
	hud._announce("Sunken Graveyard")
	await _wait(0.4)
	_check(top.you.new_loot, "new loot: the bag on your portrait")
	await _shot("14_banner_loot")
	var pressed := [0]
	top.portrait_pressed.connect(func() -> void: pressed[0] += 1)
	await _tap(top.portrait_rect().get_center() * hud.ui, 1)
	_check(pressed[0] == 1 and hud.windows.is_open(&"bags") and not top.you.new_loot, "your frame opens the bags, and the mark is gone")
	await _wait(0.2)
	await _shot("15_bags")
	hud.windows.close()
	s.mobs.erase(t)
	# faces of all the classes, in armour, side by side
	var strip := Image.create_empty(720, 4 * 100, false, Image.FORMAT_RGBA8)
	var n := 0
	for id in PlayerSwitch.ORDER:
		p = _be(id, 12)
		p.target_id = -1
		await _wait(0.5)
		_check(top.you.title == p.cls.display_name and (top.you.mp >= 0.0) == p.cls.has_mana, "%s: mana bar %s" % [id, "yes" if p.cls.has_mana else "no"])
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGBA8)
		@warning_ignore("integer_division")
		strip.blit_rect(im, Rect2i(8, 11, 176, 94), Vector2i(n % 4 * 180, n / 4 * 100))
		n += 1
	strip.save_png(out.path_join("16_classes.png"))
	SaveFile.new(FILE).erase()
	print("frames screen checks: %d failed" % fails)
	slice.keeper.state = null
	get_tree().quit(1 if fails else 0)
