class_name AreaBits
extends Node2D
## What the web game draws by code round the monsters (js/render.js): rings of fire on the floor (gates: fx/bosses/rooms/,
## cast bars: cast_bars.gd), bolts flying, and the townsfolk (GameState.folk: idle, walking, coming and going). Reads the state only.
## Ground-picture pixels, like everything in WorldView.

const T := 16
const FOLK := "res://assets/folk/folk.json"
const BOLT_S := 0.15                       # how long a bolt's line shows (render.js beams)

var state: GameState
var origin := Vector2.ZERO
var actors: Node
var _floor := Node2D.new()                 # rings: under everyone
var _over := Node2D.new()                  # bolts: over the darkness, so they read
var _beams: Array = []                     # [from, to, colour, age]
var _folk := {}                            # FolkModel -> [holder, Sprite2D, phase]
var _pics: Dictionary                      # folk.json
var _sheet: Texture2D
var _world: WorldView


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
	_world = world
	_pics = JSON.parse_string(FileAccess.get_file_as_string(FOLK))
	_sheet = load(FOLK.get_base_dir().path_join(_pics.sheet))
	_sync_folk()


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


## The townsfolk as the state has them now: who came gets a body, who left goes, everyone stands where they are.
func _sync_folk() -> void:
	if state.map.id != _world.area_id:       # the rules have left already; this picture waits for the veil
		return
	var here := state.folk.map(func(f: FolkModel) -> Array: return [f, Vector2.ZERO])
	for n: Array in NextDoor.seen_from(state):       # and those over a joined border, looks only
		for f: FolkModel in (n[0] as GameState).folk:
			here.append([f, n[1]])
	for f: FolkModel in _folk.keys():
		if not here.any(func(q: Array) -> bool: return q[0] == f):
			(_folk[f][0] as Node2D).queue_free()
			_folk.erase(f)
	for i in here.size():
		var f: FolkModel = here[i][0]
		if not _folk.has(f):
			if not _pics.kinds.has(String(f.kind)):
				continue
			_folk[f] = _body(i * 0.37 * 7.0)       # render.js: each starts on its own beat (ph)
		var v: Array = _folk[f]
		var k: Dictionary = _pics.kinds[String(f.kind)]
		var on_way := f.walking() and not f.hold
		var walk: Dictionary = k.get("walk", {}) if on_way else {}
		var seq: Array = walk.views[String(f.view)] if not walk.is_empty() else k.seq
		var r: Array = k.frames[_frame(seq, f.walked if not walk.is_empty() else Time.get_ticks_msec() / 1000.0 + v[2])]
		var s: Sprite2D = v[1]
		var foot: Array = walk.get("anchor", k.anchor)
		s.region_rect = Rect2(r[0], r[1], r[2], r[3])
		s.offset = -Vector2(foot[0], foot[1])
		var at: Vector2 = actors.folk_spot(f) + origin + here[i][1]
		(v[0] as Node2D).position = (at / ActorView.step).round() * ActorView.step if on_way else at.round()


## [holder in the depth sort, picture, idle phase]
func _body(phase: float) -> Array:
	var r := int(_pics.shadow_r)
	var holder := Node2D.new()
	var sh := Sprite2D.new()
	sh.texture = _shadow(r)
	sh.centered = false
	sh.position = Vector2(-r, -1)
	holder.add_child(sh)
	var s := Sprite2D.new()
	s.texture = _sheet
	s.region_enabled = true
	s.centered = false
	holder.add_child(s)
	_world.sorted.add_child(holder)
	return [holder, s, phase]


## The picture of a [[frame, seconds]...] loop at `t`.
static func _frame(seq: Array, t: float) -> int:
	var whole := 0.0
	for q: Array in seq:
		whole += q[1]
	t = fmod(t, whole)
	for q: Array in seq:
		if t < q[1]:
			return int(q[0])
		t -= q[1]
	return int(seq[0][0])


static func _shadow(r: int) -> ImageTexture:
	var im := Image.create_empty(2 * r + 1, 3, false, Image.FORMAT_RGBA8)
	im.fill(Color(0, 0, 0, 0.5))
	im.set_pixel(0, 2, Color(0, 0, 0, 0))
	im.set_pixel(2 * r, 2, Color(0, 0, 0, 0))
	return ImageTexture.create_from_image(im)


func _process(delta: float) -> void:
	_sync_folk()
	for b: Array in _beams.duplicate():
		b[3] += delta
		if b[3] > BOLT_S:
			_beams.erase(b)
	_floor.queue_redraw()
	_over.queue_redraw()


func _px(on: CanvasItem, x: float, y: float, w: float, h: float, c: String) -> void:
	on.draw_rect(Rect2(x, y, w, h), Color(c))


func _draw_floor() -> void:
	var on := _floor
	var t := Time.get_ticks_msec() / 1000.0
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


## render.js line(): one pixel at a time, whole pixels.
func _line(a: Vector2, b: Vector2, c: Color) -> void:
	a = a.round()
	b = b.round()
	var n := maxi(1, int(maxf(absf(b.x - a.x), absf(b.y - a.y))))
	for i in n + 1:
		_over.draw_rect(Rect2(a.lerp(b, float(i) / n).round(), Vector2.ONE), c)
