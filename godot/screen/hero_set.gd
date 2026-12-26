class_name HeroSet
extends RefCounted
## One player class's exported pictures (assets/<class>/hero.json, tools/godot_export_hero.py), loaded once and shared: his
## body in every pose as colour numbers, and one sheet per weapon and shield. Which frame shows is ActorView's job.
## The body sheet is painted through a small palette (hero_body.gdshader), so a chest, helm or legs that recolours him is
## a different palette, not another sheet.

const DIR := "res://assets/%s/"
const SHADER := preload("res://screen/hero_body.gdshader")

static var _cache := {}
static var _riders := {}

var clips := {}                   # clip -> {f: {mode: frame numbers}, t: beat seconds, at / end (a cast), turn, free...}
var acts := {}                    # ability -> level 10+ choice ("12a", "" = none) -> what he holds -> {clip | cycle, hold...} (acts.json)
var hold := {}                    # the numbers of a cast hold: how long each part lasts, which frames it uses
var items := {}                   # item id -> {slot, sheet} or {slot, part}; items that don't show aren't here
var height := 18
var hands := 0                    # a rider's: how low he holds the reins (horse_pics.gd draw_over)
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


## The same class sitting on a horse (assets/<class>/ride.json, tools/godot_export_horse.py): one clip, `ride` [8 views].
## Small, and only read once that character owns a horse.
static func rider(cls: StringName) -> HeroSet:
	if not _riders.has(cls):
		var path := DIR % cls + "ride.json"
		_riders[cls] = HeroSet.new(path) if FileAccess.file_exists(path) else null
	return _riders[cls]


## Lets go of every class not being played, so one class's pictures are in memory, not fourteen.
static func keep_only(ids: Array) -> void:
	for c: StringName in _cache.keys():
		if not ids.has(c):
			_cache.erase(c)
	for c: StringName in _riders.keys():
		if not ids.has(c):
			_riders.erase(c)


## Every loaded hero picture, for warmup.gd.
static func warm() -> Array[Texture2D]:
	var out: Array[Texture2D] = []
	for h: HeroSet in _cache.values() + _riders.values():
		if h:
			out.append(h.body)
			for s: Dictionary in h._sheets.values():
				out.append(s.tex)
	return out


func _init(path: String) -> void:
	var base := path.get_base_dir() + "/"
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	clips = d.clips
	var riding := path.ends_with("ride.json")
	if riding:
		hands = int(d.hands)
	else:
		var how: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(base + "acts.json"))
		acts = how.acts
		hold = how.hold
	items = d.items
	height = int(d.height)
	body = load(base + ("ride.png" if riding else "body.png"))
	_pics = _rects(d.body)
	_frames = d.frames
	_colours.resize(nearest_po2(d.palette.size() + 1))
	for i in d.palette.size():
		_colours[i + 1] = Color(d.palette[i])
	_parts = d.parts
	for n: String in d.sheets:        # small (a few KB each), so all are ready: a swap never waits for one
		_sheets[n] = {"tex": load(base + str(d.sheets[n].get("png", n)) + ".png"), "pics": _rects(d.sheets[n].pics), "frames": d.sheets[n].frames}


static func _rects(a: Array) -> Array:
	return a.map(func(r: Array) -> Rect2: return Rect2(r[0], r[1], r[2], r[3]))


## The colours for the looks worn on chest, head and legs ("" = none), and of the lute a Bard holds.
func palette(chest: String, head: String, legs: String, lute := "") -> ImageTexture:
	var key := chest + "|" + head + "|" + legs + "|" + lute
	if not _palettes.has(key):
		var c := _colours.duplicate()
		for q: Array in [["chest", chest], ["head", head], ["legs", legs], ["lute", lute]]:
			var paint: Dictionary = _parts.get(q[0], {}).get(q[1], {})
			for n: String in paint:
				c[int(n)] = Color(paint[n])
		var im := Image.create_empty(c.size(), 1, false, Image.FORMAT_RGBA8)
		for i in c.size():
			im.set_pixel(i, 0, c[i])
		_palettes[key] = ImageTexture.create_from_image(im)
	return _palettes[key]


## Seconds from a move's start to its blow landing.
func wind_up(clip: String) -> float:
	return float(clips[clip].t[0]) if clips.has(clip) and clips[clip].get("t") else 0.0


## What an ability looks like: its level 10+ choice first, then what his hands hold ("*" = whatever they hold).
## {} = this class has no picture for it.
func act(p: PlayerModel, ability: StringName, mode: String) -> Dictionary:
	var by: Dictionary = acts.get(String(ability), {})
	var q: Dictionary = by.get("", {})
	for lv: int in p.fork_pick:
		if p.lvl >= lv:
			q = by.get(str(lv) + String(p.fork_pick[lv]), q)
	return q.get(mode, q.get(mode.replace("o", "l"), q.get("*", {})))


func body_rect(frame: int) -> Rect2:
	return _pics[int(_frames[frame][0][0])]


func body_at(frame: int) -> Vector2:
	return Vector2(_frames[frame][0][1], _frames[frame][0][2])


## How much room one frame takes with what the hands hold (your picture in the bags is as large as fits).
func frame_rect(frame: int, sheets: Dictionary) -> Rect2:
	var out := Rect2(body_at(frame), body_rect(frame).size)
	for c: String in sheets:
		var s: Dictionary = _sheets[sheets[c]]
		for part: Variant in s.frames.get(str(frame), []):
			if part is Array:
				out = out.merge(Rect2(Vector2(part[1], part[2]), s.pics[int(part[0])].size))
	return out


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
