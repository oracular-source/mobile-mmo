class_name Seal
extends RefCounted
## Tiles shut until something opens them (world.js checkSeals, namedSeal): a slab behind an altar grinds aside when someone
## walks up to the altar; a gate or drowned steps open when the boss who holds them is gone. Shut again every fresh run.
## For the screen: tiles, open, opened_at, by. Event: seal_opened {by, x, y, boss, drains}.

var tiles: Rect2i
var by: String = ""                  # the altar's object kind, or the boss's name on the map
var boss: int = -1                   # that boss's spawn, -1 = an altar
var altar := Rect2i()                # the altar's tiles
var open: bool = false
var opened_at: float = -INF


## Someone stands in the ring of floor round the altar (one more row in front of it).
func tick(s: GameState) -> void:
	if open or boss >= 0 or not altar.has_area():
		return
	var ring := Rect2i(altar.position - Vector2i.ONE, altar.size + Vector2i(2, 3))
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if not p.dead and ring.has_point(AreaRooms.tile_of(p)):
			open_up(s)
			return


func boss_died(s: GameState, spawn: int) -> void:
	if spawn == boss and not open:
		open_up(s)


func open_up(s: GameState) -> void:
	open = true
	opened_at = s.time
	s.map.open_tiles(tiles)
	var mid := Vector2(tiles.position.x + tiles.size.x / 2.0, tiles.position.y) * GameMap.T
	s.events.emit(&"seal_opened", {"by": by, "x": mid.x, "y": mid.y + 8.0, "boss": boss >= 0,
		"drains": s.rooms != null and s.rooms.flood.state == Flood.State.DRAINING})
