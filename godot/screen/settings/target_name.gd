class_name TargetName
extends Control
## The name over your target's head, in the colour of its level (js/render.js:1855; Settings, Enemy names). Only your target has one.
## Screen space, so it stays crisp at any zoom; redrawn only when it moves on screen. The scenes that film and photograph the game
## never show it (owner: no names over heads in clips): `allowed`.

const FONT := 19                          # page px (web 10)
const LIFT := 6.0                         # game px above the head

static var allowed := not Array(OS.get_cmdline_args()).any(func(a: String) -> bool: return a.begins_with("res://screen/tests/"))

var state: GameState
var actors: Node
var hud: Control
var on := true
var _was := []


func setup(s: GameState, a: Node, h: Control) -> void:
	state = s
	actors = a
	hud = h
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)


## Whose head it is over, -1 = nobody's.
func over() -> int:
	var p := state.player(hud.me)
	return p.target_id if on and allowed and p else -1


func _process(_d: float) -> void:
	var m := state.mob(over())
	var v: ActorView = actors.view(m.id) if m and not m.dead else null
	var now := []
	if v:
		now = [m.id, get_viewport().canvas_transform * (v.feet() - Vector2(0, v.height() + LIFT))]
	if now != _was:
		_was = now
		queue_redraw()


func _draw() -> void:
	var m := state.mob(_was[0]) if not _was.is_empty() else null
	if m == null:
		return
	var text := ChatWords._cap(m.def.display_name)
	var fs := int(FONT * hud.ui)
	var font := get_theme_default_font()
	var w := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var at: Vector2 = (_was[1] + Vector2(-w / 2.0, (font.get_ascent(fs) - font.get_descent(fs)) / 2.0)).round()
	draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, int(6 * hud.ui), Color.BLACK)
	draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UiTheme.con(m.lv - state.player(hud.me).lvl))
