extends Node
## One picture of every Zone 1 area from where the web exporter took its phone screenshot (assets/<area>/shot_game.png),
## monsters cleared as there, to put side by side. Not part of the game.
##   xvfb-run -s "-screen 0 1170x2532x24" godot --path godot --rendering-driver opengl3 --resolution 1170x2532 \
##       res://screen/tests/area_shots.tscn -- --out /tmp/areashots

const AREAS := ["crossroads", "rat_tunnel", "graveyard", "crypt", "wolfwood", "boar_cave", "chapel", "town1", "dungeon1", "dungeon1_f2"]
var slice: Node
var out := "/tmp/areashots"
var i := -1
var wait := 0


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() >= 2 and a[0] == "--out":
		out = a[1]
	DirAccess.make_dir_recursive_absolute(out)
	slice = load("res://screen/slice.tscn").instantiate()
	add_child(slice)


func _process(_d: float) -> void:
	wait -= 1
	if wait > 0:
		return
	if i >= 0:
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, AREAS[i]])
		print("shot ", AREAS[i])
	i += 1
	if i >= AREAS.size():
		get_tree().quit()
		return
	var s: GameState = slice.state
	var p := s.player(slice.me)
	var id: String = AREAS[i]
	Travel.go(s, p, id)
	var cam: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/%s/meta.json" % id)).game_camera_at_shot
	Travel.place(s, p, Vector2(cam.px, cam.py))
	s.mobs.clear()
	s.spawns.clear()
	p.hp = 1e6
	wait = 40
