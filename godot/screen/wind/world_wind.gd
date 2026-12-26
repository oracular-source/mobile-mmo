class_name WorldWind
extends Node2D
## The wind of one outdoor area (js/wind.js): now and then a gust crosses the screen from the west as a wavy front, and what it
## reaches answers in turn. Calmer than the web game (owner, Dec 25: "winds rolling through like certain trees ... a little too much
## and too often"): a gust is a winding ribbon, not the whole screen, and comes a third as often (LANE, CALM). In it: trees and bushes sway, grass leans, leaves blow along. In between it's nearly still. A bush also rustles
## when somebody walks through it. Looks only: its own dice (randf). Everything comes from assets/<area>/wind.png + wind.json
## (tools/godot_export_wind.py <area>); an area without them is still.
##
## Cheap on phones: a sway swaps a sprite to another piece of the sheet all the area's things share; the rest (grass, dead bushes,
## low leaves: this node, just over the ground; leaves in the air: `over`) is two or three draw calls, only while there is some.
##
## For sound: blowing(), near(you), pan(you), strength, at(spot). All spots are ground px (map px + the area's origin).

const LEAVES := 48
const TUFTS := 90
const TUFT_STEP := 0.13
const LEAN_SOFT: Array[int] = [1, 1, 0, 1, 1, 0, 1, 0, 0, 0]      # how far grass leans, step by step, in a weak and a strong gust
const LEAN: Array[int] = [1, 2, 2, 1, 2, 2, 1, 1, 0, 1]
const BRUSH_STEP := 0.075
const CELL := 48.0
const CALM := 3.0                       # this many times longer between gusts than the web game's `every`
const LANE := 0.15                       # half a gust's height, as a share of the screen's

var over := Over.new()                   # leaves in the air, over everyone (WorldView puts it there)
var strength := 0.0                      # this gust's
var steady := false                      # tests: every roll of the dice lands in the middle, and a gust takes the whole screen like the web's

var _state: GameState
var _world: WorldView
var _origin := Vector2.ZERO
var _sheet: Texture2D
var _ground: Texture2D
var _speed := 115.0
var _every := Vector2(15, 30)            # seconds between gusts
var _k := 1.0                            # how strong they are here (grass, leaves; the trees always take the full swing)
var _many := 0                           # leaves a gust
var _leaf := ""                          # which leaves this area's gusts carry
var _full: PackedInt32Array
var _bush: PackedInt32Array
var _brush: PackedInt32Array
var _looks := {}                         # things.json img -> WindTree.Look
var _all: Array[WindTree] = []           # everything standing, west to east
var _left := PackedFloat32Array()        # their left edges, for finding them by x
var _wide := 0.0                         # the widest of them
var _bushes := {}                        # 48 px cell -> bushes somebody there would brush
var _act: Array[WindTree] = []           # swaying now
var _time := 0.0
var _view := Rect2()
var _on := false                         # a gust is crossing
var _gust := 0
var _from := 0.0
var _began := 0.0
var _wave := 0.0
var _lane_y := 0.0                       # the middle of this gust's ribbon
var _lane_h := 0.0                       # half its height
var _to_drop := 0
var _drop_x := 0.0
var _next := 0.0
var _loose := 0.0
var _scan := 0
var _was := {}                           # who -> where they stood last frame
var _pics := {}                          # leaf set -> [[LeafPic x 6] per colour]
var _live: Array[Leaf] = []
var _pool: Array[Leaf] = []
var _drew := false
var _tufts: PackedInt32Array             # x, y, kind, patch dx, dy; west to east
var _tuft_x := PackedFloat32Array()
var _lean := PackedInt32Array()          # tuft, lean: those bent this frame
var _bent: Array = []                    # [top, height, [Rect2, Rect2], [Vector2, Vector2]] per kind
var _flats: Array[Flat] = []


class Over:
	extends Node2D
	var wind: WorldWind
	var drew := false

	func _draw() -> void:
		wind._draw_leaves(self, true)


class LeafPic:
	var rect: Rect2
	var shift: Vector2


class Leaf:
	var pics: Array
	var x := 0.0
	var y := 0.0
	var z := 0.0
	var vx := 0.0
	var vz := 0.0
	var a := 0.0
	var t := 0.0
	var turn := 0.0
	var phase := 0.0
	var rest := 0.0
	var air := false
	var hidden := 0                      # 0 not looked yet, 1 lands in the open, 2 behind something


class Flat:
	var at: Vector2
	var late := 0.0
	var frames: Array[Rect2] = []
	var shift := PackedVector2Array()


## The wind of this area, put into the world just over the ground; null if it has none.
static func open(w: WorldView) -> WorldWind:
	var dir := "res://assets/%s/" % w.area_id
	if not FileAccess.file_exists(dir + "wind.json"):
		return null
	var n := WorldWind.new()
	n._load(w, dir)
	w.add_child(n)
	return n


func _load(w: WorldView, dir: String) -> void:
	_world = w
	_origin = w.origin
	_sheet = load(dir + "wind.png")
	_ground = load(dir + "ground.png")
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "wind.json"))
	_speed = d.speed
	_every = Vector2(d.gust.every[0], d.gust.every[1])
	_k = d.gust.k
	_many = int(d.gust.n)
	_leaf = d.gust.leaf
	_full = PackedInt32Array(d.seq.full)
	_bush = PackedInt32Array(d.seq.bush)
	_brush = PackedInt32Array(d.seq.brush)
	for img: String in d.pics:
		var q: Dictionary = d.pics[img]
		var k := WindTree.Look.new()
		k.rest = _rect(q.at)
		_looks[img] = k
		if not q.has("f"):
			continue
		_frames(q.f, k.frames, k.shift)
		_frames(q.get("m", []), k.back, k.back_shift)
		k.step = q.step
		k.bush = q.seq == "bush"
		k.brush = q.has("brush")
		k.dead = q.has("dead")
		k.sheds = q.has("sheds")
		k.loose = q.has("loose")
	for q: Dictionary in d.flats:
		var f := Flat.new()
		f.at = Vector2(q.x, q.y)
		_frames(q.f, f.frames, f.shift)
		f.late = randf() * 0.15
		_flats.append(f)
	for q: Dictionary in d.bent:
		var r: Array[Rect2] = []
		var s := PackedVector2Array()
		_frames(q.f, r, s)
		_bent.append([float(q.top), float(q.h), r, s])
	var tufts: Array = d.tufts
	tufts.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for t: Array in tufts:
		_tufts.append_array(PackedInt32Array(t))
		_tuft_x.append(t[0])
	_lean.resize(TUFTS * 2)
	for s: String in d.leaves:
		var set: Array = []
		for colour: Array in d.leaves[s]:
			var turns: Array[LeafPic] = []
			for q: Array in colour:
				var p := LeafPic.new()
				p.rect = _rect(q)
				p.shift = Vector2(q[4], q[5])
				turns.append(p)
			set.append(turns)
		_pics[s] = set
	for i in LEAVES:
		_pool.append(Leaf.new())
	over.wind = self


static func _rect(q: Array) -> Rect2:
	return Rect2(q[0], q[1], q[2], q[3])


static func _frames(from: Array, rects: Array[Rect2], shift: PackedVector2Array) -> void:
	for q: Array in from:
		rects.append(_rect(q))
		shift.append(Vector2(q[4], q[5]))


## Gives one of things.json's sprites its picture from the wind's sheet. False: not in it, so it keeps its own and stands still.
func dress(s: Sprite2D, t: Dictionary) -> bool:
	var k: WindTree.Look = _looks.get(t.img)
	var tree := WindTree.new()
	tree.sprite = s
	tree.off = Vector2(0, float(t.y) - (float(t.sort_y) + 0.5))      # as WorldView sets it
	tree.x0 = t.box[0]
	tree.y0 = t.box[1]
	tree.x1 = t.box[2]
	tree.y1 = t.box[3]
	tree.foot = t.sort_y
	tree.look = k if k else WindTree.Look.new()
	_all.append(tree)
	if k == null:
		return false
	s.texture = _sheet
	s.region_enabled = true
	s.region_rect = k.rest
	return true


## The area is on screen (again): still for a while, whatever was blowing is over.
func start(s: GameState) -> void:
	_state = s
	if _left.is_empty():
		_sort()
	for t in _act:
		t.show_frame(0)
		t.busy = false
	_act.clear()
	_pool.append_array(_live)
	_live.clear()
	_was.clear()
	_on = false
	_next = _time + _roll(20, 50)
	_loose = _time + _roll(3, 8)


func _sort() -> void:
	_all.sort_custom(func(a: WindTree, b: WindTree) -> bool: return a.x0 < b.x0)
	for t in _all:
		_left.append(t.x0)
		_wide = maxf(_wide, t.x1 - t.x0)
		if not t.look.brush:
			continue
		var b := _brush_box(t)
		for cx in range(floori(b.position.x / CELL), floori(b.end.x / CELL) + 1):
			for cy in range(floori(b.position.y / CELL), floori(b.end.y / CELL) + 1):
				var c := Vector2i(cx, cy)
				if not _bushes.has(c):
					_bushes[c] = [] as Array[WindTree]
				_bushes[c].append(t)


static func _brush_box(t: WindTree) -> Rect2:
	var top := t.y0 + (t.y1 - t.y0) * 0.4
	return Rect2(t.x0 - 3.0, top, t.x1 - t.x0 + 6.0, t.y1 + 4.0 - top)


func _roll(a: float, b: float) -> float:
	return (a + b) / 2.0 if steady else randf_range(a, b)


# ---------- The gust ----------

## Is a gust crossing right now?
func blowing() -> bool:
	return _on


## Where its front is, ground px.
func front() -> float:
	return _from + _speed * (_time - _began)


## When the front, a wavy line, gets to a spot.
func _arrives(x: float, y: float) -> float:
	y -= _origin.y
	return _began + (x - _from + 11.0 * sin(y / 31.0 + _wave) + 6.0 * sin(y / 13.0 + _wave * 2.0)) / _speed


## The middle of the ribbon at x: it winds a little as it goes.
func _lane(x: float) -> float:
	return _lane_y + _lane_h * 0.5 * sin(x / 70.0 + _wave)


## Is a spot in this gust's way?
func _in_lane(x: float, y: float) -> bool:
	return steady or absf(y - _lane(x)) < _lane_h


## How hard it blows at a spot, 0-1, whatever the gust's strength.
func at(x: float, y: float) -> float:
	if not _on or not _in_lane(x, y):
		return 0.0
	var t := _time - _arrives(x, y)
	if t < 0.0:
		return 0.0
	if t < 0.25:
		return t * 4.0
	return 1.0 if t < 0.9 else maxf(0.0, 1.0 - (t - 0.9) / 0.9)


## For its sound: how loud it is where you stand, 0-1 (js/wind.js windGust().near).
func near(you: Vector2) -> float:
	return at(you.x, you.y) * strength


## For its sound: where the front is from you, -1 left to 1 right.
func pan(you: Vector2) -> float:
	return clampf((front() - you.x) / 160.0, -1.0, 1.0) if _on else 0.0


## Starts a gust at the screen's west edge (tick does it now and then).
func gust(k := 0.0) -> void:
	_on = true
	_gust += 1
	strength = k if k > 0.0 else _k * _roll(0.85, 1.1)
	_from = _view.position.x - 34.0
	_began = _time
	_wave = _roll(0, 6)
	_lane_y = _view.position.y + _roll(0.2, 0.85) * _view.size.y
	_lane_h = LANE * _view.size.y
	_to_drop = _many if steady else ceili(_many * LANE * 2.0)
	_drop_x = _from


# ---------- Once a frame (slice.gd) ----------

func tick(dt: float) -> void:
	dt = minf(dt, 0.1)
	_time += dt
	_view = get_viewport().canvas_transform.affine_inverse() * get_viewport().get_visible_rect()
	if not _on and _time >= _next:
		gust()
	if _on:
		_cross()
	elif _time > _loose:                       # between gusts: one loose leaf
		_loose = _time + _roll(6, 13) * (1.0 if steady else 2.0)
		_one_leaf()
	_brushes()
	var i := _act.size()
	while i > 0:
		i -= 1
		var t := _act[i]
		if t.shed_at >= 0.0 and _time >= t.shed_at:
			t.shed_at = -1.0
			_crown(t, 2 if randf() < 0.3 else 1)
		if not t.tick(_time):
			t.busy = false
			_act.remove_at(i)
	_move_leaves(dt)
	var now := _on or not _live.is_empty()
	if now or _drew:
		queue_redraw()
		over.queue_redraw()
	_drew = now


## The gust moves on: trees are told when it gets to them, leaves lying about are picked up.
func _cross() -> void:
	var x := front()
	_scan += 1
	if _scan % 4 == 1:
		var seen := _view.grow(16.0)
		var i := _left.bsearch(x - 1.2 * _speed - 60.0 - _wide)
		while i < _all.size() and _left[i] <= x + 30.0:
			var t := _all[i]
			i += 1
			if t.gust == _gust or t.look.frames.is_empty() or t.x1 < seen.position.x or t.x0 > seen.end.x or t.y1 < seen.position.y or t.y0 > seen.end.y:
				continue
			t.gust = _gust
			if not _in_lane((t.x0 + t.x1) / 2.0, t.foot):
				continue
			var when := _arrives((t.x0 + t.x1) / 2.0, t.foot) + _roll(-0.05, 0.1)
			if when < _time - 1.2:             # walked into view well behind the front: it's over there
				continue
			when = maxf(when, _time - 0.05)
			_sway(t, _bush if t.look.bush else _full, when, t.look.step)
			if t.look.sheds and _roll(0, 1) < 0.4:
				t.shed_at = when + 0.3
	while _to_drop > 0 and x > _drop_x:
		_drop_x += (_view.size.x + 30.0) / (_many if steady else ceili(_many * LANE * 2.0)) * _roll(0.6, 1.4)
		_to_drop -= 1
		var at_x := x + _roll(0, 16)
		var at_y := _view.position.y + _roll(0.1, 0.95) * _view.size.y if steady else _lane(at_x) + _roll(-0.9, 0.9) * _lane_h
		if not _wet(at_x, at_y) and not _state.map.blocked(at_x - _origin.x, at_y - _origin.y):
			_drop(_leaf, at_x, at_y)
	if x > _view.end.x + 210.0:
		_on = false
		_next = _time + _roll(_every.x, _every.y) * (1.0 if steady else CALM)


func _sway(t: WindTree, seq: PackedInt32Array, when: float, step: float, side := 1) -> void:
	t.go(seq, when, step, side)
	if not t.busy:
		t.busy = true
		_act.append(t)


## Whoever walks through a bush rustles it.
func _brushes() -> void:
	for id: int in _state.players:
		var p: PlayerModel = _state.players[id]
		if not p.dead:
			_brushed_by(p)
		for q in p.pets:
			_brushed_by(q)
	for m in _state.mobs:
		if not m.dead:
			_brushed_by(m)


func _brushed_by(who: Actor) -> void:
	var x := who.x + _origin.x
	var y := who.y + _origin.y
	if x < _view.position.x - 20.0 or x > _view.end.x + 20.0 or y < _view.position.y - 20.0 or y > _view.end.y + 30.0:
		return
	var was: Vector2 = _was.get(who.id, Vector2(x, y))
	_was[who.id] = Vector2(x, y)
	var dx := x - was.x
	var goes := absf(dx) + absf(y - was.y) > 0.15
	var c := Vector2i(floori(x / CELL), floori(y / CELL))
	if not _bushes.has(c):
		return
	for t: WindTree in _bushes[c]:
		var b := _brush_box(t)
		if x < b.position.x or x > b.end.x or y < b.position.y or y > b.end.y:
			continue
		var fresh := _time - t.brushed >= 0.6    # once a brush: not again until it's been left alone a moment
		if fresh and not goes:
			continue
		t.brushed = _time
		if not fresh:
			continue
		_sway(t, _brush, _time, BRUSH_STEP, -1 if (dx if dx != 0.0 else t.x0 + t.x1 - 2.0 * x) < 0.0 else 1)
		for i in (3 if randf() < 0.4 else 2):
			var f := _drop("dead" if t.look.dead else "green", clampf(x + _roll(-4, 4), t.x0 + 2.0, t.x1 - 2.0), t.y1 + _roll(1, 4), _roll(9, 14))
			if f:
				f.vx = _roll(-10, 10) + signf(dx) * 12.0


# ---------- Leaves ----------

## A new leaf: lying on the ground, or `z` px up in the air. Null when enough are about already.
func _drop(kind: String, x: float, y: float, z := 0.0) -> Leaf:
	if _pool.is_empty():
		return null
	var f: Leaf = _pool.pop_back()
	_live.append(f)
	f.pics = _pics[kind].pick_random()
	f.x = x
	f.y = y
	f.z = z
	f.vx = 0.0
	f.vz = 0.0
	f.t = 0.0
	f.rest = 0.0
	f.turn = _roll(0, 6)
	f.phase = _roll(0, 6)
	f.air = z > 0.0
	f.a = 1.0 if f.air else 0.0
	f.hidden = 0
	return f


## Leaves come off a tree's crown.
func _crown(t: WindTree, n: int) -> void:
	for i in n:
		var y := t.foot + _roll(3, 14)
		_drop(_leaf, t.x0 + (t.x1 - t.x0) * _roll(0.45, 0.9), y, y - (t.y0 + (t.y1 - t.y0) * _roll(0.15, 0.5)))


func _one_leaf() -> void:
	var pick: WindTree
	var n := 0
	for i in range(_left.bsearch(_view.position.x), _left.bsearch(_view.end.x)):
		var t := _all[i]
		if t.look.loose and t.y0 > _view.position.y - 20.0 and t.y0 < _view.end.y:
			n += 1
			if randi() % n == 0:
				pick = t
	if pick:
		_crown(pick, 1)


## Water, or off the map: a leaf is gone there.
func _wet(x: float, y: float) -> bool:
	var m := _state.map
	x -= _origin.x
	y -= _origin.y
	return x < 0.0 or y < 0.0 or x >= m.w_px or y >= m.h_px or m.slow_at(x, y)


## Would a leaf land behind a tree or a house here?
func _behind(f: Leaf) -> bool:
	var i := _left.bsearch(f.x - _wide)
	while i < _all.size() and _left[i] < f.x:
		var t := _all[i]
		i += 1
		if t.foot > f.y and f.x < t.x1 and f.y - f.z > t.y0 and f.y - f.z < t.y1:
			return true
	return false


func _move_leaves(dt: float) -> void:
	var i := _live.size()
	while i > 0:
		i -= 1
		var f := _live[i]
		var w := at(f.x, f.y)
		f.t += dt
		if f.air:                                # carried on the gust, rocking down
			f.vx += (w * 62.0 + 7.0 - f.vx) * minf(1.0, dt * 2.2)
			f.x += (f.vx + sin(f.t * 3.1 + f.phase) * 9.0) * dt
			f.z += (-(15.0 - w * 9.0) + cos(f.t * 6.2 + f.phase) * 7.0) * dt
			f.turn += dt * (3.0 + w * 7.0)
			if f.z < 9.0 and f.hidden == 0:
				f.hidden = 2 if _behind(f) or _wet(f.x, f.y) else 1
			if f.hidden == 2:
				f.a -= dt * 2.5
			if f.z <= 0.0:
				f.z = 0.0
				f.air = false
				f.vx *= 0.4
		else:                                    # hops and tumbles while the gust is over it, then lies still and fades
			if f.rest == 0.0:
				f.a = minf(1.0, f.a + dt * 4.0)
			if w > 0.3 and f.z <= 0.0 and f.t > 0.2:
				f.vz = _roll(11, 24) * (0.5 + w * 0.5)
				f.rest = 0.0
			f.vz -= 75.0 * dt
			f.z = clampf(f.z + f.vz * dt, 0.0, 5.0)
			f.vx += (w * 78.0 - f.vx) * minf(1.0, dt * (3.0 if f.z > 0.0 else 7.0))
			f.x += f.vx * dt
			f.y += f.vx * 0.12 * sin(f.t * 2.0 + f.phase) * dt
			if f.z > 0.0:
				f.turn += dt * 11.0
			elif f.vx < 4.0:
				f.vx = 0.0
				f.rest += dt
				if f.rest > 1.6 or _wet(f.x, f.y):
					f.a -= dt * 0.9
		if f.a <= 0.0 and f.t > 0.3 or f.x > _view.end.x + 30.0:
			_live[i] = _live[-1]
			_live.pop_back()
			_pool.append(f)


func _draw_leaves(on: Node2D, high: bool) -> void:
	for f in _live:
		if (f.z > 6.0) != high:
			continue
		var a := clampf(f.a, 0.0, 1.0)
		var p: LeafPic = f.pics[int(f.turn) % 6]
		if not high and f.z > 1.0:
			on.draw_texture_rect_region(_sheet, Rect2(roundf(f.x), roundf(f.y) + 1.0, 2, 1), Rect2(0, 0, 1, 1), Color(0, 0, 0, a * 0.3))
		on.draw_texture_rect_region(_sheet, Rect2(Vector2(roundf(f.x), roundf(f.y - f.z)) + p.shift, p.rect.size), p.rect, Color(1, 1, 1, a))


# ---------- On the ground: grass, dead bushes, low leaves ----------

func _draw() -> void:
	if _on:
		_draw_grass()
		_draw_flats()
	_draw_leaves(self, false)


## A bent tuft covers the painted one with a bit of the same ground from next door, then its blades go over it. All the ground
## first, then all the blades: two draw calls instead of two a tuft.
func _draw_grass() -> void:
	var x := front()
	var lean := LEAN_SOFT if strength < 0.7 else LEAN
	var n := 0
	var i := _tuft_x.bsearch(maxf(_view.position.x, x - 1.5 * _speed - 20.0) - 4.0)
	while i < _tuft_x.size() and _tuft_x[i] <= minf(_view.end.x + 4.0, x + 20.0) and n < TUFTS:
		var ty := _tufts[i * 5 + 1]
		if ty > _view.position.y - 6.0 and ty < _view.end.y + 6.0 and _in_lane(_tuft_x[i], ty):
			var u := floori((_time - _arrives(_tuft_x[i], ty)) / TUFT_STEP)
			if u >= 0 and u < 10 and lean[u] > 0:
				_lean[n * 2] = i
				_lean[n * 2 + 1] = lean[u]
				n += 1
		i += 1
	for j in n:
		i = _lean[j * 2] * 5
		var b: Array = _bent[_tufts[i + 2]]
		var to := Vector2(_tufts[i] - 2, _tufts[i + 1] + b[0])
		draw_texture_rect_region(_ground, Rect2(to, Vector2(5, b[1])), Rect2(to + Vector2(_tufts[i + 3], _tufts[i + 4]), Vector2(5, b[1])))
	for j in n:
		i = _lean[j * 2] * 5
		var b: Array = _bent[_tufts[i + 2]]
		var l := _lean[j * 2 + 1] - 1
		var r: Rect2 = b[2][l]
		draw_texture_rect_region(_sheet, Rect2(Vector2(_tufts[i] - 4, _tufts[i + 1] - 4) + b[3][l], r.size), r)


## The dead bushes painted in the ground: a bent one, with the ground under it, goes over the painted one.
func _draw_flats() -> void:
	for f in _flats:
		if not _view.intersects(Rect2(f.at, Vector2(40, 36))) or not _in_lane(f.at.x + 20.0, f.at.y + 25.0):
			continue
		var u := floori((_time - _arrives(f.at.x + 20.0, f.at.y + 25.0) - f.late) / 0.1)
		if u < 0 or u >= _full.size() or _full[u] == 0:
			continue
		var r := f.frames[_full[u] - 1]
		draw_texture_rect_region(_sheet, Rect2(f.at + f.shift[_full[u] - 1], r.size), r)
