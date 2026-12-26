extends SceneTree
## Everyone who talks, by real taps, and the mumble's timing. godot --headless --path godot -s res://game/tests/talk_test.gd
## (The panel, the touches and the drawing: screen/tests/talk_shots.tscn, which also runs with --headless.)

const WHERE := {"town1": [&"smith", &"gems", &"bank", &"marrow", &"wizard", &"stable"], "crossroads": [&"fisher"], "graveyard": [&"digger"]}

var fails := 0


func ok(good: bool, what: String) -> void:
	print(("ok   " if good else "FAIL ") + what)
	fails += 0 if good else 1


func _initialize() -> void:
	var s := GameState.new(RulesTuning.load_default())
	var a := HostAuthority.new(s)
	var said: Array = []
	s.events.listen(func(k: StringName, d: Dictionary) -> void:
		if k == &"talk_line":
			said.append(d))
	s.enter_area("town1")
	var p := Progress.new_player(s, load("res://game/data/generated/classes/warrior.tres"), 9, s.map.start)
	p.stone.orb = 1                                  # the wizard's gift is had, so he chats
	p.stone.gift = 1
	for area: String in WHERE:
		if s.map.id != area:
			s.enter_area(area)
		for kind: StringName in WHERE[area]:
			var f := Folk.here(s, kind)
			said.clear()
			if f:
				p.x = f.x + 46.0                     # a few steps off: he walks up first
				p.y = f.y + 12.0
				p.hp = p.max_hp()
				a.submit(p.id, Intent.tap_folk(kind))
				for i in 30 * 8:
					a.step(GameState.TICK)
					if Talk.is_open(p):
						break
			ok(said.size() == 1 and said[0].kind == kind and said[0].text != "" and Folk.near(s, p, kind), "%s talks in %s" % [kind, area])
			a.submit(p.id, Intent.talk(&"next"))
			a.step(GameState.TICK)
			ok(not Talk.is_open(p), "... and a tap ends it")
	var board: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sounds/board.json"))
	var n := SoundTalk.notes(board.talk.voices.digger, board.talk.tune, 45)
	ok(n.size() == 5 and is_equal_approx(n[3].x, 0.115 * 3 + 0.07) and is_equal_approx(n[4].y, 0.84), "a 45-letter line: five syllables, a gap after the third, the last one low")
	ok(SoundTalk.notes(board.talk.voices.bank, board.talk.tune, 3).size() == 4 and SoundTalk.notes(board.talk.voices.bank, board.talk.tune, 200).size() == 7, "never under 4 or over 7")
	print("talk checks: %d failed" % fails)
	quit(fails)
