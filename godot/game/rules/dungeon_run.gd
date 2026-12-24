class_name DungeonRun
extends RefCounted
## One visit to an instanced dungeon (js/world.js enterZone, `instance`): coming in from outside starts it fresh; going
## between its floors keeps it, so what you killed stays dead and opened ways stay open. GameState.run = area id -> notes.


static func entering(s: GameState, from: String, to: String) -> void:
	var inside := func(id: String) -> bool: return s._areas.has(id) and (s._areas[id][0] as GameMap).instance
	if not inside.call(to):
		s.run = {}
	elif not inside.call(from):
		s.run = {"t0": s.time}


static func note(s: GameState, what: String) -> void:
	if s.map.instance:
		s.run.get_or_add(s.map.id, {})[what] = true


static func has(s: GameState, what: String) -> bool:
	return s.run.get(s.map.id, {}).has(what)


static func fell(s: GameState, m: MobModel) -> void:
	if m.sp and s.spawns.has(m.sp):
		note(s, "mob%d" % m.sp.index)


## Killed earlier this run: it doesn't come back until the next.
static func gone(s: GameState, sp: SpawnPoint) -> bool:
	if not has(s, "mob%d" % sp.index):
		return false
	sp.timer = INF
	return true
