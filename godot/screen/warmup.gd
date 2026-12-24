extends Control
## First-fight warm-up (his Dec 20 17:33 report: a ~0.7 s freeze the moment he attacked something).
## Phone browsers get each new kind of drawing ready (shader, font size, picture) the first time it is shown, and that
## landed on the first swing: the floating numbers at every size with their outline, every monster's bite, stun and
## death pictures. This shows all of them, nearly invisible, in a corner for the first few frames, then removes itself.

const FRAMES := 4
const SIZES := [20, 24, 30, 34]                  # pops.gd's sizes: miss/stunned, hits, crits, level-up
const TEXT := "0123456789! miss Stunned Level +"

var ui := 1.0
var _n := 0


func setup(scale_ui: float) -> void:
	ui = scale_ui
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	modulate.a = 0.02
	for s: int in SIZES:
		var l := Label.new()
		l.text = TEXT
		l.add_theme_font_size_override("font_size", int(s * ui))
		l.add_theme_color_override("font_color", Color.WHITE)
		l.add_theme_color_override("font_outline_color", Color.BLACK)
		l.add_theme_constant_override("outline_size", int(6 * ui))
		l.position = Vector2(0, s * 1.5 * SIZES.find(s))
		add_child(l)


func _process(_d: float) -> void:
	queue_redraw()
	_n += 1
	if _n > FRAMES:
		queue_free()


func _draw() -> void:
	var x := 0.0
	for t: Texture2D in _hero():
		draw_texture(t, Vector2(x, 260))
		x = fmod(x + 4.0, 200.0)
	for d in SpriteSet._cache.values():
		if d == null:                            # looks with no picture set of their own
			continue
		var s: SpriteSet = d
		for t in _textures(s):
			draw_texture(t, Vector2(x, 200))
			x = fmod(x + 4.0, 200.0)


## The Warrior's own sheets (body, weapons, shields) count as fight pictures too.
func _hero() -> Array:
	return HeroSet.warm()


func _textures(s: SpriteSet) -> Array:
	var out: Array = []
	for e: Dictionary in s.dirs.values():
		for k in ["stand", "walk", "bite"]:
			out.append_array(e.get(k, []))
		if e.get("shadow"):
			out.append(e.shadow)
	for a: Array in s.dead.values():
		out.append_array(a)
	for a: Array in s.idle.values():
		out.append_array(a)
	out.append_array(s.stun.values())
	out.append_array(s.climb)
	for mv: Dictionary in s.moves.values():
		for a: Array in mv.views.values():
			out.append_array(a)
	out.append_array(s.bite_shadow.values())
	if s.dead_shadow:
		out.append(s.dead_shadow)
	return out.filter(func(t: Variant) -> bool: return t is Texture2D)
