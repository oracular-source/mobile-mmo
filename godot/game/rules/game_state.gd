class_name GameState
extends RefCounted
## Everything that is true about the game right now, in one place. Only rules code changes it, and only inside
## Authority.step. No nodes, no screen: a sim, a test, a phone or a server can each hold one.

const TICK := 1.0 / 30.0             # sim.js SIM_DT: 30 rules ticks a second on every screen

var time: float = 0.0                # game clock (seconds); nothing reads the real-world clock
var tick_n: int = 0
var rng := GameRng.new()
var tuning: RulesTuning
var events := RulesEvents.new()
var map: GameMap
var paths: Pathing
var players: Dictionary = {}         # id -> PlayerModel
var mobs: Array[MobModel] = []
var spawns: Array[SpawnPoint] = []
var monsters: Dictionary = {}        # type id -> MonsterDef
var grounds: Array[Dictionary] = []  # circles and traps on the floor (ground_effects.gd)
var timers: Array[Dictionary] = []   # {at, kind, data}: game-time timers (no Timer nodes, no setTimeout)
var travel: Dictionary = {}          # a trip asked for this tick {player, to, at}; Travel.apply carries it out after it
var _areas: Dictionary = {}          # area id -> [GameMap, Pathing]: areas already loaded, for walking back in
var folk: Array[FolkModel] = []      # townsfolk in this area (town/folk.gd)
var hazards: Array[Dictionary] = []  # rings of fire on the ground (behaviours/fire_ways.gd)
var world_reactions: Array[Callable] = []   # kill payout's last step: quest credit, seals, a finale (s, mob, player)
var next: Dictionary = {}            # area id -> GameState with nobody in it: what you see over a joined border (next_door.gd)
var worlds: Worlds                    # playing together: every area somebody is in (worlds.gd); null = alone
var group_n: int = 1                 # how many players the monsters here are tuned for (group_size.gd)
var ids: Array[int] = [1]            # the last id given out; worlds share one count, so nobody's id is anybody else's
var run := DungeonRun.new()          # the dungeon trip, and what every area's rooms remember (rules/dungeon/)
var rooms: AreaRooms                 # this area's doors, chests and water; null on a bare map (the sim's arena)
var gates: Dictionary = {}           # gates unbarred for good, for every character (saved)


func _init(t: RulesTuning) -> void:
	tuning = t
	world_reactions.append(AreaRooms.killed)
	world_reactions.append(Quests.killed)


func set_map(m: GameMap) -> void:
	map = m
	folk.clear()
	rooms = null
	paths = Pathing.new(m, tuning.wade)
	paths.warm()
	mobs.clear()
	spawns.clear()
	timers.clear()
	grounds.clear()


## Swaps in an area (loaded once, then kept) with all its monsters fresh, as walking in always did (world.js enterZone),
## except those already killed on this dungeon run (DungeonRun keeps that).
## Players are placed by Travel. False if the area isn't there.
func enter_area(id: String) -> bool:
	if not ready_area(id):
		return false
	if rooms:
		run.leaving(self)
	next.clear()
	map = _areas[id][0]
	paths = _areas[id][1]
	mobs.clear()
	spawns.clear()
	timers.clear()
	grounds.clear()
	hazards.clear()
	Folk.enter(self)
	load_spawns()
	run.enter(self)
	for sp in spawns:
		if sp.timer < INF:
			spawn(sp)
	return true


## Another world of the same game (worlds.gd): one clock, one count of ids, one memory of what areas remember.
func share(o: GameState) -> void:
	time = o.time
	tick_n = o.tick_n
	ids = o.ids
	_areas = o._areas
	gates = o.gates
	run.rooms_of = o.run.rooms_of


## Everything in another world, whoever is there included, is here now, and that one is empty.
func take_all(o: GameState) -> void:
	map = o.map
	paths = o.paths
	mobs = o.mobs
	spawns = o.spawns
	timers = o.timers
	grounds = o.grounds
	hazards = o.hazards
	folk = o.folk
	rooms = o.rooms
	run = o.run
	travel = {}
	group_n = o.group_n
	for pid: int in o.players:
		players[pid] = o.players[pid]
	o.players = {}
	o.mobs = []
	o.spawns = []
	o.timers = []
	o.grounds = []
	o.hazards = []
	o.folk = []
	o.rooms = null
	o.group_n = 1
	o.run = DungeonRun.new()
	o.run.rooms_of = run.rooms_of


## Two areas trade GameStates (next_door.gd): map, monsters, townsfolk and rooms; the players, the clock and the dungeon trip stay.
func trade(o: GameState) -> void:
	for f: StringName in [&"map", &"paths", &"mobs", &"spawns", &"timers", &"grounds", &"hazards", &"folk", &"rooms"]:
		var mine: Variant = get(f)
		set(f, o.get(f))
		o.set(f, mine)


## Every area as if never walked into: coming into a friend's game, and home again.
func forget_areas() -> void:
	if run.on:
		events.listeners.erase(run._hear)
	_areas = {}
	next.clear()
	rooms = null
	run = DungeonRun.new()


## Is that area a floor of the dungeon?
func has_instance(id: String) -> bool:
	return ready_area(id) and (_areas[id][0] as GameMap).instance


## Loads an area's map and walk grid if they aren't yet (then they are kept). False if the area isn't there.
func ready_area(id: String) -> bool:
	if not _areas.has(id):
		var m := AreaStore.load_map(id, tuning)
		if m == null:
			return false
		_areas[id] = [m, AreaStore.load_paths(m, tuning)]
	return true


## A loaded area's map, null if it isn't loaded.
func map_of(id: String) -> GameMap:
	return _areas[id][0] if _areas.has(id) else null


## The areas over an area's joined borders.
func neighbours_of(id: String) -> Array[String]:
	var out: Array[String] = []
	if ready_area(id):
		for j: Dictionary in map_of(id).joins:
			if AreaStore.has(j.map) and not out.has(j.map):
				out.append(j.map)
	return out


func new_id() -> int:
	ids[0] += 1
	return ids[0]


func player(pid: int) -> PlayerModel:
	return players.get(pid)


func mob(mid: int) -> MobModel:
	if mid < 0:
		return null
	for m in mobs:
		if m.id == mid:
			return m
	return null


## Living monsters within r of a spot. padded: a big monster counts from its edge, as melee reaches do.
func mobs_within(at: Vector2, r: float, padded := false, skip: MobModel = null) -> Array[MobModel]:
	return mobs.filter(func(m: MobModel) -> bool:
		return m != skip and not m.dead and m.pos().distance_to(at) <= r + (m.pad() if padded else 0.0))


func monster_def(type: StringName) -> MonsterDef:
	if not monsters.has(type):
		monsters[type] = load("res://game/data/generated/monsters/%s.tres" % type)
	return monsters[type]


func add_timer(delay: float, kind: StringName, data: Dictionary) -> void:
	timers.append({"at": time + delay, "kind": kind, "data": data})


## The area's spawn lines (area.json) as spawn points; each comes up at once (spawns.js runs spawn() on load).
func load_spawns() -> void:
	for s: Dictionary in map.spawns:
		var sp := SpawnPoint.new()
		sp.index = int(s.i)
		sp.type = StringName(s.type)
		sp.x = s.x
		sp.y = s.y
		sp.lv = Vector2i(int(s.lv[0]), int(s.lv[1]))
		sp.group = str(s.group) if s.group != null else ""
		sp.named = s.kind == "named"
		sp.map_name = str(s.map_name)
		sp.no_respawn = s.get("no_respawn", false)
		sp.lying = float(s.get("lying", 0.0))
		for q: Dictionary in s.get("route", []):
			sp.route.append(Vector2(q.x, q.y))
		spawns.append(sp)
	for i in spawns.size():                          # a pack keeps beside its leader (Greyfang's wolves)
		if map.spawns[i].has("follow"):
			spawns[i].follow = spawns[int(map.spawns[i].follow)]
			spawns[i].follow_at = Vector2(map.spawns[i].fo.x, map.spawns[i].fo.y)


## spawns.js spawn(): the level is rolled in its range, the wander clock starts at 1-4 s (two dice, in this order).
func spawn(sp: SpawnPoint) -> MobModel:
	var d := monster_def(sp.type)
	var m := MobModel.new()
	m.id = new_id()
	m.def = d
	m.type = sp.type
	m.sp = sp
	m.lv = int(floor(rng.rr(sp.lv.x, sp.lv.y + 1)))
	m.maxhp = d.hp + d.hp_per_level * m.lv
	m.hp = m.maxhp
	m.x = sp.x
	m.y = sp.y
	m.hx = sp.x
	m.hy = sp.y
	m.wx = sp.x
	m.wy = sp.y
	m.wt = rng.rr(1, 4)
	m.boss = Bosses.make(sp.type)
	GroupSize.scale(self, m)
	sp.mob = m
	IdleWays.placed(self, m)
	mobs.append(m)
	return m
