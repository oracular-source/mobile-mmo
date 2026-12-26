class_name RoomGates
extends RoomPart
## Doors that shut and open (js/render.js renderFrame): the Prior's portcullis dropping behind you and lifting, the Bellringer's
## iron gate, the dark water over the Prior's stairs, a gate barred from one side. On the floor, under everyone, as on the web.
## Drawn again only while something moves.

const DROP_S := 0.16
const BOUNCE_S := 0.14
const LIFT_S := 1.2
const SEAL_S := 1.4
const STONE := Color("#8a8690")
const WATER := Color("#9fd8c0")
const DEEP := Color("#1a2e37", 0.8)
const RIPPLE := Color("#42646b")
const EDGE := Color("#557a7e")

var _on := Node2D.new()
var _drawn := PackedInt32Array()     # what each one looked like when last drawn
var _now := PackedInt32Array()


func begin() -> void:
	RoomSheet.load_it()
	_on.draw.connect(_draw_all)
	_on.position = origin
	keep(_on, home.world.floor_layer, 0)


func heard(kind: StringName, d: Dictionary) -> void:
	match kind:
		&"lock_shut":
			home.specks.burst(Vector2(d.x, d.y) + origin, STONE, 14, true)
		&"seal_opened":
			home.specks.burst(Vector2(d.x, d.y + (4.0 if d.boss else 0.0)) + origin, WATER if d.drains else STONE, 18 if d.boss else 16, true)
		&"bar_opened":
			home.specks.burst(Vector2(d.x, d.y) + origin, Color("#c8b89a"), 10, true)


func tick(_dt: float) -> void:
	_now.clear()
	for b in rooms.bars:
		_now.append(1 if b.open else 0)
	for q in rooms.seals:
		_now.append(_seal_look(q))
	for l in rooms.locks:
		_now.append(roundi(_down(l) * 100.0))
	if _now != _drawn:
		_drawn = _now.duplicate()
		_on.queue_redraw()


static func _named_water(q: Seal) -> bool:
	return q.by == "drowned_prior"


## Water: which ripple beat it's on; a gate: how much of it is still down, in hundredths; -1 = gone.
func _seal_look(q: Seal) -> int:
	if _named_water(q):
		return -1 if q.open else floori(state.time * 5.0) % 4096
	return roundi((1.0 - minf(1.0, (state.time - q.opened_at) / SEAL_S)) * 100.0) if q.open else 100


## How far down the portcullis is, 0-1: fast with a small bounce as it slams, slowly up again.
func _down(l: LockedRoom) -> float:
	if l.shut:
		var t := state.time - l.shut_at
		if t > DROP_S and t < DROP_S + BOUNCE_S:
			return 1.0 - 0.08 * sin((t - DROP_S) / BOUNCE_S * PI)
		return minf(1.0, t / DROP_S)
	return maxf(0.0, 1.0 - (state.time - l.opened_at) / LIFT_S)


func _draw_all() -> void:
	if _drawn.is_empty():                # shown before its first tick (the game opened in this very area)
		return
	var i := 0
	for b in rooms.bars:
		RoomSheet.put(_on, "bar_open" if b.open else "bar_shut", Vector2(b.tile * GameMap.T))
		i += 1
	for q in rooms.seals:
		var at := Vector2(q.tiles.position * GameMap.T)
		if _named_water(q):
			if _drawn[i] >= 0:
				_water(at, q.tiles.size * GameMap.T, _drawn[i])
		else:
			_gate("gate_foundry", Vector2(at.x, (q.tiles.end.y - 1) * GameMap.T - 9), _drawn[i] / 100.0)
		i += 1
	for l in rooms.locks:
		_gate("gate_prior", Vector2(l.door.position * GameMap.T) + Vector2(0, -9), _drawn[i] / 100.0)
		i += 1


## The picture slides out of a stone slot in the wall, feet first.
func _gate(pic: String, at: Vector2, down: float) -> void:
	if down <= 0.0:
		return
	var f: Array = RoomSheet.info.pics[pic][0]
	var h := roundf(f[3] * down)
	if h > 0.0:
		_on.draw_texture_rect_region(RoomSheet.tex, Rect2(at.x + f[4], at.y, f[2], h), Rect2(f[0], f[1] + f[3] - h, f[2], h))
	RoomSheet.put(_on, "slot", at)


## Deep water, the steps just showing under it, a slow ripple.
func _water(at: Vector2, size: Vector2i, beat: int) -> void:
	RoomSheet.px(_on, at.x, at.y, size.x, size.y, DEEP)
	for i in 7:
		RoomSheet.px(_on, at.x + 3 + (i * 23 + beat) % (size.x - 12), at.y + 4 + (i * 11) % (size.y - 7), 4 + i % 3, 1, RIPPLE)
	for i in range(0, size.x, 5):
		if (i * 7) % 3:
			RoomSheet.px(_on, at.x + i, at.y + size.y - 1, 3, 1, EDGE)
