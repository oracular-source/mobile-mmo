class_name SoundMusic
extends Node
## Area music (web js/music.js): the area's song plays once, then 80 to 140 quiet seconds, then again. Walk out and it fades;
## come back within two minutes and it carries on where it was. The songs are the web game's own files, fetched when needed
## (3.9 MB each, not packed). No connection: silence, and it tries again later.
## A boss with a song of his own (board.boss_music) takes over while he fights you: it starts at once and loops without a gap;
## a song that `follows` another picks up at the same beat (Brother Iris's second part). Which one: sound_bosses.gd.

const BREATH := 2.0                  # quiet seconds after you arrive
const FADE_OUT := 2.5
const RETRY := 30.0
const FOLDER := "../"                # audio/ sits next to the build's folder on the web, next to godot/ on a computer


class Song:
	extends RefCounted
	var data := {}
	var player: AudioStreamPlayer
	var level := 0.0
	var goal := 0.0
	var tau := 0.1
	var next := 0.0                  # when it may start
	var left := -INF                 # when you walked out of its area
	var on := false
	var fetching := false
	var from := -1.0                 # start here: the beat the song before it had reached


var board := {}
var now := 0.0
var _songs := {}
var _cur: Song
var _area: Song
var _fight := ""
var _allowed := true                 # Settings, Music


func setup(b: Dictionary) -> void:
	board = b


## soon: songs of the bosses who live here, fetched now.
func enter(area: String, soon := []) -> void:
	var m: Dictionary = board.areas.get(area, {}).get("music", {})
	_area = _song(m) if not m.is_empty() else null
	_fight = ""
	_go(_area)
	for k: String in soon:
		var s := _song(board.songs[k])
		if _allowed and s.player.stream == null and not s.fetching:
			_fetch(s)


## The song of whoever is fighting now, "" = nobody with one.
func fight(piece: String) -> void:
	if piece == _fight:
		return
	_fight = piece
	_go(_song(board.songs[piece]) if piece != "" else _area)


## Music on or off. Off: it fades, and no song is fetched any more.
func allow(yes: bool) -> void:
	if yes == _allowed:
		return
	_allowed = yes
	if yes:
		hear()
	elif _cur and _cur.on:
		_cur.on = false
		_cur.left = now
		_fade(_cur, 0.0, FADE_OUT)


## Starts the song now if this is one of the quiet stretches, so there is something to judge the slider by.
func hear() -> void:
	if _cur and not _cur.on:
		_cur.next = now


func _go(s: Song) -> void:
	if s == _cur:
		return
	var was := _cur
	if was and was.on:
		was.on = false
		was.left = now
		_fade(was, 0.0, FADE_OUT)
	_cur = s
	if s:
		s.next = 0.0 if s.data.has("loop") else maxf(s.next, now + BREATH)
		if was and s.data.get("follows", "") == was.data.piece and was.player.playing:
			s.from = was.player.get_playback_position()


func _song(m: Dictionary) -> Song:
	if _songs.has(m.piece):
		return _songs[m.piece]
	var s := Song.new()
	s.data = m
	s.player = AudioStreamPlayer.new()
	s.player.bus = &"Music"
	s.player.playback_type = AudioServer.PLAYBACK_TYPE_STREAM    # decoded as it plays: the other way unpacks 100 MB at once
	s.player.finished.connect(func() -> void:
		s.on = false
		s.next = now + randf_range(m.gap[0], m.gap[1]))
	add_child(s.player)
	_songs[m.piece] = s
	return s


## Called each frame once sound is allowed.
func tick(delta: float) -> void:
	now += minf(delta, 0.25)
	for s: Song in _songs.values():
		if s.level != s.goal:
			s.level = lerpf(s.level, s.goal, 1.0 - exp(-delta / s.tau))
			if absf(s.level - s.goal) < 0.0005:
				s.level = s.goal
				if s.goal == 0.0 and not s.on:
					s.player.stream_paused = true
			s.player.volume_linear = s.level
	var c := _cur
	if c == null or c.on or not _allowed:
		return
	if c.player.stream == null:
		if not c.fetching and now >= c.next - BREATH:
			_fetch(c)
		return
	if now < c.next:
		return
	var back := now - c.left < float(board.music_back) and c.player.has_stream_playback() and c.player.get_playback_position() > 1.0
	c.on = true
	if c.from >= 0.0:
		c.level = 0.0
		c.player.volume_linear = 0.0
		c.player.stream_paused = false
		c.player.play(c.from)
		c.from = -1.0
		back = true
	elif back:
		c.player.stream_paused = false
	else:
		c.level = 0.0
		c.player.volume_linear = 0.0
		c.player.stream_paused = false
		c.player.play()
	_fade(c, c.data.gain, 3.0 if back else 0.3)


func _fade(s: Song, to: float, secs: float) -> void:
	s.goal = to
	s.tau = secs / 4.0


func _fetch(s: Song) -> void:
	s.fetching = true
	if not OS.has_feature("web"):
		var path := ProjectSettings.globalize_path("res://").path_join(FOLDER + s.data.file)
		if OS.has_feature("editor") and FileAccess.file_exists(path):
			_take(s, FileAccess.get_file_as_bytes(path))
		return                               # not there: stays silent
	var r := HTTPRequest.new()
	r.timeout = 120.0
	add_child(r)
	r.request_completed.connect(func(result: int, code: int, _h: PackedStringArray, body: PackedByteArray) -> void:
		r.queue_free()
		if result == HTTPRequest.RESULT_SUCCESS and code == 200:
			_take(s, body)
		if s.player.stream == null:
			s.fetching = false
			s.next = now + RETRY)
	if r.request(_url(s.data.url)) != OK:
		r.queue_free()
		s.next = now + RETRY
		s.fetching = false


## The page's own address with the file worked out from it (a request needs the whole address).
func _url(file: String) -> String:
	return str(JavaScriptBridge.eval("new URL(%s, location.href).href" % JSON.stringify(FOLDER + file), true))


func _take(s: Song, body: PackedByteArray) -> void:
	# Only a real mp3 (it starts with a tag or a frame mark): an error page would make Godot complain.
	if body.size() < 4096 or not (body.slice(0, 3).get_string_from_ascii() == "ID3" or (body[0] == 0xFF and body[1] & 0xE0 == 0xE0)):
		return
	var m := AudioStreamMP3.new()
	m.data = body
	if s.data.has("loop"):                   # counted in beats, the one way Godot ends a loop before the file does: 100 of them
		m.loop = true
		m.loop_offset = s.data.loop[0]
		m.bpm = 60.0 * 100.0 / float(s.data.loop[1])
		m.beat_count = 100
	s.player.stream = m
