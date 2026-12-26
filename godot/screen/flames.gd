extends Node2D
## Flames and glow caps, drawn after the darkness so they stay bright (web game world.js glowFlame, glowCap). Positions are
## ground-picture pixels (meta.json flames, flame_strips, glow_caps).
## The web game's cover rule (render.js flmDraw): when a tree, a building or a character in front overlaps one, it is drawn
## in the depth sort just before the first of them instead, under the darkness, so whoever stands in front covers it.
## All flames over the darkness are one draw call (one sheet), redrawn only when a flame changes picture.


## One flame or cap while it's in the depth sort.
class InSort:
	extends Node2D
	var who: Glow
	var host: Node2D

	func _draw() -> void:
		draw_set_transform(Vector2(0, -position.y))   # drawn in ground pixels whatever its sort line is
		if who.cap:
			host.draw_cap(self, who)
		else:
			host.draw_flame(self, who)


class Glow:
	extends RefCounted
	var pos: Vector2
	var by: float                 # its sort line: feet south of it are in front
	var front: float              # the first tree or building always in front, INF if none
	var box: Rect2                # what has to be overlapped to cover it
	var cap := false
	var kind := 0                 # STRIP, TINY, LAMP, FIRE, GLINT
	var nth := 0                  # GLINT: which of the stall's stones this is
	var big := false
	var phase := 0.0
	var spots: PackedVector2Array
	var strip_y := 0.0
	var frames := 1
	var fps := 8.0
	var size: Vector2
	var off: Vector2
	var frame := -1
	var home := 0                 # 0 off screen, 1 over the darkness, 2 in the sort
	var node: InSort
	var out := false              # not burning now (put_out)
	var lean := 0                 # px its tip leans in a gust, 0-2
	var gust := 0.0               # seconds since the gust got here (its embers)
	var low := 0.0                # guttering: how much of its top is gone, 0-1 (fx/bosses/rooms/fires.gd)


enum { STRIP, TINY, LAMP, FIRE, GLINT }

const HOT := Color("#ffb347")
const PALE := Color("#ffe9a8")
const RED := Color("#e0611f")
const LAMP_ON := Color("#ffd27a")
const CAP := Color("#b8fff0")
# The gem stall (js/world.js gemGlint): every 3 s there is a chance that one stone, picked at random, sparkles (the star's sizes in GLINT_SEQ).
const GLINT_EVERY := 3.0
const GLINT_CHANCE := 0.6
const GLINT_SEQ: Array[int] = [0, 1, 2, 1, 0]
const SPORE := Color("#9af0e0")

var _flames: Array[Glow] = []
var _caps: Array[Glow] = []
var _near: Array[ActorView] = []  # everyone in the depth sort
var _sheet: Texture2D
var _cap_layer := Node2D.new()
var _t := 0.0
var wind: WorldWind                # the area's wind, null = none (ENV1: a gust leans the open flames and takes embers off a campfire)
var _stones := 0
var _glint_n := -1                # the 3 s stretch its dice were rolled for: which stone, and when in it
var _glint_on := -1
var _glint_at := 0.0


## sorted: the world's depth sort (things and characters).
func setup(meta: Dictionary, area_id: String, sorted: Node2D) -> void:
	var path := "res://assets/%s/flames.png" % area_id
	if ResourceLoader.exists(path):
		_sheet = load(path)
	var strips: Dictionary = meta.get("flame_strips", {})
	var ox := float(meta.origin[0])
	for f: Dictionary in meta.get("flames", []):
		if f.hidden:
			continue
		var g := _glow(f, sorted)
		g.box = Rect2(g.pos + Vector2(-3, -7), Vector2(10, 10))
		g.big = bool(f.big)
		if f.has("strip"):
			var s: Dictionary = strips[f.strip]
			g.kind = STRIP
			g.phase = f.phase
			g.fps = s.fps
			g.frames = int(s.frames)
			g.strip_y = s.y
			g.size = Vector2(s.frame_size[0], s.frame_size[1])
			g.off = Vector2(s.offset[0], s.offset[1])
			if f.has("glint"):
				g.kind = GLINT
				g.nth = int(f.glint) - 1
				_stones = int(f.glints)
		elif f.tiny:
			g.kind = TINY
			g.fps = 6.0
			g.phase = g.pos.x - ox
			g.frames = 3
		elif f.lamp:
			g.kind = LAMP
			g.fps = 5.0
			g.frames = 4
		else:
			g.kind = FIRE
			g.frames = 3
		_flames.append(g)
	for c: Dictionary in meta.get("glow_caps", []):
		var g := _glow(c, sorted)
		g.cap = true
		g.phase = c.phase
		g.box = Rect2(g.pos + Vector2(-2, -10), Vector2(20, 26))
		for q: Array in c.spots:
			g.spots.append(g.pos + Vector2(q[0], q[1]))
		_caps.append(g)
	add_child(_cap_layer)
	_cap_layer.draw.connect(_draw_caps)
	sorted.child_entered_tree.connect(_came)
	sorted.child_exiting_tree.connect(_left)


func _glow(d: Dictionary, sorted: Node2D) -> Glow:
	var g := Glow.new()
	g.pos = Vector2(d.x, d.y)
	g.by = d.sort_y
	g.front = INF if d.get("front_y") == null else float(d.front_y) + 0.5   # things sort half a pixel lower (world_view.gd)
	g.node = InSort.new()
	g.node.who = g
	g.node.host = self
	g.node.visible = false
	sorted.add_child(g.node)
	return g


## The flames inside this box stop burning, or burn again (Brother Iris's candles).
func put_out(box: Rect2, out: bool) -> void:
	for g in _flames:
		if box.has_point(g.pos):
			g.out = out


func _came(n: Node) -> void:
	if n is ActorView and not _near.has(n):
		_near.append(n)


func _left(n: Node) -> void:
	if n is ActorView:
		_near.erase(n)


func _process(_d: float) -> void:
	_t = Time.get_ticks_msec() / 1000.0
	var view := get_viewport().canvas_transform.affine_inverse() * get_viewport_rect()
	var redraw := false
	for g in _flames:
		var was := g.home
		_place(g, view)
		redraw = redraw or was != g.home and (was == 1 or g.home == 1)
		if g.home == 0:
			continue
		var k := posmod(floori(_t * g.fps + g.phase), g.frames) if g.kind != GLINT else _glint(g)
		if g.kind == LAMP:
			k = mini(k, 1)        # one beat in four is darker
		var blown := _blow(g) if wind and WindTouch.on else false
		if k != g.frame or blown:
			g.frame = k
			if g.home == 2:
				g.node.queue_redraw()
			else:
				redraw = true
	if redraw:
		queue_redraw()
	var caps := false             # caps breathe, so they redraw while in view
	for g in _caps:
		var was := g.home
		_place(g, view)
		caps = caps or g.home == 1 or was == 1
		if g.home == 2:
			g.node.queue_redraw()
	if caps:
		_cap_layer.queue_redraw()


## Does the gust lean this flame now? True: draw it again. Lamps have glass, the stall's stones don't burn.
func _blow(g: Glow) -> bool:
	if g.kind == LAMP or g.kind == GLINT:
		return false
	var a := wind.at(g.pos.x, g.pos.y) * wind.strength
	var was := g.lean
	g.lean = 2 if a > 0.6 and g.big else 1 if a > 0.25 else 0
	var blew := g.gust > 0.0
	g.gust = maxf(0.0, _gust_age(g)) if wind.blowing() else 0.0
	return g.lean != was or g.big and (g.gust > 0.0 or blew)


func _gust_age(g: Glow) -> float:
	return wind._time - wind._arrives(g.pos.x, g.pos.y)


## A few embers off a campfire while the gust passes: up and away with it, hot, then red, then gone.
func _embers(on: Node2D, g: Glow) -> void:
	for i in 6:
		var t := g.gust - 0.1 - i * 0.17
		if t <= 0.0 or t >= 0.9:
			continue
		var x := g.pos.x + (i * 7) % 4 - 1 + t * (26.0 + (i * 5) % 9) + sin(t * 9.0 + i * 2.1)
		var y := g.pos.y - 6.0 - t * (17.0 - (i * 3) % 7) + t * t * 6.0
		var c := PALE if t < 0.15 else HOT if t < 0.45 else RED
		_px(on, floorf(x), floorf(y), 1, 1, Color(c, 1.0 if t < 0.6 else (0.9 - t) / 0.3))


## A picture with its top blown over: the upper part one or two pixels along, the foot where it was.
func _strip(on: Node2D, g: Glow, k: int, cut: float) -> void:
	var h := g.size.y - cut
	var bands: Array = [[0.0, h, 0]] if g.lean == 0 else [[0.0, ceilf(h * 0.35), g.lean], [ceilf(h * 0.35), ceilf(h * 0.7), 1 if g.lean > 1 else 0], [ceilf(h * 0.7), h, 0]]
	for b: Array in bands:
		if b[1] > b[0]:
			on.draw_texture_rect_region(_sheet, Rect2(g.pos + g.off + Vector2(b[2], cut + b[0]), Vector2(g.size.x, b[1] - b[0])),
				Rect2(k * g.size.x, g.strip_y + cut + b[0], g.size.x, b[1] - b[0]))


## Which star shows on this stone now, -1 = none.
func _glint(g: Glow) -> int:
	var n := floori(_t / GLINT_EVERY)
	if n != _glint_n:
		_glint_n = n
		_glint_on = randi() % maxi(1, _stones) if randf() < GLINT_CHANCE else -1
		_glint_at = randf() * (GLINT_EVERY - 0.6)
	if g.nth != _glint_on:
		return -1
	var i := floori((_t - n * GLINT_EVERY - _glint_at) * g.fps)
	return GLINT_SEQ[i] if i >= 0 and i < GLINT_SEQ.size() else -1


## Off screen, over the darkness, or in the sort just before the first thing or character in front of it.
func _place(g: Glow, view: Rect2) -> void:
	if g.out or not view.intersects(g.box):
		if g.home == 2:
			g.node.visible = false
		g.home = 0
		return
	var y := g.front
	for v in _near:
		var p := v.position
		# render.js flmDraw: a character's picture is taken as 48 px to each side, 96 up, 16 down.
		if p.y > g.by and p.y < y and g.box.end.x > floorf(p.x) - 48.0 and g.box.position.x < floorf(p.x) + 48.0 \
				and g.box.end.y > floorf(p.y) - 96.0 and g.box.position.y < floorf(p.y) + 16.0 and _near_it(v, g.box):
			y = p.y
	if y == INF:
		if g.home == 2:
			g.node.visible = false
		g.home = 1
		return
	y -= 0.01
	if g.home != 2 or g.node.position.y != y:
		g.node.position.y = y
		g.node.visible = true
		g.node.queue_redraw()
	g.home = 2


## render.js flmNear: does this body really reach the flame? (The wide box above alone dulled every wall torch you walked up to.)
static func _near_it(v: ActorView, box: Rect2) -> bool:
	var w := 13.0
	var up := 23.0
	var m := v.model as MobModel
	if m:
		if m.dead:
			return false
		var big := m.boss != null or m.def.rank == MonsterDef.Rank.NAMED
		w = 30.0 if m.type == &"iris" else 24.0 if big else floorf(v.width() / 2.0) + 3.0
		up = 64.0 if m.type == &"iris" else 56.0 if big else v.side_height() + 4.0
	return box.intersects(Rect2(v.position.x - w, v.position.y - up, w * 2.0, up + 3.0))


func _draw() -> void:
	for g in _flames:
		if g.home == 1:
			draw_flame(self, g)


func _draw_caps() -> void:
	for g in _caps:
		if g.home == 1:
			draw_cap(_cap_layer, g)


func _px(on: Node2D, x: float, y: float, w: float, h: float, c: Color) -> void:
	if _sheet:                    # the sheet's white pixel, so it stays in the same draw call as the pictures
		on.draw_texture_rect_region(_sheet, Rect2(x, y, w, h), Rect2(0, 0, 1, 1), c)
	else:
		on.draw_rect(Rect2(x, y, w, h), c)


func draw_flame(on: Node2D, g: Glow) -> void:
	var x := g.pos.x
	var y := g.pos.y
	var k := g.frame
	if g.kind == GLINT and k < 0:
		return
	if g.big and g.gust > 0.0:
		_embers(on, g)
	match g.kind:
		STRIP, GLINT:
			var cut := roundf(g.low * g.size.y)
			_strip(on, g, k, cut)
		TINY:
			_px(on, x + g.lean, y - 2 - (1 if k == 1 else 0), 1, 2, HOT)
			_px(on, x, y - 1, 1, 1, PALE)
		LAMP:
			_px(on, x + 4, y - 4, 2, 3, LAMP_ON if k else HOT)
		FIRE:
			_px(on, x - 1 + (1 if g.lean else 0), y - 4 - (1 if k == 1 else 0), 3, 4, RED)
			if g.big:
				_px(on, x - 2, y - 2, 5, 2, RED)
			_px(on, x, y - 3, 1, 2, HOT)
			if k != 2:
				_px(on, x, y - 2, 1, 1, PALE)


## world.js glowCap: each cap's top breathes a cold blue-green, a spore drifts up now and then.
func draw_cap(on: Node2D, g: Glow) -> void:
	for i in g.spots.size():
		var p := 0.5 + 0.5 * sin(_t * 0.8 + g.phase + i * 1.3)
		var q := g.spots[i]
		on.draw_rect(Rect2(q.x, q.y, 1, 1), Color(CAP, 0.45 + 0.55 * p))
		if p > 0.7:
			on.draw_rect(Rect2(q.x - 1, q.y, 3, 1), Color(CAP, 0.5 * p))
	var ph := fposmod(_t * 0.15 + g.phase, 1.0)
	on.draw_rect(Rect2(g.pos.x + 8 + floorf(sin(_t * 0.9 + g.phase) * 3 + 0.5), floorf(g.pos.y + 8 - ph * 16 + 0.5), 1, 1),
		Color(SPORE, 0.6 * sin(ph * PI)))
