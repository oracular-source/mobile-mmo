class_name SoundTalk
extends RefCounted
## The townsfolk's voices: a line coming up is a short mumble in the speaker's own voice, 4 to 7 syllables in made-up words
## of three, longer for longer lines (js/audio.js sfxTalk, talkNotes). The next line, or the talk closing, stops it; what
## they do rather than say is silent. Hears `talk_line` / `talk_closed`; pace and tune are board.json `talk`.

var voices: SoundVoices
var _id := ""
var _notes: Array[Vector2] = []      # still to come: (when, pitch)


func setup(v: SoundVoices) -> void:
	voices = v


## The voices of whoever stands here, and the wizard's (he speaks through the stone anywhere).
func enter(s: GameState) -> void:
	_notes.clear()
	var ids: Array = [_voice(&"wizard").get("s", "")]
	for f in s.folk:
		ids.append(_voice(f.kind).get("s", ""))
	voices.want(ids)


## Only your own talk: the board has checked whose it is.
func heard(kind: StringName, d: Dictionary) -> void:
	if kind == &"talk_closed":
		_notes.clear()
	elif kind == &"talk_line":
		_notes.clear()
		var v := _voice(d.kind)
		if d.act or v.is_empty():
			return
		_id = v.s
		for n in notes(v, voices.board.talk.tune, str(d.text).length()):
			_notes.append(n + Vector2(voices.now, 0))
		tick()


func tick() -> void:
	while not _notes.is_empty() and voices.now >= _notes[0].x:
		voices.at_you(_id, 1.0, (_notes.pop_front() as Vector2).y)


## (seconds from the start, pitch) for each syllable; the last always sinks to the tune's last note.
static func notes(v: Dictionary, tune: Array, letters: int) -> Array[Vector2]:
	var n := clampi(roundi(letters / 9.0), 4, 7)
	var out: Array[Vector2] = []
	var t := 0.0
	for i in n:
		if i > 0 and i % 3 == 0:
			t += v.word
		out.append(Vector2(t, 1.0 + (float(tune[6 if i == n - 1 else i]) - 1.0) * float(v.sing)))
		t += v.pace
	return out


func _voice(kind: StringName) -> Dictionary:
	return voices.board.talk.voices.get(String(kind), {})
