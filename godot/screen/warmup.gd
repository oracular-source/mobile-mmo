extends Control
## First-fight warm-up (his Dec 20 17:33 report: a ~0.7 s freeze the moment he attacked something).
## Phone browsers get each new kind of drawing ready (shader, font size, picture) the first time it is shown, and that
## landed on the first swing: the floating numbers at every size with their outline, every monster's bite, stun and
## death pictures. This shows all of them, nearly invisible, in a corner for the first few frames, then removes itself.

const FRAMES := 4
const SIZES := [16, 20, 24, 30, 34, &"big", &"hit", &"num", &"small"]   # pops.gd's: its words, then its numbers
const TEXT := "0123456789! miss Stunned Level GUARD +"

var ui := 1.0
var fx: FxHome
var _n := 0


func setup(scale_ui: float, effects: FxHome) -> void:
	ui = scale_ui
	fx = effects
	var dark := ColorRect.new()                  # the darkness with a moving light in it (its shader)
	dark.size = Vector2(8, 8)
	dark.position = Vector2(0, 300)
	fx.lights.warm(dark)
	add_child(dark)
	for m: Material in _outdoors():              # an area without water may lead to one with it, and no black in between
		var r := ColorRect.new()
		r.size = Vector2(4, 4)
		r.position = Vector2(20, 300)
		r.material = m
		add_child(r)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	modulate.a = 0.02
	for s: Variant in SIZES:
		var l := Pops.label(TEXT, Color.WHITE, s, ui)
		l.position = Vector2(0, 40.0 * SIZES.find(s))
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
	for t: Texture2D in fx.warm():               # effects, blades over enemies, moving lights
		draw_texture_rect(t, Rect2(x, 290, 4, 4), false)
		x = fmod(x + 4.0, 200.0)
	for d in SpriteSet._cache.values():
		if d == null:                            # looks with no picture set of their own
			continue
		var s: SpriteSet = d
		if s.sheet == null:                      # a called-up pet: loose pictures
			continue
		for t in _textures(s):
			draw_texture(t, Vector2(x, 200))
			x = fmod(x + 4.0, 200.0)


## The ways of drawing that only some areas have: moving water, daylight in a cave.
func _outdoors() -> Array[Material]:
	var water := ShaderMaterial.new()
	water.shader = AreaWater.SHADER
	var day := CanvasItemMaterial.new()
	day.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	return [water, day]


## The Warrior's own sheets (body, weapons, shields) count as fight pictures too.
func _hero() -> Array:
	return HeroSet.warm()


## A monster's pictures are all one sheet (sprite_set.gd): showing the sheet readies every one of them.
func _textures(s: SpriteSet) -> Array:
	return [s.sheet] if s.sheet else []      # a pet is a few small pictures of its own
