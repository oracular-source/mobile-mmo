class_name OwnCast
extends Control
## The spell you are casting, its name over a green bar, and under it the gold "Next" chip: the spell you tapped that waits its
## turn (js/render.js castbar, qchip; your thumb covers the button itself). A little left of the middle, clear of the minimap.

const MIDDLE := 281.0                    # page px
const TOP := 247.0
const BAR := Rect2(-150, 28, 300, 17)
const CHIP_Y := 57.0
const CHIP_H := 34.0
const GOLD := Color("#ffd35a")
const GREEN := Color("#7dffa6")

var _drawn := []


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	position = Vector2(MIDDLE, TOP)


func show_player(p: PlayerModel) -> void:
	var a: AbilityDef = p.cast.get("a")
	var next: AbilityDef = p.queued.get("a")
	var now := [a, roundi((BAR.size.x - 4.0) * clampf(p.cast.time / maxf(0.01, a.cast_time), 0.0, 1.0)) if a else 0, next]
	if now != _drawn:
		_drawn = now
		queue_redraw()


func _draw() -> void:
	if _drawn.is_empty():
		return
	var a: AbilityDef = _drawn[0]
	if a:
		var w := UiTheme.text_width(self, a.display_name, UiTheme.SMALL)
		UiTheme.draw_text(self, a.display_name, Vector2(-w / 2.0, 20), UiTheme.SMALL, UiTheme.INK)
		draw_rect(BAR, Color("#6b5a2e"))
		draw_rect(BAR.grow(-2.0), Color("#0b0a0f"))
		draw_rect(Rect2(BAR.position + Vector2(2, 2), Vector2(_drawn[1], BAR.size.y - 4.0)), GREEN)
	var next: AbilityDef = _drawn[2]
	if next:
		var text := "Next: " + next.display_name
		var w := UiTheme.text_width(self, text, UiTheme.SMALL) + 26.0 + 9.0 * 2 + 13.0
		var r := Rect2(-w / 2.0, CHIP_Y, w, CHIP_H)
		draw_style_box(UiTheme.box(Color(0.11, 0.098, 0.082, 0.92), GOLD), r)
		if not UiIcons.draw(self, next.icon, next.color, r.position + Vector2(24, CHIP_H / 2.0), 28.0):
			draw_rect(Rect2(r.position + Vector2(14, 7), Vector2(19, 19)), next.color)
		UiTheme.draw_text(self, text, r.position + Vector2(44, 24), UiTheme.SMALL, GOLD)
