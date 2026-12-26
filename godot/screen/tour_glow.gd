class_name TourGlow
extends Control
## The wizard's tour on screen (js/tutorial.js tutGlow, tutStone): a soft pulsing edge round the one thing to tap next, and
## the words when he hands you something. What to tap is Tutorial.hint; where that is, the HUD or its windows say
## (`spot(what)`, page px; an empty box = not on screen now). The sparkle is fx_home.gd, the chime sound_board.gd.

const PULSE_S := 1.0                     # css tutglow: one second there and back
const RINGS := 5                         # the edge fades outward in this many steps
const STEP := 3.0

var state: GameState
var me := -1
var hud: Control
var _t := 0.0


func setup(s: GameState, player_id: int, h: Control) -> void:
	state = s
	me = player_id
	hud = h
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	s.events.listen(_on_event)


func _process(delta: float) -> void:
	var p := state.player(me)
	var what := Tutorial.hint(p) if p and Tutorial.on(p) and not p.dead else &""
	var r := _spot(what) if what != &"" else Rect2()
	visible = r.has_area()
	if not visible:
		return
	_t = fmod(_t + delta, PULSE_S)
	modulate.a = 0.725 - 0.275 * cos(_t / PULSE_S * TAU)   # only this changes from frame to frame: nothing is drawn again
	position = r.position
	if size != r.size:
		size = r.size
		queue_redraw()


func _spot(what: StringName) -> Rect2:
	if hud.has_method(&"spot"):
		return hud.call(&"spot", what)
	for w: Variant in [hud.get(&"bank"), hud.bag]:           # the bank's own Close, else the bags'
		if w != null and w.has_method(&"spot"):
			var r: Rect2 = w.call(&"spot", what)
			if r.has_area():
				r.position += (w as Control).position        # a window slides down to make room for a talk
				return r
	return Rect2()


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	for i in range(RINGS, 0, -1):
		draw_rect(r.grow(i * STEP + STEP / 2.0), Color(UiTheme.COPPER, 0.5 * (1.0 - float(i) / (RINGS + 1))), false, STEP)
	draw_rect(r.grow(STEP / 2.0), UiTheme.FRESH, false, STEP + 1.0)


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me:
		return
	if kind == &"close_window":
		if d.window == &"bags":
			hud.bag.close()
		return
	if kind != &"tut_gift":
		return
	if d.what in [&"ring", &"orbs", &"bag_mark"]:
		hud.bag.mark_new()
	var orb := UiTheme.rarity_color(&"orb")
	match d.what:
		&"stone":
			hud.banner.show_words("Seeing Stone", "The wizard can reach you now", orb)
			hud.call(&"_say", "The wizard gives you a Seeing Stone. It sits at the start of your quest line, under your health.")
		&"ring":
			hud.banner.show_words(UiTheme.item_name(d.id), "A ring from the wizard, in your bags", UiTheme.rarity_color(&"common"))
		&"ring_worn":
			hud.call(&"_say", "You put on the +2 %s." % UiTheme.item_name(d.id))
		&"orbs":
			if not hud.bag.is_open():
				hud.banner.show_words("2 Enchant Orbs", "In your bags", orb)
