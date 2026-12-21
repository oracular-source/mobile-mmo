class_name SoulView
extends Node2D
## Your souls where you fell, and the soul rushing back into you when you touch it (js/anim.js soulDraw, soulPickDraw;
## timings from js/data/sprites.js SOUL_FX and PDEATH.soul). Drawn over the darkness, so it glows in the darkest tunnel.
## Pictures: tools/godot_export_soul.py. Reads the player's souls and hears `soul_back`; changes nothing.

const W := 7
const H := 10
const HOVER := 3
const BOB: Array[int] = [0, 0, 0, -1, -1, -1, -2, -2, -2, -2, -1, -1, -1, 0, 0, 0]
const BOB_STEP := 0.1
const FLICK := 0.2
const RISE_WAIT := 0.45              # hidden while the body falls
const RISE_UP := 0.7
const RISE_FROM := 8.0
const LEAN := 0.12
const RUSH: Array[float] = [0.2, 0.5, 0.8, 1.0]
const RUSH_STEP := 0.04
const FLASH := 0.06
const MOTE := 0.09
const MOTES := 12
const MOTE_AT: Array[Vector2] = [Vector2(-4, 0), Vector2(4, 2), Vector2(-1, 1), Vector2(2, -1), Vector2(-3, 3)]
const LIGHT := Color("#b0d8ff")
const MID := Color("#6ea0de")
const WHITE := Color("#f0faff")

var state: GameState
var actors: Node
var me := -1
var origin := Vector2.ZERO
var _pic: Texture2D = preload("res://assets/soul/soul.png")
var _pool := Node2D.new()            # the light on the ground adds to what's under it, so it has its own material
var _picks: Array = []               # [x, y, started (game time)]
var _drew := false


func setup(s: GameState, a: Node, player_id: int) -> void:
	state = s
	actors = a
	me = player_id
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_pool.material = add
	_pool.show_behind_parent = true
	_pool.draw.connect(_draw_pools)
	add_child(_pool)
	s.events.listen(func(kind: StringName, d: Dictionary) -> void:
		if kind == &"soul_back" and d.player == me:
			_picks.append([Vector2(d.x, d.y), state.time]))


func new_area(o: Vector2) -> void:
	origin = o
	_picks.clear()


func _here() -> Array:
	var p := state.player(me) if state else null
	return p.souls.filter(func(q: Dictionary) -> bool: return q.area == state.map.id) if p else []


func _process(_d: float) -> void:
	if state == null:
		return
	var any := not _here().is_empty() or not _picks.is_empty()
	if any or _drew:                             # nothing out: nothing redrawn
		queue_redraw()
		_pool.queue_redraw()
	_drew = any


## How far a soul has risen: [strength 0..1 in 3 steps, px still to rise].
func _risen(q: Dictionary) -> Vector2:
	var e: float = state.time - float(q.born)
	if e < RISE_WAIT:
		return Vector2.ZERO
	var p := minf(1.0, (e - RISE_WAIT) / RISE_UP)
	return Vector2(minf(3.0, 1.0 + floorf(p * 3.0)) / 3.0, roundf(RISE_FROM * (1.0 - p) * (1.0 - p)))


func _bob() -> int:
	return BOB[int(state.time / BOB_STEP) % BOB.size()]


func _draw_pools() -> void:
	for q: Dictionary in _here():
		var r := _risen(q)
		var at := (origin + Vector2(q.x, q.y)).round()
		_pool.draw_texture_rect_region(preload("res://assets/soul/pool.png"), Rect2(at + Vector2(-7, -3), Vector2(15, 6)),
			Rect2(0 if _bob() > -2 else 15, 0, 15, 6), Color(1, 1, 1, r.x))


func _blit(at: Vector2, frame: int, a: float) -> void:
	draw_texture_rect_region(_pic, Rect2(at.round(), Vector2(W, H)), Rect2(frame * W, 0, W, H), Color(1, 1, 1, a))


func _dot(at: Vector2, c: Color, a: float) -> void:
	draw_rect(Rect2(at.round(), Vector2.ONE), Color(c, a))


func _draw() -> void:
	if state == null:
		return
	for q: Dictionary in _here():
		var r := _risen(q)
		if r.x > 0.0:
			var at := (origin + Vector2(q.x, q.y)).round()
			_blit(at + Vector2(-3, r.y - HOVER - H + _bob()), int(state.time / FLICK) % 4, r.x)
	for f in _picks.duplicate():
		if not _draw_pick(f[0] + origin, state.time - f[1]):
			_picks.erase(f)


## It leans away, rushes into your chest with two faint copies behind it, flashes, then motes rise off you.
func _draw_pick(from: Vector2, e: float) -> bool:
	var v: ActorView = actors.view(me)
	if v == null:
		return false
	var chest := v.feet().round() + Vector2(0, -10)
	var a := from.round() + Vector2(-3, -HOVER - H)
	var b := chest - Vector2(3, 5)
	var rush := RUSH.size() * RUSH_STEP
	if e < LEAN:
		_blit(a + Vector2.ONE, 0, 1.0)
		return true
	e -= LEAN
	if e < rush:
		var i := mini(RUSH.size() - 1, int(e / RUSH_STEP))
		for j in range(maxi(0, i - 2), i):
			_blit(a.lerp(b, RUSH[j]), 0, 0.25 + 0.15 * (j - maxi(0, i - 2)))
		_blit(a.lerp(b, RUSH[i]), 0, 1.0 if RUSH[i] < 1.0 else 0.6)
		return true
	e -= rush
	if e < FLASH:
		for d: Vector2 in [Vector2.ZERO, Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
			_dot(chest + d, WHITE, 1.0)
			_dot(chest + d * 2.0, LIGHT if d != Vector2.ZERO else WHITE, 0.8 if d != Vector2.ZERO else 1.0)
		return true
	e -= FLASH
	if e < FLASH:
		_dot(chest, LIGHT, 0.9)
		for d: Vector2 in [Vector2(3, 0), Vector2(-3, 0), Vector2(0, 3), Vector2(0, -3), Vector2(2, 2), Vector2(-2, 2), Vector2(2, -2), Vector2(-2, -2)]:
			_dot(chest + d, MID, 0.7)
		return true
	var t := int((e - FLASH) / MOTE)
	if t >= MOTES:
		return false
	for d in MOTE_AT:
		if t < int(absf(d.y) / 2.0):
			continue
		var al := maxf(0.0, 1.0 - float(t) / MOTES)
		@warning_ignore("integer_division")
		_dot(chest + Vector2(d.x + (t / 6) * signf(d.x), -2.0 - d.y - t), LIGHT if al > 0.5 else MID, al)
	return true
