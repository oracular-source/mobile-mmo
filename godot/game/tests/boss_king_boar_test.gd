extends SceneTree
## Checks for the Skeleton King, his bats and the Boar Boss, on the real rules with no screen (about 2 s):
##   godot --headless --path godot -s res://game/tests/boss_king_boar_test.gd

const Mobs := preload("res://game/tests/boss_mobs.gd")
const Dodge := preload("res://game/tests/boss_dodge.gd")
const Bot := preload("res://game/tests/warrior_bot.gd")
var fails := 0
var t := RulesTuning.load_default()
var warrior: ClassDef = load("res://game/data/generated/classes/warrior.tres")
# The fight on the table (each check starts a fresh one).
var s: GameState
var a: HostAuthority
var p: PlayerModel
var m: MobModel
var log: Array


func ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


## The arena, a Warrior who can take a lot, the boss `off` from the middle of the floor and already fighting.
func fight(type: StringName, lv: int, gap := Vector2(40, 0)) -> void:
	s = GameState.new(t)
	s.rng.seed_to(7)
	s.set_map(GameMap.arena())
	Mobs.put(s)
	a = HostAuthority.new(s)
	p = Progress.new_player(s, warrior, lv, Vector2(200, 160))
	p.xp_frozen = true
	p.hp = 5000.0
	log = []
	var into := log
	s.events.listen(func(k: StringName, d: Dictionary) -> void: into.append([k, d, s.time]))
	m = put(type, lv, p.pos() + gap)
	Combat.engage(s, m, p)


func put(type: StringName, lv: int, at: Vector2) -> MobModel:
	var sp := SpawnPoint.new()
	sp.type = type
	sp.x = at.x
	sp.y = at.y
	sp.lv = Vector2i(lv, lv)
	s.spawns.append(sp)
	return s.spawn(sp)


func run(secs: float, until := Callable()) -> bool:
	for i in int(round(secs * 30)):
		a.step(GameState.TICK)
		if until.is_valid() and until.call():
			return true
	return not until.is_valid()


func heard(k: StringName) -> Array:
	return log.filter(func(e: Array) -> bool: return e[0] == k)


func _initialize() -> void:
	bone()
	head()
	bats_leave()
	charge()
	charge_ends()
	print("king and boar checks: %d failed" % fails)
	quit(1 if fails else 0)


func bone() -> void:
	fight(&"boss1", 7)
	var k: SkeletonKing = m.boss
	ok(run(4, func() -> bool: return not k.cast.is_empty()) and absf(s.time - 3.0) < 0.1, "the King raises a bone 3 s in (%.2f)" % s.time)
	var at := m.pos()
	run(1.9)
	ok(m.pos() == at and heard(&"bone_launch").size() == 1 and heard(&"spell_hurt").is_empty(), "he stands still, and it leaves his hand before it lands")
	run(0.2)
	var hit: Array = heard(&"spell_hurt")
	ok(hit.size() == 1 and hit[0][1].dmg >= 15 and hit[0][1].dmg <= 26, "it hits you where you stand (%s)" % [hit[0][1].dmg if hit else "-"])
	ok(run(6, func() -> bool: return not k.cast.is_empty()) and absf(s.time - 10.0) < 0.3, "the next one 5 s later")
	p.x = m.x - 130.0
	run(2.1)
	ok(heard(&"bone_land")[1][1].how == &"miss" and heard(&"spell_hurt").size() == 1, "out of range when it lands: it falls short")
	p.x = m.x - 20.0
	run(6, func() -> bool: return not k.cast.is_empty())
	run(1)
	m.stun = 2.0
	var broke := s.time
	run(0.1)
	ok(k.cast.is_empty() and heard(&"boss_interrupted").size() == 1, "a stun breaks it")
	run(9, func() -> bool: return not k.cast.is_empty())
	ok(s.time - broke > 6.8, "and he waits 5 s after the stun (%.1f)" % (s.time - broke))
	run(2.1)
	m.aslow = 60.0
	m.aslow_x = 1.6
	run(9, func() -> bool: return not k.cast.is_empty())
	run(2.5)
	ok(heard(&"spell_hurt").size() == 3, "a slowed swing doesn't slow the throw")
	m.slow_cast = true
	run(9, func() -> bool: return not k.cast.is_empty())
	run(3.0)
	ok(not k.cast.is_empty() and run(0.3) and k.cast.is_empty(), "a slowed mind does: 3.2 s")


func head() -> void:
	fight(&"boss1", 7, Vector2(20, 0))
	var k: SkeletonKing = m.boss
	run(0.5)
	m.hp = m.maxhp * 0.49
	run(0.1)
	var at := m.pos()
	var swings := heard(&"mob_swing").size()
	ok(heard(&"king_grips").size() == 1 and k.head_on, "at half health he grips his skull")
	m.stun = 1.0
	run(1.5)
	ok(k.bats.size() > 0 and m.pos() == at and not k.head_out, "the move runs on while he's stunned, standing still")
	run(0.3)
	ok(k.head_out and k.bats.size() == 3 and heard(&"mob_swing").size() == swings, "three bats out, then he fights on")
	run(5)
	var bat_ids := k.bats.map(func(b: MobModel) -> int: return b.id)
	var nips := heard(&"hurt").filter(func(e: Array) -> bool: return e[1].mob in bat_ids)
	ok(nips.size() >= 3 and nips.all(func(e: Array) -> bool: return e[1].dmg <= 4), "the bats nip (%d in 5 s)" % nips.size())
	ok(k.bats.all(func(b: MobModel) -> bool: return b.dist_to(p) < 30.0), "and circle close to you")
	var xp := p.xp
	Combat.hit_mob(s, k.bats[0], 5.0, &"direct", "test", p)
	ok(k.bats[0].dead and p.xp == xp, "one hit kills a bat, and it pays nothing")
	p.x = 40.0
	p.y = 40.0
	run(6)
	ok(k.bats[1].dist_to(p) < 40.0, "they come after you")
	run(20)
	ok(heard(&"king_grips").size() == 1, "he does it once a fight")


func bats_leave() -> void:
	fight(&"boss1", 7, Vector2(20, 0))
	var k: SkeletonKing = m.boss
	m.hp = m.maxhp * 0.4
	run(2.5)
	Combat.hit_mob(s, m, 99999.0, &"direct", "test", p)
	run(0.1)
	ok(m.dead and k.back.size() == 3 and s.mobs.size() == 1, "he dies: the bats are gone at once")
	ok(heard(&"mob_killed").size() == 1 and heard(&"mob_gone").size() == 3, "one kill paid, the bats left without one")
	fight(&"boss1", 7, Vector2(20, 0))
	k = m.boss
	m.hp = m.maxhp * 0.4
	run(1.0)
	Combat.player_die(s, p, m)
	run(1.5)
	ok(s.mobs.size() == 1 and heard(&"died").size() == 1, "you die: his bats go, even ones still to come")
	ok(run(10, func() -> bool: return m.state == &"idle") and m.hp == m.maxhp and not k.head_on and k.bolt == SkeletonKing.FIRST, "home again he is whole")
	Combat.respawn(s, p)
	p.hp = 5000.0
	p.x = m.x - 20.0
	p.y = m.y
	Combat.engage(s, m, p)
	m.hp = m.maxhp * 0.4
	run(2.5)
	ok(k.head_out and k.bats.size() == 3, "and can tear it off again")


func charge() -> void:
	fight(&"boarboss", 13, Vector2(40, 0))
	var b: BoarBoss = m.boss
	ok(run(5, func() -> bool: return b.phase == &"back") and absf(s.time - 4.0) < 0.1, "the Boar Boss trots back 4 s in")
	run(2, func() -> bool: return b.phase == &"wind")
	ok(m.dist_to(p) > 50.0, "to 4 tiles off (%.0f px)" % m.dist_to(p))
	run(0.3)
	p.y += 20.0
	run(0.1)
	ok(b.lane.dot((p.pos() - m.pos()).normalized()) > 0.999 and not b.locked, "he turns with you")
	ok(run(0.3, func() -> bool: return b.locked), "then locks")
	log.clear()
	var hp := p.hp
	ok(run(2, func() -> bool: return b.phase == &"") and heard(&"boar_charge_hit").size() == 1 and p.hp < hp, "stand in his lane and he rams you (%d)" % (hp - p.hp))
	ok(heard(&"hurt")[0][1].what == "charge" and m.atk > 1.8, "a big hit, then his ordinary swing starts over")
	# Step out of it, the way the sim's player does.
	log.clear()
	var bot := Bot.new(s, a, p)
	var seen := {}
	for i in 30 * 12:
		Dodge.act(bot)
		a.step(GameState.TICK)
		seen[b.phase] = s.time
		if b.phase == &"open":
			break
	ok(heard(&"boar_charge_hit").is_empty() and seen.has(&"run") and seen.has(&"skid"), "step out of his lane: he runs past and skids")
	var at := m.pos()
	log.clear()
	run(1.9)
	ok(b.phase == &"open" and m.pos() == at and heard(&"mob_swing").is_empty(), "and stands open for 2 s")
	run(0.2)
	ok(b.phase == &"", "then fights on")
	# Two players in one lane: whoever he runs into takes it.
	fight(&"boarboss", 13, Vector2(70, 0))
	b = m.boss
	var q := Progress.new_player(s, warrior, 13, p.pos() + Vector2(0, 6))
	q.hp = 5000.0
	run(9, func() -> bool: return b.phase == &"run")
	run(2, func() -> bool: return b.phase == &"")
	ok(heard(&"boar_charge_hit").size() == 2, "two of you in his lane: both are hit")


func charge_ends() -> void:
	# A wall behind you, and you step aside at the last moment.
	fight(&"boarboss", 13, Vector2(66, 0))
	var b: BoarBoss = m.boss
	m.x = 100.0
	p.x = 30.0
	run(9, func() -> bool: return b.phase == &"run")
	p.y += 60.0
	ok(run(2, func() -> bool: return b.phase == &"stun") and heard(&"boar_crash").size() == 1, "into the wall: he is stunned")
	log.clear()
	run(2.9)
	ok(m.stun > 0.0 and heard(&"mob_swing").is_empty(), "for 3 s")
	run(0.2)
	ok(b.phase == &"" and m.stun <= 0.0 and b.cd > 1.5, "and 2 s more before the next charge (%.1f)" % b.cd)
	for how: String in ["stun", "root"]:
		fight(&"boarboss", 13, Vector2(80, 0))
		b = m.boss
		run(6, func() -> bool: return b.phase == &"wind")
		run(0.7)
		m.set(how, 1.0)
		run(0.1)
		ok(b.phase == &"" and b.cd > 2.8 and heard(&"boar_charge_broken").size() == 1, "a %s spends the charge" % how)
		log.clear()
		ok(run(5, func() -> bool: return b.phase != &"") and s.time > 3.0, "he tries again")
	# Rule c, and home again.
	fight(&"boarboss", 13, Vector2(60, 0))
	b = m.boss
	var sp := SpawnPoint.new()
	sp.type = &"boar"
	sp.x = 360.0
	sp.y = 40.0
	sp.lv = Vector2i(11, 11)
	sp.timer = 1.0
	s.spawns.append(sp)
	run(3)
	ok(sp.mob == null, "the cave's boars don't come back while he fights")
	run(6, func() -> bool: return b.phase == &"wind")
	Combat.player_die(s, p, m)
	run(0.1)
	ok(sp.mob != null and b.phase == &"", "they do as soon as it's over, and he drops the charge")
	ok(run(20, func() -> bool: return m.state == &"idle") and b.cd == BoarBoss.FIRST and m.hp == m.maxhp, "home again: the first charge is 4 s away")
