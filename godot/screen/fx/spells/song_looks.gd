class_name SongLooks
extends SpellLook
## The Bard's notes (js/anim.js songNote, whistleIdle, noteDraw): two in the song's colour as it starts, one when his passive has
## readied a stronger pulse, and a quieter one every few seconds while a song plays.

const STARTS := 2
const GAP := 0.22                  # seconds between two notes of one start
const LIFE := 1.0
const QUIET_LIFE := 1.2


class Note:
	extends RefCounted
	var at := Vector2.ZERO
	var dir := 1.0
	var col := Color.WHITE
	var t := 0.0                   # below 0: still to come
	var sway := 0.0
	var quiet := false


var _notes: Array[Note] = []
var _idle := {}                    # player -> seconds to his next quiet note


func new_area() -> void:
	_notes.clear()
	_idle.clear()


func heard(kind: StringName, d: Dictionary) -> void:
	if kind == &"song_on":
		var p := state.player(d.player)
		for i in STARTS:
			_note(p, p.ability(d.ability), false, i * GAP)
	elif kind == &"build_up" and d.kind == "note" and d.n == d.max:
		var p := state.player(d.player)
		_note(p, p.main_attack(), false, 0.0)


func _note(p: PlayerModel, a: AbilityDef, quiet: bool, wait: float) -> void:
	if a == null:
		return
	var n := Note.new()
	n.at = home.spot(p) + Vector2(p.dir * 4.0, -12)
	n.dir = p.dir
	n.col = a.color
	n.t = -wait
	n.sway = randf() * 6.0
	n.quiet = quiet
	_notes.append(n)


func tick(dt: float) -> void:
	for i in range(_notes.size() - 1, -1, -1):
		_notes[i].t += dt
		if _notes[i].t >= (QUIET_LIFE if _notes[i].quiet else LIFE):
			_notes.remove_at(i)
	for id: int in state.players:
		var p: PlayerModel = state.players[id]
		if p.songs.is_empty() or p.dead or p.lying:
			if _idle.has(id):
				_idle[id] = 1.5
			continue
		_idle[id] = _idle.get(id, 1.5) - dt
		if _idle[id] <= 0.0:
			_idle[id] = randf_range(2.5, 5.0)
			_note(p, p.ability(p.songs[randi() % p.songs.size()]), true, 0.0)


func busy(layer: int) -> bool:
	return layer == FxKind.LIT and not _notes.is_empty()


func draw(on: CanvasItem, layer: int) -> void:
	if layer != FxKind.LIT:
		return
	for n in _notes:
		if n.t < 0.0:
			continue
		var p := n.t / (QUIET_LIFE if n.quiet else LIFE)
		var x := FxSheet.r(n.at.x + n.dir * p * 3.0 + sin(n.sway + p * 5.0))
		var y := FxSheet.r(n.at.y - p * (5.0 if n.quiet else 7.0))
		var c := FxSheet.see(n.col, (p / 0.15 if p < 0.15 else 1.0 - (p - 0.15) / 0.85) * (0.65 if n.quiet else 1.0))
		FxSheet.px(on, x + 1, y, 1, 3, c)          # a stem and a head: a quarter note
		FxSheet.px(on, x, y + 2, 1, 1, c)
