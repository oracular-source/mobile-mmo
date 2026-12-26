class_name TowerBell
extends Critter
## The bell in the graveyard's tower (js/area.js bellToll, bellPic): the bell you hear is the bell you see swing. The sound layer
## books the strokes a moment ahead (SoundAmbience.bell); the bell starts to move at once, reaches the end of a swing on each
## stroke, and dies down after the last. Hanging still it is the tower's own picture.

const HIT := 0.81                     # a stroke sounds this far through its swing, on the way up

var corner := Vector2.ZERO            # top-left of the arch's inside
var feet := 0.0
var turns: Array[Vector2] = []        # [when, how far]: -3 (left) to 3
var _tower: Sprite2D


func setup(d: Dictionary, _i: int) -> void:
	corner = Vector2(d.x, d.y)
	at = Vector2(d.at[0], d.at[1])
	home = at
	feet = d.sort + 0.6
	_tower = life.standing(d.sort, at.x)


## `strokes` strokes, the first in `wait` seconds, `gap` apart.
func toll(wait: float, gap: float, strokes: int) -> void:
	var now := life.time
	turns = [Vector2(now, 0), Vector2(maxf(now + 0.3, now + wait - gap * HIT), -2)]
	var side := -1.0
	var when := 0.0
	for i in strokes:
		side = -side
		when = now + wait + gap * i + gap * (1.0 - HIT)
		turns.append(Vector2(when, side * 3.0))
	for far: float in [2.0, 1.4, 0.9]:
		side = -side
		when += gap
		turns.append(Vector2(when, side * far))
	turns.append(Vector2(when + gap, 0))


## Slow at each end, fast through the middle.
func _tilt() -> int:
	if turns.is_empty() or life.time >= turns[-1].x:
		turns.clear()
		return 0
	var i := 0
	while i < turns.size() - 2 and life.time >= turns[i + 1].x:
		i += 1
	var k := maxf(0.0, (life.time - turns[i].x) / (turns[i + 1].x - turns[i].x))
	return roundi(turns[i].y + (turns[i + 1].y - turns[i].y) * (1.0 - cos(PI * k)) / 2.0)


func layers() -> int:
	var n := _tilt()
	if n == 0:
		hide()
		return 0
	if bit == null:
		bit = SortBit.new()
		bit.picture = func(on: SortBit) -> void: FxSheet.of("bell").put(on, Vector2(0, corner.y - feet), on.look)
		life.world.sorted.add_child(bit)
	bit.place(Vector2(corner.x, 0), feet, n + 3 if n < 0 else n + 2)
	if _tower:
		bit.modulate = _tower.modulate
	return 0
