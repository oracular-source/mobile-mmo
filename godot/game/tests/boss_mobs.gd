extends RefCounted
## The two bosses and their helpers for tests, with the numbers of js/data/mobs.js:47,91,92 written out, so a test runs
## before the converter covers their areas. No loot tables.


static func put(s: GameState) -> void:
	var boss := _def(&"boss1", "the Skeleton King", 247, 44, 6.5, 2.4, 27, 70, 0.1, 19, MonsterDef.Rank.BOSS)
	boss.behaviours.push_front(_step(&"boss_think"))
	var bat := _def(&"kbat", "a crypt bat", 1, 0, 0.6, 0.25, 40, 90, 0.0, 12, MonsterDef.Rank.NORMAL)
	bat.behaviours.push_front(_step(&"swoop"))
	bat.gives_xp = false
	for d: MonsterDef in [boss, bat,
			_def(&"boarboss", "Boar Boss", 222, 56, 6, 2.3, 30, 60, 0.15, 37, MonsterDef.Rank.NAMED),
			_def(&"boar", "a thornback boar", 20, 9, 2, 1, 30, 40, 0.0, 14, MonsterDef.Rank.NORMAL)]:   # stand-in numbers: it only has to come back
		s.monsters[d.id] = d


static func _def(id: StringName, title: String, hp: float, hpl: float, dmg: float, dmgl: float, spd: float, aggro: float,
		armor: float, reach: float, rank: MonsterDef.Rank) -> MonsterDef:
	var d := MonsterDef.new()
	d.id = id
	d.display_name = title
	d.hp = hp
	d.hp_per_level = hpl
	d.damage = dmg
	d.damage_per_level = dmgl
	d.speed = spd
	d.aggro = aggro
	d.armor = armor
	d.reach = reach
	d.rank = rank
	d.behaviours.append(_step(&"chase_and_swing"))
	return d


static func _step(kind: StringName) -> BehaviourDef:
	var b := BehaviourDef.new()
	b.kind = kind
	b.can_end_tick = true
	return b
