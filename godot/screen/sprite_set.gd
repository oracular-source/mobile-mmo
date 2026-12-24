class_name SpriteSet
extends RefCounted
## One character's or monster's exported pictures (a <name>.json manifest next to its PNGs, tools/
## godot_export_mob.py; players: hero_set.gd), loaded once and shared. Only pictures and their timing table: which one shows is ActorView's job.

const ORDER := ["e", "se", "s", "sw", "w", "nw", "n", "ne"]   # 45-degree sectors from east, clockwise (y down)

static var _cache := {}

var dirs := {}                  # d -> {stand, walk, bite: [Texture2D], anchor, shadow: Texture2D, shadow_off, bite_view}
var dead := {}                  # "e"/"w" -> [Texture2D]
var dead_frame_s: Array = []
var dead_hold_s := 0.0
var dead_fade_s := 0.4
var dead_shadow: Texture2D
var dead_shadow_off := Vector2.ZERO
var idle := {}                  # "e"/"w" -> [Texture2D] (beetle, Ironshell)
var idle_frame_s: Array = []
var stun := {}                  # "e"/"w" -> Texture2D
var moves := {}                 # "squeal", "call", "tuck" -> {views: {e, w, maybe more: [Texture2D]}, frame_s, anchor, total_s}
var climb: Array = []           # head-on, coming out of a wall hole (tunnel rats)
var climb_frame_s := 0.09
var walk_frame_s := 1.0 / 6.0
var bite_t := {"wind": 0.25, "smear": 0.05, "hit": 0.06, "rec": 0.1}
var bite_shadow := {}           # bite view -> Texture2D
var lunge_px := 0.0
var height := 16                # rows above the feet (tap room, where bars and numbers sit)
var width := 16.0               # its side picture (the web game's im.w): the target ring is sized by it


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
	var base := path.get_base_dir() + "/"
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var tex := func(f: Variant) -> Texture2D: return load(base + str(f)) if f != null else null
	var list := func(a: Variant) -> Array: return (a as Array).map(func(f: String) -> Texture2D: return load(base + f)) if a is Array else []
	var whole_shadow: Texture2D = tex.call(d.get("shadow").file) if d.get("shadow") is Dictionary else null
	for k: String in d.dirs:
		var e: Dictionary = d.dirs[k]
		dirs[k] = {"stand": list.call(e.get("stand")), "walk": list.call(e.get("walk")), "bite": list.call(e.get("bite")),
			"anchor": Vector2(e.anchor[0], e.anchor[1]), "bite_view": str(e.get("bite_view", k)),
			"shadow": tex.call(e.shadow) if e.has("shadow") else whole_shadow,
			"shadow_off": Vector2(e.shadow_offset[0], e.shadow_offset[1])}
	height = int(dir("s").anchor.y) + 1        # picture rows above the feet
	var t: Dictionary = d.get("timing", {})
	walk_frame_s = float(d.get("walk_frame_s", walk_frame_s))
	if t.get("bite") is Dictionary:
		bite_t = t.bite
	if d.get("bite") is Dictionary:
		lunge_px = float(d.bite.get("lunge_px", 0.0))
		for v: String in d.bite.get("shadow_by_view", {}):
			bite_shadow[v] = tex.call(d.bite.shadow_by_view[v])
	if d.get("dead") is Dictionary:
		var dd: Dictionary = d.dead
		dead = {"e": list.call(dd.get("e")), "w": list.call(dd.get("w"))}
		dead_frame_s = t.get("dead_frame_s", dd.get("frame_s", []))
		dead_hold_s = float(t.get("dead_hold_s", dd.get("hold_s", 0.0)))
		dead_fade_s = float(t.get("dead_fade_s", dd.get("fade_s", 0.4)))
		dead_shadow = tex.call(dd.get("shadow"))
		dead_shadow_off = Vector2(dd.shadow_offset[0], dd.shadow_offset[1]) if dd.has("shadow_offset") else Vector2.ZERO
	if d.get("idle") is Dictionary:
		idle = {"e": list.call(d.idle.get("e")), "w": list.call(d.idle.get("w"))}
		idle_frame_s = t.get("idle_frame_s", d.idle.get("frame_s", []))
	for k: String in d.get("moves", {}):
		var mv: Dictionary = d.moves[k]
		var views := {}
		for v: String in ORDER:
			if mv.has(v):
				views[v] = list.call(mv[v])
		moves[k] = {"views": views, "frame_s": mv.frame_s, "anchor": Vector2(mv.anchor[0], mv.anchor[1]),
			"total_s": (mv.frame_s as Array).reduce(func(a: float, x: float) -> float: return a + x, 0.0)}
	if d.get("climb") is Dictionary:
		climb = list.call(d.climb.frames)
		climb_frame_s = float(d.climb.frame_s)
	if d.get("stun") is Dictionary:
		stun = {"e": tex.call(d.stun.get("e")), "w": tex.call(d.stun.get("w"))}
		if d.stun.has("size_px"):
			width = float(d.stun.size_px[0])


func dir(d: String) -> Dictionary:
	return dirs.get(d, dirs.get("s", dirs.values()[0]))


## The frame of a list of per-frame durations at time t (looping or holding the last).
static func frame_at(durs: Array, t: float, loop: bool) -> int:
	if durs.is_empty():
		return 0
	var total := 0.0
	for x in durs:
		total += float(x)
	if loop and total > 0.0:
		t = fmod(t, total)
	var acc := 0.0
	for i in durs.size():
		acc += float(durs[i])
		if t < acc:
			return i
	return durs.size() - 1
