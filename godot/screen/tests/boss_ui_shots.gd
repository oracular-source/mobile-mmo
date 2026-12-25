extends Node
## Pictures of the Dev menu's Bosses list and of cast bars and words in a fight (not exported), at the window's size:
##   xvfb-run -s "-screen 0 1080x2044x24" godot --path godot --rendering-driver opengl3 --resolution 1080x2044 \
##       res://screen/tests/boss_ui_shots.tscn -- --out /tmp/bossui

const FILE := "user://boss_ui_save.json"
var slice: Node
var out := "/tmp/bossui"


func _ready() -> void:
	_run.call_deferred()


func _wait(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s_%s.png" % [out, name])


func _tap(at: Vector2) -> void:
	for down in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = at
		e.pressed = down
		Input.parse_input_event(e)
		await _wait(2)


func _mid(c: Control) -> Vector2:
	return c.get_global_transform_with_canvas() * (c.size / 2.0)


func _run() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[1] if a.size() > 1 else out
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await _wait(40)
	var hud: Control = slice.hud
	await _tap(_mid(hud._dev._toggle))
	await _shot("dev")
	await _tap(_mid(hud._dev._list[4]))
	print("list open: ", hud.bosses.visible)
	await _shot("list")
	await _tap(Vector2(20, 20))
	print("closed by a tap outside: ", not hud.bosses.visible)
	hud.bosses.open()
	var to_screen: Transform2D = hud.bosses._list.get_global_transform_with_canvas()
	await _tap(to_screen * Vector2(100, (BossPicker.ROW.y + BossPicker.GAP) * 1 + 40))     # the Skeleton King
	await _wait(60)
	var s: GameState = slice.state
	print("in the crypt: ", s.map.id == "crypt")
	var p := s.player(slice.me)
	var m: MobModel = s.mobs.filter(func(o: MobModel) -> bool: return o.type == &"boss1")[0]
	s.mobs.assign([m])
	Combat.engage(s, m, p)
	for i in 400:
		p.hp = p.max_hp()
		await _wait(1)
		if m.boss.cast.get("t", 0.0) > 0.9:
			break
	await _shot("cast")
	m.stun = 1.0
	await _wait(8)
	await _shot("broken")
	p.y += 260.0                                   # off the bottom: the bar stays at the edge
	m.boss.bolt = 0.0
	m.x = p.x
	m.y = p.y - 230.0
	for i in 200:
		await _wait(1)
		if m.boss.cast.get("t", 0.0) > 0.5:
			break
	await _shot("edge")
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()
