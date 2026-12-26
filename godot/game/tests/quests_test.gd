extends SceneTree
## The wizard's quest line and the Seeing Stone. godot --headless --path godot -s res://game/tests/quests_test.gd

var fails := 0
var s: GameState
var a: HostAuthority
var p: PlayerModel
var heard: Array = []                    # [event, data]


func ok(good: bool, what: String) -> void:
	print(("ok   " if good else "FAIL ") + what)
	fails += 0 if good else 1


func _do(i: Intent) -> void:
	heard.clear()
	a.submit(p.id, i)
	a.step(GameState.TICK)
	a.step(GameState.TICK)


func _got(k: StringName) -> Array:
	return heard.filter(func(e: Array) -> bool: return e[0] == k).map(func(e: Array) -> Dictionary: return e[1])


## A real kill of one of a kind, through the payout.
func _kill(type: StringName, guards := false) -> void:
	heard.clear()
	var m := MobModel.new()
	m.id = s.new_id()
	m.type = type
	m.def = s.monster_def(type)
	m.lv = 1
	m.pdmg = 0.0 if guards else 5.0
	m.odmg = 5.0 if guards else 0.0
	KillPayout.pay_later(s, m, p)


func _said() -> Array:
	return p.talk.lines.map(func(l: Dictionary) -> String: return l.text) if Talk.is_open(p) else []


func _initialize() -> void:
	Quests.calls_at_ten = true
	s = GameState.new(RulesTuning.load_default())
	a = HostAuthority.new(s)
	a.dev = true
	s.events.listen(func(k: StringName, d: Dictionary) -> void: heard.append([k, d]))
	s.enter_area("town1")
	p = Progress.new_player(s, load("res://game/data/generated/classes/warrior.tres"), 5, s.map.start)
	var q: Array = TownData.quests()
	ok(Quests.goal(p) == "" and Quests.marks(p).is_empty(), "no stone, no quest line")
	_kill(&"trat")
	ok(p.quest.s == 0, "kills before the stone don't count")

	# The gift, with full bags first.
	for i in p.bags.size():
		p.bags[i] = {"id": &"cap", "n": 1, "lv": 1}
	var wiz := Folk.here(s, &"wizard")
	p.x = wiz.x
	p.y = wiz.y + 12.0
	_do(Intent.tap_folk(&"wizard"))
	ok(p.stone.orb == 1 and p.stone.gift == 0 and _said() == [Quests.NO_ROOM] and p.over.is_empty(), "bags full: the stone comes, the orb waits with him")
	p.bags[3] = {}
	_do(Intent.tap_folk(&"wizard"))
	ok(p.stone.gift == 1 and p.bags[3].id == &"orb1" and _said() == [Quests.LATE_GIFT], "room again: he hands over the orb")
	ok(Quests.goal(p) == "Tap the Seeing Stone" and Quests.glows(p), "the line says to tap the stone")
	_do(Intent.stone())
	ok(p.window == &"stone" and _said() == [q[0].intro] and p.quest.seen == 1 and not Quests.glows(p), "the stone opens with the first quest, and it's heard")
	_do(Intent.window(&""))
	ok(not Talk.is_open(p) and Quests.goal(p) == "Kill 10 tunnel rats 0/10" and Quests.goal(p, true) == "Kill Old Gnawbone", "the line shows the side task, flipped the boss")

	# Counting.
	_kill(&"trat")
	ok(p.quest.s == 1 and _got(&"quest_progress")[0].n == 1, "a tunnel rat counts")
	_kill(&"brat", true)
	_kill(&"rat")
	ok(p.quest.s == 1, "the guards' kills and other rats don't")
	_do(Intent.turn_in(&"side"))
	ok(p.quest.s_in == 0, "nothing to turn in yet")
	_kill(&"gnaw")
	ok(_got(&"quest_done").size() == 1 and Quests.goal(p) == "Turn in: Old Gnawbone" and Quests.news(s, p) == Quests.PART_DONE, "Gnawbone falls: his part is ready")
	ok(Quests.marks(p).size() == 1 and Quests.marks(p)[0].label == "Kill 10 tunnel rats (1/10)", "the map now points to the side task")
	for i in 9:
		_kill(&"brat")
	ok(p.quest.s == 10 and Quests.news(s, p) == Quests.ALL_DONE, "ten rats: all of it is done")

	# Turning in: a level 2 gets a share of level 2, not of the quest's level 6.
	p.lvl = 2
	p.xp = 0
	var side := Rules.js_round(minf(s.tuning.need(6) * 0.5 / 3.0, s.tuning.need(2) / 3.0))
	_do(Intent.stone())
	_do(Intent.turn_in(&"side"))
	ok(_got(&"quest_turned_in")[0].xp == side and p.xp == side and not Talk.is_open(p), "the side task pays %d XP" % side)
	_do(Intent.turn_in(&"side"))
	ok(p.xp == side, "only once")
	p.lvl = 5
	p.xp = s.tuning.need(5) - 1
	_do(Intent.turn_in(&"boss"))
	ok(p.lvl == 6 and _got(&"level_up").size() == 1, "its XP levels you up the ordinary way")
	ok(_got(&"quest_step").size() == 1 and p.quest.step == 1 and p.quest.b == 0 and _said() == [q[0].done, q[1].intro], "the step closes: how it went, then what's next")

	# The rest of the line, by the Dev button.
	for i in 3:
		_do(Intent.dev("quest"))
		_do(Intent.turn_in(&"boss"))
		_do(Intent.turn_in(&"side"))
	ok(p.quest.step == 4 and Quests.current(p).name == "Brother Iris" and not Quests.has_part(Quests.current(p), &"side"), "three steps later: Brother Iris, no side task")
	_do(Intent.stone())
	_kill(&"iris")
	_do(Intent.turn_in(&"boss"))
	ok(Quests.current(p).is_empty() and _said() == [q[4].done] and Quests.goal(p) == "Seeing Stone" and not Quests.glows(p), "after Iris the line rests")
	ok(q.all(func(d: Dictionary) -> bool: return AreaStore.has(d.boss.mark.area) and _types(d)), "every quest's area and monsters exist")

	# Level 10: the stone calls once.
	p.lvl = 9
	p.xp = s.tuning.need(9)
	p.window = &""
	heard.clear()
	Progress.level_ups(s, p)
	ok(_got(&"stone_calls").size() == 1 and Quests.goal(p) == "The wizard calls" and Quests.glows(p), "at level 10 the stone calls")
	_do(Intent.stone())
	ok(_said() == TownData.tut().ten and p.window == &"" and Quests.goal(p) == "Seeing Stone", "a tap answers, no window")
	p.tut.s = "walk"
	p.quest.step = 0
	ok(Quests.marks(p).is_empty() and Quests.goal(p) == Tutorial.goal(p), "during the wizard's tour his quests wait")
	print("quest checks: %d failed" % fails)
	quit(fails)


func _types(d: Dictionary) -> bool:
	return Quests.PARTS.all(func(k: StringName) -> bool:
		return not Quests.has_part(d, k) or d[String(k)].kinds.all(func(t: String) -> bool: return s.monster_def(StringName(t)) != null))
