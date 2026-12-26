class_name SoundVoices
extends Node
## Every recorded sound and the players that play them (web js/audio.js sfx + js/ambience.js ambFall, ambPan, sndSpace).
## Numbers come from assets/sounds/board.json, written by tools/godot_record_sounds.py out of the web game's own tables.
## A fixed pool of players is made once; when all are busy a new sound is dropped, never queued, as in the web game.

const DIR := "res://assets/sounds/"
const BUSES := {"sfx": &"You", "mob": &"Monsters", "talk": &"Talk", "amb": &"Ambience", "crit": &"Ambience"}
const FLAT := 10                     # players for sounds right at you
const PLACED := 24                   # players for sounds somewhere on the map
const WARM_MS := 2.0                 # how long a frame may spend getting files ready
const EAR := 512                     # width of the off-screen "room" the placed players pan in


## One sound: its takes and the web's limits for it.
class Def:
	extends RefCounted
	var files: Array
	var takes: Array[AudioStream] = []
	var got := 0                     # files looked at so far
	var bus: StringName
	var scenery := false
	var last := -1                   # the take played last, never twice in a row
	var top := 3                     # most of it ringing at once
	var gap := 0.0                   # shortest time between two
	var cd := 0.0
	var wobble := 0.0                # every play a little louder or softer
	var ring := 0.0                  # length of the recipe
	var centre := 1.0                # the panner's centre level, if it's already in the file
	var reach := {}
	var dull := PackedFloat32Array() # dB lost to the treble cut at 0, 1/4, 1/2, 3/4 and all of the reach
	var wall_db := 0.0
	var clock: Clock                 # shared by a family: Gnawbone's bite and a rat's count together


class Clock:
	extends RefCounted
	var at := -99.0


## One player in the pool and what it is busy with.
class Voice:
	extends RefCounted
	var node: Node                   # AudioStreamPlayer or AudioStreamPlayer2D
	var until := -1.0
	var clock: Clock
	var scenery := false
	var hum: Def                     # a long quiet hum: its loudness follows you while it plays
	var spot := Vector2.ZERO
	var vol := 0.0


var board := {}
var awake := false                   # anybody can hear us (the page was touched and is on screen)
var now := 0.0                       # this node's own clock (s)
var ear := Vector2.ZERO              # where you stand on the map
var map: GameMap                     # for walls between you and a sound
var ref_px := 24.0
var _defs := {}
var _flat: Array[Voice] = []
var _placed: Array[Voice] = []
var _todo: Array[Def] = []           # sounds still to get ready, a little each frame
var _samples := false                # the browser plays our files itself (web); they're handed over ahead of time


func setup() -> void:
	board = JSON.parse_string(FileAccess.get_file_as_string(DIR + "board.json"))
	_samples = OS.has_feature("web")
	ref_px = float(board.dist.ref) * float(board.tile)
	for bus: String in board.levels:
		if AudioServer.get_bus_index(bus) < 0:       # they outlive a scene reload
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, bus)
	var clocks := {}
	for id: String in board.sounds:
		var b: Dictionary = board.sounds[id]
		var d := Def.new()
		d.files = b.files
		d.bus = BUSES[b.kind]
		d.scenery = b.kind == "amb" or b.kind == "crit"
		d.top = int(b.max)
		d.gap = b.gap
		d.cd = b.cd
		d.wobble = b.wobble
		d.ring = b.ring
		d.centre = b.get("centre", 1.0)
		d.reach = b.get("reach", {})
		d.dull = PackedFloat32Array(b.get("dull_db", []))
		d.wall_db = b.get("wall_db", 0.0)
		var family: String = b.get("shares", id)
		if not clocks.has(family):
			clocks[family] = Clock.new()
		d.clock = clocks[family]
		_defs[id] = d
	for i in FLAT:
		_flat.append(_voice(AudioStreamPlayer.new(), self))
	# Placed players sit in a tiny off-screen room of their own, so left/right is exactly what we set and never depends on
	# the game's camera. It draws nothing.
	var room := SubViewport.new()
	room.size = Vector2i(EAR, 2)
	room.disable_3d = true
	room.render_target_update_mode = SubViewport.UPDATE_DISABLED
	room.audio_listener_enable_2d = true
	add_child(room)
	for i in PLACED:
		var n := AudioStreamPlayer2D.new()
		n.max_distance = 1.0e6
		n.attenuation = 0.0
		n.panning_strength = 2.0 / float(ProjectSettings.get_setting("audio/general/2d_panning_strength", 0.5))
		n.area_mask = 0
		_placed.append(_voice(n, room))


func _voice(n: Node, parent: Node) -> Voice:
	parent.add_child(n)
	var v := Voice.new()
	v.node = n
	return v


## Asks for these sounds to be ready; done a little each frame. One needed sooner is loaded on the spot.
func want(ids: Array) -> void:
	for id: String in ids:
		var d: Def = _defs.get(id)
		if d and d.got < d.files.size() and not _todo.has(d):
			_todo.append(d)


func ready_all() -> bool:
	return _todo.is_empty()


func ring_of(id: String) -> float:
	return (_defs[id] as Def).ring if _defs.has(id) else 0.0


## The next take of a sound; true when it has them all.
func _get_ready(d: Def) -> bool:
	if d.got < d.files.size():
		var s: AudioStream = load(DIR + str(d.files[d.got]))
		d.got += 1
		if s:
			d.takes.append(s)
			if _samples and not AudioServer.is_stream_registered_as_sample(s):
				AudioServer.register_stream_as_sample(s)
	return d.got >= d.files.size()


func _process(delta: float) -> void:
	now += minf(delta, 0.25)
	for v in _placed:
		if v.hum:
			if v.until > now:
				v.node.volume_linear = v.vol * _carry(v.hum.reach, v.spot.distance_to(ear))
			else:
				v.hum = null
	var t0 := Time.get_ticks_usec()
	while not _todo.is_empty() and Time.get_ticks_usec() - t0 < WARM_MS * 1000.0:
		if _get_ready(_todo[0]):
			_todo.pop_front()


## A sound right at you (your own hits, a level up, someone talking to you). True if it played.
func at_you(id: String, vol := 1.0, pitch := 1.0) -> bool:
	var d := _allowed(id)
	if d == null:
		return false
	var v := _free(_flat)
	if v == null:
		return false
	_start(v, d, _wobbled(d, vol), pitch)
	return true


## A sound from a spot on the map: distance, walls, left/right. reach: where it carries differently than usual.
func at(id: String, x: float, y: float, vol := 1.0, pitch := 1.0, reach := {}) -> bool:
	var d := _allowed(id)
	if d == null:
		return false
	var dx := x - ear.x
	var dist := Vector2(dx, y - ear.y).length()
	var carries: Dictionary = reach if not reach.is_empty() else d.reach
	var far: float = float(carries.get("range", 12.0)) * float(board.tile)
	var k := _carry(carries, dist)
	if k < 0.01:
		return false
	if d.scenery and k < 0.5 and _scenery_ringing() >= int(board.dist.voices):
		return false                 # plenty ringing already: the quiet far ones go first
	if map and _walled(x, y, dist):
		k *= float(board.dist.wall) * db_to_linear(d.wall_db)
	elif not d.dull.is_empty():
		var q := clampf(dist / far, 0.0, 1.0) * 4.0
		var i := mini(int(q), 3)
		k *= db_to_linear(lerpf(d.dull[i], d.dull[i + 1], q - i))
	return _start_placed(d, _wobbled(d, vol) * k, pitch, dx / maxf(dist, ref_px) * float(board.dist.pan))


func _carry(reach: Dictionary, dist: float) -> float:
	var tile: float = board.tile
	return fall(dist, float(reach.get("range", 12.0)) * tile, float(reach.get("ref", board.dist.ref)) * tile, float(reach.get("roll", board.dist.roll)))


## A hum of a few seconds (the wizard's orb): walk off while it swells and it fades with you.
func hum(id: String, x: float, y: float) -> void:
	if not at(id, x, y):
		return
	for v in _placed:
		if v.node.stream in _defs[id].takes and v.hum == null and v.until > now:
			v.hum = _defs[id]
			v.spot = Vector2(x, y)
			v.vol = v.node.volume_linear / _carry(v.hum.reach, v.spot.distance_to(ear))


## A faint far-off sound with no place of its own. pan: -1 left .. 1 right.
func far_off(id: String, vol: float, pan: float) -> bool:
	var d := _allowed(id)
	return d != null and _start_placed(d, _wobbled(d, vol), 1.0, pan)


## Web ambFall: full inside `ref`, then an inverse curve, tapered to silence at `reach` (px).
static func fall(d: float, reach: float, ref: float, roll: float) -> float:
	if d >= reach:
		return 0.0
	var q := d / reach
	return minf(ref / (ref + roll * (maxf(d, ref) - ref)), 1.0 - q * q)


## Web ambBlocked: the source is nudged toward you first, so a sound on its own wall tile doesn't block itself.
func _walled(x: float, y: float, d: float) -> bool:
	var t: float = board.tile
	if d < t * 1.5:
		return false
	var n := t * 0.8 / d
	return not map.sight_clear(x + (ear.x - x) * n, y + (ear.y - y) * n, ear.x, ear.y)


## The web's own brakes: cooldown, a burst in one moment plays once, too many at once.
func _allowed(id: String) -> Def:
	var d: Def = _defs.get(id)
	if d == null:
		push_warning("no such sound: " + id)
		return null
	if d.takes.is_empty():
		_get_ready(d)
		if d.takes.is_empty():
			return null
	if d.scenery:
		return d
	var since := now - d.clock.at
	if since < d.cd or since < d.gap:
		return null
	var same := 0
	var all := 0
	for pool: Array[Voice] in [_flat, _placed]:
		for v in pool:
			if v.until > now and not v.scenery:
				all += 1
				if v.clock == d.clock:
					same += 1
	return d if same < d.top and all < int(board.limit) else null


func _scenery_ringing() -> int:
	var n := 0
	for v in _placed:
		if v.until > now and v.scenery:
			n += 1
	return n


func _free(pool: Array[Voice]) -> Voice:
	for v in pool:
		if v.until <= now:
			return v
	return null


func _wobbled(d: Def, vol: float) -> float:
	return vol * (1.0 + randf_range(-d.wobble, d.wobble))


func _start_placed(d: Def, vol: float, pitch: float, pan: float) -> bool:
	var v := _free(_placed)
	if v == null:
		return false
	# The web pans at equal power (left cos, right sin); Godot's own is a straight split, so we give it the split and the
	# level that come out the same.
	var a := (clampf(pan, -0.85, 0.85) + 1.0) * PI / 4.0
	var both := cos(a) + sin(a)
	(v.node as AudioStreamPlayer2D).position = Vector2(EAR * sin(a) / both, 1.0)
	_start(v, d, vol * both / d.centre, pitch)
	return true


func _start(v: Voice, d: Def, vol: float, pitch: float) -> void:
	var n := d.takes.size()
	var i := randi() % n
	if n > 1 and i == d.last:
		i = (i + 1 + randi() % (n - 1)) % n
	d.last = i
	d.clock.at = now
	v.clock = d.clock
	v.scenery = d.scenery
	v.hum = null
	v.until = now + d.takes[i].get_length() / pitch + 0.06
	v.node.stream = d.takes[i]
	v.node.bus = d.bus
	v.node.volume_linear = vol
	v.node.pitch_scale = pitch
	v.node.play()
