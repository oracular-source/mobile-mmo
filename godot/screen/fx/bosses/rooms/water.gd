class_name RoomWater
extends RoomPart
## The water in Dungeon 1's rooms (state.rooms.flood: the Prior's chamber and the finale's sanctum): in over the floor from the
## middle, lapping while it stands, out again down a small whirlpool, wet stone and one puddle left behind (js/render.js floodDraw,
## drainDraw; js/area.js d1LapDraw). Also what always moves there: a pool's edge, the casting pit's coals.
## The rules turn whole tiles (Flood); this draws the edge between them from the same times. Wading: fx/wading.gd.

const SHADER := preload("res://screen/fx/bosses/rooms/water.gdshader")
const SPAN := 16.0                   # seconds the times picture can hold, from -1 on
const WET_BEFORE := -0.35            # the edge grows out of what was water already
const RISE_FOAM := [Color("#86b4a6"), Color("#5a8478")]
const DRAIN_FOAM := [Color("#33505c"), Color("#0f181e")]
const PUDDLE_S := 1.5                # it comes back to rest slowly
const SWIRL := [Color("#6f9c90"), Color("#36564f"), Color("#4a7068")]
const EYE := Color("#142220")

var flood: Flood
var _box := Rect2i()                 # map px
var _pics: Texture2D                 # the room under water; below that, drained
var _under := Node2D.new()           # the floor as the water left it
var _edge := Node2D.new()            # the water on the move
var _mat := ShaderMaterial.new()
var _loops := {}                     # name -> RoomLoop
var _img: Image
var _times: ImageTexture
var _tiles: Array[Dictionary] = []   # those on the move, with their times
var _stay: Array[Vector2i] = []      # came up before the drain cut the rise short
var _was: Flood.State = Flood.State.DRY
var _full := false
var _dry_at := -INF
var _n := 1


func begin() -> void:
	flood = rooms.flood
	_box = Rect2i(info.box[0], info.box[1], info.box[2], info.box[3])
	_pics = load("res://assets/%s/flood.png" % home.world.area_id)
	_mat.shader = SHADER
	_img = Image.create_empty(_box.size.x / GameMap.T, _box.size.y / GameMap.T, false, Image.FORMAT_RGBA8)
	_times = ImageTexture.create_from_image(_img)
	_mat.set_shader_parameter("times", _times)
	_mat.set_shader_parameter("origin", Vector2(_box.position))
	_under.position = origin
	_under.draw.connect(_draw_under)
	_edge.position = origin + Vector2(_box.position)
	_edge.material = _mat
	_edge.draw.connect(_draw_edge)
	_edge.visible = false
	keep(_under, home.world, 1)
	var hold := Node2D.new()
	hold.position = origin
	keep(hold, home.world, 2)
	for name: String in info.loops:
		var l := RoomLoop.new()
		l.setup(info.loops[name])
		hold.add_child(l)
		_loops[name] = l
	keep(_edge, home.world, 3)
	_full = flood.state == Flood.State.FULL
	if flood.state == Flood.State.RISING:      # you come back to it half way
		_move(flood.rising + flood.wet)


func warm(on: Node2D) -> void:
	warm_bit(on, _pics)
	warm_bit(on, _pics, _mat)
	warm_bit(on, FxSheet.tex)


func heard(kind: StringName, d: Dictionary) -> void:
	match kind:
		&"flood_rises":
			_full = false
			_move(flood.rising)
		&"flood_full":
			_full = true
		&"dungeon_cleared":                    # won while it was still coming in: the rest comes sooner (Flood.hurry)
			if flood.state == Flood.State.RISING:
				_move(_tiles)
		&"flood_drains":
			_n = maxi(1, d.n)
			_stay.clear()
			if not _full:
				for q in flood.draining:
					if not state.map.slow_as_built(q.x, q.y):
						_stay.append(Vector2i(q.x, q.y))
			_move(flood.draining)
		&"flood_gone":
			_dry_at = home.time
			_full = false
		&"flood_sank":
			_full = false


## New tiles on the move: their times go into the picture the shader reads.
func _move(list: Array[Dictionary]) -> void:
	_tiles = list.duplicate()
	_img.fill(Color(0, 0, 0, 1))
	var draining := flood.state == Flood.State.DRAINING
	var at := _box.position / GameMap.T
	if not draining:
		for y in _img.get_height():
			for x in _img.get_width():
				if state.map.slow_as_built(x + at.x, y + at.y):
					_put(x, y, WET_BEFORE, 128)
	for q in _tiles:
		if Rect2i(at, _img.get_size()).has_point(Vector2i(q.x, q.y)):
			_put(q.x - at.x, q.y - at.y, q.at, 255)
	_times.update(_img)
	var foam: Array = DRAIN_FOAM if draining else RISE_FOAM
	_mat.set_shader_parameter("foam_a", Vector3(foam[0].r, foam[0].g, foam[0].b))
	_mat.set_shader_parameter("foam_b", Vector3(foam[1].r, foam[1].g, foam[1].b))
	_edge.queue_redraw()
	_under.queue_redraw()


func _put(x: int, y: int, at: float, kind: int) -> void:
	var v := clampi(roundi((at + 1.0) / SPAN * 65535.0), 0, 65535)
	_img.set_pixel(x, y, Color8(v >> 8, v & 255, kind))


func tick(_dt: float) -> void:
	if flood.state != _was:
		_was = flood.state
		_under.queue_redraw()
	var moving := flood.state == Flood.State.RISING or flood.state == Flood.State.DRAINING
	_edge.visible = moving
	if moving:
		_mat.set_shader_parameter("t", flood.t)
		_mat.set_shader_parameter("beat", floorf(home.time * 2.5))
	# Which water laps now: the whole room, the pool as it always was, or the puddle it left.
	var name := ""
	if flood.state == Flood.State.FULL and _loops.has("full"):
		name = "full"
	elif flood.state == Flood.State.DRY and flood.drained and _loops.has("puddle"):
		name = "puddle"
	elif flood.state != Flood.State.DRAINING:
		name = "pool"
	for k: String in _loops:
		var l: RoomLoop = _loops[k]
		l.visible = k == name or k not in ["full", "puddle", "pool"]
		if l.visible:
			l.play(home.time)
	if name == "puddle":
		_loops.puddle.modulate.a = clampf((home.time - _dry_at) / PUDDLE_S, 0.0, 1.0)


func _pic(on: CanvasItem, at: Rect2, drained := false) -> void:
	on.draw_texture_rect_region(_pics, at, Rect2(at.position - Vector2(_box.position) + Vector2(0, _box.size.y if drained else 0), at.size))


func _draw_under() -> void:
	match flood.state:
		Flood.State.FULL:
			_pic(_under, _box)
		Flood.State.DRAINING:
			if _full:
				_pic(_under, _box)
			for q in _stay:
				_pic(_under, Rect2(q * GameMap.T, Vector2(GameMap.T, GameMap.T)))
		Flood.State.DRY:
			if flood.drained and info.drained:
				_pic(_under, _box, true)


## Over the old floor, the picture of how it will be: under water, drained, or simply the floor as built.
func _draw_edge() -> void:
	var to := Rect2(Vector2.ZERO, _box.size)
	if flood.state == Flood.State.DRAINING and not info.drained:
		_edge.draw_texture_rect_region((home.world.get_child(0) as Sprite2D).texture, to, Rect2(origin + Vector2(_box.position), _box.size))
	else:
		_edge.draw_texture_rect_region(_pics, to, Rect2(Vector2(0, _box.size.y if flood.state == Flood.State.DRAINING else 0), _box.size))


func busy(layer: int) -> bool:
	return layer == FxKind.LIT and flood.state == Flood.State.DRAINING


## A small quiet whirlpool where it goes down: two thin arms curling into a dark dimple, shrinking as the water goes.
func draw(on: CanvasItem, _layer: int) -> void:
	var left := float(flood.draining.size()) / _n
	var r0 := 3.0 + 7.0 * maxf(left, 0.25)
	var a := minf(1.0, flood.t * 2.0) * 0.6 * minf(1.0, 0.4 + left * 2.0)
	var c := flood.center + origin
	for arm in 2:
		for j in 7:
			var r := r0 * (1.0 - j / 7.0)
			var an := home.time * 3.0 + arm * PI + j * 0.6
			FxSheet.px(on, FxSheet.r(c.x + cos(an) * r), FxSheet.r(c.y + sin(an) * r * 0.55), 1, 1, FxSheet.see(SWIRL[0 if j == 0 else 1 + j % 2], a))
	FxSheet.px(on, FxSheet.r(c.x) - 1, FxSheet.r(c.y), 3, 1, FxSheet.see(EYE, a))
