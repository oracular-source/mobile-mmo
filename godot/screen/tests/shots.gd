extends Node
## Screenshot driver for the slice (not part of the game): runs slice.tscn in a real window, plays it through the input
## router only (walk, pick a rat, Bash), saves pictures of walking, a rat fight with numbers, and a level-up.
## The one cheat: XP is set just short of level 2 at the start, so the first kill levels up.
##   xvfb-run -s "-screen 0 720x1280x24" godot --path godot res://screen/tests/shots.tscn -- --out /home/claude/shots

var slice: Node
var out := "/tmp/shots"
var step := 0
var t := 0.0
var rat: MobModel
var hits := 0
var level_t := -1.0
var hit_t := -1.0
var bashed := false


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() >= 2 and a[0] == "--out":
		out = a[1]
	DirAccess.make_dir_recursive_absolute(out)
	slice = load("res://screen/slice.tscn").instantiate()
	add_child(slice)
	var s: GameState = slice.state
	var p := s.player(slice.me)
	p.xp = s.tuning.need(1) - 1
	s.events.listen(func(kind: StringName, d: Dictionary) -> void:
		if kind == &"hit" and d.player == p.id:
			hits += 1
			hit_t = t
		elif kind == &"level_up":
			level_t = t)


func _process(delta: float) -> void:
	t += delta
	var s: GameState = slice.state
	var p := s.player(slice.me)
	match step:
		0:
			if t > 1.0:
				rat = _nearest_rat(s, p)
				# Walk toward the rat, stopping a little short of it.
				var to := rat.pos() + (p.pos() - rat.pos()).normalized() * 30.0
				slice.router.walk_to(to)
				step = 1
		1:
			if t > 2.2:
				_shot("1_walking")
				step = 2
		2:
			if not p.has_goal() or t > 12.0:
				slice.router.pick(rat)
				step = 3
		3:
			if p.dist_to(rat) > 14.0 and not rat.dead:
				slice.router.walk_to(rat.pos() + (p.pos() - rat.pos()).normalized() * 12.0)
			elif not bashed:
				slice.router.cast_slot(1)          # Shield Bash, once
				bashed = true
			if hits >= 2 and t - hit_t > 0.25 and t - hit_t < 0.4:
				_shot("2_fight_rat")
				step = 4
		4:
			if level_t > 0.0 and t - level_t > 0.35:
				_shot("3_level_up")
				step = 5
		5:
			if t - level_t > 1.5:
				_shot("4_after")
				get_tree().quit()
	if t > 90.0:
		_shot("timeout")
		get_tree().quit()


func _nearest_rat(s: GameState, p: PlayerModel) -> MobModel:
	var best: MobModel = null
	for m in s.mobs:
		if m.type == &"rat" and not m.dead and (best == null or p.dist_to(m) < p.dist_to(best)):
			best = m
	return best


func _shot(name: String) -> void:
	var img := get_viewport().get_texture().get_image()
	img.save_png(out.path_join(name + ".png"))
	print("shot ", name, " at t=", snappedf(t, 0.01))
