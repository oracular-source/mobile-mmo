class_name Progress
extends RefCounted
## Levels (combat.js:170 levelUps): XP in hand past the level's need turns into levels, new spells and full health.


## quiet: the caller sends the level_up events itself (a kill sends them after its mob_killed, so XP shows first).
static func level_ups(s: GameState, p: PlayerModel, quiet := false) -> Array[int]:
	var t := s.tuning
	var gained: Array[int] = []
	while p.lvl < t.level_cap and p.xp >= t.need(p.lvl):
		p.xp -= t.need(p.lvl)
		p.lvl += 1
		p.hp = Rules.max_hp(p.cls, p.lvl)
		p.mp = Rules.max_mp(p.cls, p.lvl)
		p.rebuild_abilities()
		p.sync_bar()
		gained.append(p.lvl)
		if not quiet:
			emit_level(s, p, p.lvl)
	return gained


static func emit_level(s: GameState, p: PlayerModel, lv: int) -> void:
	var learned: Array[StringName] = []
	for a in p.cls.abilities:
		if a.level == lv:
			learned.append(a.id)
	s.events.emit(&"level_up", {"player": p.id, "lv": lv, "learned": learned})


## A new character of a class at a level (the sim's resetPlayer, a fresh save): full health, main attack on the bar.
static func new_player(s: GameState, cls: ClassDef, lv: int, at: Vector2) -> PlayerModel:
	var p := PlayerModel.new()
	p.id = s.new_id()
	p.cls = cls
	p.lvl = lv
	p.rebuild_abilities()
	p.loadout = [StringName(cls.loadout[0])]
	p.sync_bar()
	p.hp = Rules.max_hp(cls, lv)
	p.mp = Rules.max_mp(cls, lv)
	p.x = at.x
	p.y = at.y
	s.players[p.id] = p
	return p


## combat.js:452 soulTick: walk into a soul you left and its XP is yours again.
static func soul_tick(s: GameState, p: PlayerModel) -> void:
	for i in range(p.souls.size() - 1, -1, -1):
		var q: Dictionary = p.souls[i]
		if q.area == s.map.id and Vector2(p.x - q.x, p.y - q.y).length() <= s.tuning.soul_touch:
			p.xp += int(q.xp)
			p.souls.remove_at(i)
			s.events.emit(&"soul_back", {"player": p.id, "xp": q.xp, "x": q.x, "y": q.y})
			level_ups(s, p)
			return                               # one a tick: two on one spot come back a moment apart
