class_name BagDoll
extends Control
## You, in the middle of your gear (js/ui.js dollcv): your standing picture with what you wear, as large as fits at a whole
## number of screen pixels per picture pixel, your class and level under it. Same pictures as in the world (HeroSet).

const NAME_H := 60.0

var _holder := Node2D.new()
var _body := Sprite2D.new()
var _gear := Node2D.new()
var _hero: HeroSet
var _frame := 0
var _hands := {}
var _name := ""


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_body.centered = false
	_body.region_enabled = true
	var paint := ShaderMaterial.new()
	paint.shader = HeroSet.SHADER
	_body.material = paint
	_gear.draw.connect(func() -> void:
		if _hero:
			_hero.draw_gear(_gear, _frame, _hands))
	add_child(_holder)
	_holder.add_child(_body)
	_holder.add_child(_gear)


func show_you(p: PlayerModel) -> void:
	_name = "%s · Lv %d" % [p.cls.display_name, p.lvl]
	queue_redraw()
	_hero = HeroSet.of(p.cls.id)
	_holder.visible = _hero != null
	if _hero == null:
		return
	var look := {}
	for s in ActorView.LOOK_SLOTS:
		look[s] = _hero.items.get(String(p.worn.get(s, {}).get("id", "")), {})
	_hands = {}
	if look[&"weapon"].has("sheet"):
		_hands["w"] = look[&"weapon"].sheet
	if look[&"offhand"].has("sheet"):
		_hands["o"] = look[&"offhand"].sheet
	_frame = int(_hero.clips.stand.f["".join(_hands.keys())][SpriteSet.ORDER.find("se" if p.dir >= 0 else "sw")][0])
	_body.texture = _hero.body
	_body.region_rect = _hero.body_rect(_frame)
	_body.position = _hero.body_at(_frame)
	(_body.material as ShaderMaterial).set_shader_parameter("palette",
		_hero.palette(look[&"chest"].get("part", ""), look[&"head"].get("part", ""), look[&"legs"].get("part", ""), look[&"offhand"].get("lute", "")))
	_gear.queue_redraw()
	var box := _hero.frame_rect(_frame, _hands)
	var to := get_global_transform_with_canvas()
	var s := maxf(0.01, to.get_scale().x)
	var k := maxf(1.0, floorf(minf((size.x - 24.0) / box.size.x, (size.y - NAME_H - 16.0) / box.size.y) * s)) / s
	var at := Vector2(size.x / 2.0, (size.y - NAME_H + 16.0) / 2.0) - box.get_center() * k
	_holder.scale = Vector2(k, k)
	_holder.position = to.affine_inverse() * (to * at).round()


func _draw() -> void:
	draw_style_box(UiTheme.box(UiTheme.WELL, UiTheme.IRON_DIM), Rect2(Vector2.ZERO, size))
	var w := UiTheme.text_width(self, _name, UiTheme.BODY)
	draw_string(get_theme_default_font(), Vector2((size.x - w) / 2.0, size.y - 27.0), _name, HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.BODY, UiTheme.INK)
