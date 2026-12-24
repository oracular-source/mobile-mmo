extends "res://screen/tests/step2_shots.gd"
## Calls Gnawbone at his bone pile with real touches, then hits Ironshell to see him pull into his shell; saves pictures
## (not exported).
##   xvfb-run -s "-screen 0 1080x2044x24" godot --path godot --rendering-driver opengl3 --resolution 720x1280 res://screen/tests/summon_shots.tscn -- --out /tmp/summon


func _run() -> void:
	_boot()
	await _wait(1.5)
	var s: GameState = slice.state
	var p := s.player(slice.me)
	p.lvl = 6
	p.hp = p.max_hp()
	slice.router._send(Intent.dev("goto:rat_tunnel"))
	await _wait(1.5)
	var ask: SummonPanel = slice.hud.summon
	_check(not ask.is_open() and ask.modulate.a == 1.0, "warmed up and out of sight")
	var g: MobModel = s.mobs.filter(func(o: MobModel) -> bool: return o.type == &"gnaw")[0]
	g.sp.mob = null
	g.sp.timer = 300.0
	s.mobs.clear()
	p.x = 568.0
	p.y = 505.0
	await _wait(0.8)
	_check(not ask.is_open(), "no paw: no question")
	await _shot("1_hint")
	Bags.give(s, p, &"severed_paw", 2, 1)
	_tap(_spot(Vector2(560, 480)))
	await _wait(0.4)
	_check(ask.is_open() and not p.has_goal(), "tapping the pile with a paw asks")
	await _shot("2_ask")
	_tap(ask._no.get_global_transform_with_canvas() * (ask._no.size / 2.0))
	await _wait(0.3)
	_check(not ask.is_open() and not p.has_goal() and g.sp.mob == null, "Not now closes it and nothing walks")
	_tap(_spot(Vector2(560, 480)))
	await _wait(0.3)
	p.y = 545.0
	await _wait(0.3)
	_check(not ask.is_open(), "walking off closes it")
	p.y = 505.0
	await _wait(0.3)
	_check(ask.is_open(), "coming back asks again")
	_tap(ask._yes.get_global_transform_with_canvas() * (ask._yes.size / 2.0))
	await _wait(0.35)
	_check(not ask.is_open() and g.sp.mob != null and Bags.count(p, &"severed_paw") == 1, "Summon calls him and uses one paw")
	await _shot("3_appears")
	await _wait(1.5)
	await _shot("4_fight")
	# Ironshell, from the side, from below and from above.
	slice.router._send(Intent.dev("goto:crossroads"))
	await _wait(1.2)
	var m: MobModel = s.mobs.filter(func(o: MobModel) -> bool: return o.type == &"ironshell")[0]
	s.mobs.assign([m])
	s.spawns.clear()
	p.lvl = 9
	for side: Array in [["side", Vector2(-26, 0)], ["front", Vector2(0, 26)], ["back", Vector2(0, -24)]]:
		m.hp = m.maxhp
		p.x = m.x + side[1].x
		p.y = m.y + side[1].y
		p.hp = 500.0
		await _wait(0.7)
		m.atk = 1.9
		Combat.hit_mob(s, m, 3.0, &"direct", "Strike", p)
		for i in 5:
			await _wait(0.12)
			await _shot("tuck_%s_%d" % [side[0], i])
	SaveFile.new(FILE).erase()
	print("summon screen checks: %d failed" % fails)
	slice.keeper.state = null
	get_tree().quit(1 if fails else 0)
