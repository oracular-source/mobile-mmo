class_name OwnFace
extends Control
## Your own portrait: your character's head as he stands facing you, in the armour he wears, without the weapon and shield that
## would cover his face (js/frames.js myFace). Painted by the same palette as his body on the ground (hero_set.gd).

const TALL := 18                         # every body stands this many rows above its feet
const SOUTH := 2                         # SpriteSet.ORDER

var _set: HeroSet
var _cls := &""
var _worn := []


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = HeroSet.SHADER
	material = m


## Called now and then; does nothing while he wears the same.
func show_player(p: PlayerModel) -> void:
	var worn := [p.worn.get(&"chest", {}).get("id", &""), p.worn.get(&"head", {}).get("id", &""), p.worn.get(&"legs", {}).get("id", &"")]
	if p.cls.id == _cls and worn == _worn:
		return
	_cls = p.cls.id
	_worn = worn
	_set = HeroSet.of(_cls)
	if _set:
		var look := worn.map(func(id: StringName) -> String: return _set.items.get(String(id), {}).get("part", ""))
		(material as ShaderMaterial).set_shader_parameter(&"palette", _set.palette(look[0], look[1], look[2]))
	queue_redraw()


func _draw() -> void:
	if _set == null:
		return
	var frame := int(_set.clips.stand.f[""][SOUTH][0])
	var have := _set.body_rect(frame)
	var at := _set.body_at(frame)
	var c: Array = Portraits.data().classes.get(String(_cls), [0, 0, 12])
	# x counts from the middle 12 pixels of the body, y from the top row of the 18-tall picture (js/data/portraits.js)
	var cut := Rect2(have.position + Vector2(-6.0 + c[0], 1.0 - TALL + c[1]) - at, Vector2.ONE * float(c[2]))
	Portraits.draw_cut(self, _set.body, cut, have, Rect2(Vector2.ZERO, size))
