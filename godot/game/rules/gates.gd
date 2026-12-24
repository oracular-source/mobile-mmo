class_name Gates
extends RefCounted
## Ways that are shut (js/world.js checkBars, namedSeal): a gate barred from one side (the chapel's east gate) opens for
## good once you lift the bar from inside; a seal opens when the named that holds it falls (the stairs under the Drowned
## Prior's water, the Bellringer's iron gate) and shuts again on a fresh dungeon run. The screen draws them from
## GameMap.bars and seals with is_open(); `opened_at` lets it play the gate rising.

const T := GameMap.T


## An area as built has every gate shut.
static func shut_all(m: GameMap) -> void:
	for b: Dictionary in m.bars:
		_turn(m, b, false)
	for q: Dictionary in m.seals:
		_turn(m, q, false)
	m.version = 0                                # the walk grid is baked from here
	m.changed = Rect2i()


## Walking into an area: the bars you lifted before stay lifted, a dungeon's seals are as this run left them.
static func entered(s: GameState) -> void:
	for b: Dictionary in s.map.bars:
		if s.gates.has(b.id) and not b.open:
			_turn(s.map, b, true)
	for i in s.map.seals.size():
		var q: Dictionary = s.map.seals[i]
		var open := DungeonRun.has(s, "seal%d" % i)
		if open != q.open:
			_turn(s.map, q, open)
		q.opened_at = -INF


static func tick(s: GameState) -> void:
	for b: Dictionary in s.map.bars:
		if b.open:
			continue
		var gate := Vector2i(int(b.tx), int(b.ty))
		var near := false
		for pid: int in s.players:
			var p: PlayerModel = s.players[pid]
			var at := Vector2i(floori(p.x / T), floori(p.y / T))
			if p.dead or maxi(absi(at.x - gate.x), absi(at.y - gate.y)) > 1:
				continue
			near = true
			var side := at - gate
			var inside: bool = {"W": side.x < 0, "E": side.x > 0, "N": side.y < 0, "S": side.y > 0}[b.from]
			if inside:
				s.gates[b.id] = true
				_turn(s.map, b, true)
				s.events.emit(&"gate_opened", {"player": pid, "gate": b.id, "at": Vector2(gate * T) + Vector2(8, 4)})
				break
			elif not b.get("near", false):
				s.events.emit(&"gate_barred", {"player": pid, "gate": b.id})
		b.near = near


## A named fell: whatever it held opens.
static func fell(s: GameState, m: MobModel) -> void:
	for i in s.map.seals.size():
		var q: Dictionary = s.map.seals[i]
		if q.open or m.sp == null or not m.sp.named or m.sp.map_name != q.by:
			continue
		_turn(s.map, q, true)
		q.opened_at = s.time
		DungeonRun.note(s, "seal%d" % i)
		s.events.emit(&"seal_opened", {"mob": m.id, "by": q.by, "at": Vector2((q.x0 + q.x1 + 1) * T / 2.0, q.y0 * T + 12.0)})


## Shuts a bar or a seal, or gives the ground back as it was.
static func _turn(m: GameMap, g: Dictionary, open: bool) -> void:
	var r := Rect2i(int(g.tx), int(g.ty), 1, 1) if g.has("tx") else Rect2i(int(g.x0), int(g.y0), int(g.x1 - g.x0) + 1, int(g.y1 - g.y0) + 1)
	r = Rect2i(r.position * T, r.size * T)
	g.open = open
	if open:
		m.put_solid_rect(r, g.was)
	else:
		g.was = m.get_solid_rect(r)
		m.set_solid_rect(r.position.x, r.position.y, r.size.x, r.size.y, 1)
