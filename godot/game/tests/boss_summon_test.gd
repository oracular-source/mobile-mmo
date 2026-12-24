extends SceneTree
## Calling a named back with its key, and Ironshell's shell, on the real rules with no screen:
##   godot --headless --path godot -s res://game/tests/boss_summon_test.gd

var fails := 0
var t := RulesTuning.load_default()
var warrior: ClassDef = load("res://game/data/generated/classes/warrior.tres")
var s: GameState
var a: HostAuthority
var p: PlayerModel
var log: Array = []


func ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


func world(area: String, lv: int) -> void:
	s = GameState.new(t)
	s.rng.seed_to(7)
	s.enter_area(area)
	a = HostAuthority.new(s)
	p = Progress.new_player(s, warrior, lv, s.map.start)
	log = []
	s.events.listen(func(k: StringName, d: Dictionary) -> void: log.append([k, d]))


func run(secs: float) -> void:
	for i in maxi(1, roundi(secs * 30)):
		a.step(GameState.TICK)


func heard(k: StringName) -> Array:
	return log.filter(func(e: Array) -> bool: return e[0] == k).map(func(e: Array) -> Dictionary: return e[1])


func stand(at: Vector2) -> void:
	p.x = at.x
	p.y = at.y
	run(0.1)


func gnaws() -> Array:
	return s.mobs.filter(func(m: MobModel) -> bool: return m.type == &"gnaw" and not m.dead)


func _initialize() -> void:
	gnawbone()
	two_players()
	other_areas()
	keys_drop()
	ironshell()
	print("summon checks: %d failed" % fails)
	quit(1 if fails else 0)


const AT := Vector2(568, 504)                    # just below the pile (tiles 34-35 x 29-30)
const OFF := Vector2(568, 600)
const PILE := Vector2(560, 480)


func gnawbone() -> void:
	world("rat_tunnel", 6)
	ok(s.map.summons.size() == 1 and s.map.summons[0].key == &"severed_paw" and s.map.summons[0].tiles == Rect2i(34, 29, 2, 2), "the tunnel's map says a severed paw on the bone pile calls Gnawbone")
	var g: MobModel = gnaws()[0]
	var sp := g.sp
	s.mobs.assign([g])                           # only him: the rest of the den would join in
	s.spawns.assign([sp])
	g.calm = INF
	stand(AT)
	ok(heard(&"summon_spot").size() == 1 and heard(&"summon_spot")[0].up, "walking up while he's here says so")
	Bags.give(s, p, &"severed_paw", 2, 1)
	a.submit(p.id, Intent.summon())
	run(0.1)
	ok(heard(&"summon_refused")[0].why == &"up" and Bags.count(p, &"severed_paw") == 2 and gnaws().size() == 1, "no second one, and the key is kept")
	p.target_id = -1
	KillPayout.kill(s, g, p)
	ok(sp.timer == 300.0, "killed, he'd be back in 5 minutes")
	run(1.0)
	ok(heard(&"summon_spot").size() == 1, "standing there doesn't ask again")
	stand(OFF)
	stand(AT)
	var o: Dictionary = heard(&"summon_spot")[-1]
	ok(heard(&"summon_spot").size() == 2 and not o.up and o.have == 2 and o.type == &"gnaw" and o.object == &"gnaw_pile", "walking up again asks, once")
	a.submit(p.id, Intent.tap_ground(PILE))
	run(0.1)
	ok(heard(&"summon_spot").size() == 3 and not p.has_goal(), "tapping the pile while there asks again and doesn't walk")
	a.submit(p.id, Intent.summon())
	run(0.1)
	ok(gnaws().size() == 1 and sp.mob == gnaws()[0] and heard(&"summoned").size() == 1 and heard(&"summoned")[0].mob == sp.mob.id, "the paw calls him")
	ok(Bags.count(p, &"severed_paw") == 1, "and uses one up")
	run(3.0)
	ok(sp.mob.state == &"chase" and Combat.victim(s, sp.mob) == p, "he comes out fighting")
	KillPayout.kill(s, sp.mob, p)
	ok(sp.timer == 300.0, "killed again, the 5 minutes start over")
	# From across the room, and with nothing to lay down.
	stand(OFF + Vector2(0, 60))
	a.submit(p.id, Intent.summon())
	run(0.1)
	ok(heard(&"summon_refused")[-1].why == &"too_far" and Bags.count(p, &"severed_paw") == 1, "not from far off")
	stand(Vector2(568, 530))
	ok(p.at_summon == -1, "two steps back you're no longer at it")
	a.submit(p.id, Intent.summon())
	run(0.1)
	ok(gnaws().size() == 1 and Bags.count(p, &"severed_paw") == 0, "but may still say yes")
	KillPayout.kill(s, sp.mob, p)
	p.bags.assign(Bags.empty())
	stand(OFF)
	stand(AT)
	ok(heard(&"summon_spot")[-1].have == 0, "without a paw it only hints")
	a.submit(p.id, Intent.summon())
	run(0.1)
	ok(heard(&"summon_refused")[-1].why == &"no_key" and gnaws().is_empty(), "and nothing comes")
	for i in Bags.SIZE:
		Bags.give(s, p, &"cap", 1, 1)
	Bags.give(s, p, &"severed_paw", 1, 1)
	ok(Bags.in_squares(p, &"severed_paw") == 0 and not Bags.take_one(s, p, &"severed_paw"), "a paw still waiting for a free square can't be used")
	sp.timer = 0.05
	run(0.2)
	ok(gnaws().size() == 1, "his own clock still brings him back")
	# Dead men lay no keys.
	KillPayout.kill(s, sp.mob, p)
	p.over.clear()
	p.bags.assign(Bags.empty())
	Bags.give(s, p, &"severed_paw", 1, 1)
	Combat.player_die(s, p, null)
	a.submit(p.id, Intent.summon())
	run(0.1)
	ok(gnaws().is_empty() and Bags.count(p, &"severed_paw") == 1, "not while you're dead")


func two_players() -> void:
	world("rat_tunnel", 6)
	var sp := (gnaws()[0] as MobModel).sp
	KillPayout.kill(s, sp.mob, p)
	s.mobs.clear()
	s.spawns.assign([sp])
	var q := Progress.new_player(s, warrior, 6, AT)
	q.id = 99
	s.players[99] = q
	for w: PlayerModel in [p, q]:
		w.bags.assign(Bags.empty())
		Bags.give(s, w, &"severed_paw", 1, 1)
		w.x = AT.x
		w.y = AT.y
	run(0.1)
	ok(heard(&"summon_spot").size() == 2, "two players at the pile are each asked")
	a.submit(p.id, Intent.summon())
	a.submit(q.id, Intent.summon())
	run(0.1)
	ok(gnaws().size() == 1 and Bags.count(p, &"severed_paw") == 0 and Bags.count(q, &"severed_paw") == 1, "both say yes at once: one comes, the second keeps the paw")


## The throne and the straw bed work the same from their map lines alone. Uses Gnawbone's room with those lines, so it
## needs neither the crypt nor the cave.
func other_areas() -> void:
	for row: Array in [[&"throne", &"crown_shard"], [&"straw_bed", &"curled_tusk"]]:
		world("rat_tunnel", 6)
		var sp := (gnaws()[0] as MobModel).sp
		s.map.summons.assign([{"type": &"gnaw", "spawn": sp.index, "key": row[1], "object": row[0], "tiles": Rect2i(34, 29, 2, 2)}])
		s.mobs.clear()
		sp.mob = null
		sp.timer = INF                           # a named gone for good (a dungeon run) can still be called
		p.bags[4] = {"id": row[1], "n": 1, "lv": 0}
		stand(AT)
		a.submit(p.id, Intent.summon())
		run(0.1)
		ok(gnaws().size() == 1 and p.bags[4].is_empty() and heard(&"summoned")[0].object == row[0], "%s and %s work the same" % row)


func keys_drop() -> void:
	world("rat_tunnel", 4)
	for type: StringName in [&"trat", &"brat"]:
		var sp := SpawnPoint.new()
		sp.type = type
		sp.lv = Vector2i(4, 4)
		var m := s.spawn(sp)
		var n := 0
		for i in 4000:
			n += LootRoller.roll(s, m, p, s.map.zone).count(&"severed_paw")
		ok(absf(n / 4000.0 - 0.065) < 0.015, "%s drop a paw about 1 in 15 (%.3f)" % [type, n / 4000.0])
		ok(not LootRoller.roll(s, m, p, "cross").has(&"severed_paw") and (m.def.loot.key_drops as Dictionary).keys() == ["tunnel"], "only in the tunnel")
	ok(Bags.item(&"severed_paw").stackable and Bags.item(&"severed_paw").rarity == &"key", "paws stack")


func ironshell() -> void:
	world("crossroads", 7)
	var m: MobModel = s.mobs.filter(func(o: MobModel) -> bool: return o.type == &"ironshell")[0]
	Combat.hit_mob(s, m, 2.0, &"dot", "Rot", p)
	ok(heard(&"glances").is_empty(), "damage over time gets through Ironshell's shell")
	Combat.hit_mob(s, m, 2.0, &"direct", "Strike", p)
	Combat.hit_mob(s, m, 2.0, &"direct", "Strike", p)
	var g := heard(&"glances")
	ok(g.size() == 2 and g[0].first and not g[1].first, "every direct hit glances off, the hint comes once")
	var r: MobModel = s.mobs.filter(func(o: MobModel) -> bool: return o.type == &"rat")[0]
	Combat.hit_mob(s, r, 1.0, &"direct", "Strike", p)
	ok(heard(&"glances").size() == 2, "a rat has no shell")
	var m2 := s.spawn(m.sp)
	Combat.hit_mob(s, m2, 2.0, &"direct", "Strike", p)
	ok(heard(&"glances")[-1].first, "the next Ironshell tells you again")
