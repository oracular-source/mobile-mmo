class_name BarredGate
extends RefCounted
## A gate barred from one side (world.js checkBars; the chapel's east gate). Walk up to it from inside and you lift the bar:
## it stays open for good, for every character (GameState.gates, saved). From the other side it won't budge.
## For the screen: tile, id, open. Events: bar_opened {player, id, x, y}, bar_stuck {player, id}.

var tile: Vector2i
var id: String = ""
var from: String = "W"               # the inside
var open: bool = false
var _near: Dictionary = {}           # player id -> stood beside it last tick, so it answers once per approach


func tick(s: GameState) -> void:
	if open:
		return
	if s.gates.has(id):                  # lifted before (a save read after the area was built)
		_open(s)
		return
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		var d := AreaRooms.tile_of(p) - tile
		var near := not p.dead and absi(d.x) <= 1 and absi(d.y) <= 1
		var was: bool = _near.get(pid, false)
		_near[pid] = near
		if not near or was:
			continue
		if (from == "W" and d.x < 0) or (from == "E" and d.x > 0) or (from == "N" and d.y < 0) or (from == "S" and d.y > 0):
			s.gates[id] = 1
			_open(s)
			s.events.emit(&"bar_opened", {"player": pid, "id": id, "x": tile.x * GameMap.T + 8.0, "y": tile.y * GameMap.T + 4.0})
			return
		s.events.emit(&"bar_stuck", {"player": pid, "id": id})


func _open(s: GameState) -> void:
	open = true
	s.map.open_tiles(Rect2i(tile, Vector2i.ONE))
