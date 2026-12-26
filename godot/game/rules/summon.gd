class_name Summon
extends RefCounted
## Calling a named back with its key (js/world.js:300-337): Gnawbone's bone pile and a severed paw, the Skeleton King's
## throne and a crown shard, the Boar boss's straw bed and a curled tusk. The map says which object calls whom and with
## what (its `named` lines, GameMap.summons), so a new one needs no code here. No cooldown: the key is the price.
##
## What the screen hears: `summon_spot` (you walked up to one, or tapped it while there: `up`, `have` keys), `summoned`
## (he came out), `summon_refused` (`why`: up, no_key, too_far). It answers with Intent.summon().

const TAP_ABOVE := 8.0               # world.js:335: a tap a little above the object still counts
const WALK_OFF := 2                  # tiles past the ring you may drift while deciding (world.js:238 promptWatch)


## Once per player tick: offers it once each time you walk up (world.js:332 checkSummon).
static func tick(s: GameState, p: PlayerModel) -> void:
	if s.map.summons.is_empty():
		return
	var at := _spot(s.map, p, 0)
	if at != p.at_summon:
		p.at_summon = at
		if at >= 0:
			_offer(s, p, at)


## A tap on the object while you stand at it offers it again, and doesn't walk (world.js:334 tapSummon).
static func tapped(s: GameState, p: PlayerModel, at: Vector2) -> bool:
	if not over(s, p, at):
		return false
	_offer(s, p, p.at_summon)
	return true


## Is this spot on the object you stand at? (The screen asks too: such a tap counts whatever way you walk.)
static func over(s: GameState, p: PlayerModel, at: Vector2) -> bool:
	if p.at_summon < 0 or p.at_summon >= s.map.summons.size():
		return false
	var r: Rect2i = s.map.summons[p.at_summon].tiles
	var box := Rect2(r.position * GameMap.T, r.size * GameMap.T).grow_side(SIDE_TOP, TAP_ABOVE)
	return box.has_point(at)


## Lays the key and calls him (world.js:316 doSummon). Refused, with the key kept, when he is up or you have none.
static func use_key(s: GameState, p: PlayerModel) -> void:
	var at := _spot(s.map, p, WALK_OFF)
	if at < 0:
		s.events.emit(&"summon_refused", {"player": p.id, "why": &"too_far"})
		return
	var n: Dictionary = s.map.summons[at]
	var sp := _spawn_of(s, n)
	var why := &"up" if sp == null or _up(sp) else &"" if Bags.take_one(s, p, n.key) else &"no_key"
	if why != &"":
		s.events.emit(&"summon_refused", {"player": p.id, "type": n.type, "object": n.object, "why": why})
		return
	var m := s.spawn(sp)
	sp.timer = 0.0
	Combat.engage(s, m, p)                           # he comes out fighting, at whoever called him (owner, Dec 25)
	s.events.emit(&"summoned", {"player": p.id, "mob": m.id, "type": n.type, "object": n.object, "key": n.key})


static func _offer(s: GameState, p: PlayerModel, at: int) -> void:
	var n: Dictionary = s.map.summons[at]
	var sp := _spawn_of(s, n)
	s.events.emit(&"summon_spot", {"player": p.id, "type": n.type, "object": n.object, "key": n.key,
		"have": Bags.in_squares(p, n.key), "up": sp == null or _up(sp)})


static func _up(sp: SpawnPoint) -> bool:
	return sp.mob != null and not sp.mob.dead


static func _spawn_of(s: GameState, n: Dictionary) -> SpawnPoint:
	for sp in s.spawns:
		if sp.index == n.spawn and sp.type == n.type:
			return sp
	return null


## The summon object you stand at: on its tiles or the ring of floor round them (world.js:310 summonAt). -1 = none.
static func _spot(map: GameMap, p: PlayerModel, extra: int) -> int:
	var tile := Vector2i(floori(p.x / GameMap.T), floori(p.y / GameMap.T))
	for i in map.summons.size():
		if (map.summons[i].tiles as Rect2i).grow(1 + extra).has_point(tile):
			return i
	return -1
