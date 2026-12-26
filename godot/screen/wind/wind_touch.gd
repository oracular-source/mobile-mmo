class_name WindTouch
extends Node2D
## What else the wind touches (ENV1, owner, Dec 23: "make it so the wind picks up the water a little bit ... interactive
## systems for the environment"): a gust ruffles the water it crosses. (Flames leaning and embers: flames.gd.) Small and seldom, as calm
## as the gusts themselves. A child of WorldWind: over the ground, under everything standing. Nothing is drawn while nothing blows.
## Tried and dropped: grass bending under your feet; the tufts are too small and dark to see it at the game's size.

const CELL := Vector2i(11, 5)        # one ruffle at most in each of these patches of water, px
const SHARE := 0.42                  # of the patches get one
const LIFE := 0.95                   # seconds a ruffle lasts
const LIT := Color("#6f9aa3")
const DIM := Color("#3f6670")

static var on := false               # DRAFT (Art 2, Dec 26): switched on when the owner says yes

var _wind: WorldWind
var _wet: PackedByteArray            # map px: water here?
var _w := 0
var _h := 0
var _drew := false


static func under(w: WorldWind, dir: String) -> WindTouch:
	if not on:
		return null
	var n := WindTouch.new()
	n._wind = w
	if ResourceLoader.exists(dir + "water.png"):
		var im: Image = (load(dir + "water.png") as Texture2D).get_image()
		if im.is_compressed():
			im.decompress()
		im.convert(Image.FORMAT_L8)
		n._wet = im.get_data()
		n._w = im.get_width()
		n._h = im.get_height()
	w.add_child(n)
	return n


func tick() -> void:
	if _wind._on or _drew:
		queue_redraw()
	_drew = _wind._on

func _draw() -> void:
	if _wind._on and _w > 0:
		_draw_ruffles()


## Short level lines that open, run a few pixels with the gust and close, only where it is passing.
func _draw_ruffles() -> void:
	var o := _wind._origin
	var x := _wind.front() - o.x
	var v := _wind._view
	var x0 := maxi(0, floori(maxf(v.position.x - o.x, x - (LIFE + 0.4) * _wind._speed) / CELL.x))
	var x1 := mini(ceili(float(_w) / CELL.x), ceili(minf(v.end.x - o.x, x + 20.0) / CELL.x))
	var y0 := maxi(0, floori((v.position.y - o.y) / CELL.y))
	var y1 := mini(ceili(float(_h) / CELL.y), ceili((v.end.y - o.y) / CELL.y))
	for cy in range(y0, y1):
		for cx in range(x0, x1):
			var h := hash(Vector3i(cx, cy, _wind._gust))
			if (h & 1023) / 1023.0 > SHARE:
				continue
			var at := Vector2(cx * CELL.x + (h >> 10) % CELL.x, cy * CELL.y + (h >> 16) % CELL.y)
			if not _water(at.x, at.y):
				continue
			var u := (_wind._time - _wind._arrives(at.x + o.x, at.y + o.y)) / LIFE
			if u < 0.0 or u >= 1.0:
				continue
			var half := sin(u * PI) * (1.5 + ((h >> 20) & 3))
			var mid := at.x + floorf(u * 6.0)
			_line(mid - half, mid + half, at.y, DIM)
			if half > 2.0 and h & (1 << 24):
				_line(mid - half * 0.5, mid + half * 0.5, at.y, LIT)


func _line(a: float, b: float, y: float, c: Color) -> void:
	var from := -1
	for x in range(roundi(a), roundi(b) + 1):       # never over the bank
		var ok := x < roundi(b) and _water(x, y)
		if ok and from < 0:
			from = x
		elif not ok and from >= 0:
			draw_texture_rect_region(_wind._sheet, Rect2(Vector2(from, y) + _wind._origin, Vector2(x - from, 1)), Rect2(0, 0, 1, 1), c)
			from = -1


func _water(x: float, y: float) -> bool:
	return x >= 0.0 and y >= 1.0 and x < _w and y < _h - 1 and _wet[int(y) * _w + int(x)] > 0
