class_name MountButton
extends UiTheme.TouchButton
## The Mount button, top right under your target (js/mount.js mountBtnSync): there once you own a horse, lit while you ride.
## Tap it (or press X) to call your horse or send it off.

const SIZE := Vector2(126, 64)
const TOP := Minimap.AT_Y + Minimap.SIZE.y + 6.0   # page px: under the minimap

var state: GameState
var me := -1:
	set(v):
		me = v
		_sync()


func setup(s: GameState, player_id: int) -> void:
	state = s
	text = "Mount"
	font_size = UiTheme.BODY
	size = SIZE
	me = player_id
	s.events.listen(func(kind: StringName, d: Dictionary) -> void:
		if d.get("player", -1) == me and kind in [&"mounted", &"dismounted", &"horse_changed", &"talk_line", &"talk_closed"]:
			_sync())


func layout(page_size: Vector2) -> void:
	position = Vector2(page_size.x - Minimap.SIZE.x - Minimap.RIGHT, TOP)   # left of Dev until that button goes


func covers(p: Vector2) -> bool:
	return visible and Rect2(position, size).has_point(p)


func _sync() -> void:
	var p := state.player(me)
	visible = p != null and p.horse.own == 1 and p.talk.is_empty()   # a talk stands in its place
	main = p != null and p.riding
	queue_redraw()
