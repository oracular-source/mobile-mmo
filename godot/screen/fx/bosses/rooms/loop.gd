class_name RoomLoop
extends Node2D
## A few pictures over and over (a shoreline creeping, coals breathing), each kept as runs of one colour. Every picture is a
## node drawn once and then only shown or hidden, so a loop costs nothing to play.

var _step := 0.3
var _pal := PackedColorArray()
var _shown := -1


func setup(d: Dictionary) -> void:
	position = Vector2(d.at[0], d.at[1])
	_step = d.step
	for c: String in d.pal:
		_pal.append(Color(c))
	for f: String in d.frames:
		var n := Node2D.new()
		n.draw.connect(_draw_runs.bind(n, Marshalls.base64_to_raw(f)))
		add_child(n)                       # all of them show at first, behind the veil, so each is drawn once


func _draw_runs(on: Node2D, runs: PackedByteArray) -> void:
	for i in range(0, runs.size(), 8):
		FxSheet.px(on, runs.decode_s16(i), runs.decode_s16(i + 2), runs.decode_s16(i + 4), 1, _pal[runs.decode_s16(i + 6)])


func play(time: float) -> void:
	var k := floori(time / _step) % get_child_count()
	if k == _shown:
		return
	if _shown < 0:
		for n: Node2D in get_children():
			n.visible = false
	else:
		(get_child(_shown) as Node2D).visible = false
	(get_child(k) as Node2D).visible = true
	_shown = k
