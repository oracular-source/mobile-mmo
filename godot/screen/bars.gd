extends Node2D
## Small health bars over anyone hurt (monsters below full, you when hurt), drawn over the darkness. Reads state only.

## Off (owner, Dec 20 17:27): the game has no bars over heads. An on/off setting is on the backlog (HPBAR1).
const SHOW := false

var state: GameState
var actors: Node


func _process(_d: float) -> void:
	queue_redraw()


func _draw() -> void:
	if state == null or not SHOW:
		return
	for m in state.mobs:
		if not m.dead and m.hp < m.maxhp:
			_bar(m.id, m.hp / m.maxhp, Color("#c0392b"))
	for pid: int in state.players:
		var p: PlayerModel = state.players[pid]
		var mx := Rules.max_hp(p.cls, p.lvl)
		if not p.dead and p.hp < mx - 0.5:
			_bar(pid, p.hp / mx, Color("#3fae4f"))


func _bar(id: int, f: float, c: Color) -> void:
	var v: ActorView = actors.view(id)
	if v == null:
		return
	var at := v.feet() + Vector2(-8, -v.height() - 3)
	draw_rect(Rect2(at, Vector2(16, 2)), Color(0, 0, 0, 0.8))
	draw_rect(Rect2(at, Vector2(round(16.0 * clampf(f, 0.0, 1.0)), 2)), c)
