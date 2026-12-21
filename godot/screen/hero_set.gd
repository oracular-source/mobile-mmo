class_name HeroSet
extends RefCounted
## One player class's exported pictures (assets/<class>/hero.json, tools/godot_export_hero.py), loaded once and shared: his
## body in every pose as colour numbers, and one sheet per weapon and shield. Which frame shows is ActorView's job.
## The body sheet is painted through a small palette (hero_body.gdshader), so a chest, helm or legs that recolours him is
## a different palette, not another sheet.

const DIR := "res://assets/%s/"
const SHADER := preload("res://screen/hero_body.gdshader")
const COLOURS := 64               # palette width (hero_body.gdshader has the same number)

static var _cache := {}

var clips := {}                   # clip -> {f: {mode: frame numbers}, t: beat seconds, at / end (a cast), turn, free...}
var items := {}                   # item id -> {slot, sheet} or {slot, part}; items that don't show aren't here
var height := 18
var body: Texture2D
var _pics: Array = []             # body picture -> Rect2 on the sheet
var _frames: Array = []           # frame -> [[body picture, x, y], order]
var _sheets := {}                 # name -> {tex, pics, frames: {frame: parts}}
var _colours: PackedColorArray
var _parts := {}
var _palettes := {}               # "chest|head|legs" looks -> ImageTexture


## null when the class has no export yet.
static func of(cls: StringName) -> HeroSet:
	if not _cache.has(cls):
		var path := DIR % cls + "hero.json"
		_cache[cls] = HeroSet.new(path) if FileAccess.file_exists(path) else null
	return _cache[cls]


## Every loaded hero picture, for warmup.gd.
static func warm() -> Array[Texture2D]:
	var out: Array[Texture2D] = []
	for h: HeroSet in _cache.values():
		if h:
			out.append(h.body)
			for s: Dictionary in h._sheets.values():
				out.append(s.tex)
	return out


func _init(path: String) -> void:
	var base := path.get_base_dir() + "/"
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	clips = d.clips
	items = d.items
	height = int(d.height)
	body = load(base + "body.png")
	_pics = _rects(d.body)
	_frames = d.frames
	_colours.resize(COLOURS)
	for i in d.palette.size():
		_colours[i + 1] = Color(d.palette[i])
	_parts = d.parts
	for n: String in d.sheets:        # small (a few KB each), so all are ready: a swap never waits for one
		_sheets[n] = {"tex": load(base + n + ".png"), "pics": _rects(d.sheets[n].pics), "frames": d.sheets[n].frames}


static func _rects(a: Array) -> Array:
	return a.map(func(r: Array) -> Rect2: return Rect2(r[0], r[1], r[2], r[3]))


## The colours for the looks worn on chest, head and legs ("" = none).
func palette(chest: String, head: String, legs: String) -> ImageTexture:
	var key := chest + "|" + head + "|" + legs
	if not _palettes.has(key):
		var c := _colours.duplicate()
		for q: Array in [["chest", chest], ["head", head], ["legs", legs]]:
			var paint: Dictionary = _parts[q[0]].get(q[1], {})
			for n: String in paint:
				c[int(n)] = Color(paint[n])
		var im := Image.create_empty(COLOURS, 1, false, Image.FORMAT_RGBA8)
		for i in COLOURS:
			im.set_pixel(i, 0, c[i])
		_palettes[key] = ImageTexture.create_from_image(im)
	return _palettes[key]


func body_rect(frame: int) -> Rect2:
	return _pics[int(_frames[frame][0][0])]


func body_at(frame: int) -> Vector2:
	return Vector2(_frames[frame][0][1], _frames[frame][0][2])


## Draws the gear of one frame on `on`, over the body: each part in the frame's order. sheets: {"w": name, "o": name}.
func draw_gear(on: CanvasItem, frame: int, sheets: Dictionary) -> void:
	var n := {"w": 0, "o": 0}
	for c: String in _frames[frame][1]:
		var s: Dictionary = _sheets[sheets[c]]
		var part: Variant = s.frames[str(frame)][n[c]]
		n[c] += 1
		if part is Array:
			var r: Rect2 = s.pics[int(part[0])]
			on.draw_texture_rect_region(s.tex, Rect2(Vector2(part[1], part[2]), r.size), r)
