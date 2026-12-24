extends SceneTree
## Quick checks of pets, minds and songs on the real rules with no screen (a few seconds):
##   godot --headless --path godot -s res://game/tests/pets_test.gd

var fails := 0
var t := RulesTuning.load_default()
var s: GameState
var a: HostAuthority
var p: PlayerModel
var heard: Array = []


func ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


## A fresh arena with one player and some monsters {type, lv, dx}.
func arena(cls: String, lv: int, mobs: Array = [], forks := {}) -> void:
	s = GameState.new(t)
	s.rng.seed_to(11)
	s.set_map(GameMap.arena())
	a = HostAuthority.new(s)
	p = Progress.new_player(s, load("res://game/data/generated/classes/%s.tres" % cls), lv, s.map.start)
	p.xp_frozen = true
	p.fork_pick = forks
	p.rebuild_abilities()
	heard = []
	s.events.listen(func(k: StringName, d: Dictionary) -> void: heard.append([k, d]))
	for m: Array in mobs:
		var sp := SpawnPoint.new()
		sp.type = StringName(m[0])
		sp.lv = Vector2i(m[1], m[1])
		sp.x = p.x + m[2]
		sp.y = p.y
		sp.no_respawn = true
		s.spawns.append(sp)
		s.spawn(sp)


func run(secs: float, until := Callable()) -> bool:
	for i in int(secs * 30):
		a.step(GameState.TICK)
		if until.is_valid() and until.call():
			return true
	return not until.is_valid()


func cast(id: StringName, m: MobModel = null) -> void:
	a.submit(p.id, Intent.cast_ability(id, m.id if m else -1))


func got(k: StringName) -> Array:
	return heard.filter(func(e: Array) -> bool: return e[0] == k).map(func(e: Array) -> Dictionary: return e[1])


func _initialize() -> void:
	seed(1)
	pets()
	orders()
	pet_abilities()
	charm()
	sleep_and_fear()
	feign()
	songs()
	print("pets checks: %d failed" % fails)
	quit(1 if fails else 0)


func pets() -> void:
	arena("necro", 8, [["rat", 8, 45]])
	cast(&"raise")
	ok(run(5, func() -> bool: return p.pets.size() == 1) and s.time > 2.9, "Raise Bones takes its 3 s cast and a skeleton stands there")
	var q := p.pets[0]
	ok(q.maxhp == 26 + 12 * 8 and q.ac == 12, "its numbers are the level 8 ones")
	var m := s.mobs[0]
	cast(&"tap", m)
	ok(run(10, func() -> bool: return m.pet_hit), "it goes for what you fight and hits it")
	ok(run(6, func() -> bool: return Combat.victim(s, m) == q), "the monster turns on the pet")
	ok(run(6, func() -> bool: return not got(&"pet_hurt").is_empty()), "and hurts it, not you")
	q.hp = 20.0
	cast(&"mendb")
	run(2)
	ok(not got(&"pet_healed").is_empty() and q.hp > 60.0, "Mend Bones heals it")
	q.hp = 1.0
	ok(run(8, func() -> bool: return p.pets.is_empty()) and got(&"pet_died").size() == 1, "it can die")
	ok(Combat.victim(s, m) == p, "then the monster comes for you")
	Combat.player_die(s, p, m)
	ok(m.state == &"return", "you die: it walks home")

	arena("necro", 10, [], {10: "a"})
	cast(&"raise")
	run(4)
	ok(p.pets.size() == 2, "Bone Pair raises two")
	Combat.player_die(s, p, null)
	ok(p.pets.is_empty(), "they go when you die")

	arena("enchanter", 6, [["rat", 6, 40]])
	cast(&"blade")
	run(3)
	p.pets[0].life = 0.5
	run(1)
	ok(p.pets.is_empty() and got(&"pet_gone")[0].why == &"faded", "the floating sword falls when its time is up")

	arena("necro", 8)
	cast(&"raise")
	run(4)
	Travel.go(s, p, "crossroads")
	ok(p.pets.size() == 1 and p.pets[0].dist_to(p) < 20.0, "a pet comes with you to another area")


func orders() -> void:
	arena("necro", 8, [["rat", 8, 150]])
	cast(&"raise")
	run(4)
	var m := s.mobs[0]
	m.wt = 999.0
	ok(p.pets[0].target_id < 0, "it leaves idle monsters alone")
	a.submit(p.id, Intent.set_target(m.id))
	a.submit(p.id, Intent.pet(&"attack"))
	ok(run(8, func() -> bool: return m.pet_hit), "Attack sends it at one that isn't fighting yet")
	a.submit(p.id, Intent.pet(&"back_off"))
	run(0.2)
	ok(p.pets[0].hold and p.pets[0].target_id < 0, "Back off pulls it out and keeps it out")


func pet_abilities() -> void:
	arena("magician", 12, [["beetle", 12, 30], ["beetle", 12, 40]])
	cast(&"fire")
	ok(run(6, func() -> bool: return not p.pets.is_empty()) and p.pets[0].look == &"fire", "Summon Fire")
	p.hp = 9999.0
	cast(&"burnout")
	run(1.6)
	ok(p.buff(&"burnout") > 0.0, "Burnout is on")
	cast(&"lash", s.mobs[0])
	ok(run(10, func() -> bool: return s.mobs[0].dots.any(func(d: Dictionary) -> bool: return d.has("pet"))), "fire hits leave a burn")
	run(2)
	cast(&"detonate")
	run(0.1)
	ok(p.pets.is_empty() and got(&"detonated").size() == 1, "Detonate blows it up")
	cast(&"mende")
	run(0.1)
	ok(not p.casting(), "nothing left to mend")

	arena("magician", 12, [["beetle", 12, 20]])
	cast(&"earth")
	run(4)
	var had := p.pets[0].hp
	cast(&"elink")
	run(0.1)
	p.hp = p.max_hp()
	Pets.share_hit(s, p, 40.0, s.mobs[0])
	ok(p.pets[0].hp <= had - 20.0, "Elemental Link: the pet takes half of a hit")


func charm() -> void:
	arena("enchanter", 12, [["rat", 10, 40], ["rat", 10, 50], ["gnaw", 6, 60]])
	var c := s.mobs[0]
	cast(&"blade")
	run(3)
	cast(&"charm", s.mobs[2])
	run(0.1)
	ok(not p.casting(), "a named can't be charmed")
	for m in s.mobs:
		Combat.engage(s, m, p)
		m.stun = 3.0                                  # hold still while we cast
	cast(&"charm", c)
	ok(run(6, func() -> bool: return got(&"charmed").size() == 1), "Charm takes an ordinary one")
	ok(not s.mobs.has(c) and p.pets.size() == 2 and p.pets[0].charmed == c, "it is your main pet now, the sword fights on")
	run(3)
	ok(got(&"pet_swing").any(func(d: Dictionary) -> bool: return d.pet == p.pets[0].id), "it fights for you")
	if p.pets[0].is_charm():
		p.pets[0].charm_t = 0.05
	run(0.1)
	ok(s.mobs.has(c) and c.state == &"chase" and Combat.victim(s, c) == p, "the charm breaks and it comes for YOU")

	arena("enchanter", 12, [["rat", 10, 40]], {12: "b"})
	cast(&"charm", s.mobs[0])
	run(1.2)
	c = p.pets[0].charmed if not p.pets.is_empty() else null
	ok(c != null and p.pets[0].thrall == 6.0, "Thrall fork")
	a.submit(p.id, Intent.set_target(c.id))
	run(1.5)
	cast(&"mlash")
	run(0.05)
	ok(s.mobs.has(c), "attacking your own charmed one lets it go")


func sleep_and_fear() -> void:
	arena("enchanter", 8, [["rat", 8, 40]])
	var m := s.mobs[0]
	cast(&"mez", m)
	run(0.1)
	ok(m.mez > 10.0, "Mesmerize")
	Combat.engage(s, m, p)
	run(3)
	ok(got(&"hurt").is_empty(), "a sleeping monster does nothing")
	Combat.hit_mob(s, m, 3.0, &"direct", "test", p)
	ok(m.mez <= 0.0 and got(&"woke").size() == 1, "a hit wakes it")

	arena("necro", 9, [["rat", 9, 30]])
	m = s.mobs[0]
	cast(&"dread", m)
	run(0.1)
	var far := 0.0
	for i in 150:
		a.step(GameState.TICK)
		far = maxf(far, m.dist_to(p))
	ok(far > 60.0, "Dread: it runs (%d px off)" % int(far))
	ok(run(15, func() -> bool: return m.fear <= 0.0 and m.dist_to(p) < 20.0), "and comes back when it wears off")

	arena("enchanter", 12, [["rat", 12, 40]])
	cast(&"phantasm")
	run(0.1)
	Combat.engage(s, s.mobs[0], p)
	run(4)
	ok(got(&"decoy_missed").size() > 0 and got(&"hurt").is_empty(), "Phantasm: it swings at the copy")
	ok(run(6, func() -> bool: return p.decoy == null), "the copy fades")


func feign() -> void:
	arena("monk", 9, [["rat", 9, 14], ["rat", 9, 16], ["rat", 9, 18]])
	for m in s.mobs:
		Combat.engage(s, m, p)
	a.submit(p.id, Intent.set_target(s.mobs[0].id))
	cast(&"mfeign")
	run(0.2)
	ok(p.lying and s.mobs[0].state == &"chase" and s.mobs[1].state != &"chase" and s.mobs[2].state != &"chase", "Feign Death splits a pack")
	run(2)
	ok(not p.lying and Combat.fighting(s, p).size() == 1, "you get up and one is left")
	p.cds.clear()
	cast(&"mfeign")
	run(0.2)
	ok(not Combat.in_combat(s, p), "with only one on you the fight is dropped")

	arena("necro", 10, [["rat", 10, 14]])
	cast(&"shroud")
	run(0.1)
	ok(not p.lying, "Grave Shroud needs a pet")
	Combat.engage(s, s.mobs[0], p)
	s.mobs[0].threat[p.id] = 500.0
	Pets.summon(s, p, {})
	cast(&"shroud")
	run(0.1)
	ok(p.lying and Combat.victim(s, s.mobs[0]) == p.pets[0], "Grave Shroud: it turns on the pet")
	a.submit(p.id, Intent.move_to(p.pos() + Vector2(0, 40)))
	run(0.1)
	ok(not p.lying and Combat.victim(s, s.mobs[0]) == p, "moving gets you up, and it remembers")


func songs() -> void:
	arena("bard", 9, [["beetle", 9, 14]])
	cast(&"dirge")
	run(1.6)
	cast(&"smend")
	run(1.6)
	ok(p.songs == Array([&"dirge", &"smend"], TYPE_STRING_NAME, &"", null), "two songs play")
	Combat.engage(s, s.mobs[0], p)
	p.hp = 40.0
	heard = []
	run(3.2)
	ok(got(&"song_pulse").size() >= 2 and got(&"hit").any(func(d: Dictionary) -> bool: return d.kind == &"song"), "they pulse: Dirge hurts")
	ok(got(&"healed").size() > 0, "and Mending heals")
	cast(&"chant")
	run(0.1)
	ok(p.songs == Array([&"smend", &"chant"], TYPE_STRING_NAME, &"", null), "a third takes the oldest one's place")
	run(2)
	cast(&"chant")
	run(0.1)
	ok(p.songs == Array([&"smend"], TYPE_STRING_NAME, &"", null), "a second tap stops it")
	cast(&"crescendo")
	run(1.6)
	ok(p.songs.is_empty() and got(&"song_pulse").any(func(d: Dictionary) -> bool: return d.finale), "Crescendo: one big pulse, songs over")
	arena("bard", 9)
	var x0 := p.x
	a.submit(p.id, Intent.move_to(p.pos() + Vector2(60, 0)))
	run(1)
	var slow := p.x - x0
	cast(&"travel")
	x0 = p.x
	a.submit(p.id, Intent.move_to(p.pos() + Vector2(60, 0)))
	run(1)
	ok(p.x - x0 > slow * 1.4, "Song of Travel: you run faster")
