class_name CastBars
extends Control
## The spell a monster is casting, over its own head, its name inside (js/frames.js castOver). Bosses, named and rares get a
## bigger one that stays at the edge of the screen when they are off it, so a spell is never missed. Reads the cast from
## MobModel.casting (ordinary casters) or its boss script's cast. Screen space, so the words stay crisp at any zoom.

const NEAR := 260.0                  # game px: only a fighting big one this close sticks to the edge
const PLAIN := Vector2(122, 19)      # page px (the web's 66 x 10 and 100 x 14)
const LARGE := Vector2(185, 26)
const EDGE := 11.0
const TOP := 158.0                   # clear of the top frames (page px); one stuck to a side stays under the minimap...
const UNDER_MAP := Minimap.AT_Y + Minimap.SIZE.y + 6.0
const BOTTOM := 340.0                # ...and of the log and the buttons

const FRAME := Color("#0b0a0f")
const IRON := Color("#45454c")
const WELL := Color("#09090c")
const FILL := Color("#c4621e")
const SHINE := Color("#ee8a3a")

var state: GameState
var actors: Node
var hud: Control
var names: TargetName                # its name over your target: the bar goes above it
var _drew := false


func setup(s: GameState, a: Node, h: Control) -> void:
	state = s
	actors = a
	hud = h
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)


static func cast_of(m: MobModel) -> Dictionary:
	return m.boss.cast if m.boss and not m.boss.cast.is_empty() else m.casting


func _process(_d: float) -> void:
	var any := state.mobs.any(func(m: MobModel) -> bool: return not m.dead and not cast_of(m).is_empty())
	if any or _drew:
		queue_redraw()
	_drew = any


func _draw() -> void:
	for m in state.mobs:
		var c := cast_of(m)
		var v: ActorView = actors.view(m.id)
		if not m.dead and not c.is_empty() and v:
			_bar(m, c, v)


func _bar(m: MobModel, c: Dictionary, v: ActorView) -> void:
	var u: float = hud.ui
	var view := get_viewport_rect().size
	var big := m.def.rank != MonsterDef.Rank.NORMAL
	var sz := (LARGE if big else PLAIN) * u
	var on := get_viewport().canvas_transform * (v.feet() + Vector2(0, -v.height()))
	var y := on.y - EDGE * u - sz.y
	if names and names.over() == m.id:
		y -= TargetName.LIFT * get_viewport().canvas_transform.x.x + 12.0 * u
	var top := maxf(TOP, hud.windows.below + 6.0)      # and of someone talking
	var x := on.x
	var you := state.player(hud.me)
	if big and m.state == &"chase" and you and m.dist_to(you) < NEAR:
		y = clampf(y, maxf(top, UNDER_MAP) * u, view.y - BOTTOM * u) if x < sz.x / 2.0 or x > view.x - sz.x / 2.0 or on.y > view.y else maxf(top * u, y)
		x = clampf(x, sz.x / 2.0 + EDGE * u, view.x - sz.x / 2.0 - EDGE * u)
	var at := Vector2(x - sz.x / 2.0, y).round()
	var r := Rect2(at, sz.round())
	draw_rect(r.grow(roundf(4.0 * u)), FRAME)
	draw_rect(r.grow(roundf(2.0 * u)), IRON)
	draw_rect(r, WELL)
	var full := roundf(r.size.x * clampf(c.t / c.dur, 0.0, 1.0))
	draw_rect(Rect2(at, Vector2(full, r.size.y)), FILL)
	draw_rect(Rect2(at, Vector2(full, roundf(r.size.y / 2.0))), SHINE)
	var font := get_theme_default_font()
	var fs := int((19 if big else 15) * u)
	var w := font.get_string_size(c.name, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	if w > r.size.x - 11.0 * u:      # a long name shrinks to fit
		fs = int(fs * (r.size.x - 11.0 * u) / w)
		w = font.get_string_size(c.name, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var t := at + Vector2((r.size.x - w) / 2.0, (r.size.y + font.get_ascent(fs) - font.get_descent(fs)) / 2.0)
	draw_string_outline(font, t, c.name, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, int(5 * u), Color.BLACK)
	draw_string(font, t, c.name, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color.WHITE)
