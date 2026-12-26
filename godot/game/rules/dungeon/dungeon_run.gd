class_name DungeonRun
extends RefCounted
## One trip through a dungeon (world.js `run`, dungeonCleared, checkPortals' chest and stairs, finishRun). It starts when you
## walk into an instance from outside and lasts across its floors: the dead stay dead, doors stay open, chests stay empty.
## Walking out ends it and everything is as built again. The one place that keeps, and throws away, what areas remember.
##
## For the screen: on, t0, tally[player] {kills, xp, loot}, chest {area, x, y, opened}, stairs {tx, ty, x, y, t0} (up after
## STAIRS_RISE). Events: run_started, dungeon_cleared {x, y, secs}, final_chest_opened {player, x, y, coin, items},
## run_done {player, secs, kills, xp, loot} (someone stepped on the way out: show the summary and ask; yes = the
## Intent.leave_run()), souls_moved {player, n}.

const STAIRS_RISE := 3.6             # world.js:223 STAIRS.form
const CHEST_REACH := 12.0
const CHEST_LEVEL := 15              # run.chest.lv is never set, so 15
const ASK_REACH := 2.0 * GameMap.T   # world.js promptWatch: walk away and the question is gone

var on: bool = false
var t0: float = 0.0
var tally: Dictionary = {}
var chest: Dictionary = {}           # the last chest, once the dungeon is cleared
var stairs: Dictionary = {}
var keep: Dictionary = {}            # whatever a boss must remember across floors (Iris has woken); gone with the run
var finale: Finale                   # the last fight after Brother Iris falls (bosses/finale.gd): on, waiting or won
var rooms_of: Dictionary = {}        # area id -> AreaRooms, outdoor areas too (their chests refill, their gates stay open)
var home: String = ""                # the floor you came in by
var _door: Dictionary = {}           # where that floor leads back out: {to, at}
var _asked: Dictionary = {}          # player id -> where they stood when the way out asked
var _shut: Array = []                # the floors of a run that is over
var _heard: Array = []               # events since the last tick


## Walking out of an area, while its monsters are still there. Timers die with the area, but a boss who has already
## vanished is a kill you made: timers marked "settle" (monk.gd) are carried out now (the web's still land after you left).
func leaving(s: GameState) -> void:
	var owed := s.timers.filter(func(q: Dictionary) -> bool: return q.data.get("settle", false))
	for q: Dictionary in owed:
		s.timers.erase(q)
		q.data.fn.call(s)
	_digest(s)
	if finale:
		finale.leaving(s)
	s.rooms.left(s)


## Walking in: map, walk grid and spawn points are new, no monster is up yet.
func enter(s: GameState) -> void:
	if on and not s.map.instance:
		_end(s)
	if not rooms_of.has(s.map.id):
		rooms_of[s.map.id] = AreaRooms.new(s)
	s.rooms = rooms_of[s.map.id]
	if s.map.instance and not on:
		_start(s)
	s.rooms.entered(s)
	_asked.clear()


func _start(s: GameState) -> void:
	on = true
	t0 = s.time
	home = s.map.id
	_door = {}
	for e: Dictionary in s.map.exits:
		if _door.is_empty() or e.name == s.map.start_exit:
			_door = {"to": e.to, "at": e.get("at", "")}
	s.events.listen(_hear)
	s.events.emit(&"run_started", {"area": home})


func _end(s: GameState) -> void:
	for pid: int in s.players:
		settle(s, s.players[pid])
	close(s)


func _floors() -> Array:
	return rooms_of.keys().filter(func(id: String) -> bool: return rooms_of[id].map.instance)


## One player is out, standing in the area outside now: what waited for them in there comes along.
func settle(s: GameState, p: PlayerModel) -> void:
	if not chest.is_empty() and chest.items.has(p.id) and not chest.opened.has(p.id):   # walked out past the last chest
		chest.opened[p.id] = s.time
		for id: StringName in chest.items[p.id]:
			Bags.give(s, p, id, 1, CHEST_LEVEL, true)
	_souls_out(s, _floors() if on else _shut, p)
	_asked.erase(p.id)


## The run goes on in another GameState (worlds.gd).
func rehear(from: GameState, to: GameState) -> void:
	from.events.listeners.erase(_hear)
	to.events.listen(_hear)


## Nobody is left inside: everything in there as built again. s: where it was run.
func close(s: GameState) -> void:
	on = false
	_shut = _floors()
	s.events.listeners.erase(_hear)
	for id: String in _shut:
		rooms_of[id].map.restore()
		rooms_of.erase(id)
	tally = {}
	chest = {}
	stairs = {}
	keep = {}
	finale = null
	_heard = []


## combat.js:464 soulSettle: souls left in there wait by the door outside, since the place you fell is gone.
func _souls_out(s: GameState, floors: Array, p: PlayerModel) -> void:
	for e: Dictionary in s.map.exits:
		if e.to != home:
			continue
		var n := 0
		for q: Dictionary in p.souls:
			if q.area in floors:
				q.area = s.map.id
				q.x = e.arrive_px[0]
				q.y = e.arrive_px[1]
				n += 1
		if n > 0:
			s.events.emit(&"souls_moved", {"player": p.id, "n": n})
		return


## A listener only while a run is on, for the tally and the chest a boss leaves; acted on in the next tick.
func _hear(kind: StringName, d: Dictionary) -> void:
	if kind == &"mob_killed" or kind == &"loot" or kind == &"boss_vanished":
		_heard.append([kind, d])


func _digest(s: GameState) -> void:
	var list := _heard
	_heard = []
	for h: Array in list:
		var d: Dictionary = h[1]
		if h[0] == &"boss_vanished":
			s.rooms.boss_vanished(s, d)
			continue
		var mine: Dictionary = tally.get_or_add(d.player, {"kills": 0, "xp": 0, "loot": []})
		if h[0] == &"mob_killed":
			if s.monster_def(d.type).gives_xp:   # combat.js:212
				mine.kills += 1
				mine.xp += int(d.xp)
		else:
			var it := Bags.item(d.id)
			if it and it.rarity != &"junk" and it.rarity != &"key":
				mine.loot.append(it.display_name)


## The end of the dungeon (world.js:967): his chest where he fell, and stairs out of the floor behind the altar.
## items: player id -> what the chest holds for them. Without it, each finds one green, as on the web today.
func cleared(s: GameState, at: Vector2, items := {}) -> void:
	chest = {"area": s.map.id, "x": at.x, "y": at.y + 14.0, "opened": {}, "items": items}
	var o := s.map.out_stairs
	if not o.is_empty():
		stairs = {"tx": int(o.tx), "ty": int(o.ty), "x": (o.tx + 1.0) * GameMap.T, "y": (o.ty + 1.0) * GameMap.T, "t0": s.time}
	s.events.emit(&"dungeon_cleared", {"x": at.x, "y": at.y, "secs": roundi(s.time - t0)})


func stairs_up(s: GameState) -> bool:
	return not stairs.is_empty() and s.time - stairs.t0 >= STAIRS_RISE


func tick(s: GameState) -> void:
	if not on:
		return
	_digest(s)
	if chest.is_empty() or chest.area != s.map.id:
		return
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if not p.dead and not chest.opened.has(pid) and p.pos().distance_to(Vector2(chest.x, chest.y)) < CHEST_REACH:
			_open_chest(s, p)
		var c := AreaRooms.tile_of(p)
		var on_it: bool = not p.dead and stairs_up(s) and c.x >= stairs.tx and c.x <= stairs.tx + 1 and absi(c.y - stairs.ty) <= 1
		if on_it and not _asked.has(pid):
			_asked[pid] = p.pos()
			var mine: Dictionary = tally.get(pid, {"kills": 0, "xp": 0, "loot": []})
			s.events.emit(&"run_done", {"player": pid, "secs": roundi(s.time - t0), "kills": mine.kills, "xp": mine.xp, "loot": mine.loot})
		elif not on_it and _asked.has(pid) and (p.dead or p.pos().distance_to(_asked[pid]) > ASK_REACH):
			_asked.erase(pid)


func _open_chest(s: GameState, p: PlayerModel) -> void:
	chest.opened[p.id] = s.time
	var coin := 20 + int(floor(s.rng.rr(0, 15)))
	var items: Array = chest.items.get(p.id, [])
	if items.is_empty():
		items = [StringName(s.rng.pick(s.tuning.pools[String(p.cls.id)].uncommon))]
	p.copper += coin
	s.events.emit(&"final_chest_opened", {"player": p.id, "x": chest.x, "y": chest.y, "coin": coin, "items": items})
	for id: StringName in items:
		Bags.give(s, p, id, 1, CHEST_LEVEL, true)


## Intent.leave_run(): yes to the way out's question, still standing by it. Back out the way you came into the dungeon.
func leave(s: GameState, p: PlayerModel) -> void:
	if not on or not _asked.has(p.id) or not s.travel.is_empty() or _door.is_empty():
		return
	if AreaStore.has(_door.to):
		s.travel = {"player": p.id, "to": _door.to, "at": _door.at}
	else:
		s.events.emit(&"exit_closed", {"player": p.id, "to": _door.to})
