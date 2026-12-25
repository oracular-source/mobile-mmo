class_name RoomChest
extends RefCounted
## A hidden chest (world.js checkChests, openChest): walk up to it for copper and a piece of gear for your class. Each player
## has their own turn at it. Outside it fills again after 20 minutes; in a dungeon once a run, and never while the named it
## belongs to still stands. A small one is a buried lockbox, shut while the dead round it still walk.
## For the screen: x, y, small, pop_at (a chest where a boss vanished drops in at this time; not there before), opened.
## Events: chest_opened {player, x, y, coin, items, small}, chest_shut {player, why, by, mins}
##   why: "guard" (by = who), "undead", "emptied" (this run), "empty" (mins until it fills).

const REACH := 14.0
const GUARD := 6.0 * GameMap.T
const RESTLESS := 8.0 * GameMap.T
const SMALL_COPPER := 30.0           # items.js:266 CHEST_SMALL
const SMALL_ORB := 0.25

var x: float = 0.0
var y: float = 0.0
var small: bool = false
var guarded: bool = true             # false: the chest a boss left behind
var pop_at: float = -INF
var opened: Dictionary = {}          # player id -> when
var _near: Dictionary = {}


func pos() -> Vector2:
	return Vector2(x, y)


func tick(s: GameState) -> void:
	if s.time < pop_at:
		return
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if opened.has(pid) and not s.map.instance and s.time - opened[pid] >= float(s.tuning.raw.CHEST_REFILL):
			opened.erase(pid)
		var near := not p.dead and p.pos().distance_to(pos()) < REACH
		var was: bool = _near.get(pid, false)
		_near[pid] = near
		if near and not was:
			_try(s, p)


func _try(s: GameState, p: PlayerModel) -> void:
	if opened.has(p.id):
		if s.map.instance:
			_no(s, p, "emptied")
		else:
			_no(s, p, "empty", "", maxi(1, ceili((float(s.tuning.raw.CHEST_REFILL) - (s.time - opened[p.id])) / 60.0)))
		return
	var who := _guard(s) if guarded else null
	if who:
		_no(s, p, "guard", who.def.display_name)
	elif small and s.mobs.any(func(m: MobModel) -> bool: return not m.dead and m.def.undead and Vector2(m.hx, m.hy).distance_to(pos()) < RESTLESS):
		_no(s, p, "undead")
	else:
		_open(s, p)


func _no(s: GameState, p: PlayerModel, why: String, by := "", mins := 0) -> void:
	s.events.emit(&"chest_shut", {"player": p.id, "why": why, "by": by, "mins": mins})


func _guard(s: GameState) -> MobModel:
	for n: Dictionary in s.map.named:
		var sp := AreaRooms.spawn_at(s, int(n.spawn))
		if sp and sp.mob and not sp.mob.dead and Vector2(sp.mob.hx, sp.mob.hy).distance_to(pos()) < GUARD:
			return sp.mob
	return null


## The same dice in the same order as the web's openChest. Odds and level by area; an area without its own uses the
## crossroads' (the web does too, so Dungeon 1's second floor pays level 2 gear there today).
func _open(s: GameState, p: PlayerModel) -> void:
	opened[p.id] = s.time
	var coin := 0
	var items: Array[StringName] = []
	var lv := 0
	if small:
		coin = int(floor(s.rng.rr(SMALL_COPPER, SMALL_COPPER * 2.0)))
		if s.rng.next() < SMALL_ORB:
			items.append(&"orb1")
	else:
		var odds: Dictionary = s.tuning.raw.CHEST_ODDS
		var o: Dictionary = odds.get(s.map.id, odds.crossroads)
		var pools: Dictionary = s.tuning.pools.get(String(p.cls.id), {})
		var r := s.rng.next()
		var pool: Array = pools.get("rare" if r < float(o.rare) else "uncommon" if r < float(o.rare) + float(o.unc) else "common", [])
		if pool.is_empty():
			pool = pools.get("uncommon", [])
		if pool.is_empty():
			pool = pools.get("common", [])
		lv = int(o.lv)
		coin = int(floor(s.rng.rr(float(o.cu), float(o.cu) * 2.0)))
		if not pool.is_empty():
			items.append(StringName(s.rng.pick(pool)))
		if s.rng.next() < float(s.tuning.raw.orbChest):
			items.append(&"orb1")
	p.copper += coin
	s.events.emit(&"chest_opened", {"player": p.id, "x": x, "y": y, "coin": coin, "items": items, "small": small})
	for id in items:
		Bags.give(s, p, id, 1, lv)
