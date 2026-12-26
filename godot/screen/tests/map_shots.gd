extends Node
## The minimap and the map, played with real touches (not exported). Own save file.
##   xvfb-run -s "-screen 0 720x1480x24" godot --path godot --rendering-driver opengl3 --resolution 720x1362 res://screen/tests/map_shots.tscn -- --out /tmp/map

const FILE := "user://map_shots_save.json"
var slice: Node
var out := "/tmp/map"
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
	await _wait(0.3)


func _on(c: Control, at := Vector2(0.5, 0.5)) -> Vector2:
	return c.get_global_transform_with_canvas() * (c.size * at)


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name + ".png"))


## Uncovers everything within r tiles of the middle of an area.
func _know(p: PlayerModel, id: String, r: float) -> void:
	var d := Places.of(id)
	var a := Explored.tiles(p, id)
	for i in a.size():
		if Vector2(i % int(d.w), i / int(d.w)).distance_to(Vector2(d.w, d.h) / 2.0) < r:
			a[i] = 255
	p.explored[id] = a


func _run() -> void:
	await _wait(1.5)
	var s: GameState = slice.state
	var p := s.player(slice.me)
	var hud: Control = slice.hud
	var mm: Minimap = hud.minimap
	var win: MapWindow = hud.map
	var view := win.view
	slice.router._send(Intent.dev("tour"))
	await _wait(1.0)
	await _shot("1_tour")
	_check(mm.visible and mm._marks.any(func(m: Dictionary) -> bool: return m.name == "The wizard"), "the tour marks the wizard")
	p.tut.s = "done"
	Talk.close(s, p)
	p.stone = {"orb": 1, "gift": 1, "seen": 1, "gem_tip": 1, "ten": 0}
	p.quest.seen = 1
	p.tour = TourModel.new()
	p.lvl = 5
	p.horse.own = 1
	Quests.changed(s, p)
	_know(p, "crossroads", 18.0)
	_know(p, "rat_tunnel", 40.0)
	_know(p, "graveyard", 14.0)
	_know(p, "wolfwood", 30.0)
	_know(p, "town1", 30.0)
	Travel.place(s, p, Vector2(30, 24) * 16.0)
	mm.refresh()
	slice.router._send(Intent.set_target(s.mobs[0].id))
	hud.banner.show_words("Quest complete", "Kill 10 tunnel rats: turn it in at the Seeing Stone", UiTheme.FRESH)
	await _wait(0.6)
	await _shot("2_minimap")
	# the minimap itself: drag, pinch, back to you
	var mid := _on(mm, Vector2(0.5, 0.4))
	await _touch(0, mid, true)
	await _slide(0, mid, mid + Vector2(-70, 40))
	await _touch(0, mid + Vector2(-70, 40), false)
	var off := mm._middle
	_check(off != Minimap.FOLLOW and off.x > p.x / 16.0 + 5.0 and off.y < p.y / 16.0 and not win.is_open() and not p.has_goal(), "one finger drags the minimap, and nothing else happens")
	await _wait(0.2)
	await _shot("2b_minimap_dragged")
	await _wait(5.0)
	_check(mm._middle == Minimap.FOLLOW, "left alone, it goes back to you")
	await _touch(0, mid - Vector2(30, 0), true)
	await _touch(1, mid + Vector2(30, 0), true)
	await _slide(1, mid + Vector2(30, 0), mid + Vector2(130, 0))
	_check(mm.zoom > 2.0 and mm._middle == Minimap.FOLLOW, "two fingers zoom it in (%.1fx), still on you" % mm.zoom)
	await _touch(1, mid + Vector2(130, 0), false)
	await _touch(0, mid - Vector2(30, 0), false)
	_check(not win.is_open(), "a pinch doesn't open the map")
	await _wait(0.2)
	await _shot("2c_minimap_close")
	await _touch(0, mid, true)
	await _slide(0, mid, mid + Vector2(-70, 40))
	await _touch(0, mid + Vector2(-70, 40), false)
	slice.router.walk_to(p.pos() + Vector2(0, 40))
	await _wait(1.2)
	_check(mm._middle == Minimap.FOLLOW and mm.zoom > 2.0, "walking brings it back, the zoom stays")
	await _touch(0, mid - Vector2(65, 0), true)
	await _touch(1, mid + Vector2(65, 0), true)
	await _slide(1, mid + Vector2(65, 0), mid + Vector2(-45, 0))
	await _touch(1, mid + Vector2(-45, 0), false)
	await _touch(0, mid - Vector2(65, 0), false)
	_check(mm.zoom < 1.0 and mm.zoom >= Minimap.ZOOM.x, "and out again (%.1fx)" % mm.zoom)
	await _wait(0.2)
	await _shot("2d_minimap_wide")
	mm._zoom_to(1.0)
	p.goal = Vector2.INF
	await _tap(_on(mm))
	_check(win.is_open() and p.window == &"map" and not p.has_goal(), "tapping the minimap opens the map, and you don't walk")
	_check(view.area == "crossroads", "on your own area")
	await _shot("3_map")
	var sink: Array = view.marks.filter(func(m: Dictionary) -> bool: return m.to == "rat_tunnel")
	await _tap(view.get_global_transform_with_canvas() * view._spot(sink[0]))
	_check(view.picked.get("to", "") == "rat_tunnel" and win._what.text == "Rat Tunnel", "tapping a mark says where it leads: %s, %s, %s" % [win._what.text, win._level.text, win._sub.text])
	await _shot("4_picked")
	var z0 := view.zoom
	await _tap(view.get_global_transform_with_canvas() * Vector2(view.size.x - 40, 40))
	await _wait(0.4)
	_check(view.zoom > z0, "+ zooms in")
	var c := _on(view, Vector2(0.4, 0.5))
	z0 = view.zoom
	await _touch(0, c - Vector2(60, 0), true)
	await _touch(1, c + Vector2(60, 0), true)
	var under := view._tile_at(view._between())
	await _slide(1, c + Vector2(60, 0), c + Vector2(180, 0))
	_check(view.zoom > z0 * 1.8 and view._tile_at(view._between()).distance_to(under) < 0.6, "two fingers zoom, and the ground stays under them")
	await _touch(1, c + Vector2(180, 0), false)
	await _touch(0, c - Vector2(60, 0), false)
	var m0 := view.middle
	await _touch(0, c, true)
	await _slide(0, c, c + Vector2(-120, 60))
	await _touch(0, c + Vector2(-120, 60), false)
	_check(view.middle.x > m0.x and view.middle.y <= m0.y, "one finger drags")
	await _wait(0.5)
	await _shot("5_zoomed")
	var tabs := win._tabs
	await _tap(tabs.get_global_transform_with_canvas() * (tabs._rects()[tabs._ids.find("rat_tunnel") + 1].get_center()))
	_check(view.area == "rat_tunnel" and win._sub.text.begins_with("You are not"), "a tab shows another area")
	view.zoom_to(1.0, view.size / 2.0)
	await _wait(0.3)
	await _shot("6_other_area")
	await _tap(tabs.get_global_transform_with_canvas() * (tabs._rects()[0].get_center() - Vector2(tabs._x, 0)))
	_check(view.area == "crossroads", "Here goes back to you")
	view.zoom_to(1.0, view.size / 2.0)
	await _tap(_on(win._size))
	_check(mm.pin_size == "M" and slice.keeper.data.settings.pins == "M", "the pin size changes on both maps and is kept")
	await _wait(0.3)
	await _shot("7_pins_m")
	slice.router._send(Intent.dev("goto:rat_tunnel"))
	await _wait(1.5)
	_check(win.is_open() and view.area == "rat_tunnel", "walk through a way out and the open map comes along")
	await _shot("8_tunnel")
	await _tap(Vector2(360, 200) * hud.ui)
	_check(not win.is_open() and not p.has_goal(), "a tap on the world closes it and doesn't walk")
	hud.set_pins("S")
	await _wait(0.3)
	await _shot("9_tunnel_minimap")
	slice.router._send(Intent.dev("goto:town1"))
	await _wait(1.5)
	Travel.place(s, p, Folk.here(s, &"bank").pos() + Vector2(0, 26))
	slice.router._send(Intent.tap_folk(&"smith"))
	Talk.open(s, p, &"wizard", ["Rats are pouring out of the big tunnel under the crossroads. Something down there is feeding them. Find it."], {})
	await _wait(0.4)
	_check(mm.visible and hud.talk_panel.box().end.x < mm.position.x, "a talk stands left of the minimap")
	await _shot("10_talk")
	hud.windows.open(&"stone")
	await _wait(0.4)
	_check(not mm.visible, "with a window open too, the minimap steps aside")
	await _shot("11_talk_window")
	hud.windows.close()
	Talk.close(s, p)
	await _wait(0.2)
	_check(mm.visible, "and comes back")
	slice.keeper.save_now()
	var q := SaveSchema.unpack(GameState.new(RulesTuning.load_default()), p.cls, SaveFile.new(FILE).read().characters.warrior)
	_check(q.explored.wolfwood == p.explored.wolfwood, "what you explored is in the save")
	SaveFile.new(FILE).erase()
	print("map screen checks: %d failed" % fails)
	slice.keeper.state = null
	get_tree().quit(1 if fails else 0)
