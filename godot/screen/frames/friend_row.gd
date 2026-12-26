class_name FriendRow
extends Control
## A friend's thin row under your frame while you play together: their class and level, and their health. The look of the pet's row.
## A tap picks them for your heals, another lets them go (friends.gd); while picked the row says so and has a blue edge.

signal pressed(player_id: int)

const HIGH := 58.0
const FONT := 19

const PICKED := Color("#6fd3ff")

var _drawn := []
var _pid := -1


func _init() -> void:
	size = Vector2(PetRow.SIZE.x, HIGH)
	mouse_filter = Control.MOUSE_FILTER_STOP
	gui_input.connect(_touched)
	visible = false


## f: a line of Party.friends(). here: they are in your area, as they are this very moment; null = somewhere else, and their row says where.
func show_friend(f: Dictionary, here: PlayerModel, picked := false) -> void:
	visible = not f.is_empty()
	if f.is_empty():
		return
	_pid = f.pid
	var dead: bool = here.dead if here else f.dead
	var k: float = here.hp / maxf(1.0, here.max_hp()) if here else f.k
	var now := [GroupPage.name_of(f), "down" if dead else "+ healing" if picked else "Lv %d" % f.lvl if here else GroupPage.place_of(f), 0 if dead else roundi((size.x - 26.0) * clampf(k, 0.0, 1.0)), here != null, picked and not dead]
	if now != _drawn:
		_drawn = now
		queue_redraw()


func covers(p: Vector2) -> bool:
	return visible and Rect2(position, size).has_point(p)


func _touched(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		accept_event()
		if e.pressed:
			pressed.emit(_pid)


func _draw() -> void:
	if _drawn.is_empty():
		return
	draw_style_box(UiTheme.box(Color(0.067, 0.067, 0.082, 0.8), PICKED if _drawn[4] else UiTheme.IRON), Rect2(Vector2.ZERO, size))
	var font := get_theme_default_font()
	draw_string(font, Vector2(11, 25), _drawn[0], HORIZONTAL_ALIGNMENT_LEFT, -1, FONT, Color("#9fd8ff"))
	draw_string(font, Vector2(size.x - 11.0 - UiTheme.text_width(self, _drawn[1], FONT), 25), _drawn[1], HORIZONTAL_ALIGNMENT_LEFT, -1, FONT, PICKED if _drawn[4] else UiTheme.DIM)
	draw_rect(Rect2(11, 34, size.x - 22, 15), Color("#2a2433"))
	draw_rect(Rect2(13, 36, size.x - 26, 11), Color("#0b0a0f"))
	draw_rect(Rect2(13, 36, _drawn[2], 11), UnitFrame.HP[0] if _drawn[3] else Color("#6b3a36"))   # dimmer: too far to help
