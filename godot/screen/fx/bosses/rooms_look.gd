class_name RoomsLook
extends BossLook
## What an area's rooms show, in every area (state.rooms, state.run): chests, gates, rising and draining water, the Prior's fires,
## and how a dungeon ends. Each is a part of its own in rooms/; this makes the ones the area needs and passes everything on.
## Pictures: assets/rooms/ and assets/<area>/rooms.json, flood.png, fires.png (tools/godot_export_rooms.py).

const WARM_TICKS := 5                # behind the black veil (slice.gd VEIL_FRAMES)

var _parts: Array[RoomPart] = []
var _warm: Node2D
var _ticks := 0


func begin() -> void:
	var r := state.rooms
	var list: Array[RoomPart] = [RoomChests.new()]
	if not (r.bars.is_empty() and r.seals.is_empty() and r.locks.is_empty()):
		list.append(RoomGates.new())
	var path := "res://assets/%s/rooms.json" % home.world.area_id
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else {}
	if not info.is_empty():
		list.append(RoomWater.new())
		if info.has("fires"):
			list.append(RoomFires.new())
		if info.has("beams"):
			list.append(RoomBeams.new())
	if state.map.instance:
		list.append(RoomWayOut.new())
	_warm = Node2D.new()                 # everything drawn once by his feet, so nothing stops the phone later
	_warm.position = home.spot(state.player(home.me))
	home.world.overlay.add_child(_warm)
	for p in list:
		p.home = home
		p.state = state
		p.rooms = r
		p.info = info
		p.origin = home.world.origin
		p.begin()
		p.warm(_warm)
		_parts.append(p)


func heard(kind: StringName, d: Dictionary) -> void:
	for p in _parts:
		p.heard(kind, d)


func tick(dt: float) -> void:
	_ticks += 1
	if _warm and _ticks > WARM_TICKS:
		_warm.queue_free()
		_warm = null
	for p in _parts:
		p.tick(dt)


func lights(on: DarkLights) -> void:
	for p in _parts:
		p.lights(on)


func busy(layer: int) -> bool:
	for p in _parts:
		if p.busy(layer):
			return true
	return false


func draw(on: CanvasItem, layer: int) -> void:
	for p in _parts:
		if p.busy(layer):
			p.draw(on, layer)


func leave() -> void:
	if _warm:
		_warm.queue_free()
	for p in _parts:
		p.leave()
	_parts.clear()
