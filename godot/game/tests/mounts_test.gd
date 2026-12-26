extends SceneTree
## Your horse: buying it, riding, what gets you off. godot --headless --path godot -s res://game/tests/mounts_test.gd

var fails := 0
var s: GameState
var a: HostAuthority
var p: PlayerModel
var heard: Array = []


func ok(good: bool, what: String) -> void:
	print(("ok   " if good else "FAIL ") + what)
	fails += 0 if good else 1


func wait(secs: float) -> void:
	for i in ceili(secs / GameState.TICK):
		a.step(GameState.TICK)


func send(i: Intent) -> void:
	heard.clear()
	a.submit(p.id, i)
	a.step(GameState.TICK)


## Did this happen (with this reason) since the last send?
func did(kind: StringName, why: StringName) -> bool:
	return heard.any(func(e: Array) -> bool: return e[0] == kind and (e[1].get("why") == why or e[1].get("what") == why))


## Pixels walked east in half a second, from where new characters stand in Town 1.
func pace() -> float:
	Travel.place(s, p, s.map.start)
	var x := p.x
	a.submit(p.id, Intent.steer(Vector2.RIGHT))
	wait(0.5)
	a.submit(p.id, Intent.stop())
	a.step(GameState.TICK)
	return p.x - x


func _initialize() -> void:
	s = GameState.new(RulesTuning.load_default())
	a = HostAuthority.new(s)
	a.dev = true
	s.events.listen(func(k: StringName, d: Dictionary) -> void: heard.append([k, d]))
	s.enter_area("town1")
	p = Progress.new_player(s, load("res://game/data/generated/classes/warrior.tres"), 12, s.map.start)
	var price := Mounts.price()
	p.copper = price - 1
	send(Intent.stable(&"buy"))
	ok(did(&"horse_refused", &"far"), "he doesn't sell across the town")
	var f := Folk.here(s, &"stable")
	Travel.place(s, p, f.pos() + Vector2(-16, 8))
	send(Intent.tap_folk(&"stable"))
	ok(p.window == &"stable" and Talk.line(p).text.begins_with("Save up"), "tapping him opens the stable; not while Brother Iris lives")
	send(Intent.stable(&"buy"))
	ok(did(&"horse_refused", &"iris"), "no horse before Brother Iris is dead")
	p.loot_mem.first[&"malrec"] = 1
	send(Intent.stable(&"buy"))
	ok(did(&"horse_refused", &"copper") and p.copper == price - 1, "a copper short buys nothing")
	send(Intent.stable(&"coat", &"black"))
	ok(p.horse.coat == "black" and did(&"horse_changed", &"coat"), "pick a colour before you buy")
	send(Intent.mount())
	ok(not p.riding, "no horse, no riding")
	var foot := pace()
	Travel.place(s, p, f.pos() + Vector2(-16, 8))
	p.copper = price + 5
	send(Intent.stable(&"buy"))
	ok(p.horse.own == 1 and p.copper == 5 and p.riding and Talk.line(p).text.begins_with("She's yours"), "bought, paid, and you're on it")
	ok(absf(pace() / foot - Mounts.speed()) < 0.02, "it is as much faster as town.json says")
	send(Intent.mount())
	ok(not p.riding and did(&"dismounted", &"manual"), "the button sends it off")
	wait(3.0)
	ok(not p.riding, "and it stays away")
	send(Intent.mount())
	ok(p.riding, "the button calls it back")
	send(Intent.sit(true))
	ok(not p.riding and p.sit, "sitting down gets you off")
	wait(3.0)
	ok(p.sit and not p.riding, "and it lets you rest")
	send(Intent.sit(false))
	wait(1.3)
	ok(not p.riding, "not back yet after 1.3 s")
	wait(0.4)
	ok(p.riding, "but it is after 1.5 calm seconds")
	send(Intent.option(&"auto_mount", false))
	send(Intent.cast_slot(0))
	ok(not p.riding and did(&"dismounted", &"cast"), "any attack gets you off")
	wait(3.0)
	ok(not p.riding, "with auto-mount off it waits for the button")
	send(Intent.option(&"auto_mount", true))
	Travel.go(s, p, "crossroads")
	Combat.arrive_end(s, p)
	wait(2.0)
	ok(p.riding, "it follows you to another area")
	var m: MobModel = s.mobs[0]
	Travel.place(s, p, m.pos() + Vector2(14, 0))
	Combat.engage(s, m, p)
	heard.clear()
	Combat.hurt_player(s, m, p, {"dmg": 9.0})
	a.step(GameState.TICK)
	ok(not p.riding and did(&"dismounted", &"hit"), "a hit knocks you off")
	send(Intent.mount())
	ok(did(&"mount_refused", &"fight"), "you can't call it in a fight")
	s.mobs.clear()
	wait(2.0)
	ok(p.riding, "after the fight you're back on")
	Combat.player_die(s, p, null)
	a.step(GameState.TICK)
	ok(not p.riding, "the dead don't ride")
	send(Intent.respawn())
	Travel.go(s, p, "dungeon1")
	wait(2.5)
	send(Intent.mount())
	ok(not p.riding and did(&"mount_refused", &"place"), "it won't go down into Dungeon 1")
	var q := SaveSchema.unpack(GameState.new(s.tuning), p.cls, JSON.parse_string(JSON.stringify(SaveSchema.pack(s, p))))
	ok(q.horse == p.horse and q.horse.coat == "black" and not q.riding, "the save keeps the horse")
	s.enter_area("town1")
	p = Progress.new_player(s, p.cls, 1, s.map.start)
	send(Intent.dev("horse"))
	ok(p.horse.own == 1 and p.riding, "the Dev menu gives one free")
	print("mounts checks: %d failed" % fails)
	quit(fails)
