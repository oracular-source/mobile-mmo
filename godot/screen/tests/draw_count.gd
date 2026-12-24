extends Node
## Draw calls at the crossroads campfire and in a 6-monster fight, with the effects shown and hidden (not exported).
##   xvfb-run -s "-screen 0 720x1280x24" godot --path godot --rendering-driver opengl3 res://screen/tests/draw_count.tscn

const FILE := "user://draw_count_save.json"
var slice: Node
var only := ""


func _ready() -> void:
	_run.call_deferred()


func _frames(n: int, hide_fx: bool) -> int:
	var most := 0
	for i in n:
		if hide_fx:
			_hide(slice.world)
		await get_tree().process_frame
		most = maxi(most, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
	return most


func _hide(n: Node) -> void:
	for c in n.get_children():
		if c is SortBit and only != "layers" or (c is FxHome.Layer or c is DarkLights) and only != "bits":
			c.visible = false
		_hide(c)


func _run() -> void:
	SaveFile.new(FILE).erase()
	slice = load("res://screen/slice.tscn").instantiate()
	slice.keeper = SaveKeeper.new(SaveFile.new(FILE))
	add_child(slice)
	await _frames(60, false)
	var s: GameState = slice.state
	var p := s.player(slice.me)
	p.lvl = 12
	p.rebuild_abilities()
	p.sync_bar()
	p.x = 328.0
	p.y = 425.0
	await _frames(30, false)
	print("campfire: %d with effects, %d without" % [await _frames(120, false), await _frames(120, true)])
	s.mobs.clear()
	p.x = 420.0
	p.y = 560.0
	for i in 6:
		var sp := SpawnPoint.new()
		sp.type = &"beetle"
		sp.lv = Vector2i(3, 3)
		sp.x = p.x + cos(i * TAU / 6.0) * 20.0
		sp.y = p.y + sin(i * TAU / 6.0) * 14.0
		var m := s.spawn(sp)
		m.maxhp = 99999.0
		m.hp = m.maxhp
		Combat.engage(s, m, p)
	p.target_id = s.mobs[0].id
	p.auto_attack = true
	p.hp = 99999.0
	var with := 0
	for k in 8:
		p.hp = 99999.0
		p.gcd = 0.0
		for id: StringName in [&"cleave", &"bash", &"ham", &"stance", &"throw"]:
			p.cds.erase(id)
		Cast.try_cast(s, p, p.ability([&"cleave", &"bash", &"ham", &"stance"][k % 4]), Cast.Source.AUTO)
		with = maxi(with, await _frames(30, false))
	var without := 0
	for k in 8:
		p.hp = 99999.0
		p.gcd = 0.0
		p.cds.clear()
		Cast.try_cast(s, p, p.ability([&"cleave", &"bash", &"ham", &"stance"][k % 4]), Cast.Source.AUTO)
		without = maxi(without, await _frames(30, true))
	for what in ["layers", "bits"]:
		only = what
		var n := 0
		for k in 4:
			p.gcd = 0.0
			p.cds.clear()
			Cast.try_cast(s, p, p.ability([&"cleave", &"bash", &"ham", &"stance"][k % 4]), Cast.Source.AUTO)
			n = maxi(n, await _frames(30, true))
		print("  without only the %s: %d" % [what, n])
	only = ""
	print("6-monster fight: %d with effects, %d without" % [with, without])
	SaveFile.new(FILE).erase()
	slice.keeper.state = null
	get_tree().quit()
