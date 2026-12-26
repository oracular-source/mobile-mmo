extends SceneTree
## The wizard's tour, played by a bot with real intents: the whole of it, "I know", closing the game mid-way, wandering off,
## taps on others, losing the ring, dying, another class. godot --headless --path godot -s res://game/tests/tour_test.gd

const FILE := "user://tour_test.json"

var fails := 0
var s: GameState
var a: HostAuthority
var keeper: SaveKeeper
var p: PlayerModel
var said: Array[String] = []         # every line, "kind: text"
var gifts: Array[StringName] = []
var shut: Array[StringName] = []     # windows he closed
var beat := 0


func ok(good: bool, what: String) -> void:
	print(("ok   " if good else "FAIL ") + what)
	fails += 0 if good else 1


## A class's character on this "phone", as slice.gd starts one: fresh, or from the save.
func play(cls: StringName) -> void:
	if p:
		keeper.save_now()
	s = GameState.new(RulesTuning.load_default())
	a = HostAuthority.new(s)
	a.dev = true
	keeper = SaveKeeper.new(SaveFile.new(FILE))
	var id := PlayerSwitch.load_player(s, keeper, cls)
	keeper.follow(s, id)
	p = s.player(id)
	said.clear()
	gifts.clear()
	shut.clear()
	s.events.listen(func(k: StringName, d: Dictionary) -> void:
		if k == &"talk_line":
			said.append("%s: %s" % [d.kind, d.text])
		elif k == &"tut_gift":
			gifts.append(d.what)
		elif k == &"close_window":
			shut.append(d.window))


func him() -> FolkModel:
	return Folk.here(s, &"wizard")


## One tick of a player who follows him, taps through the talk and taps whatever glows.
func bot(follow := true) -> void:
	beat += 1
	if beat % 8 == 0:
		if follow and him() and p.tut.s == "walk":
			if him().pos().distance_to(p.pos()) > 24.0:
				a.submit(p.id, Intent.move_to(him().pos()))
		elif follow and s.map.id == "crossroads" and p.tut.s == "walk":
			a.submit(p.id, Intent.move_to(Vector2(408, 712)))
		_tap(Tutorial.hint(p))
	a.step(GameState.TICK)


func _tap(what: StringName) -> void:
	var l := Talk.line(p)
	if l.is_empty() or not (l.wait if l.has("wait") else false):
		if not Talk.buttons(p).is_empty():
			return
		if not l.is_empty() and not l.has("auto") and not p.talk.has("auto"):
			a.submit(p.id, Intent.talk(&"next"))
		return
	match what:
		&"portrait":
			a.submit(p.id, Intent.window(&"bags"))
		&"wear":
			a.submit(p.id, Intent.wear(p.bags.find_custom(func(b: Dictionary) -> bool: return b.get("id", &"") == p.window_pick)))
			a.submit(p.id, Intent.window(&"bags", &"ring"))
		&"worn:ring":
			a.submit(p.id, Intent.window(&"bags", &"ring"))
		&"enchant":
			a.submit(p.id, Intent.service(&"enchant", -1, &"ring"))
		&"close":
			a.submit(p.id, Intent.window(&""))
		_:
			if String(what).begins_with("bag:"):
				a.submit(p.id, Intent.window(&"bags", StringName(String(what).trim_prefix("bag:"))))


## Plays until `there`, or gives up after `secs`.
func until(there: Callable, secs := 60.0, follow := true) -> bool:
	for i in int(secs * 30):
		if there.call():
			return true
		bot(follow)
	return there.call()


func at(step: String, n := 0) -> Callable:
	return func() -> bool: return p.tut.s == step and p.tut.n == n


func _initialize() -> void:
	SaveFile.new(FILE).erase()
	_whole()
	_losing_things()
	_resuming()
	_skip()
	_dev()
	SaveFile.new(FILE).erase()
	print("tour checks: %d failed" % fails)
	quit(fails)


func _whole() -> void:
	play(&"warrior")
	ok(p.tut.s == "hi" and him().visiting and him().pos().distance_to(p.pos()) < 30.0 and Tutorial.goal(p) == "", "a new character starts beside him at the campfire")
	ok(Tutorial.mark(s, p) == {"area": "crossroads", "x": 23, "y": 27}, "the map knows where he is")
	until(at("stone"))
	ok(p.stone.orb == 1 and gifts == [&"stone"] and Tutorial.goal(p) == "Talk to the wizard" and not said.has("wizard: " + str(TownData.tut().ask)), "a first character isn't asked; he hands over the stone")
	until(at("walk"))
	until(func() -> bool: return him() and him().hold, 20.0, false)
	ok(him().hold and Tutorial.goal(p) == "Follow the wizard", "he stops when you lag")
	until(func() -> bool: return not him().hold, 10.0)
	ok(not him().hold, "and sets off again once you're close")
	until(func() -> bool: return s.map.id == "town1")
	a.step(GameState.TICK)
	ok(p.tut.s == "walk" and absf(him().y - 2.4 * 16.0) < 3.0 and s.folk.filter(func(f: FolkModel) -> bool: return f.kind == &"wizard").size() == 1, "over the border he is just inside the gate, once")
	ok(said.has("wizard: " + str(TownData.tut().walk[0].text)), "he talked on the way")
	for n in 5:
		ok(until(at("stop", n)), "stop %d: %s" % [n, TownData.tut().tour[n].goal])
		until(func() -> bool: return Talk.is_open(p), 5.0)
		if n == 0:
			a.submit(p.id, Intent.tap_folk(&"bank"))
		if n == 1:
			ok(Tutorial.free_enchant(p), "his two enchants are free")
		if n == 4:
			ok(until(func() -> bool: return p.window == &"bank") and Tutorial.at_bank(p) and Tutorial.hint(p) in [&"close", &""], "the bank opens for a look")
		until(func() -> bool: return p.tut.s != "stop")
	ok(p.tut.s == "done" and p.worn.ring.id == &"tring_str" and p.worn.ring.e == 2 and p.stone.gift == 1 and Bags.count(p, &"orb1") == 0, "done: the ring worn at +2, both orbs used")
	ok(gifts == [&"stone", &"bag_mark", &"ring", &"orbs"] and shut == [&"bags"], "each thing handed over once, the bags closed for you")
	ok(said.has("gems: Now tap Enchant."), "right after putting it on he only says to tap Enchant")
	ok(said.all(func(l: String) -> bool: return said.count(l) == 1), "nobody says a thing twice")
	until(func() -> bool: return not him().walking())
	ok(him().pos().distance_to(Vector2(17.6, 6.4) * 16.0) < 1.0 and Tutorial.mark(s, p).is_empty() and not Tutorial.on(p), "he goes back to his orb")


func _losing_things() -> void:
	play(&"wizard")
	until(func() -> bool: return not Talk.buttons(p).is_empty())
	ok(p.tut.s == "ask" and Talk.buttons(p) == ["I know", "Show me"], "a second character is asked")
	a.submit(p.id, Intent.talk(&"pick", 1))
	until(at("walk"))
	ok(p.tut.s == "walk", "Show me: the tour")
	# Wandering off, a wolf's distance the wrong way: called back, once.
	p.y -= 260.0
	for i in 30 * 14:
		a.step(GameState.TICK)
	ok(said.count("wizard: " + str(TownData.tut().lost)) == 1 and p.tut.called.has("out"), "wander off and he calls you back, once")
	var m: MobModel = s.mobs[0]
	m.x = p.x + 6.0
	m.y = p.y
	m.lv = 5
	m.calm = 0.0
	for i in 30 * 6:
		a.step(GameState.TICK)
	ok(not Combat.in_combat(s, p), "nothing picks a fight meanwhile")
	Tutorial.stone_tapped(s, p)
	ok(Talk.is_open(p), "the stone asks him again")
	Combat.player_die(s, p, null)
	a.step(GameState.TICK)
	a.submit(p.id, Intent.respawn())
	a.step(GameState.TICK)
	ok(not p.dead and p.tut.s == "walk", "dying keeps the step")
	until(at("stop", 0))
	# Someone who isn't at this stop: the window, not a word.
	p.x = Folk.here(s, &"stable").x
	p.y = Folk.here(s, &"stable").y + 14.0
	for i in 20:
		a.step(GameState.TICK)
	var before := said.size()
	a.submit(p.id, Intent.tap_folk(&"stable"))
	a.step(GameState.TICK)
	ok(p.window == &"stable" and said.size() == before and not Talk.is_open(p), "others open their window without a word")
	a.submit(p.id, Intent.window(&""))
	p.x = him().x
	p.y = him().y + 20.0
	until(at("stop", 1))
	until(func() -> bool: return Bags.in_squares(p, &"tring_int") == 1)
	ok(Bags.in_squares(p, &"tring_int") == 1, "a caster gets the caster's ring")
	p.bags[p.bags.find_custom(func(b: Dictionary) -> bool: return b.get("id", &"") == &"tring_int")] = {}
	a.step(GameState.TICK)
	ok(Bags.in_squares(p, &"tring_int") == 1 and gifts.count(&"ring") == 1, "lose the ring and you get another, without the fuss")
	until(func() -> bool: return Bags.in_squares(p, &"orb1") == 2)
	Bags.take_one(s, p, &"orb1")
	a.step(GameState.TICK)
	ok(Bags.in_squares(p, &"orb1") == 2, "the same for an orb")


## Each time: save, start the game afresh, carry on.
func _resuming() -> void:
	until(func() -> bool: return p.worn.has(&"ring") and p.worn.ring.get("e", 0) == 1)
	play(&"wizard")
	a.step(GameState.TICK)
	ok(p.tut.s == "stop" and p.tut.n == 1 and Talk.is_open(p) and p.talk.i == 0 and him().pos().distance_to(Vector2(15.1, 11.9) * 16.0) < 1.0, "closed at a stop: he's still there, from his first line")
	until(at("walk", 2))
	ok(p.worn.ring.e == 2 and Bags.count(p, &"orb1") == 0, "what was done isn't asked again, and the second enchant is")
	for i in 60:
		bot(false)
	play(&"wizard")
	a.step(GameState.TICK)
	ok(p.tut.s == "walk" and p.tut.n == 2 and him().walking() and him().pos().distance_to(p.pos()) < 90.0, "closed on a walk: he sets off from the stop before")
	ok(until(at("stop", 2)), "and gets there")
	play(&"rogue")
	until(func() -> bool: return Talk.is_open(p) and p.talk.i == 2)
	play(&"wizard")
	ok(p.tut.s == "stop" and p.tut.n == 2, "another class meanwhile changes nothing")
	play(&"rogue")
	a.step(GameState.TICK)
	ok(p.tut.s == "hi" and p.talk.i == 0 and s.map.id == "crossroads" and him().pos().distance_to(p.pos()) < 30.0, "closed at the campfire: the scene again")
	until(func() -> bool: return not Talk.buttons(p).is_empty())
	ok(p.tut.s == "ask", "and he still knows there's another character")


func _skip() -> void:
	a.submit(p.id, Intent.talk(&"pick", 0))
	until(at("done"))
	ok(p.tut.s == "done" and p.stone.orb == 1 and p.stone.gift == 1 and p.stone.gem_tip == 1 and p.worn.ring.id == &"tring_str" and p.worn.ring.e == 2 and Bags.count(p, &"orb1") == 0, "I know: the stone and the ring at +2, no orbs")
	ok(gifts == [&"stone", &"ring_worn"] and p.stat(&"strength") > 0.0, "handed over once, and it counts")
	for i in 30 * 25:
		a.step(GameState.TICK)
	ok(him() == null, "he walks off to town")


func _dev() -> void:
	p.lvl = 9
	p.quest.step = 2
	p.bags[3] = {"id": &"gravemail", "n": 1, "lv": 5}
	a.submit(p.id, Intent.dev("tour"))
	a.step(GameState.TICK)
	a.step(GameState.TICK)
	ok(p.tut.s == "hi" and Talk.is_open(p) and p.lvl == 9 and p.quest.step == 2 and p.bags[3].id == &"gravemail" and p.worn.ring.e == 2, "Dev, Wizard's tour: from the top, nothing lost")
