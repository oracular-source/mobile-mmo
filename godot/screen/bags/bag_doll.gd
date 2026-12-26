class_name BagDoll
extends Control
## You, in the middle of your gear (js/ui.js dollcv): your standing picture with what you wear (hero_figure.gd), as large as
## fits at a whole number of screen pixels per picture pixel, your name and level under it.

const NAME_H := 60.0

var _you := HeroFigure.new()
var _name := ""


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_you)


func show_you(p: PlayerModel) -> void:
	_name = "%s · Lv %d" % [p.called(), p.lvl]
	queue_redraw()
	_you.dress(p.cls.id, p.worn, p.dir)
	if _you.hero == null:
		return
	var box := _you.box()
	var to := get_global_transform_with_canvas()
	var s := maxf(0.01, to.get_scale().x)
	var k := maxf(1.0, floorf(minf((size.x - 24.0) / box.size.x, (size.y - NAME_H - 16.0) / box.size.y) * s)) / s
	var at := Vector2(size.x / 2.0, (size.y - NAME_H + 16.0) / 2.0) - box.get_center() * k
	_you.scale = Vector2(k, k)
	_you.position = to.affine_inverse() * (to * at).round()


func _draw() -> void:
	draw_style_box(UiTheme.box(UiTheme.WELL, UiTheme.IRON_DIM), Rect2(Vector2.ZERO, size))
	var w := UiTheme.text_width(self, _name, UiTheme.BODY)
	draw_string(get_theme_default_font(), Vector2((size.x - w) / 2.0, size.y - 27.0), _name, HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.BODY, UiTheme.INK)
