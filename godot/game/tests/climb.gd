extends SceneTree
## The Zone 1 climb on Godot's rules, level 1 to 14, the way js/sim.js runClimb walks it without gear: the same areas, sweeps,
## leave levels, pulls and rests, so tools/climb.py (gear=False) can stand beside it (XPGODOT1). Not a real playthrough: every pull
## is a fight in the arena, the walk between two is straight-line x1.4. XP is what the kills really paid, quests are left out (both).
##   godot --headless --path godot -s res://game/tests/climb.gd -- --cls warrior,wizard --seeds 2
## Prints minutes and kills at each level and writes /tmp/godot_climb.json.

const AREAS := ["crossroads", "rat_tunnel", "graveyard", "crypt", "wolfwood", "chapel"]
const STAY := {"crossroads": 3, "rat_tunnel": 7, "graveyard": 8, "crypt": 9, "wolfwood": 12, "chapel": 14}
const SWEEPS := 4
const HOP := 30.0
const DEATH := 25.0
const KEY := {"rat_tunnel": 0, "crypt": 0}           # their named come back only for a key: once is enough here
const GOAL := 14

var tuning := RulesTuning.load_default()
var maps := {}
var speed := 0.0


func _initialize() -> void:
	var a := {}
	var u := OS.get_cmdline_user_args()
	for i in range(0, u.size() - 1, 2):
		a[u[i].trim_prefix("--")] = u[i + 1]
	var out := {}
	for cls: String in str(a.get("cls", "warrior")).split(","):
		out[cls] = []
		for seed_n in int(a.get("seeds", 1)):
			var r := _climb(cls, seed_n + 1)
			out[cls].append(r)
			print("%-12s %.2f h  fight %.2f rest %.2f  %d kills %d deaths  minutes at each level %s" % [cls, r.min / 60.0, r.fight / 60.0, r.rest / 60.0,
				r.kills, r.deaths, str(r.levels.map(func(l: Array) -> int: return roundi(l[1])))])
	FileAccess.open("/tmp/godot_climb.json", FileAccess.WRITE).store_string(JSON.stringify(out))
	quit()


## One area's pulls: camps together, easiest first, named last (sim.js climbGroups).
func _pulls(id: String) -> Array:
	if not maps.has(id):
		var s := GameState.new(tuning)
		s.enter_area(id)
		var by := {}
		for sp in s.spawns:
			var k := sp.group if sp.group != "" else "s%d" % sp.index
			if not by.has(k):
				by[k] = []
			by[k].append(sp)
		var gs: Array = by.values()
		var plain := gs.filter(func(g: Array) -> bool: return not _named(g))
		var order := range(plain.size())
		order.sort_custom(func(x: int, y: int) -> bool: return x < y if plain[x][0].lv.x == plain[y][0].lv.x else plain[x][0].lv.x < plain[y][0].lv.x)
		maps[id] = [order.map(func(i: int) -> Array: return plain[i]) + gs.filter(_named), s.map.xp_area]
	return maps[id]


func _named(g: Array) -> bool:
	return g.any(func(sp: SpawnPoint) -> bool: return sp.named)


func _climb(cls: String, seed_n: int) -> Dictionary:
	var c := {"cls": cls, "seed": seed_n, "lvl": 1, "xp": 0, "sec": 0.0, "fight": 0.0, "rest": 0.0, "kills": 0, "deaths": 0, "fights": 0, "levels": [[1, 0.0, 0]], "seen": {}, "lost": {}}
	var dice := RandomNumberGenerator.new()
	dice.seed = seed_n
	for lap in 12:
		var before: int = c.fights
		for id: String in AREAS:
			for n in SWEEPS:
				var f: int = c.fights
				_area(c, id, dice)
				if c.lvl >= GOAL or c.fights == f or c.lvl >= STAY[id]:
					break
			if c.lvl >= GOAL:
				break
		if c.lvl >= GOAL or c.fights == before:
			break
	return {"min": c.sec / 60.0, "fight": c.fight / 60.0, "rest": c.rest / 60.0, "kills": c.kills, "deaths": c.deaths, "lvl": c.lvl, "levels": c.levels}


func _area(c: Dictionary, id: String, dice: RandomNumberGenerator) -> void:
	var here := _pulls(id)
	var at := Vector2.INF
	for gi: int in here[0].size():
		var g: Array = here[0][gi]
		var lvs := g.map(func(sp: SpawnPoint) -> int: return dice.randi_range(sp.lv.x, sp.lv.y))
		var top: int = lvs.max()
		var named := _named(g)
		var key := "%s:%d" % [id, gi]
		if top > c.lvl + (1 if named else 2) or top < c.lvl - 3 or int(c.lost.get(key, 0)) >= c.lvl or named and c.seen.has(key) and KEY.has(id):
			continue
		if at == Vector2.INF:
			c.sec += HOP
		else:
			c.sec += at.distance_to(Vector2(g[0].x, g[0].y)) * 1.4 / speed
		at = Vector2(g[0].x, g[0].y)
		var won := false
		for tries in 2:
			won = _fight(c, g, lvs, here[1], named)
			if won or c.lvl >= GOAL:
				break
		if named and won:
			c.seen[key] = 1
		if not won:
			c.lost[key] = c.lvl


## One pull in the arena, then the rest to 80%; the kills pay as they do in the game, by the area it stands in.
func _fight(c: Dictionary, g: Array, lvs: Array, xp_area: String, named: bool) -> bool:
	c.fights += 1
	var s := GameState.new(tuning)
	s.rng.seed_to(c.seed * 104729 + c.fights)
	s.set_map(GameMap.arena())
	s.map.xp_area = xp_area
	var auth := HostAuthority.new(s)
	var p := Progress.new_player(s, load("res://game/data/generated/classes/%s.tres" % c.cls), c.lvl, s.map.start)
	speed = tuning.player_speed
	p.xp_frozen = true
	var paid := [0, 0]
	s.events.listen(func(kind: StringName, d: Dictionary) -> void:
		if kind == &"mob_killed":
			paid[0] += int(d.xp)
			paid[1] += 1)
	var path := "res://game/tests/bots/%s.gd" % c.cls
	var bot: RefCounted = load(path if ResourceLoader.exists(path) else "res://game/tests/warrior_bot.gd").new(s, auth, p)
	var t := 0.0
	while t < 15.0 and bot.has_method("prep") and not bot.prep():
		auth.step(GameState.TICK)
		t += GameState.TICK
	p.hp = p.max_hp()
	p.mp = p.max_mp()
	p.sit = false
	for i in g.size():
		var sp := SpawnPoint.new()
		sp.type = g[i].type
		sp.x = p.x + 80.0 + i * 14.0
		sp.y = p.y + (14.0 if i > 0 else 0.0)
		sp.lv = Vector2i(lvs[i], lvs[i])
		sp.group = "pull" if g.size() > 1 else ""
		sp.no_respawn = true
		s.spawns.append(sp)
		s.spawn(sp).at_pull = true
	t = 0.0
	var limit := 420.0 if named else 240.0
	while t < limit and not p.dead and _left(s, p):
		bot.think()
		auth.step(GameState.TICK)
		t += GameState.TICK
	c.sec += t
	c.fight += t
	var won := not p.dead and t < limit
	if won:
		auth.submit(p.id, Intent.steer(Vector2.ZERO))
		var r := 0.0
		while r < 600.0 and (p.hp < 0.8 * p.max_hp() or p.cls.has_mana and p.mp < 0.8 * p.max_mp()):
			p.sit = true
			auth.step(GameState.TICK)
			r += GameState.TICK
		c.sec += r
		c.rest += r
	elif p.dead:
		c.deaths += 1
		c.sec += DEATH
	c.kills += paid[1]
	c.xp += paid[0]
	while c.lvl < tuning.level_cap and c.xp >= tuning.need(c.lvl):
		c.xp -= tuning.need(c.lvl)
		c.lvl += 1
		c.levels.append([c.lvl, c.sec / 60.0, c.kills])
	return won


static func _left(s: GameState, p: PlayerModel) -> bool:
	return s.mobs.any(func(m: MobModel) -> bool: return not m.dead) or p.pets.any(func(q: PetModel) -> bool: return q.is_charm())
