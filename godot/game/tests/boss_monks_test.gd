extends SceneTree
## The Drowned Prior and the Bellringer (rules/bosses/monk.gd, prior.gd, bellringer.gd), in a plain room with no screen:
##   godot --headless --path godot -s res://game/tests/boss_monks_test.gd
## Their numbers are copied from js/data/mobs.js here, so it runs without the generated Dungeon 1 data.

const Prior := preload("res://game/rules/bosses/prior.gd")
const Bell := preload("res://game/rules/bosses/bellringer.gd")
const NUMBERS := {   # hp, per level, damage, per level, speed, aggro, armor, reach, rank, kind
	&"prior": [230, 58, 5, 2, 23, 60, 0.1, 26, MonsterDef.Rank.NAMED, &"grasp"],
	&"bellringer": [210, 54, 5.6, 2.2, 25, 58, 0.15, 25, MonsterDef.Rank.NAMED, &"toll"],
	&"dead": [51, 21, 4.4, 1.75, 25, 48, 0, 16, MonsterDef.Rank.NORMAL, &""],
}
var fails := 0
var t := RulesTuning.load_default()
var warrior: ClassDef = load("res://game/data/generated/classes/warrior.tres")
var s: GameState
var a: HostAuthority
var p: PlayerModel
var m: MobModel
var log: Array


class Turns:                          # stands in for Brother Iris's shared turn-taker
	extends RefCounted
	var turn: StringName = &"grasp"
	var did: Array = []
	func may_cast(k: StringName) -> bool: return k == turn
	func did_cast(k: StringName) -> void: did.append(k)


func ok(c: bool, what: String) -> void:
	print(("ok   " if c else "FAIL ") + what)
	fails += 0 if c else 1


static func def(id: StringName) -> MonsterDef:
	var n: Array = NUMBERS[id]
	var d := MonsterDef.new()
	d.id = id
	d.display_name = id
	d.hp = n[0]
	d.hp_per_level = n[1]
	d.damage = n[2]
	d.damage_per_level = n[3]
	d.speed = n[4]
	d.aggro = n[5]
	d.armor = n[6]
	d.reach = n[7]
	d.rank = n[8]
	for k: StringName in [n[9], &"chase_and_swing"]:
		if k != &"":
			var b := BehaviourDef.new()
			b.kind = k
			b.can_end_tick = true
			d.behaviours.append(b)
	return d


## A room with one monk in it, chasing a level 15 Warrior `away` px to his left.
func fight(id: StringName, away := 40.0, wet := false) -> void:
	s = GameState.new(t)
	s.rng.seed_to(7)
	s.set_map(GameMap.arena())
	if wet:
		s.map.slow_tile.fill(1)
	for k: StringName in NUMBERS:
		s.monsters[k] = def(k)
	a = HostAuthority.new(s)
	p = Progress.new_player(s, warrior, 15, Vector2(200, 168))
	log = []
	s.events.listen(func(k: StringName, d: Dictionary) -> void: log.append([k, d]))
	var sp := SpawnPoint.new()
	sp.type = id
	sp.x = 200.0 + away
	sp.y = 168.0
	sp.lv = Vector2i(15, 15)
	sp.no_respawn = true
	m = s.spawn(sp)
	Combat.engage(s, m, p)


## Steps until `until`; he's kept from walking and swinging, and you're kept alive, so only the move is tested.
func run(secs: float, until := Callable(), pin := true) -> bool:
	for i in int(secs * 30):
		if pin and not m.dead:
			m.root = 1.0
			m.atk = 9.0
		if pin and not p.dead:
			p.hp = p.max_hp()
		a.step(GameState.TICK)
		if until.is_valid() and until.call():
			return true
	return not until.is_valid()


func heard(k: StringName) -> Array:
	return log.filter(func(e: Array) -> bool: return e[0] == k).map(func(e: Array) -> Dictionary: return e[1])


func casting() -> bool:
	return not m.boss.cast.is_empty()


func _initialize() -> void:
	grasp()
	dead_rise()
	toll()
	cover()
	vanish()
	finale()
	print("monk checks: %d failed" % fails)
	quit(1 if fails else 0)


func grasp() -> void:
	fight(&"prior")
	ok(run(6, casting) and absf(s.time - 5.0) < 0.1, "the Prior's first Grasp starts 5 s in (%.2f)" % s.time)
	var spots: Array = m.boss.cast.spots
	ok(spots.size() == 3 and spots[0] == p.pos(), "three spots, the first under you %s" % [spots])
	run(2, func() -> bool: return not casting())
	ok(heard(&"grasp_lands")[0].caught == [p.id] and p.slow_x == Prior.MIRE_SLOW and heard(&"spell_hurt").size() == 1, "standing on it: hit once and slowed hard")
	ok(run(10, casting), "and again 9 s later")
	p.x -= 60.0
	p.y += 40.0
	run(2, func() -> bool: return not casting())
	ok(heard(&"grasp_lands")[1].caught.is_empty() and heard(&"spell_hurt").size() == 1, "stepping off all three: nothing")
	run(10, casting)
	m.stun = 2.0
	run(0.1)
	ok(not casting() and heard(&"boss_interrupted").size() == 1 and absf(m.boss.cd - 5.4) < 0.01, "a stun breaks it off, the next comes sooner")
	run(3)
	ok(heard(&"grasp_lands").size() == 2, "a broken Grasp never lands")


func dead_rise() -> void:
	fight(&"prior", 40, true)
	run(13)
	var r: Array = heard(&"rises")
	ok(r.size() == 1 and s.mob(r[0].mob).lv == 14 and s.mob(r[0].mob).state == &"chase", "in water: one of his dead climbs out after 12 s, after you")
	var o := s.mob(r[0].mob)
	o.pdmg = 1.0
	KillPayout.kill(s, o, p)
	var pay: Dictionary = heard(&"mob_killed")[0]
	ok(pay.xp > 0 and pay.coin == 0 and pay["items"].is_empty(), "it pays XP but no loot")
	run(50)
	ok(heard(&"rises").size() == 2, "two a fight, no more")
	Combat.player_die(s, p, m)
	run(10, func() -> bool: return m.state == &"idle", false)
	run(0.1)
	ok(m.state == &"idle" and s.mobs.size() == 1 and m.boss.rise_n == 0 and m.boss.cd == Prior.GRASP.first and not casting(), "you fall: he's home, his dead gone, all as at the start")
	fight(&"prior")
	run(14)
	ok(heard(&"rises").is_empty(), "on dry floor none rise")


## The first toll with you standing `away` px off; `mid` runs while the bar fills. Returns what it did.
func one_toll(away: float, mid := Callable()) -> Dictionary:
	fight(&"bellringer", away)
	run(6, casting)
	if mid.is_valid():
		mid.call()
	run(5, func() -> bool: return not heard(&"toll_meets").is_empty())
	return heard(&"toll_meets")[0] if not heard(&"toll_meets").is_empty() else {"how": &""}


func toll() -> void:
	var e := one_toll(30)
	ok(e.how == &"stun" and absf(heard(&"player_stunned")[0].secs - (3.0 - 2.0 * 30 / 36)) < 0.01, "the Toll close in: stunned, longer the closer")
	var near: int = heard(&"spell_hurt")[0].dmg
	e = one_toll(100)
	var t0: float = heard(&"toll_rings")[0].ring.t0
	ok(e.how == &"slow" and absf(s.time - t0 - 100.0 / 90) < 0.1, "further out it hits when the line reaches you, and slows")
	ok(p.stun_t == 0.0 and absf(p.slow_x - (1.0 - 0.5 * (1.0 - 64.0 / 114))) < 0.01 and heard(&"spell_hurt")[0].dmg < near, "fainter with distance (%d, %d close in)" % [heard(&"spell_hurt")[0].dmg, near])
	e = one_toll(40, func() -> void: p.x -= 120.0)
	ok(e.how == &"far" and heard(&"spell_hurt").is_empty(), "out of its reach: nothing")
	e = one_toll(110, func() -> void:
		run(3, func() -> bool: return not casting())
		run(0.8)
		p.x = m.x - 30.0)
	ok(e.how == &"slipped" and heard(&"spell_hurt").is_empty(), "blinking inside the line: nothing")
	e = one_toll(100, func() -> void: m.stun = 2.0)
	ok(e.how == &"" and heard(&"boss_interrupted").size() == 1, "a stun breaks it off: no wave")
	e = one_toll(100, func() -> void:
		run(3, func() -> bool: return not casting())
		m.stun = 2.0)
	ok(e.how == &"slow", "stunning him once it rolls doesn't stop the wave")


func cover() -> void:
	var pillar := func() -> void:
		s.map.wall_tile[10 * s.map.w + 15] = 1        # x 240-256, between you (200) and him (300)
		s.map.pillar_tile.resize(s.map.wall_tile.size())
		s.map.pillar_tile[10 * s.map.w + 15] = 1
	fight(&"bellringer", 100)
	pillar.call()
	run(8, func() -> bool: return not heard(&"toll_meets").is_empty())
	var e: Dictionary = heard(&"toll_meets")[0]
	ok(e.how == &"cover" and e.cover == &"pillar" and heard(&"spell_hurt").is_empty(), "behind a pillar the toll breaks on it")
	var r: Dictionary = heard(&"toll_rings")[0].ring
	ok(r.hits.size() == 1 and r.cut[Bell.RAYS / 2] == 46.0, "the wave knows where it was stopped %s" % [r.hits])
	fight(&"bellringer", 100)
	pillar.call()
	p.y += 50.0
	run(8, func() -> bool: return not heard(&"toll_meets").is_empty())
	ok(heard(&"toll_meets")[0].how == &"slow", "beside it you're not sheltered")
	if not AreaStore.has("dungeon1_f2"):
		print("skip the foundry's own cover: no dungeon1_f2 data here (tools/godot_import_map.py dungeon1_f2)")
		return
	var f := AreaStore.load_map("dungeon1_f2", t)
	ok(f.heavy_at(256, 600) == &"fallen bell" and f.heavy_at(176, 565) == &"bell mould" and f.heavy_at(13 * 16 + 8, 36 * 16 + 8) == &"pillar" and f.heavy_at(280, 538) == &"",
		"the foundry's bell, mould and pillars are cover")


func vanish() -> void:
	for id: StringName in [&"prior", &"bellringer"]:
		fight(id, 60)
		var seen: Array = []
		s.world_reactions.append(func(_s: GameState, q: MobModel, _p: PlayerModel) -> void: seen.append(q.type))
		run(6, casting)
		m.pdmg = m.maxhp
		m.hp = 10.0
		Combat.hit_mob(s, m, 500, &"direct", "Strike", p)
		var v: Array = heard(&"boss_vanished")
		ok(v.size() == 1 and v[0].mob == m.id and m.dead and not casting() and p.target_id != m.id, "%s: a hit past a quarter and he wails and is gone" % id)
		run(0.1)
		ok(s.mobs.is_empty() and heard(&"mob_killed").is_empty() and seen.is_empty(), "  out of the fight, but the kill waits")
		run(v[0].secs - 0.2)
		ok(heard(&"mob_killed").is_empty(), "  still waiting while he goes")
		run(0.3)
		ok(heard(&"mob_killed").size() == 1 and heard(&"mob_killed")[0].xp > 0 and seen == [id], "  then it counts, once, and the world hears")
		run(2)
		var met: Array = heard(&"toll_meets")
		if id == &"bellringer":
			ok(met.size() == 1 and met[0].how == &"slow" and m.boss.rings.is_empty(), "  his last toll is a real one")
		ok(heard(&"spell_hurt").size() == (1 if id == &"bellringer" else 0), "  and the broken cast never lands")
	fight(&"bellringer", 20)
	Combat.hit_mob(s, m, m.maxhp * 0.74 / warrior.params.get("tierX", 1.0) / t.crit_x, &"direct", "Strike", p)
	ok(not m.dead, "above a quarter he stays")
	m.hp = 1.0
	Combat.hit_mob(s, m, 5, &"direct", "Strike", p)
	run(2)
	ok(heard(&"toll_meets")[0].how == &"slow", "his last toll never stuns, even close in")


func finale() -> void:
	for id: StringName in [&"prior", &"bellringer"]:
		fight(id, 60)
		var turns := Turns.new()
		turns.turn = &"none"
		m.boss.finale = true
		m.boss.turns = turns
		run(7)
		ok(heard(&"boss_cast").is_empty() and is_equal_approx(m.def.damage, NUMBERS[id][2] * 0.75) and s.monsters[id].damage == float(NUMBERS[id][2]), "%s returning: waits for his turn, hits softer" % id)
		turns.turn = m.boss.kind
		run(0.1)
		turns.turn = &"none"
		run(2)
		ok(turns.did == [m.boss.kind], "  casts on his turn and passes it on")
		m.pdmg = m.maxhp
		m.hp = 5.0
		Combat.hit_mob(s, m, 500, &"direct", "Strike", p)
		ok(heard(&"boss_vanished").is_empty() and heard(&"mob_killed").size() == 1 and heard(&"mob_killed")[0].coin == 0, "  dies for good, no loot")
