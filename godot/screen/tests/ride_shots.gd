extends Node
## Your horse through the real slice and the real router: every class's 8 views, the poof, the stable window, the paddock.
##   xvfb-run -s "-screen 0 720x1280x24" godot --path godot --rendering-driver opengl3 res://screen/tests/ride_shots.tscn -- --out /tmp/ride
## Add --classes warrior,wizard to choose who rides (default those two; "all" = every class).

const FILE := "user://ride_shots_save.json"
const CELL := 260

var slice: Node
var s: GameState
var out := "/tmp/ride"
var who: Array = ["warrior", "wizard"]


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	for i in a.size() - 1:
		if a[i] == "--out":
			out = a[i + 1]
		if a[i] == "--classes":
			who = PlayerSwitch.ORDER.map(func(c: StringName) -> String: return String(c)) if a[i + 1] == "all" else Array(a[i + 1].split(","))
	DirAccess.make_dir_recursive_absolute(out)
	_run.call_deferred()


func _run() -> void:
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await get_tree().create_timer(1.5).timeout
	s = slice.state
	await _stable()
	var rows: Array[Image] = []
	for id: String in who:
		PlayerSwitch.switch(slice, StringName(id))
		await _frames(8)
		for fit in _fits():
			rows.append_array(await _views(fit))
	_sheet(rows, "views.png")
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()


func me() -> PlayerModel:
	return s.player(slice.me)


## Buying one with real presses, and the paddock behind it.
func _stable() -> void:
	var p := me()
	if s.map.id != "town1":
		s.travel = {"player": p.id, "to": "town1", "at": ""}
	await get_tree().create_timer(1.5).timeout
	p = me()
	p.lvl = 12
	p.copper = 6200
	var f := Folk.here(s, &"stable")
	Travel.place(s, p, f.pos() + Vector2(-14, 8))
	slice.router._send(Intent.tap_folk(&"stable"))
	await get_tree().create_timer(0.6).timeout
	await _screen("stable_before.png")
	p.copper = 7400
	p.loot_mem.first[&"malrec"] = 1
	await _frames(3)
	await _screen("stable_ready.png")
	await _tap(slice.hud.stable._buy)
	await get_tree().create_timer(0.05).timeout
	await _screen("poof.png")
	await get_tree().create_timer(0.8).timeout
	await _tap(slice.hud.stable._coats[2])
	await get_tree().create_timer(0.8).timeout
	await _screen("stable_after.png")
	slice.hud.stable.close()
	Travel.place(s, p, Vector2(470, 190))
	await get_tree().create_timer(3.4).timeout
	await _screen("paddock.png")
	var bar: ActionBar = slice.hud.bar
	bar._press(0, bar.spot(&"mount").get_center())
	var film: Array[Image] = []
	for i in 10:
		film.append(await _cut())
		await _frames(2)
	_sheet([_row(film)], "poof_film.png")
	Travel.place(s, p, Vector2(280, 190))
	await get_tree().create_timer(2.0).timeout
	await _screen("town.png")


func _fits() -> Array:
	var h := HeroSet.of(me().cls.id)
	var fit := {}
	for i: String in h.items:
		var sl: StringName = StringName(h.items[i].slot)
		if not fit.has(sl) and Bags.item(StringName(i)) and Gear.can_wear(me(), StringName(i)):
			fit[sl] = StringName(i)
	return [{}, fit]


## Standing and trotting each way, in what `fit` puts on.
func _views(fit: Dictionary) -> Array[Image]:
	var p := me()
	if s.map.id != "crossroads":
		s.travel = {"player": p.id, "to": "crossroads", "at": ""}
		await get_tree().create_timer(1.2).timeout
		p = me()
	p.lvl = 12
	p.worn = {}
	for k: StringName in fit:
		p.worn[k] = {"id": fit[k], "n": 1, "lv": 5}
	Gear.refresh(p)
	if not p.horse.own:
		slice.router._send(Intent.dev("horse"))
	elif not p.riding:
		slice.router._send(Intent.mount())
	slice.zoom.setup(get_viewport().get_visible_rect().size, 7)
	slice.get_node("HUD").visible = false
	slice.pops.visible = false
	s.mobs.clear()
	var trot: Array[Image] = []
	var still: Array[Image] = []
	for i in 8:
		Travel.place(s, p, Vector2(420, 560) - Vector2.from_angle(i * PI / 4.0) * 12.0)
		await get_tree().create_timer(1.7).timeout
		slice.router._send(Intent.steer(Vector2.from_angle(i * PI / 4.0)))
		await get_tree().create_timer(0.25).timeout
		trot.append(await _cut())
		slice.router._send(Intent.stop())
		await _frames(4)
		still.append(await _cut())
	return [_row(trot), _row(still)]


func _cut() -> Image:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	return im.get_region(Rect2i(im.get_width() / 2 - CELL / 2, im.get_height() / 2 - CELL / 2 - 60, CELL, CELL))


func _row(list: Array[Image]) -> Image:
	var row := Image.create_empty(CELL * list.size(), CELL, false, Image.FORMAT_RGB8)
	for i in list.size():
		row.blit_rect(list[i], Rect2i(0, 0, CELL, CELL), Vector2i(i * CELL, 0))
	return row


func _sheet(rows: Array[Image], name: String) -> void:
	var sheet := Image.create_empty(rows[0].get_width(), CELL * rows.size(), false, Image.FORMAT_RGB8)
	for i in rows.size():
		sheet.blit_rect(rows[i], Rect2i(Vector2i.ZERO, rows[i].get_size()), Vector2i(0, i * CELL))
	sheet.save_png(out.path_join(name))
	print("wrote ", out.path_join(name))


## A finger on the middle of a button.
func _tap(c: Control) -> void:
	for down: bool in [true, false]:
		var e := InputEventScreenTouch.new()
		e.index = 0
		e.position = c.get_global_transform_with_canvas() * (c.size / 2.0)
		e.pressed = down
		Input.parse_input_event(e)
		await _frames(1)


func _screen(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name))
	print("wrote ", out.path_join(name))


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame
