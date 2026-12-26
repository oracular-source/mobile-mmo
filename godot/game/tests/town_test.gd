extends SceneTree
## Townsfolk, talking and what a save keeps of town life. godot --headless --path godot -s res://game/tests/town_test.gd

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
	var war: ClassDef = load("res://game/data/generated/classes/warrior.tres")
	var p := Progress.new_player(s, war, 5, s.map.start)
	ok(s.folk.size() == 6, "six people live in Town 1")
	a.submit(p.id, Intent.tap_folk(&"bank"))
	for i in 30 * 25:
		a.step(GameState.TICK)
		if Talk.is_open(p):
			break
	ok(Talk.is_open(p) and p.window == &"bank" and said.size() == 1 and said[0].kind == &"bank", "tapping the banker walks up, opens the bank, he talks")
	a.submit(p.id, Intent.window(&""))
	a.step(GameState.TICK)
	ok(not Talk.is_open(p), "closing the bank ends his talk")
	var got: Array = []
	Talk.open(s, p, &"wizard", ["one", {"text": "two", "wait": true}, {"text": "three", "auto": 0.5}, "four"],
		{"buttons": ["Yes", "No"], "then": func(_s: GameState, _p: PlayerModel, done: bool, pick: int) -> void: got.append([done, pick])})
	for w: StringName in [&"next", &"next", &"next"]:
		a.submit(p.id, Intent.talk(w))
	a.step(GameState.TICK)
	ok(p.talk.i == 1, "a waiting line ignores taps")
	Talk.next(s, p)
	for i in 20:
		a.step(GameState.TICK)
	ok(p.talk.i == 3 and Talk.buttons(p).size() == 2, "a timed line goes on by itself")
	a.submit(p.id, Intent.talk(&"pick", 1))
	a.step(GameState.TICK)
	ok(got == [[true, 1]], "a button answers, once")
	Talk.open(s, p, Folk.here(s, &"bank"), ["hello"])
	p.x += 200.0
	a.step(GameState.TICK)
	ok(not Talk.is_open(p), "walking off ends a talk")
	var wiz := Folk.here(s, &"wizard")
	var there: Array = []
	Folk.walk(wiz, [wiz.pos() + Vector2(40, 0), wiz.pos() + Vector2(40, 40)], 0.0, func(_s: GameState) -> void: there.append(1))
	for i in 30 * 3:
		a.step(GameState.TICK)
	ok(there.size() == 1 and wiz.view == &"s" and not wiz.walking(), "the wizard walks round a corner and arrives")
	p.bags[0] = {"id": &"cap", "n": 1, "lv": 4, "e": 2}
	p.quest.step = 3
	p.stone.orb = 1
	p.horse.coat = "grey"
	p.keep[&"cap"] = 1
	p.dust = 12
	var q := SaveSchema.unpack(GameState.new(s.tuning), war, JSON.parse_string(JSON.stringify(SaveSchema.pack(s, p))))
	ok(q.bags[0] == p.bags[0] and q.quest == p.quest and q.stone == p.stone and q.horse == p.horse and q.keep == p.keep and q.dust == 12 and q.tut == p.tut, "enchants, quest, stone, horse, stars and dust come back")
	p.bank[3] = p.bags[0]
	ok(SaveSchema.unpack_bank(JSON.parse_string(JSON.stringify(SaveSchema.pack_bank(p.bank)))) == p.bank, "so does the bank")
	print("town checks: %d failed" % fails)
	quit(fails)
