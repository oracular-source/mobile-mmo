class_name SpriteSet
extends RefCounted
## One monster look's exported pictures (assets/<look>/<look>.png + .json, tools/godot_export_mob.py; players: hero_set.gd),
## loaded once and shared. Only pictures and their timing table: which one shows is ActorView's job.
## All its frames are cuts of one sheet placed on one canvas, so every frame has the same anchor (the pixel on its feet) and
## a crowd of one kind draws in few calls.

const ORDER := ["e", "se", "s", "sw", "w", "nw", "n", "ne"]   # 45-degree sectors from east, clockwise (y down)

static var _cache := {}

var sheet: Texture2D
var dirs := {}                  # d -> {stand, walk, idle, wind, swing: [Texture2D], anchor, shadow, shadow_off, bite_shadow, bite_view}
var dead := {}                  # "e"/"w" -> [Texture2D]
var dead_frame_s: Array = []
var dead_alpha: Array = []      # how solid each death frame is; empty = all of them
var dead_hold_s := 0.0
var dead_fade_s := 0.4
var dead_stay := false          # the body stays (Brother Iris's robe, the Bellringer's bell)
var dead_shadow: Texture2D
var dead_shadow_off := Vector2.ZERO
var idle_frame_s: Array = []
var walk_frames_s: Array = []
var wind_s: Array = []          # the wind-up's beats, ending when the hit lands
var swing_s: Array = []         # from the hit tick on
var wind_total := 0.25
var swing_total := 0.2
var stun := {}                  # "e"/"w" -> Texture2D; empty = it keeps its views
var lying := {}                 # "e"/"w" -> Texture2D: waiting as a heap of bones
var moves := {}                 # "squeal", "howl", "rise"... -> {views: d -> [Texture2D], frame_s, alpha, total}
var casts := {}                 # "bolt", "heal"... -> {hold, release: d -> [Texture2D], release_s, total, loop, up, hold_s}
var bolt_from := {}             # view -> where its bolt leaves, from its feet
var climb: Array = []           # head-on, coming out of a wall hole (tunnel rats)
var climb_frame_s := 0.09
var bite_t := {"wind": 0.25, "smear": 0.05, "hit": 0.06, "rec": 0.1}   # the plain four beats, for whoever times something to the hit
var lunge: Array = []           # how much of lunge_px each swing frame slides in
var lunge_px := 0.0
var floats := false             # a wisp: hovers and bobs
var pet_lunge := {}             # a pet's hit: {px, s, out} it slides toward its target and back (no bite pictures)
var height := 16                # rows above the feet (tap room, where bars and numbers sit)
var side_height := 11.0         # and its height (im.h): where a hit marks it (fx)
var width := 16.0               # its side picture (the web game's im.w): the target ring is sized by it

var _rects: Dictionary
var _made := {}                 # frame name -> AtlasTexture
var _canvas: Vector2


## null when the manifest isn't there (the screen then draws a placeholder).
static func get_set(json_path: String) -> SpriteSet:
	if _cache.has(json_path):
		return _cache[json_path]
	var s: SpriteSet = null
	if FileAccess.file_exists(json_path):
		s = SpriteSet.new()
		s._read(json_path)
	_cache[json_path] = s
	return s


func _read(path: String) -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d.has("rects"):
		_read_pet(path.get_base_dir() + "/", d)
		return
	sheet = load(path.get_base_dir() + "/" + str(d.sheet))
	_rects = d.rects
	_canvas = Vector2(d.canvas[0], d.canvas[1])
	var anchor := Vector2(d.anchor[0], d.anchor[1])
	for k: String in d.dirs:
		var e: Dictionary = d.dirs[k]
		dirs[k] = {"stand": _list(e.stand), "walk": _list(e.walk), "idle": _list(e.idle), "wind": _list(e.wind), "swing": _list(e.swing),
			"anchor": anchor, "bite_view": str(e.bite_view), "shadow": _shadow(e.shadow_r), "bite_shadow": _shadow(e.bite_shadow_r),
			"shadow_off": Vector2(-float(e.shadow_r), -1), "bite_shadow_off": Vector2(-float(e.bite_shadow_r), -1)}
	width = float(d.width)
	height = int(d.height)
	side_height = float(d.height)            # where a hit marks it (fx); the side picture's height
	floats = d.floats
	var t: Dictionary = d.timing
	walk_frames_s = t.walk_s
	idle_frame_s = t.idle_s if t.idle_s is Array else []
	wind_s = t.wind_s
	swing_s = t.swing_s
	wind_total = _sum(wind_s)
	swing_total = _sum(swing_s)
	bite_t = {"wind": wind_total, "smear": float(swing_s[0]), "hit": float(swing_s[1]), "rec": float(swing_s[2])}
	lunge = d.lunge
	lunge_px = float(d.lunge_px)
	if d.has("dead"):
		var dd: Dictionary = d.dead
		dead = {"e": _list(dd.e), "w": _list(dd.w)}
		dead_frame_s = dd.frame_s
		dead_alpha = dd.get("alpha", [])
		dead_hold_s = float(dd.hold_s)
		dead_fade_s = float(dd.fade_s)
		dead_stay = dd.stay
		if int(dd.shadow_r) > 0:
			dead_shadow = _shadow(dd.shadow_r)
			dead_shadow_off = Vector2(-float(dd.shadow_r), -1)
	for k: String in d.moves:
		var mv: Dictionary = d.moves[k]
		moves[k] = {"views": _views(mv.views), "frame_s": mv.frame_s, "alpha": mv.get("alpha", []), "total": _sum(mv.frame_s)}
	for k: String in d.casts:
		var c: Dictionary = d.casts[k]
		casts[k] = {"hold": _views(c.get("hold", {})), "release": _views(c.release), "release_s": c.release_s, "total": _sum(c.release_s),
			"loop": c.get("loop", []), "up": c.get("up", []), "hold_s": c.get("hold_s", [])}
	for k: String in d.get("bolt_from", {}):
		bolt_from[k] = Vector2(d.bolt_from[k][0], d.bolt_from[k][1])
	for k: String in d.get("stun", {}):
		stun[k] = frame(d.stun[k])
	for k: String in d.get("lying", {}):
		lying[k] = frame(d.lying[k])
	if d.has("climb"):
		climb = _list(d.climb.frames)
		climb_frame_s = float(d.climb.frame_s)
	_rects = {}


## A frame by name: its cut of the sheet, set on the look's canvas by the texture's own margin.
func frame(n: String) -> Texture2D:
	if not _made.has(n):
		var r: Array = _rects[n]
		var at := AtlasTexture.new()
		at.atlas = sheet
		at.region = Rect2(r[0], r[1], r[2], r[3])
		var full := Vector2(r[2], r[3]) if n.begins_with("shadow_") else Vector2(r[6], r[7]) if r.size() > 6 else _canvas
		at.margin = Rect2(Vector2(r[4], r[5]), full - at.region.size)
		_made[n] = at
	return _made[n]


func _shadow(r: float) -> Texture2D:
	return frame("shadow_r%d" % int(r))


func _list(names: Array) -> Array:
	return names.map(func(n: String) -> Texture2D: return frame(n))


func _views(v: Dictionary) -> Dictionary:
	var out := {}
	for d: String in v:
		out[d] = _list(v[d])
	return out


static func _sum(a: Array) -> float:
	var s := 0.0
	for x: float in a:
		s += x
	return s


func dir(d: String) -> Dictionary:
	return dirs.get(d, dirs.get("s", dirs.values()[0]))


## The frames of a move or cast seen from view d: its own, else the bite's view, else its side.
func seen(views: Dictionary, d: String, side: String) -> Array:
	return views.get(d, views.get(dir(d).bite_view, views.get(side, views.get("e", []))))


## The frame of a list of per-frame durations at time t (looping or holding the last).
static func frame_at(durs: Array, t: float, loop: bool) -> int:
	if durs.is_empty():
		return 0
	if loop:
		var total := _sum(durs)
		if total > 0.0:
			t = fposmod(t, total)
	var acc := 0.0
	for i in durs.size():
		acc += float(durs[i])
		if t < acc:
			return i
	return durs.size() - 1


## The pets' simple format (tools/godot_export_mob.py --pets): a left and a right side picture, loose PNGs, a slide-in hit.
func _read_pet(base: String, d: Dictionary) -> void:
	var list := func(a: Variant) -> Array: return (a as Array).map(func(f: String) -> Texture2D: return load(base + f)) if a is Array else []
	var whole_shadow: Texture2D = load(base + str(d.shadow.file)) if d.get("shadow") is Dictionary else null
	for k: String in d.dirs:
		var e: Dictionary = d.dirs[k]
		var stand: Array = list.call(e.get("stand"))
		dirs[k] = {"stand": stand, "walk": list.call(e.get("walk")), "idle": [], "wind": [], "swing": stand,
			"anchor": Vector2(e.anchor[0], e.anchor[1]), "bite_view": str(e.get("bite_view", k)),
			"shadow": load(base + str(e.shadow)) if e.has("shadow") else whole_shadow, "bite_shadow": null,
			"shadow_off": Vector2(e.shadow_offset[0], e.shadow_offset[1]), "bite_shadow_off": Vector2.ZERO}
	height = int(dir("s").anchor.y) + 1
	side_height = float(height)
	var ws := float(d.get("walk_frame_s", 1.0 / 6.0))
	walk_frames_s = (dir("s").walk as Array).map(func(_t: Texture2D) -> float: return ws)
	width = float(d.frame_size[0]) if d.has("frame_size") else width
	pet_lunge = d.get("lunge", {})
