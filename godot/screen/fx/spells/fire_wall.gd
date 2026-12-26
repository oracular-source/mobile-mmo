class_name FireWall
extends RefCounted
## The Wizard's Flame Wall (js/anim.js fireWall, fireEnts, fireTongue, fireGround, fireLights): tongues of fire come out of the
## ground one after another along a line across the enemy's path, lick for as long as the spell burns, and sink at the end. What
## hurts is still the whole circle, so a scorched ring marks it. Knee high when learned, waist to chest at the top.
## ground_looks.gd keeps the circle itself and calls this for the fire. Each tongue is a SortBit, so far ones are behind
## people and near ones in front; they are kept and used again by the next wall.

const GAP := 3.6                   # px between tongues
const RUN := 0.3                   # seconds until the last one is up
const UP := 0.16
const DOWN := 1.3
const LICK: Array[int] = [0, 1, 0, -1, 1, 0, -1]
const RED := Color("#b8401a")
const ORANGE := Color("#e0611f")
const YELLOW := Color("#ffb347")
const PALE := Color("#ffe9a8")
const TIP := Color("#ff8a3c")
const CHAR := Color("#1d130e")
const EMBER := Color("#8e2a16")


class Tongue:
	extends RefCounted
	var at := Vector2.ZERO         # whole ground px
	var s := 0                     # its own rhythm
	var late := 0.0
	var k := 1.0                   # its height next to the others
	var f := 0                     # which lick it is in
	var h := 0                     # px high now


class Wall:
	extends RefCounted
	var a := 0.0                   # which way it was cast
	var tongues: Array[Tongue] = []


var _walls := {}                   # ground id -> Wall
var _bits: Array[SortBit] = []
var _shows: Array[Tongue] = []     # what each of those shows


func new_area() -> void:
	_walls.clear()
	for b in _bits:
		b.queue_free()
	_bits.clear()
	_shows.clear()


## The wall stands across `a`, the way it was cast. p: how hard it hits, 0-1.
func light(id: int, at: Vector2, r: float, a: float, p: float) -> void:
	var w := Wall.new()
	w.a = a
	var along := Vector2(-sin(a), cos(a))
	var n := int((r - 3.0) * 2.0 / GAP) + 1
	for i in n:
		var q := i / (n - 1.0) * 2.0 - 1.0
		var t := Tongue.new()
		t.s = i * 37 % 11
		t.at = FxSheet.rv(at + along * q * (r - 3.0) + Vector2.from_angle(a) * (1.5 if i % 2 else -1.5))      # two loose rows
		var near := t.at.y > at.y and absf(t.at.x - at.x) < 9.0      # in front of whoever stands in the middle: kept low
		t.late = i / (n - 1.0) * RUN
		t.k = (0.72 + (t.s % 5) * 0.09) * (0.6 + 0.2 * (1.0 - p) if near else 1.0) * (0.8 if absf(q) > 0.9 else 1.0)
		w.tongues.append(t)
	_walls[id] = w


## Every tongue's height right now. laid: GroundLooks' circles by id.
func tick(home: FxHome, laid: Dictionary) -> void:
	if _walls.is_empty():
		return
	var n := 0
	for id: int in _walls.keys():
		var l: GroundLooks.Laid = laid.get(id)
		if l == null:
			_walls.erase(id)
			continue
		if l.age < 0.0 or not home.view.grow(l.r).has_point(l.at):
			continue
		var end := minf(1.0, l.g.t / DOWN)
		var high := 5.6 + 4.6 * l.p
		for q: Tongue in _walls[id].tongues:
			var t := l.age - q.late
			if t < 0.0:
				continue
			var up := minf(1.0, t / UP)
			var over := 1.0 + 0.3 * sin(PI * t / 0.34) if t < 0.34 else 1.0      # a little taller as it bursts out
			q.f = int(home.time * 9.0 + q.s)
			var lick := LICK[(q.f * 3 + q.s) % 7] * (0.5 + 0.5 * l.p) if end > 0.3 and up == 1.0 else 0.0
			q.h = int(FxSheet.r(high * q.k * up * over * minf(1.0, end * (0.8 + q.s / 22.0)) + lick))
			if q.h > 0:
				_stand(home, n, q)
				n += 1
	for i in range(n, _bits.size()):
		_bits[i].visible = false


func _stand(home: FxHome, i: int, q: Tongue) -> void:
	if i >= _bits.size():
		var b := SortBit.new()
		b.picture = _draw_tongue.bind(i)
		home.world.sorted.add_child(b)
		_bits.append(b)
		_shows.append(null)
	if _shows[i] != q:
		_shows[i] = q
		_bits[i].look = -1
	_bits[i].place(q.at, q.at.y + 0.5, q.f * 64 + q.h)


## A pear, widest a quarter of the way up, pale low down, red only at the rim, the tip bending the other way to the belly.
func _draw_tongue(on: SortBit, i: int) -> void:
	var q := _shows[i]
	var h := q.h
	var big := h > 6
	for k in h:
		var u := (k + 0.5) / h
		var w := 1 if u < 0.14 and big else (2 if big else 1) if u < 0.5 else (1 if big else (q.s + q.f) % 2) if u < 0.72 else 0
		var x := FxSheet.r(sin(q.f * 1.3 + q.s - u * 3.4) * u * (1.7 if big else 1.1)) if k else 0.0
		var y := -0.5 - k                          # the bit's own spot is half a pixel down, for the sorting
		FxSheet.px(on, x - w, y, w * 2 + 1, 1, ORANGE if u < 0.72 else RED)
		if w == 2:
			FxSheet.px(on, x + (2 if q.s % 2 else -2), y, 1, 1, RED)
		if u < 0.62:
			var inner := maxi(0, w - 1)
			FxSheet.px(on, x - inner, y, inner * 2 + 1, 1, YELLOW)
		if u < 0.36:
			FxSheet.px(on, x, y, 1, 1, PALE)
	if h > 3 and (q.f + q.s) % 4 == 0:              # a pixel breaking off the tip
		FxSheet.px(on, (q.s % 3) - 1, -1.5 - h - (q.f >> 2) % 2, 1, 1, TIP)


## The true circle as a ring of char with embers glowing in it (round, not flat: that is how the hits are measured), and the
## scorched strip the wall stands on.
func draw_ground(on: CanvasItem, id: int, l: GroundLooks.Laid, time: float) -> void:
	var w: Wall = _walls.get(id)
	if w == null:
		return
	var out := minf(1.0, l.g.t / 0.8)
	var n := int(FxSheet.r(l.r * 2.4))
	for i in ceili(n * minf(1.0, l.age / 0.35)):
		var k := i * 7 % 5
		if k == 1:
			continue
		var a := w.a + PI / 2.0 + i * TAU / n
		var hot := k == 3 or k == 0
		FxSheet.px(on, FxSheet.r(l.at.x + cos(a) * l.r), FxSheet.r(l.at.y + sin(a) * l.r), 2 if k == 2 else 1, 1,
			FxSheet.see(ORANGE, out * (0.6 + 0.3 * sin(time * 4.0 + i * 2.1))) if hot else FxSheet.see(CHAR, out * 0.65))
	var burnt := FxSheet.see(CHAR, 0.5 * out)
	for q in w.tongues:
		if l.age < q.late:
			continue
		FxSheet.px(on, q.at.x - 3, q.at.y, 6, 1, burnt)
		FxSheet.px(on, q.at.x - 2, q.at.y + 1, 3, 1, burnt)
		FxSheet.px(on, q.at.x - 1 + q.s % 3, q.at.y + 1, 1, 1, FxSheet.see(EMBER if (int(time * 5.0) + q.s) % 3 else ORANGE, 0.8 * out))


## Two soft pools of light along the line, breathing like every fire (js/render.js fl).
func lights(on: DarkLights, time: float, laid: Dictionary) -> void:
	for id: int in _walls:
		var l: GroundLooks.Laid = laid.get(id)
		if l == null or l.age < 0.0:
			continue
		var k := minf(1.0, l.age / 0.3) * minf(1.0, l.g.t / DOWN)
		if k < 0.1:
			continue
		var side := Vector2(-sin(_walls[id].a), cos(_walls[id].a)) * l.r * 0.5
		var r := FxSheet.r((24.0 + 10.0 * l.p) * (0.5 + 0.5 * k) * (1.0 + 0.04 * sin(time * 9.0) + 0.02 * sin(time * 23.0)))
		for s: float in [-1.0, 1.0]:
			on.add(l.at + side * s + Vector2(0, -4), r, (18.0 + 12.0 * l.p) * k, 0)
