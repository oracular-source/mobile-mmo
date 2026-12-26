class_name SoundBosses
extends RefCounted
## The boss fights' own sounds: which event or picture makes which recording (js/boarboss.js bcSounds, js/king8.js, js/world.js,
## js/malrec_fight.js, js/anim.js). SoundBoard hands it every event and a tick. Silent on purpose, as in the web game: the
## portcullis, water rising and draining, gates, the Toll's wind-up, hands of the risen dead, a chest (only its loot chimes).

## event -> [sound, pitch], at the monster (or at the event's own x, y).
const AT := {
	&"bone_launch": ["bone_fly", 1.0], &"king_rip": ["king_rip", 1.0], &"king_bats": ["king_bats", 1.0],
	&"boar_charge_hit": ["boar_ram", 1.0], &"charge_hits": ["boar_ram", 1.0], &"boar_locked": ["bb_snort", 1.0],
	&"toll_rings": ["boss_toll", 1.0],
	&"iris_ring": ["ash_bolt", 0.7], &"iris_bolt": ["ash_bolt", 0.8], &"iris_opens": ["dead_rise", 0.8],
	&"iris_candle_out": ["candle_wake", 1.0], &"iris_wake": ["candle_wake", 1.0],
	&"boss_healed": ["mob_mend", 0.8], &"mob_healed": ["mob_mend", 1.0],
}
## Heard in these areas: got ready as you walk in.
const READY := {
	"crypt": ["bone_fly", "bone_hit", "king_rip", "king_bats", "king_crumble", "king_sword", "king_crown"],
	"boar_cave": ["boar_hoof", "boar_ram", "bb_scrape", "bb_snort", "bb_skid", "bb_crash", "bb_huff"],
	"dungeon1": ["prior_grasp", "prior_gone", "mob_mend"],
	"dungeon1_f2": ["boss_toll", "bell_gone", "prior_grasp", "prior_gone", "candle_wake", "ash_bolt", "dead_rise", "mob_mend", "demon_chant"],
}
const GONE := {&"prior": "prior_gone", &"bellringer": "bell_gone"}
const RIB := 0.26                    # king8.js cast: a rib cracks out this long after he begins
const HOME := 0.45                   # king8.js KH_BACK: his bats fly home first...
const HOME_GAP := 0.06
## Then he falls (king8.js ms.death, death_on, dsword): when he collapses, his sword hits, his crown lands.
const FALL := {true: [0.76, 1.17, 2.03], false: [0.64, 1.05, 1.91]}      # head torn off, still on
const CROWN_RINGS := 0.3
const HOOF := 0.8                    # boarboss.js BB_HOOF: the thornback's hoof, bigger and lower

var board: SoundBoard
var _left := {}                      # monster id -> true: it wailed and vanished, its kill comes later without a sound
var _home := 0.0                     # seconds the King's bats need to get home
var _boar := {"phase": &"", "frame": -1}


func setup(b: SoundBoard) -> void:
	board = b


func enter() -> void:
	_left.clear()
	_home = 0.0


func heard(kind: StringName, d: Dictionary) -> void:
	var m := board.state.mob(d.get("mob", -1))
	if AT.has(kind):
		var at := Vector2(d.x, d.y) if d.has("x") else m.pos() if m else Vector2.INF
		if at != Vector2.INF:
			board.voices.at(AT[kind][0], at.x, at.y, 1.0, AT[kind][1])
		return
	match kind:
		&"boss_cast":
			if d.name == "Bone Throw" and m:
				board.later(RIB, "bone_hit", m.pos() - Vector2(0, 14), 1.25)
		&"bone_land":
			var p := board.state.player(d.player)
			if p:
				board.voices.at("bone_hit", p.x, p.y)
		&"king_bats_home":
			_home = HOME + (d.back.size() - 1) * HOME_GAP + 0.1 if not d.back.is_empty() else 0.0
		&"grasp_lands":
			if not d.spots.is_empty():
				board.voices.at("prior_grasp", d.spots[0].x, d.spots[0].y)
		&"boss_vanished":
			_left[d.mob] = true
			board.voices.at(GONE[d.type], d.x, d.y)
		&"iris_candle_lifts":
			if int(d.candle) % 3 == 0 and m:
				var c: Vector2 = (m.boss as Iris).candles[int(d.candle)]
				board.voices.at("candle_wake", c.x + 8.0, c.y)
		&"finale_starts":                              # Brother Iris falls: his cry, and the choir as the eye leaves his hood
			board._voice(&"iris", "die", d.body_x, d.body_y)
			board.voices.at("demon_chant", d.body_x, d.body_y)
		&"mob_killed":
			if not d.has("shared"):
				_killed(d, m)


func _killed(d: Dictionary, m: MobModel) -> void:
	if m == null or _left.has(d.mob):
		return
	if GONE.has(d.type):                               # for good, in the finale
		board.voices.at(GONE[d.type], m.x, m.y)
		if d.type == &"bellringer":
			board.later(0.42, "boss_toll", m.pos())
	elif d.type == &"boss1":
		var t: Array = _fall(m)
		for i in 3:
			board.later(_home + float(t[i]), ["king_crumble", "king_sword", "king_crown"][i], m.pos())


func _fall(m: MobModel) -> Array:
	return FALL[(m.boss as SkeletonKing).head_out]


## Its death makes no cry of its own (or it was heard already).
static func no_cry(type: StringName) -> bool:
	return GONE.has(type) or type == &"iris"


## How long to hold the loot's chime back for this kill, 0 = the usual.
func loot_after(d: Dictionary) -> float:
	var m := board.state.mob(d.mob)
	return _home + float(_fall(m)[2]) + CROWN_RINGS if d.type == &"boss1" and m else 0.0


## The Boar Boss's hooves and breath, each on the picture you see: phase and frame, not events.
func tick() -> void:
	for m in board.state.mobs:
		if m.boss is BoarBoss and not m.dead:
			_boar_step(m, m.boss as BoarBoss)
			return
	_boar.phase = &""


func _boar_step(m: MobModel, b: BoarBoss) -> void:
	var f := -1
	match b.phase:
		&"wind": f = int(b.t / 0.25) % 2
		&"run": f = int(b.t / 0.06) % 4
		&"stun": f = int((b.t - 0.16) / 0.3) % 4 if b.t >= 0.16 else -2
	var fresh: bool = b.phase != _boar.phase
	if fresh or f != _boar.frame:
		_boar.frame = f
		_boar.phase = b.phase
		if b.phase == &"wind" and f == 1:
			_at(m, "bb_scrape", randf_range(0.94, 1.06))
		elif b.phase == &"run" and f % 2 == 0:
			_at(m, "boar_hoof", HOOF * (1.06 if f else 0.96))
		elif b.phase == &"skid" and fresh:
			_at(m, "bb_skid", 1.0)
		elif b.phase == &"stun" and fresh:
			_at(m, "bb_crash", 1.0)
		elif b.phase == &"stun" and f == 1 and b.t < 2.4:
			_at(m, "bb_huff", randf_range(0.96, 1.04))


func _at(m: MobModel, id: String, pitch: float) -> void:
	board.voices.at(id, m.x, m.y, 1.0, pitch)


## The song that goes with who is fighting now, "" = the area's (js/music.js musTick).
func song() -> String:
	var s := board.state
	for m in s.mobs:
		if not m.dead and m.state == &"chase" and board.voices.board.boss_music.has(String(m.type)):
			return "iris2" if m.boss is Iris and (m.boss as Iris).open_t >= 0.0 else String(board.voices.board.boss_music[String(m.type)])
	return "iris2" if s.run.finale and s.run.finale.state == &"on" else ""


## His songs for an area, fetched as you walk in so the first note is there when he turns on you.
func songs_of(mobs: Array) -> Array:
	var out: Array = []
	for t: String in mobs:
		var k: String = board.voices.board.boss_music.get(t, "")
		if k != "":
			out.append(k)
			for q: String in board.voices.board.songs:
				if board.voices.board.songs[q].get("follows", "") == k:
					out.append(q)
	return out
