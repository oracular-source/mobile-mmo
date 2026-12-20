extends Control
## One action-bar button: the ability's colour and short name, a cooldown sweep, a gold edge on the main attack while
## auto-attack is on. Reads the player each frame; a press only says so (the input router turns it into an Intent).

signal pressed(slot: int)

var slot := 0
var state: GameState
var me := -1
var _a: AbilityDef
var _left := 0.0                  # 0..1 of the wait still to run
var _secs := 0.0
var _ready := false
var _auto := false


func _gui_input(e: InputEvent) -> void:
	if (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT) or (e is InputEventScreenTouch and e.pressed):
		pressed.emit(slot)
		accept_event()


func refresh() -> void:
	var p := state.player(me)
	if p == null:
		return
	_a = p.ability(p.loadout[slot]) if slot < p.loadout.size() and p.loadout[slot] != &"" else null
	_left = 0.0
	_secs = 0.0
	if _a:
		var cd: float = p.cds.get(_a.id, 0.0)
		var total := _a.cooldown_at(p.lvl)
		if Cast.is_main(p, _a):
			cd = p.swing_t
			total = state.tuning.gcd
		elif not _a.off_gcd and p.gcd > cd:
			cd = p.gcd
			total = state.tuning.gcd
		_left = clampf(cd / total, 0.0, 1.0) if total > 0.0 else 0.0
		_secs = cd if cd > 1.6 else 0.0
		_ready = Cast.check(state, p, _a) == &""
		_auto = Cast.is_main(p, _a) and p.auto_attack
	queue_redraw()


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	draw_rect(r, Color("#15161a"))
	if _a == null:
		draw_rect(r, Color("#3a3d44"), false, 2.0)
		return
	var c := _a.color
	draw_rect(r.grow(-6), c.darkened(0.55))
	draw_rect(Rect2(6, 6, size.x - 12, 6), c)
	if _left > 0.0:
		_sweep(r.get_center(), size.x * 0.75, _left)
	var font := get_theme_default_font()
	var fs := int(size.y * 0.22)
	var txt := _a.short_name
	var w := font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	draw_string_outline(font, Vector2((size.x - w) / 2, size.y * 0.62), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 4, Color.BLACK)
	draw_string(font, Vector2((size.x - w) / 2, size.y * 0.62), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color.WHITE if _ready or _left > 0.0 else Color(0.6, 0.6, 0.6))
	if _secs > 0.0:
		var s := str(ceili(_secs))
		draw_string_outline(font, Vector2(size.x * 0.5 - fs * 0.3, size.y * 0.9), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 4, Color.BLACK)
		draw_string(font, Vector2(size.x * 0.5 - fs * 0.3, size.y * 0.9), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color("#ffd35a"))
	draw_string(font, Vector2(6, size.y - 6), str(slot + 1), HORIZONTAL_ALIGNMENT_LEFT, -1, int(fs * 0.7), Color(1, 1, 1, 0.45))
	draw_rect(r, Color("#d8a93a") if _auto else Color("#5a5e66"), false, 3.0 if _auto else 2.0)


## A dark clock-hand sweep over the part of the wait still to run, from 12 o'clock, clockwise.
func _sweep(c: Vector2, rad: float, f: float) -> void:
	var pts := PackedVector2Array([c])
	var n := maxi(2, int(32 * f))
	for i in n + 1:
		var a := -PI / 2.0 + TAU * (1.0 - f) + TAU * f * float(i) / n
		pts.append(c + Vector2(cos(a), sin(a)) * rad)
	var clip := Rect2(Vector2(6, 6), size - Vector2(12, 12))
	for i in pts.size():
		pts[i] = pts[i].clamp(clip.position, clip.end)
	var col := PackedColorArray([Color(0, 0, 0, 0.62)])
	for i in range(1, pts.size() - 1):
		draw_primitive(PackedVector2Array([pts[0], pts[i], pts[i + 1]]), PackedColorArray([col[0], col[0], col[0]]), PackedVector2Array())
