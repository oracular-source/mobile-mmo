extends Node
## Films the small life for a GIF (not exported): stands him somewhere and saves every 6th frame, cut round a spot.
##   xvfb-run -a -s "-screen 0 720x1280x24" godot --path godot --fixed-fps 60 --rendering-driver opengl3 \
##       res://screen/tests/life_shots.tscn -- --out /tmp/life --scenes paddock,bats,bell
## Also prints the draw calls at each place, with the small life shown and hidden.

const FILE := "user://life_shots_save.json"
const EVERY := 6
const SCENES := {               # area, where he stands (map px), the middle of the picture from there, its size (game px), seconds
	"paddock": ["town1", Vector2(470, 268), Vector2(12, -86), Vector2(150, 110), 12.0],
	"stable": ["town1", Vector2(420, 330), Vector2(-14, -74), Vector2(150, 90), 8.0],
	"bell": ["graveyard", Vector2(376, 230), Vector2(0, -90), Vector2(110, 130), 9.0],
	"bats": ["crypt", Vector2(424, 396), Vector2(0, -22), Vector2(130, 110), 9.0],
	"graves": ["graveyard", Vector2(600, 262), Vector2(0, -50), Vector2(150, 130), 1.0],
	"deer": ["wolfwood", Vector2(1040, 400), Vector2(-90, 0), Vector2(150, 120), 1.0],
	"chapel": ["chapel", Vector2(330, 240), Vector2(-20, -50), Vector2(150, 120), 1.0],
	"den": ["boar_cave", Vector2(150, 130), Vector2(0, -20), Vector2(150, 120), 1.0],
}
var slice: Node


func _ready() -> void:
	_run.call_deferred()


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var out: String = args[args.find("--out") + 1]
	var want: PackedStringArray = args[args.find("--scenes") + 1].split(",") if args.has("--scenes") else PackedStringArray(SCENES.keys())
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await _frames(60)
	var s: GameState = slice.state
	slice.zoom.setup(get_viewport().get_visible_rect().size, 4)
	slice.get_node("HUD").visible = false
	slice.pops.visible = false
	for name: String in want:
		var q: Array = SCENES[name]
		var p := s.player(slice.me)
		p.lvl = 7
		if s.map.id != q[0]:
			slice.router._send(Intent.dev("goto:" + q[0]))
			await _frames(60)
		if name != "bats":
			s.mobs.clear()
		p.x = q[1].x
		p.y = q[1].y
		await _frames(30)
		if name == "bell":
			slice.fx.life.toll(2.1, 1.65, 4)
		var most := 0
		for i in int(q[4] * 60 / EVERY):
			p.hp = p.max_hp()
			await _frames(EVERY)
			await RenderingServer.frame_post_draw
			most = maxi(most, _calls())
			var im := get_viewport().get_texture().get_image()
			var size: Vector2 = q[3] * 4.0
			var c: Vector2 = (get_viewport().canvas_transform * (q[1] + q[2] + slice.world.origin)).round() - (size / 2.0).round()
			im.get_region(Rect2i(Vector2i(c), Vector2i(size))).save_png(out.path_join("%s_%03d.png" % [name, i]))
		var bare := 0
		var life: WorldLife = slice.fx.life
		var all := life.critters
		life.critters = [] as Array[Critter]
		for c in all:
			c.hide()
		for l in slice.fx._layers:
			l.visible = false
		for i in 30:
			await get_tree().process_frame
			bare = maxi(bare, _calls())
		life.critters = all
		for l in slice.fx._layers:
			l.visible = true
		print("%s: %d draw calls, %d without the small life and effects" % [name, most, bare])
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()


func _calls() -> int:
	return int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
