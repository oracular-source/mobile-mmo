extends Node
## Pictures of chosen spots in the real build, monsters cleared: to look at changed props. Not part of the game.
##   xvfb-run -s "-screen 0 1280x960x24" godot --path godot --rendering-driver opengl3 --resolution 1280x960 \
##       res://screen/tests/spot_shots.tscn -- --out /tmp/spots graveyard,16,12 chapel,20,30     (area, tile x, tile y)

var slice: Node
var out := "/tmp/spots"
var spots: Array[PackedStringArray] = []
var i := -1
var wait := 0


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var k := 0
	while k < a.size():
		if a[k] == "--out":
			out = a[k + 1]
			k += 1
		else:
			spots.append(a[k].split(","))
		k += 1
	DirAccess.make_dir_recursive_absolute(out)
	slice = load("res://screen/slice.tscn").instantiate()
	add_child(slice)


func _process(_d: float) -> void:
	wait -= 1
	if wait > 0:
		return
	if i >= 0:
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, "_".join(spots[i])])
		print("shot ", spots[i])
	i += 1
	if i >= spots.size():
		get_tree().quit()
		return
	var s: GameState = slice.state
	var p := s.player(slice.me)
	if i == 0 or spots[i - 1][0] != spots[i][0]:
		Travel.go(s, p, spots[i][0])
	Travel.place(s, p, Vector2(float(spots[i][1]) * 16 + 8, float(spots[i][2]) * 16 + 8))
	s.mobs.clear()
	s.spawns.clear()
	p.hp = 1e6
	wait = 45
