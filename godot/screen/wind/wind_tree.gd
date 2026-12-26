class_name WindTree
extends RefCounted
## One standing thing of a windy area (wind/world_wind.gd): a tree or bush that sways, or a wall or post a leaf can fall behind.
## A sway is a list of frames; each is another piece of the same sheet, so it costs no draw call and a still tree costs nothing.


## One picture and its frames, shared by every tree that looks the same.
class Look:
	var rest: Rect2
	var frames: Array[Rect2] = []        # frame 1-6 in the sheet
	var shift := PackedVector2Array()    # where each goes, from the resting picture's corner
	var back: Array[Rect2] = []          # the same leaning west (bushes brushed from the east)
	var back_shift := PackedVector2Array()
	var step := 0.1                      # seconds a frame
	var bush := false
	var brush := false                   # rustles when somebody walks through
	var dead := false
	var sheds := false                   # leaves come off it in a gust
	var loose := false                   # and one now and then between gusts


var look: Look
var sprite: Sprite2D
var off: Vector2                         # the resting picture's place
var x0: float                            # its box, ground px
var y0: float
var x1: float
var y1: float
var foot: float                          # its sort line
var gust := 0                            # the last gust it answered
var brushed := -9.0                      # when somebody last went through it
var busy := false                        # in the list of those swaying
var seq: PackedInt32Array
var i := 0
var at := 0.0
var step := 0.1
var side := 1
var shed_at := -1.0
var _shown := 0


func go(s: PackedInt32Array, when: float, secs: float, way := 1) -> void:
	seq = s
	i = 0
	at = when
	step = secs
	side = way


## The next frame, if it's time. False once it stands still again.
func tick(now: float) -> bool:
	if now < at:
		return true
	if i >= seq.size():
		return false
	show_frame(seq[i])
	i += 1
	at = maxf(at + step * (1.5 if i > seq.size() - 3 else 1.0), now - 0.05)
	return true


func show_frame(f: int) -> void:
	if f * side == _shown:
		return
	_shown = f * side
	if f == 0:
		sprite.region_rect = look.rest
		sprite.offset = off
	elif side < 0 and not look.back.is_empty():
		sprite.region_rect = look.back[f - 1]
		sprite.offset = off + look.back_shift[f - 1]
	else:
		sprite.region_rect = look.frames[f - 1]
		sprite.offset = off + look.shift[f - 1]
