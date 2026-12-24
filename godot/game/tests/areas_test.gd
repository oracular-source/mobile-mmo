extends SceneTree
## Zone 1 end to end, on the real rules with no screen:  godot --headless --path godot -s res://game/tests/areas_test.gd
## 1. Every area loads and every way out takes you where it says, onto open ground (and the way back exists).
## 2. Every kind of monster in every area fights a Warrior for a few seconds: nothing breaks, someone gets hurt.
## Errors from the engine (a missing picture, a bad behaviour) show in the output; run it and look for "ERROR".

const AREAS := ["crossroads", "rat_tunnel", "graveyard", "crypt", "wolfwood", "boar_cave", "chapel", "town1", "dungeon1", "dungeon1_f2"]
var fails := 0
var t := RulesTuning.load_default()
var warrior: ClassDef = load("res://game/data/generated/classes/warrior.tres")


func ok(c: bool, what: String) -> void:
	if not c:
		print("FAIL " + what)
	fails += 0 if c else 1


func world(area: String, lv := 1) -> Array:
	var s := GameState.new(t)
	s.rng.seed_to(11)
	s.enter_area(area)
	var a := HostAuthority.new(s)
	var p := Progress.new_player(s, warrior, lv, s.map.start)
	return [s, a, p]


func _initialize() -> void:
	for id in AREAS:
		ok(AreaStore.has(id), "%s is imported" % id)
		exits(id)
	for id in AREAS:
		fights(id)
	print("areas checks: %d failed" % fails)
	quit(1 if fails else 0)


## Stand on each way out (or push into the hole) and see where you come out.
func exits(id: String) -> void:
	var w := world(id, 15)
	var s: GameState = w[0]
	var a: HostAuthority = w[1]
	var p: PlayerModel = w[2]
	var n := 0
	for e: Dictionary in s.map.exits.duplicate():
		if not AreaStore.has(e.to):
			continue
		s.enter_area(id)
		s.mobs.clear()
		s.spawns.clear()
		p.exit_guard = -1
		p.at_exit = -1
		if e.get("rim", false):
			Travel.place(s, p, Vector2(e.pit_center[0], e.pit_center[1] + 14.0))
			a.submit(p.id, Intent.tap_ground(Vector2(e.pit_center[0], e.pit_center[1])))
		else:
			var tile: Array = e.trigger_tiles[e.trigger_tiles.size() / 2]
			Travel.place(s, p, Vector2(tile[0] * 16 + 8, tile[1] * 16 + 8))
		var went := false
		for i in 300:
			a.step(GameState.TICK)
			if s.map.id == e.to:
				went = true
				break
		ok(went, "%s: the way out %s takes you to %s" % [id, e.name, e.to])
		if went:
			ok(not s.map.blocked(p.x, p.y), "%s -> %s by %s: you land on open ground (%s)" % [id, e.to, e.name, p.pos()])
			ok(s.map.exits.any(func(q: Dictionary) -> bool: return q.to == id), "%s has a way back to %s" % [e.to, id])
			n += 1
		a.submit(p.id, Intent.stop())
	print("%s: %d ways out walked" % [id, n])


## One of each kind, pulled and fought a few seconds.
func fights(id: String) -> void:
	var kinds := {}
	var w0 := world(id)
	for sp in (w0[0] as GameState).spawns:
		kinds[sp.type] = sp
	for type: StringName in kinds:
		var sp: SpawnPoint = kinds[type]
		var w := world(id, clampi(sp.lv.x, 1, 15))
		var s: GameState = w[0]
		var a: HostAuthority = w[1]
		var p: PlayerModel = w[2]
		var m: MobModel = null
		for q in s.mobs:
			if q.type == type:
				m = q
		if m == null:
			continue                          # a rare or a summoned named isn't out at the start
		p.hp = 100000.0
		Travel.place(s, p, m.pos() + Vector2(m.reach() - 2.0, 0))
		if s.map.blocked(p.x, p.y):
			Travel.place(s, p, m.pos())
		p.target_id = m.id
		p.auto_attack = true
		Combat.engage(s, m, p)
		var n := {"hurt": 0, "hit": 0}           # a lambda gets copies of plain locals, so count in a dictionary
		s.events.listen(func(k: StringName, d: Dictionary) -> void:
			if k == &"hurt":
				n.hurt += 1
			elif k == &"hit" and d.mob == m.id:
				n.hit += 1)
		a.submit(p.id, Intent.auto_attack(true))
		for i in 30 * 8:
			a.step(GameState.TICK)
		ok(n.hurt > 0 or m.dead, "%s: %s fights back (hurt %d)" % [id, type, n.hurt])
		ok(n.hit > 0, "%s: the Warrior hits %s" % [id, type])
	print("%s: %d kinds fought" % [id, kinds.size()])
