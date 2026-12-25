class_name AreaBits
extends Node2D
## What the web game draws by code round the monsters (js/render.js): barred gates and seals on the floor, rings of fire,
## bolts flying, monsters' cast bars, and the townsfolk standing at their stations. Reads the state only.
## Ground-picture pixels, like everything in WorldView.

const T := 16
const FOLK := "res://assets/folk/folk.json"
const BAR_BACK := Color(0, 0, 0, 0.8)
const BAR_FILL := Color("#ffb060")
const BOLT_S := 0.15                       # how long a bolt's line shows (render.js beams)

var state: GameState
var origin := Vector2.ZERO
var actors: Node
var _floor := Node2D.new()                 # gates, seals, rings: under everyone
var _over := Node2D.new()                  # bolts and cast bars: over the darkness, so they read
var _beams: Array = []                     # [from, to, colour, age]
var _folk: Array = []                      # [Sprite2D, frames, seq, phase]
var _sheet: Texture2D


## world: its WorldView (the folk stand in its depth sort).
func setup(world: WorldView, s: GameState, a: Node) -> void:
	state = s
	actors = a
	origin = world.origin
	world.floor_layer.add_child(_floor)
	world.overlay.add_child(_over)
	_floor.draw.connect(_draw_floor)
	_over.draw.connect(_draw_over)
	s.events.listen(_heard)
	_add_folk(world)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and state:
		state.events.listeners.erase(_heard)


func _heard(kind: StringName, d: Dictionary) -> void:
	if kind == &"mob_bolt":
		var v: ActorView = actors.view(d.mob) if actors else null
		var p := state.player(d.player)
		var m := state.mob(d.mob)
		if p and m:
			var from := m.pos() + Vector2(0, -12)
			if v and v.pics and v.pics.bolt_from.has(v._d):
				from = m.pos() + v.pics.bolt_from[v._d]
			_beams.append([from + origin, p.pos() + Vector2(0, -8) + origin, Color(d.col), 0.0])


func _add_folk(world: WorldView) -> void:
	var list: Array = state.map.npcs
	if list.is_empty() or not FileAccess.file_exists(FOLK):
		return
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FOLK))
	_sheet = load("res://assets/folk/" + str(d.sheet))
	for i in list.size():
		var n: Dictionary = list[i]
		var k: Dictionary = d.kinds.get(n.kind, {})
		if k.is_empty():
			continue
		var holder := Node2D.new()
		holder.position = (Vector2(n.x, n.y) + origin).round()
		var sh := Sprite2D.new()
		sh.texture = _shadow(int(d.shadow_r))
		sh.centered = false
		sh.position = Vector2(-int(d.shadow_r), -1)
		holder.add_child(sh)
		var s := Sprite2D.new()
		s.texture = _sheet
		s.region_enabled = true
		s.centered = false
		s.offset = -Vector2(k.anchor[0], k.anchor[1])
		holder.add_child(s)
		world.sorted.add_child(holder)
		_folk.append([s, k.frames, k.seq, i * 0.37 * 7.0])       # render.js: each starts on its own beat (ph)


static func _shadow(r: int) -> ImageTexture:
	var im := Image.create_empty(2 * r + 1, 3, false, Image.FORMAT_RGBA8)
	im.fill(Color(0, 0, 0, 0.5))
	im.set_pixel(0, 2, Color(0, 0, 0, 0))
	im.set_pixel(2 * r, 2, Color(0, 0, 0, 0))
	return ImageTexture.create_from_image(im)


func _process(delta: float) -> void:
	var t := Time.get_ticks_msec() / 1000.0
	for f: Array in _folk:
		var seq: Array = f[2]
		var at: float = fmod(t + f[3], SpriteSet._sum(seq.map(func(q: Array) -> float: return q[1])))
		var k := 0
		for q: Array in seq:
			if at < q[1]:
				k = int(q[0])
				break
			at -= q[1]
		var r: Array = f[1][k]
		(f[0] as Sprite2D).region_rect = Rect2(r[0], r[1], r[2], r[3])
	for b: Array in _beams.duplicate():
		b[3] += delta
		if b[3] > BOLT_S:
			_beams.erase(b)
	_floor.queue_redraw()
	_over.queue_redraw()


func _px(on: CanvasItem, x: float, y: float, w: float, h: float, c: String) -> void:
	on.draw_rect(Rect2(x, y, w, h), Color(c))


## render.js: a barred gate's two plank leaves with the bar across, or swung open; a seal as flood water over the steps,
## an iron gate rising (the Bellringer's), or a stone slab.
func _draw_floor() -> void:
	var on := _floor
	var t := Time.get_ticks_msec() / 1000.0
	var rooms := state.rooms
	for b in (rooms.bars if rooms else ([] as Array[BarredGate])):
		var x: float = b.tile.x * T + origin.x
		var y: float = b.tile.y * T + origin.y
		_px(on, x - 1, y - 6, 3, 22, "#0b0a0f"); _px(on, x + 14, y - 6, 3, 22, "#0b0a0f")
		_px(on, x, y - 5, 1, 20, "#84848e"); _px(on, x + 15, y - 5, 1, 20, "#5a5a64")
		if not b.open:
			_px(on, x + 1, y - 3, 14, 18, "#0b0a0f"); _px(on, x + 2, y - 2, 12, 16, "#4a3222")
			for i in [4, 7, 10]:
				_px(on, x + 2 + i, y - 2, 1, 16, "#2a1a12")
			_px(on, x + 1, y + 4, 14, 3, "#0b0a0f"); _px(on, x + 1, y + 5, 14, 1, "#7a5a42")
			_px(on, x + 3, y + 4, 2, 3, "#2b2738"); _px(on, x + 11, y + 4, 2, 3, "#2b2738")
		else:
			_px(on, x + 1, y - 3, 3, 18, "#0b0a0f"); _px(on, x + 2, y - 2, 1, 16, "#4a3222")
			_px(on, x + 12, y - 3, 3, 18, "#0b0a0f"); _px(on, x + 13, y - 2, 1, 16, "#4a3222")
			_px(on, x - 4, y + 13, 8, 2, "#0b0a0f"); _px(on, x - 3, y + 13, 6, 1, "#7a5a42")
	for q in (rooms.seals if rooms else ([] as Array[Seal])):
		var x: float = q.tiles.position.x * T + origin.x
		var y: float = q.tiles.position.y * T + origin.y
		var w: float = q.tiles.size.x * T
		if q.by != "drowned_prior":                     # an iron gate that rises into the arch
			var p := 1.0 - minf(1.0, (state.time - q.opened_at) / 1.4) if q.open else 1.0
			if p <= 0.0:
				continue
			var top: float = (q.tiles.end.y - 1) * T - 6 + origin.y
			var h := roundf(22 * p)
			_px(on, x - 1, top - 2, w + 2, 3, "#0b0a0f"); _px(on, x, top - 1, w, 1, "#4a4652")
			var bx := x + 1
			while bx < x + w - 1:
				_px(on, bx, top, 3, h, "#0b0a0f"); _px(on, bx + 1, top, 1, h, "#6a5a4e")
				bx += 4
			for cy in [5, 14]:
				if cy < h:
					_px(on, x, top + cy, w, 3, "#0b0a0f"); _px(on, x, top + cy + 1, w, 1, "#7a6458")
			continue
		if q.open:
			continue
		var hh: float = q.tiles.size.y * T                # the Prior's flood water over the steps
		_px(on, x, y, w, hh, "#2b4a48"); _px(on, x, y, w, 1, "#1d3432")
		for i in 6:
			_px(on, x + fmod(i * 23 + floorf(t * 6), w - 4), y + 3 + (i * 11) % int(hh - 6), 4, 1, "#5f8a80")
	for h: Dictionary in state.hazards:                      # Ember Brand, Fire Ring: embers round, filling in
		var p: float = h.t / h.dur
		var c := Vector2(h.x, h.y) + origin
		for a in 56:
			if (a + floori(t * 10)) % 6 == 0:
				continue
			var an := a / 56.0 * TAU
			_px(on, roundf(c.x + cos(an) * h.r), roundf(c.y + sin(an) * h.r * 0.6) - 1, 2, 2, "#ff8a3c" if a % 2 else "#ffe9a8")
		var fill := Color("#ffb060") if p > 0.8 and floori(t * 12) % 2 else Color("#c4471f")
		fill.a = 0.18 + 0.32 * p
		on.draw_set_transform(c, 0.0, Vector2(1.0, 0.6))
		on.draw_circle(Vector2.ZERO, h.r * p, fill)
		on.draw_set_transform(Vector2.ZERO)


func _draw_over() -> void:
	for b: Array in _beams:
		_line(b[0], b[1], b[2])
	for m in state.mobs:                                     # a cast bar over a casting monster's head
		if m.dead or m.casting.is_empty():
			continue
		var v: ActorView = actors.view(m.id) if actors else null
		var top := (v.feet() if v else m.pos() + origin) + Vector2(-8, -(v.height() if v else 16.0) - 5)
		_over.draw_rect(Rect2(top, Vector2(16, 2)), BAR_BACK)
		_over.draw_rect(Rect2(top, Vector2(roundf(16.0 * clampf(m.casting.t / m.casting.dur, 0, 1)), 2)), BAR_FILL)


## render.js line(): one pixel at a time, whole pixels.
func _line(a: Vector2, b: Vector2, c: Color) -> void:
	a = a.round()
	b = b.round()
	var n := maxi(1, int(maxf(absf(b.x - a.x), absf(b.y - a.y))))
	for i in n + 1:
		_over.draw_rect(Rect2(a.lerp(b, float(i) / n).round(), Vector2.ONE), c)
