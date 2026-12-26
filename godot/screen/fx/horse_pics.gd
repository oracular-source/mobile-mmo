class_name HorsePics
extends RefCounted
## Horses, their reins, the poof and the stable's stalls: assets/horse/horse.png (tools/godot_export_horse.py), read the way
## FxSheet reads the shared effects sheet. Loaded the first time an area has a horse in it or you ride one.

const DIR := "res://assets/horse/"
## The way you face -> [the horse's own view, mirrored]. Only these five are drawn.
const VIEW := {"e": ["e", false], "se": ["se", false], "s": ["s", false], "sw": ["se", true], "w": ["e", true],
	"nw": ["ne", true], "n": ["n", false], "ne": ["ne", false]}

static var tex: Texture2D
static var info := {}             # horse.json: bob, t (ms a picture), toss, step, shadow, stall, coats
static var _all := {}


static func ready_up() -> void:
	if tex == null:
		tex = load(DIR + "horse.png")
		info = JSON.parse_string(FileAccess.get_file_as_string(DIR + "horse.json"))


static func of(name: String) -> FxSheet:
	ready_up()
	if not _all.has(name):
		var s := FxSheet.new(info.sheets[name])
		s.from = tex
		_all[name] = s
	return _all[name]


static func has(name: String) -> bool:
	ready_up()
	return info.sheets.has(name)


## Which of the 7 pictures under a rider: standing, or the trot.
static func trot(time: float, moving: bool) -> int:
	ready_up()
	return 1 + int(time * 1000.0 / float(info.t.trot)) % (info.bob.size() - 1) if moving else 0


static func bob(i: int) -> float:
	return float(info.bob[i])


## Half the shadow's width under a ridden horse (js/horse2.js rideShadow).
static func shade(dir: String) -> float:
	var v: String = VIEW[dir][0]
	return float(info.shadow["e" if v == "e" else "se" if v.length() == 2 else "s"])


## The horse under you, and what of it passes in front of you with the reins. Feet at 0,0. hands: HeroSet.hands.
static func draw_under(on: CanvasItem, coat: String, dir: String, i: int) -> void:
	of("back_%s_%s" % [coat, VIEW[dir][0]]).put(on, Vector2.ZERO, i, VIEW[dir][1])


static func draw_over(on: CanvasItem, coat: String, dir: String, i: int, hands: int) -> void:
	var v: String = VIEW[dir][0]
	var name := "rein_e_%d" % hands if v == "e" else "rein_ne" if v == "ne" else "front_%s_%s" % [coat, v]
	if has(name):                    # going away there is nothing in front of you
		of(name).put(on, Vector2.ZERO, i, VIEW[dir][1])
