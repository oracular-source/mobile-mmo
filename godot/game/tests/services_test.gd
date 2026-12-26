extends SceneTree
## What the townsfolk do with your things (town/services.gd), through real intents. godot --headless --path godot -s res://game/tests/services_test.gd

var fails := 0
var s: GameState
var a: HostAuthority
var p: PlayerModel
var heard: Array = []                    # every event since the last ask()


func ok(good: bool, what: String) -> void:
	print(("ok   " if good else "FAIL ") + what)
	fails += 0 if good else 1


func ask(what: StringName, square := -1, slot: StringName = &"") -> void:
	heard.clear()
	a.submit(p.id, Intent.service(what, square, slot))
	a.step(GameState.TICK)


func why() -> StringName:
	for h: Array in heard:
		if h[0] == &"service_refused":
			return h[1].why
	return &""


func by(kind: StringName) -> void:
	p.x = Folk.here(s, kind).x + 12.0
	p.y = Folk.here(s, kind).y + 12.0


func put(i: int, id: StringName, n := 1, e := 0) -> void:
	p.bags[i] = {"id": id, "n": n, "lv": 5}
	if e > 0:
		p.bags[i]["e"] = e


func _initialize() -> void:
	s = GameState.new(RulesTuning.load_default())
	a = HostAuthority.new(s)
	s.enter_area("town1")
	s.events.listen(func(k: StringName, d: Dictionary) -> void: heard.append([k, d]))
	p = Progress.new_player(s, load("res://game/data/generated/classes/warrior.tres"), 5, s.map.start)
	p.x = -500.0                                    # nobody near
	for i in 16:
		p.bags[i] = {}
	p.copper = 0
	p.worn.clear()

	put(0, &"shell", 3)
	put(1, &"gwblade")
	ask(&"sell", 0)
	ok(why() == &"far" and p.copper == 0 and not p.bags[0].is_empty(), "nobody near: no sale, and you're told")
	by(&"marrow")                                   # the gem cutter is a step away: stand on his far side
	p.y -= 30.0
	ask(&"sell", 0)
	ok(p.copper == 24 and p.bags[0].is_empty(), "Marrow pays for the whole stack")
	ask(&"star", 1)
	ask(&"sell", 1)
	ok(why() == &"starred" and p.bags[1].id == &"gwblade", "starred gear can't be sold")
	ask(&"unstar", 1)
	ok(p.keep.is_empty(), "unstarred again")
	put(2, &"whisker", 5)
	put(3, &"severed_paw", 2)
	p.over.append({"id": &"cap", "n": 1, "lv": 2})
	ask(&"sell_junk")
	ok(p.copper == 29 and p.bags[2].is_empty() and p.bags[3].id == &"severed_paw", "all junk goes, a key stays")
	ok(p.over.is_empty() and p.bags[0].get("id") == &"cap", "what waited moves into the freed square")
	ask(&"buy_orb")
	ok(why() == &"copper", "an orb costs 1000 copper")
	p.copper = 1500
	ask(&"buy_orb")
	ok(p.copper == 500 and Bags.in_squares(p, &"orb1") == 1, "bought an orb")

	ask(&"enchant", -1, &"weapon")
	Gear.wear(s, p, 1)
	ask(&"enchant", -1, &"weapon")
	ok(why() == &"far", "no enchanting at Marrow's")
	by(&"gems")
	p.stone.orb = 1
	ok(Services.first_enchant(s, p) and Services.greeting(s, p, &"gems").begins_with("The wizard sent you"), "the gem cutter offers the first enchant")
	var str0 := p.stat(&"strength")
	ask(&"enchant", -1, &"weapon")
	ok(p.worn[&"weapon"].e == 1 and p.copper == 480 and Bags.in_squares(p, &"orb1") == 0, "one orb and 20 copper: +1")
	ok(is_equal_approx(p.stat(&"strength"), str0 * 1.03) and not Services.first_enchant(s, p), "3% stronger, and the hint is done")
	ask(&"enchant", -1, &"weapon")
	ok(why() == &"orb", "no orb, no enchant")
	p.worn[&"weapon"].e = 5
	ask(&"enchant", -1, &"weapon")
	ok(why() == &"max", "+5 is the end")
	put(1, &"gwblade")
	ok(Gear.compare(p, p.bags[1]) == "down", "the same blade without +5 is worse")
	p.bags[1]["e"] = 1
	ask(&"move_enchant", 1)
	ok(p.worn[&"weapon"].e == 5 and p.bags[1].e == 1 and p.copper == 420, "moving 4 steps costs 60; the old one keeps the new one's +1")

	p.dust = 39
	ask(&"make_orb")
	ok(why() == &"dust", "39 dust isn't enough")
	ask(&"break_down", 1)
	ok(p.dust == 39 + 16 + 20 and p.bags[1].is_empty(), "a +1 blue: 16 dust and half an orb back")
	ask(&"make_orb")
	ok(p.dust == 35 and Bags.in_squares(p, &"orb1") == 1, "40 dust makes an orb")
	put(1, &"gwblade")
	ask(&"break_quick", 1)
	ok(why() == &"safe", "the quick way never takes a blue")
	by(&"smith")
	ok(Services.greeting(s, p, &"smith").begins_with("Good iron"), "the smith sees the blue")
	put(4, &"gwhelm", 1, 2)
	ask(&"smelt_all")
	ok(p.dust == 55 and p.copper == 510 and p.bags[1].is_empty() and p.bags[4].e == 2, "smelting all leaves the enchanted one")
	ask(&"break_down", 4)
	ok(p.dust == 55 + 20 + 40 and p.copper == 590, "one by one the smith takes it, orbs back too")

	ask(&"auto_dust", 2)
	Bags.give(s, p, &"mosscap", 1, 4)
	Bags.give(s, p, &"gwhelm", 1, 4)
	ok(p.dust == 120 and Bags.count(p, &"mosscap") == 0 and Bags.count(p, &"gwhelm") == 1, "auto dust up to green: a green breaks, a blue doesn't")
	Bags.give(s, p, &"mosscap", 1, 4, true)
	ok(Bags.count(p, &"mosscap") == 1, "a kept reward never breaks")

	by(&"bank")
	for i in 16:
		p.bags[i] = {}
	put(0, &"whisker", 5)
	put(1, &"cap", 1, 2)
	p.bank[4] = {"id": &"whisker", "n": 2, "lv": 0}
	ask(&"bank_in", 0)
	ask(&"bank_in", 1)
	ok(p.bank[4].n == 7 and p.bank[0].e == 2 and p.bags[1].is_empty(), "into the bank: junk stacks, gear keeps its +2")
	put(0, &"cap")
	ask(&"bank_in", 0)
	ok(p.bank[1].id == &"cap" and p.bank[0].e == 2, "two caps never become one")
	ask(&"bank_out", 0)
	ok(p.bags[0].e == 2 and p.bank[0].is_empty(), "and out again")
	for i in 16:
		put(i, &"cap")
	ask(&"bank_out", 4)
	ok(why() == &"bags_full" and p.bank[4].n == 7, "full bags: it stays in the bank")
	ok(not Bags.try_give(s, p, &"orb1", 1) and p.over.is_empty(), "a present is refused when bags are full, nothing waits")
	ask(&"destroy", 0)
	ok(why() == &"gear", "gear is never destroyed")
	put(0, &"rag", 3)
	ask(&"destroy", 0)
	ok(p.bags[0].is_empty(), "junk can be")
	print("service checks: %d failed" % fails)
	quit(fails)
