extends Node2D
# A blight wolf (GODOT1 pilot, throwaway): pictures exported from the web game (tools/godot_export_wolf.py).
# Simple behaviour, only enough to load the phone like a real fight: notice you, run in, bite, die, come back.

static var D: Dictionary = {}          # wolf.json, shared by every wolf
static var TEX := {}                   # file -> Texture2D
const ASSET := "res://pilot/wolf_art/"
const ORDER := ["e", "se", "s", "sw", "w", "nw", "n", "ne"]

var world
var home := Vector2.ZERO
var hp := 1.0
var hp_max := 1.0
var state := "idle"                    # idle, chase, bite, dead
var dir := "s"
var t := 0.0                           # animation clock
var bite_t := 0.0
var stun := 0.0
var dead_t := 0.0
var flash := 0.0
@onready var spr: Sprite2D = $Sprite
@onready var shadow: Sprite2D = $Shadow
@onready var bar: Node2D = $Bar

static func load_data() -> void:
	if D.is_empty():
		D = JSON.parse_string(FileAccess.get_file_as_string(ASSET + "wolf.json"))

static func tex(f) -> Texture2D:
	if f == null: return null
	if not TEX.has(f): TEX[f] = load(ASSET + f)
	return TEX[f]

func _ready() -> void:
	load_data()
	spr.centered = false; shadow.centered = false
	hp_max = float(D.get("hp_at_level_10", 237)); hp = hp_max
	dir = ORDER[randi() % 8]

func speed() -> float: return float(D.get("speed_px_per_s", 30))
func atk() -> Dictionary: return D.get("attack", {})
var since_hit := 9.0                   # seconds since its last bite landed (for the smear/hit/recover frames)

func face4(v: Vector2) -> String:
	# Standing and biting the web game uses side, front or back only.
	if abs(v.y) > abs(v.x) * 1.2: return "s" if v.y > 0 else "n"
	return "e" if v.x > 0 else "w"

func hurt(n: float) -> void:
	if state == "dead": return
	hp -= n; flash = 0.12
	world.pop_number(position + Vector2(0, -20), str(int(n)), Color("#ffffff"))
	if state == "idle": wake()
	if hp <= 0:
		state = "dead"; dead_t = 0.0
		world.wolf_died(self)

func wake() -> void:
	# Pack wolves within 70 px join in (web game).
	state = "chase"
	for w in world.wolves:
		if w.state == "idle" and (w.position - position).length() < 70.0: w.state = "chase"

func _process(delta: float) -> void:
	t += delta
	flash = max(0.0, flash - delta)
	var p: Vector2 = world.player.position
	var to := p - position
	var moving := false
	match state:
		"dead":
			dead_t += delta
			if dead_t > 10.0:                     # back again, so the fight never runs dry
				position = home; hp = hp_max; state = "idle"
		_:
			if stun > 0: stun -= delta
			elif state == "idle":
				if to.length() < float(D.get("aggro_radius_px", 52)) and world.player.alive: wake()
			else:
				since_hit += delta
				var reach: float = float(atk().get("range_px", 22)) - 4.0
				if to.length() > reach:
					var step: Vector2 = (to.normalized() + world.crowd(self) * 0.8).normalized() * speed() * delta
					if world.walkable(position + step): position += step; moving = true
					elif world.walkable(position + Vector2(step.x, 0)): position.x += step.x; moving = true
					elif world.walkable(position + Vector2(0, step.y)): position.y += step.y; moving = true
					dir = ORDER[posmod(roundi(atan2(to.y, to.x) / (PI / 4)), 8)]
					bite_t = 0.0; state = "chase"
				else:
					dir = face4(to)
					state = "bite"; bite_t += delta
					var push: Vector2 = world.crowd(self) * 12.0 * delta   # spread round you, not stacked on one spot
					if push != Vector2.ZERO and world.walkable(position + push): position += push
					var sw: float = float(atk().get("swing_interval_s", 2.0))
					if bite_t >= sw:
						bite_t -= sw; since_hit = 0.0
						world.player_hurt(float(atk().get("damage_at_level_10", 18.3)) * randf_range(0.7, 1.25) * 0.6)
	_show(moving)

func _show(moving: bool) -> void:
	var V: Dictionary = D["dirs"].get(dir, D["dirs"]["s"])
	var f: String
	modulate.a = 1.0
	if state == "dead":
		var Dd: Dictionary = D["dead"]
		var L: Array = Dd["e"] if dir in ["e", "se", "ne", "s"] else Dd["w"]
		var tt := dead_t; var k := 0
		var fs: Array = Dd["frame_s"]
		while k < L.size() - 1 and tt >= float(fs[k]): tt -= float(fs[k]); k += 1
		f = L[k]
		var lie := 0.5 + float(Dd["hold_s"])
		modulate.a = clamp(1.0 - (dead_t - lie) / float(Dd["fade_s"]), 0.0, 1.0)
	elif state == "bite":
		var B: Dictionary = D["bite"]; var bl: Array = V["bite"]
		var sw: float = float(atk().get("swing_interval_s", 2.0))
		if since_hit < float(B["smear_s"]): f = bl[1]
		elif since_hit < float(B["smear_s"]) + float(B["hit_s"]): f = bl[2]
		elif since_hit < float(B["smear_s"]) + float(B["hit_s"]) + float(B["rec_s"]): f = bl[3]
		elif bite_t > sw - float(B["wind_s"]): f = bl[0]
		else: f = V["stand"][0]
	elif moving:
		f = V["walk"][int(t / float(D["walk_frame_s"])) % V["walk"].size()]
	else:
		f = V["stand"][0]
	spr.texture = tex(f)
	var an: Array = V["anchor"]
	spr.offset = -Vector2(an[0], an[1])
	shadow.texture = tex(V["shadow"])
	var so: Array = V["shadow_offset"]
	shadow.offset = Vector2(so[0], so[1])
	shadow.visible = state != "dead"
	var snap := position.round() - position
	spr.position = snap; shadow.position = snap
	spr.self_modulate = Color(2.5, 2.5, 2.5) if flash > 0 else Color(1, 1, 1)
	bar.visible = state != "dead" and hp < hp_max
	bar.position = snap + Vector2(-8, -16)
	bar.queue_redraw()
