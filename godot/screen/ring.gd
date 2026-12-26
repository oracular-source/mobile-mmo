extends Node2D
## The target ring under the picked monster (js/render.js targetRing): a thin yellow ellipse. Big ones get a ring round
## their whole body, nose to tail (the monster's own `ring`, RING1), so you can see how much room they take.
## With `friend` set it is the blue one under the friend your heals go to, brighter while they are in reach (friends.gd).
## It is brighter while you're close enough to hit, so it also answers "do I need to step in?". Reads the player's target.

const COLOR := Color("#ffcc33")
const FRIEND := Color("#6fd3ff")                   # js/render.js TARGET_ALLY
const IN_REACH := 0.75
const OUT_OF_REACH := 0.35

var state: GameState
var actors: Node
var me := -1
var friend := false
var _rx := 0


func follow() -> void:
	var p := state.player(me)
	if friend:
		_friend(p)
		return
	var m := state.mob(p.target_id) if p else null
	visible = m != null and not m.dead
	if not visible:
		return
	var v: ActorView = actors.view(m.id)
	position = (v.feet() if v else Vector2(m.x, m.y)) + Vector2(0, 1)
	modulate.a = IN_REACH if Cast.in_reach(p, m) else OUT_OF_REACH
	var w: float = v.width() if v else 16.0
	var rx := int(m.def.params.get("ring", clampi(roundi(w * 0.3) + 3, 7, 14)))
	if rx != _rx:
		_rx = rx
		queue_redraw()


func _friend(p: PlayerModel) -> void:
	var q := Friends.picked(state, p) if p else null
	visible = q != null
	if q == null:
		return
	var v: ActorView = actors.view(q.id)
	position = (v.feet() if v else q.pos()) + Vector2(0, 1)
	modulate.a = IN_REACH if Friends.gate(state, p, q) == &"" else OUT_OF_REACH
	if _rx != 8:
		_rx = 8
		queue_redraw()


func _draw() -> void:
	if _rx <= 0:
		return
	var ry := maxi(2, roundi(_rx * 0.34))
	var seen := {}
	for dx in range(-_rx, _rx + 1):
		var dy := roundi(ry * sqrt(maxf(0.0, 1.0 - pow(float(dx) / _rx, 2))))
		seen[Vector2i(dx, dy)] = true
		seen[Vector2i(dx, -dy)] = true
	for dy in range(-ry, ry + 1):
		var dx := roundi(_rx * sqrt(maxf(0.0, 1.0 - pow(float(dy) / ry, 2))))
		seen[Vector2i(dx, dy)] = true
		seen[Vector2i(-dx, dy)] = true
	for q: Vector2i in seen:
		draw_rect(Rect2(q, Vector2.ONE), FRIEND if friend else COLOR)
