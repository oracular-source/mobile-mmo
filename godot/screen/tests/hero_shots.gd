extends Node
## Plays the Warrior's moves on the real slice at zoom 5, bare and in three outfits, and saves one contact sheet (not
## exported). A row per move, a picture every 1/15 s, cut round him.
##   xvfb-run -s "-screen 0 720x1280x24" godot --path godot --rendering-driver opengl3 res://screen/tests/hero_shots.tscn -- --out /tmp/hero

const FILE := "user://hero_shots_save.json"
const CELL := 300
const COLS := 10
const FITS := [
	{},
	{&"weapon": &"rsword", &"offhand": &"ishield"},
	{&"weapon": &"gwblade", &"offhand": &"kite", &"chest": &"gravemail", &"head": &"gwhelm", &"legs": &"barrowgreaves"},
]

var slice: Node
var s: GameState
var p: PlayerModel
var out := "/tmp/hero"
var rows: Array[Image] = []


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() >= 2:
		out = a[1]
	DirAccess.make_dir_recursive_absolute(out)
	_run.call_deferred()


func _run() -> void:
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await get_tree().create_timer(1.5).timeout
	s = slice.state
	p = s.player(slice.me)
	slice.zoom.setup(get_viewport().get_visible_rect().size, 9)
	slice.get_node("HUD").visible = false
	slice.pops.visible = false
	p.lvl = 9
	p.rebuild_abilities()
	p.sync_bar()
	for i in FITS.size():
		p.worn = {}
		for k: StringName in FITS[i]:
			p.worn[k] = {"id": FITS[i][k], "n": 1, "lv": 5}
		Gear.refresh(p)
		await _move("strike", Vector2(18, 0))
		await _move("strike", Vector2(-13, 13))
		await _move("bash", Vector2(0, 18))
		await _move("cleave", Vector2(18, 0))
		await _move("ham", Vector2(13, -13))
		await _move("throw", Vector2(40, 0))
		await _move("strike", Vector2(0, -18), Vector2(-1, 0))     # swinging while he walks off
		await _move("bandage", Vector2.ZERO)
		s.mobs.clear()
		p.sit = true
		await _film(2)
		p.sit = false
		Combat.player_die(s, p, null)
		await _film(COLS)
		p.dead = false
		p.hp = p.max_hp()
		p.set_pose(&"idle", s.time)
	var sheet := Image.create_empty(CELL * COLS, CELL * rows.size(), false, Image.FORMAT_RGB8)
	for r in rows.size():
		sheet.blit_rect(rows[r], Rect2i(Vector2i.ZERO, rows[r].get_size()), Vector2i(0, r * CELL))
	sheet.save_png(out.path_join("hero.png"))
	print("wrote ", out.path_join("hero.png"))
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()


## One ability against a rat standing at `at` from him, on the open ground by the crossroads.
func _move(id: StringName, at: Vector2, walk := Vector2.ZERO) -> void:
	s.mobs.clear()
	p.x = 420.0
	p.y = 560.0
	p.hp = p.max_hp() * 0.5
	p.steer = Vector2.ZERO
	p.goal = Vector2.INF
	p.auto_attack = false
	p.target_id = -1
	if at != Vector2.ZERO:
		var sp := SpawnPoint.new()
		sp.type = &"beetle"
		sp.lv = Vector2i(9, 9)
		sp.x = p.x + at.x
		sp.y = p.y + at.y
		var m := s.spawn(sp)
		m.stun = 9.0
		p.target_id = m.id
	await get_tree().create_timer(0.2).timeout
	p.gcd = 0.0
	p.swing_t = 0.0
	p.cds.clear()
	Cast.try_cast(s, p, p.ability(id), Cast.Source.AUTO)
	await _film(COLS, walk, 0.22 if id == &"bandage" else 1.0 / 15.0)


func _film(n: int, walk := Vector2.ZERO, gap := 1.0 / 15.0) -> void:
	var row := Image.create_empty(CELL * COLS, CELL, false, Image.FORMAT_RGB8)
	var t0 := s.time
	for i in n:
		while s.time < t0 + gap * i:
			p.steer = walk
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		row.blit_rect(im, Rect2i(im.get_width() / 2 - CELL / 2, im.get_height() / 2 - CELL / 2 - 40, CELL, CELL), Vector2i(i * CELL, 0))
	p.steer = Vector2.ZERO
	rows.append(row)
