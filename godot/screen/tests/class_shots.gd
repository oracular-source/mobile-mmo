extends Node
## Every class through the real class switch: each one stands, swings its main attack and casts its other moves at a
## beetle in a few directions, filmed at zoom 5; plus the class picker, open. Saves contact sheets (not exported).
##   xvfb-run -s "-screen 0 720x1280x24" godot --path godot --rendering-driver opengl3 res://screen/tests/class_shots.tscn -- --out /tmp/cls
## Add --classes wizard,bard to film only some.

const FILE := "user://class_shots_save.json"
const CELL := 200
const COLS := 12

var slice: Node
var s: GameState
var out := "/tmp/cls"
var only: Array = []
var rows: Array[Image] = []
var labels: Array[String] = []


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	for i in a.size() - 1:
		if a[i] == "--out":
			out = a[i + 1]
		if a[i] == "--classes":
			only = a[i + 1].split(",")
	DirAccess.make_dir_recursive_absolute(out)
	_run.call_deferred()


func _run() -> void:
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await get_tree().create_timer(1.5).timeout
	s = slice.state
	# the picker, as the Dev menu opens it
	slice.hud.open_picker()
	await _frames(3)
	await _save_screen("picker.png")
	slice.hud.picker.visible = false
	slice.zoom.setup(get_viewport().get_visible_rect().size, 9)
	slice.get_node("HUD").visible = false
	slice.pops.visible = false
	for id in PlayerSwitch.ORDER:
		if not only.is_empty() and not only.has(String(id)):
			continue
		if not PlayerSwitch.has_class(id):
			continue
		PlayerSwitch.switch(slice, id)
		await _frames(8)
		var p: PlayerModel = s.player(slice.me)
		if p.cls.id != id:
			push_error("switch to %s failed" % id)
			continue
		p.lvl = 12
		p.rebuild_abilities()
		p.sync_bar()
		for fit in _fits(p):
			p.worn = {}
			for k: StringName in fit:
				p.worn[k] = {"id": fit[k], "n": 1, "lv": 5}
			Gear.refresh(p)
			await _film(p, "", Vector2.ZERO, "%s stand %s" % [id, fit.values()])
			var at := [Vector2(18, 0), Vector2(-13, 13), Vector2(0, -18)]
			var n := 0
			for ab: StringName in p.loadout:
				if ab == &"" or p.ability(ab) == null:
					continue
				await _film(p, ab, at[n % 3], "%s %s" % [id, ab])
				n += 1
	_sheet()
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()


## Bare, then the first weapon and off hand this class can show with a look on.
func _fits(p: PlayerModel) -> Array:
	var h := HeroSet.of(p.cls.id)
	var fit := {}
	for i: String in h.items:
		var sl: StringName = StringName(h.items[i].slot)
		if not fit.has(sl) and Bags.item(StringName(i)) and Gear.can_wear(p, StringName(i)):
			fit[sl] = StringName(i)
	return [{}, fit]


func _film(p: PlayerModel, ab: StringName, at: Vector2, label: String) -> void:
	s.mobs.clear()
	p.x = 420.0
	p.y = 560.0
	p.hp = p.max_hp()
	p.mp = p.max_mp()
	p.steer = Vector2.ZERO
	p.goal = Vector2.INF
	p.auto_attack = false
	p.target_id = -1
	p.lying = false
	if at != Vector2.ZERO:
		var sp := SpawnPoint.new()
		sp.type = &"beetle"
		sp.lv = Vector2i(9, 9)
		sp.x = p.x + at.x
		sp.y = p.y + at.y
		var m := s.spawn(sp)
		m.stun = 9.0
		p.target_id = m.id
	await get_tree().create_timer(0.15).timeout
	p.gcd = 0.0
	p.swing_t = 0.0
	p.cds.clear()
	var gap := 1.0 / 15.0
	if ab != &"":
		Cast.try_cast(s, p, p.ability(ab), Cast.Source.AUTO)
		if p.casting():
			gap = maxf(gap, (p.cast.a.cast_time + 0.6) / COLS)
	var row := Image.create_empty(CELL * COLS, CELL, false, Image.FORMAT_RGB8)
	var t0 := s.time
	for i in COLS:
		while s.time < t0 + gap * i:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		row.blit_rect(im, Rect2i(im.get_width() / 2 - CELL / 2, im.get_height() / 2 - CELL / 2 - 30, CELL, CELL), Vector2i(i * CELL, 0))
	rows.append(row)
	labels.append(label)


func _sheet() -> void:
	# one sheet per class, so each stays a readable size
	var by := {}
	for r in rows.size():
		var c := labels[r].get_slice(" ", 0)
		if not by.has(c):
			by[c] = []
		by[c].append(r)
	for c: String in by:
		var list: Array = by[c]
		var sheet := Image.create_empty(CELL * COLS, CELL * list.size(), false, Image.FORMAT_RGB8)
		for i in list.size():
			sheet.blit_rect(rows[list[i]], Rect2i(0, 0, CELL * COLS, CELL), Vector2i(0, i * CELL))
		sheet.save_png(out.path_join("class_%s.png" % c))
		print("wrote ", out.path_join("class_%s.png" % c), "  rows: ", ", ".join(list.map(func(r: int) -> String: return labels[r])))


func _save_screen(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(name))
	print("wrote ", out.path_join(name))


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame
