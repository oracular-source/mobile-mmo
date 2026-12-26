class_name PetRow
extends Control
## Your pet's thin row under your frame (js/render.js ui, #petrow): its name, what it is hitting ("held" after Back off) and a bar
## of its health. A charmed monster's bar is how long the charm has left; the last seconds of anything timed turn it red.

const SIZE := Vector2(345, 58)
const FONT := 19
const SOON := 5.0
const RED := Color("#ff4d4d")

var _drawn := []


func _init() -> void:
	size = SIZE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false


func show_pet(s: GameState, q: PetModel) -> void:
	visible = q != null
	if q == null:
		return
	var called := cap(q.name)
	var col := Color("#cfc8b2")
	var k := q.hp / maxf(1.0, q.maxhp)
	if q.is_charm():
		called = "Charmed %s %ds" % [called, ceili(q.charm_t)]
		k = q.charm_t / maxf(0.01, q.charm_max)
		col = RED if q.charm_t < SOON else Color("#ff9de2")
	elif q.life > 0.0:
		called += " %ds" % ceili(q.life)
		if q.life < SOON:
			col = RED
	var on := s.mob(q.target_id)
	var doing := "held" if q.hold else "› " + bare(on.def.display_name) if on and not on.dead else ""
	var now := [called, doing, roundi((SIZE.x - 26.0) * clampf(k, 0.0, 1.0)), col]
	if now != _drawn:
		_drawn = now
		queue_redraw()


## A monster's name without its "a" or "the", with a capital (js/frames.js foeName).
static func bare(called: String) -> String:
	for a: String in ["a ", "an ", "the "]:
		if called.to_lower().begins_with(a):
			called = called.substr(a.length())
			break
	return cap(called)


static func cap(t: String) -> String:
	return t.left(1).to_upper() + t.substr(1)


func _draw() -> void:
	if _drawn.is_empty():
		return
	draw_style_box(UiTheme.box(Color(0.067, 0.067, 0.082, 0.8), UiTheme.IRON), Rect2(Vector2.ZERO, SIZE))
	var font := get_theme_default_font()
	var w := UiTheme.text_width(self, _drawn[0], FONT)
	draw_string(font, Vector2(11, 25), _drawn[0], HORIZONTAL_ALIGNMENT_LEFT, -1, FONT, Color("#dddddd"))
	var room := SIZE.x - 22.0 - w - 12.0
	if room > 30.0:
		var tw := minf(room, UiTheme.text_width(self, _drawn[1], FONT))
		draw_string(font, Vector2(SIZE.x - 11.0 - tw, 25), _drawn[1], HORIZONTAL_ALIGNMENT_LEFT, room, FONT, UiTheme.DIM)
	draw_rect(Rect2(11, 34, SIZE.x - 22, 15), Color("#2a2433"))
	draw_rect(Rect2(13, 36, SIZE.x - 26, 11), Color("#0b0a0f"))
	draw_rect(Rect2(13, 36, _drawn[2], 11), _drawn[3])
