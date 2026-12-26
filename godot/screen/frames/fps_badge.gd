class_name FpsBadge
extends Control
## Two small signs by the minimap: the FPS counter in its corner (js/main.js fpsTick; amber under 45, red under 30; Settings `fps`)
## and, dim under its right edge, which build this is (the owner checks it on every one). Never takes a touch. The long numbers
## (slowest frame, draws, objects) are in the FPS report (perf_report.gd).

const EVERY := 0.5
const FONT := 20
const BUILD := 15

var map_size := Minimap.SIZE
var show_fps := true
var _t := 0.0
var _frames := 0
var _fps := 0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(delta: float) -> void:
	_t += delta
	_frames += 1
	if _t < EVERY:
		return
	var now := roundi(_frames / _t)
	_t = 0.0
	_frames = 0
	if now != _fps:
		_fps = now
		if show_fps:
			queue_redraw()


func _draw() -> void:
	var font := get_theme_default_font()
	if show_fps and _fps > 0:
		var t := str(_fps)
		var w := UiTheme.text_width(self, t, FONT)
		var r := Rect2(8, 8, maxf(32.0, w + 11.0), 26)
		draw_rect(r, Color(0.043, 0.043, 0.055, 0.8))
		draw_string(font, Vector2(r.get_center().x - w / 2.0, 28), t, HORIZONTAL_ALIGNMENT_LEFT, -1, FONT,
			Color("#ff6b5e") if _fps < 30 else Color("#ffb347") if _fps < 45 else Color("#d8d4ca"))
	var at := Vector2(map_size.x - UiTheme.text_width(self, BuildStamp.ID, BUILD), map_size.y + 17.0)
	draw_string_outline(font, at, BuildStamp.ID, HORIZONTAL_ALIGNMENT_LEFT, -1, BUILD, 4, Color(0, 0, 0, 0.8))
	draw_string(font, at, BuildStamp.ID, HORIZONTAL_ALIGNMENT_LEFT, -1, BUILD, UiTheme.DIM)
