class_name HeroFigure
extends Node2D
## A class's character standing still outside the world (your bags, the start screen): the same pictures as in the game
## (HeroSet), wearing what you give it. Its feet's sort spot is this node's origin; scale it by whole screen pixels.

var hero: HeroSet
var frame := 0
var hands := {}                      # "w" / "o" -> sheet
var _body := Sprite2D.new()
var _gear := Node2D.new()


func _init() -> void:
	_body.centered = false
	_body.region_enabled = true
	var paint := ShaderMaterial.new()
	paint.shader = HeroSet.SHADER
	_body.material = paint
	_gear.draw.connect(func() -> void:
		if hero:
			hero.draw_gear(_gear, frame, hands))
	add_child(_body)
	add_child(_gear)


## worn: slot -> {id}. dir: 1 looks right, -1 left.
func dress(cls: StringName, worn: Dictionary, dir := 1, sit := false) -> void:
	hero = HeroSet.of(cls)
	visible = hero != null
	if hero == null:
		return
	var look := {}
	for s in ActorView.LOOK_SLOTS:
		look[s] = hero.items.get(String(worn.get(s, worn.get(String(s), {})).get("id", "")), {})
	hands = {}
	if look[&"weapon"].has("sheet"):
		hands["w"] = look[&"weapon"].sheet
	if look[&"offhand"].has("sheet"):
		hands["o"] = look[&"offhand"].sheet
	var mode := "".join(hands.keys())
	if sit:
		var c: Dictionary = hero.clips.sit
		frame = int(c.get("fw", {}).get(mode, {}).get(hands.get("w", ""), c.f[mode])[0 if dir >= 0 else 1])
	else:
		frame = int(hero.clips.stand.f[mode][SpriteSet.ORDER.find("se" if dir >= 0 else "sw")][0])
	_body.texture = hero.body
	_body.region_rect = hero.body_rect(frame)
	_body.position = hero.body_at(frame)
	(_body.material as ShaderMaterial).set_shader_parameter("palette",
		hero.palette(look[&"chest"].get("part", ""), look[&"head"].get("part", ""), look[&"legs"].get("part", ""), look[&"offhand"].get("lute", "")))
	_gear.queue_redraw()


## How much room it takes, in its own pixels.
func box() -> Rect2:
	return hero.frame_rect(frame, hands)
