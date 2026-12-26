extends "res://screen/tests/step2_shots.gd"
## Plays the wizard's tour on the real slice up to the smith, then the bank: follows him, taps through the talk and touches
## whatever glows; saves pictures (not exported).
##   xvfb-run -a -s "-screen 0 720x1280x24" godot --path godot --rendering-driver opengl3 res://screen/tests/tour_shots.tscn -- --out /tmp/tour

const GIVE_UP_S := 150.0

var seen := {}


func _run() -> void:
	PlayerSwitch.tours = true
	_boot()
	await _wait(1.2)
	slice.hud.start.visible = false                  # a new save opens on the start screen, which holds the world still
	await _wait(0.5)
	await _shot("0_hello")
	var p: PlayerModel = slice.state.player(slice.me)
	var t0 := Time.get_ticks_msec()
	while Tutorial.on(p) and p.tut.n < 2 and Time.get_ticks_msec() - t0 < GIVE_UP_S * 1000.0:
		await _go_on(p)
	_check(p.tut.n == 2 and p.worn.get(&"ring", {}).get("e", 0) == 2, "touching only what glows puts the ring on and enchants it twice")
	p.tut.s = "stop"                                 # straight to the banker
	p.tut.n = 4
	var end: Array = TownData.tut().tour[4].way[-1]
	p.x = end[0] * 16.0
	p.y = end[1] * 16.0 + 16.0
	Talk.close(slice.state, p)
	while Tutorial.on(p) and Time.get_ticks_msec() - t0 < GIVE_UP_S * 1000.0:
		await _go_on(p)
	_check(p.tut.s == "done", "the bank opens, its Close glows, and the tour ends")
	await _shot("9_done")
	SaveFile.new(FILE).erase()
	print("tour screen checks: %d failed" % fails)
	slice.keeper.state = null
	get_tree().quit(1 if fails else 0)


func _go_on(p: PlayerModel) -> void:
	await _wait(0.25)
	var w := Folk.here(slice.state, &"wizard")
	var hint := Tutorial.hint(p)
	var glow: TourGlow = slice.hud.glow
	if hint != &"" and glow.visible:
		if not seen.has(hint):
			seen[hint] = true
			await _wait(0.3)
			await _shot("glow_" + String(hint).replace(":", "_"))
		if Talk.line(p).get("wait", false):
			_tap((glow.position + glow.size / 2.0) * slice.hud.ui)
			return
	if Talk.is_open(p) and Talk.hints_tap(p):
		slice.router._send(Intent.talk(&"next"))
	elif p.tut.s == "walk":
		var to := w.pos() if w else Vector2(408, 712)
		if slice.state.map.id == "crossroads" and to.distance_to(p.pos()) <= 24.0:
			to = Vector2(408, 720)                   # he waits just over the town line: step over it
		if to.distance_to(p.pos()) > 14.0:
			slice.router._send(Intent.move_to(to))
