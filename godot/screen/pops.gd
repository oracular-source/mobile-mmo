class_name Pops
extends Control
## Floating numbers and words over heads (damage, misses, heals, "Stunned", "Level 4!"), a listener on GameState.events.
## A monster's hit shows when its bite picture lands (the smear beat after the damage tick), not on the tick itself.
## Screen space: placed through the camera each frame, so text stays crisp at any zoom.

const RISE := 14.0                # game px a word floats up
const LIFE := 1.0
## HITNUM2 (his rule, Dec 19): a hit number says two things, one small signal each. SIZE: a crit is big. COLOUR: orange when your main
## attack's extra kicked in. So small white, big white, small orange, big orange; never a "!" or a word. What ticks by itself
## (poison, songs, thorns, your pet) is smaller, in its own colour. js/fx.js FLOAT: [page px, seconds, game px it rises, outline]
const LOOK := {&"big": [32, 1.6, 10.0, 9], &"hit": [21, 1.1, 16.0, 6], &"num": [20, 1.1, 14.0, 6], &"small": [16, 0.9, 10.0, 5]}
const EXTRA := Color("#ff9a3c")
const TICKS := {&"dot": Color("#9be37a"), &"song": Color("#ffd27a"), &"shield": Color("#d8b880")}
const PET := Color("#d8d2c0")
const GOOD := Color("#7dffa6")
const NUDGE: Array[Vector2] = [Vector2(0, 0), Vector2(16, -4), Vector2(-16, -4), Vector2(8, -12), Vector2(-8, -12), Vector2(24, -10), Vector2(-24, -10),
	Vector2(0, -20)]                 # spots round the first number, so quick hits don't cover each other (js/fx.js)

var state: GameState
var actors: Node
var me := -1
var ui := 1.0                     # HUD scale (hud.gd)
var wait_for := Callable()        # (event, data) -> seconds until what he sent arrives, -1 = nothing flies (FxHome.number_wait)
var _wait: Array = []             # [show at (game time), id, text, colour, size or LOOK]
var _live: Array = []             # [Label, world feet, height, age, id, LOOK or &""]


func setup(s: GameState, a: Node, player_id: int) -> void:
	state = s
	actors = a
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	s.events.listen(_on_event)


## A new area: words still floating belong to the old one.
func clear() -> void:
	for p in _live:
		p[0].queue_free()
	_live.clear()
	_wait.clear()


func _on_event(kind: StringName, d: Dictionary) -> void:
	match kind:
		&"hit":
			if d.player == me:
				_hit(d)
		&"hurt":
			if d.player == me:
				var v: ActorView = actors.view(d.mob)
				var late: float = float(v.pics.bite_t.smear) if v and v.pics else 0.0
				_add(late, me, str(int(round(d.dmg))), Color("#ff5a5a"), &"num")
		&"miss":
			if d.player == me:
				_add(maxf(0.0, _flies(kind, d)), d.mob, "miss", Color("#b8b8b8"), 20)
		&"healed":
			if d.player == me or d.get("by", -1) == me:      # a friend you heal shows it too
				_add(maxf(0.0, _flies(kind, d)) if d.player == me else 0.0, d.player, "+%d" % int(round(d.amount)), UiTheme.rarity_color(&"purple") if d.get("trick", false) else GOOD, &"big" if d.get("crit", false) else &"num")
		&"trick":                                    # a purple that gives mana back
			if d.player == me and d.has("mana"):
				_add(0.0, me, "+%d mana" % d.mana, UiTheme.rarity_color(&"purple"), &"num")
		&"guarded":                                  # the Paladin's three Strikes softened this one
			if d.player == me:
				_add(0.0, me, "GUARD", Color("#f2e6b0"), 16)
		&"calls_adds":
			_add(0.0, d.mob, d.get("shout", "SQUEAL!"), Color("#ffb37a"), 30)
		&"shouts":
			_add(0.0, d.mob, "TO ME!", Color("#ffb37a"), 30)
		&"rises":
			_add(0.0, d.mob, "rises", Color("#9fd8c0"), 20)
		&"chants":
			_add(0.0, d.mob, "chants", Color("#e0c3ff"), 20)
		&"blinks":
			_add(0.0, d.mob, "blinks", Color("#ffd27a"), 20)
		&"mob_healed":
			_add(0.0, d.mob, "+%d" % int(d.amount), Color("#9be37a"), 24)
		&"charge_hits":
			_add(0.0, d.mob, "CHARGE!", Color("#ffb37a"), 24)
		&"summoned":
			_add(0.0, d.mob, state.mob(d.mob).def.display_name, Color("#ff9de2"), 30)
		&"flees":
			_add(0.0, d.mob, "flees!", Color("#ffb37a"), 20)
		&"dismounted":
			if d.player == me and d.why == &"hit":
				_add(0.0, me, "Knocked off!", Color("#ffb37a"), 24)
		&"stunned":
			_add(0.0, d.mob, "Stunned", Color("#9fb4ee"), 20)
		&"dusted":
			if d.player == me:
				_add(0.0, me, "+%d dust" % d.dust, UiTheme.rarity_color(&"orb"), 20)
		&"fork_refused":
			if d.player == me and d.why == &"no_fire":
				_add(0.0, me, "Swap at a campfire", Color("#ffb347"), 20)
		&"quest_turned_in":
			if d.player == me and int(d.xp) > 0:
				_add(0.0, me, "+%d XP" % d.xp, Color("#c9a227"), 30)
		&"level_up":
			if d.player == me:
				_add(0.0, me, "Level %d!" % d.lv, Color("#ffd35a"), 34)


func _hit(d: Dictionary) -> void:
	var col: Color = EXTRA if d.get("bonus", false) else PET if d.get("pet", -1) >= 0 else TICKS.get(d.kind, Color.WHITE)
	var look := &"hit"
	if d.get("pet", -1) >= 0:
		look = &"hit" if d.crit else &"small"
	elif d.crit:
		look = &"big"
	elif TICKS.has(d.kind):
		look = &"small"
	_add(_lands(&"hit", d), d.mob, str(int(round(d.dmg))), col, look)


## Your own number shows when the blow lands in the picture, not on the tap (FxHome knows when).
func _lands(kind: StringName, d: Dictionary) -> float:
	return maxf(0.0, _flies(kind, d))


func _flies(kind: StringName, d: Dictionary) -> float:
	return wait_for.call(kind, d) if wait_for.is_valid() else -1.0


## A word over someone's head right now, or over a spot on the ground picture (boss_words.gd).
func over(id: int, text: String, col: Color, size: int) -> void:
	_add(0.0, id, text, col, size)


func at(spot: Vector2, text: String, col: Color, size: int) -> void:
	_show(-1, spot, 6.0, text, col, size)


## size: a word's, in page px, or a number's LOOK.
func _add(delay: float, id: int, text: String, col: Color, size: Variant) -> void:
	_wait.append([state.time + delay, id, text, col, size])


func _process(delta: float) -> void:
	for w in _wait.duplicate():
		if state.time >= w[0]:
			_wait.erase(w)
			_spawn(w[1], w[2], w[3], w[4])
	var ct := get_viewport().get_canvas_transform()
	for p in _live.duplicate():
		p[3] += delta
		var l: Label = p[0]
		var life := LIFE
		var up: float = RISE * p[3]
		l.modulate.a = clampf(1.6 - p[3] * 1.6, 0.0, 1.0)
		if p[5] != &"":                              # a number: quick up, slower at the top, solid for two thirds, then gone
			life = LOOK[p[5]][1]
			var k := minf(1.0, p[3] / life)
			up = LOOK[p[5]][2] * (1.0 - (1.0 - k) * (1.0 - k))
			l.modulate.a = 1.0 if k < 0.65 else 1.0 - (k - 0.65) / 0.35
		var at: Vector2 = ct * (p[1] + Vector2(0, -p[2] - 4.0 - up))
		l.position = at - l.size * 0.5
		if p[3] > life:
			l.queue_free()
			_live.erase(p)


func _spawn(id: int, text: String, col: Color, size: Variant) -> void:
	var v: ActorView = actors.view(id)
	if v:
		_show(id, v.feet(), v.height(), text, col, size)


func _show(id: int, feet: Vector2, high: float, text: String, col: Color, size: Variant) -> void:
	var look: StringName = size if size is StringName else &""
	var l := label(text, col, size, ui)
	add_child(l)
	var off := Vector2.ZERO
	if look != &"" and look != &"big":
		var n := _live.filter(func(q: Array) -> bool: return q[4] == id and q[5] != &"" and q[5] != &"big" and q[3] < 0.6).size()
		off = NUDGE[n % NUDGE.size()]
	else:                                            # words and crits over the same head stack upward instead of on top of each other
		off.y = -14.0 if look == &"big" else 0.0
		for q in _live:
			if q[4] == id and (q[5] == &"" or q[5] == &"big") and q[3] < 0.5:
				off.y -= 9.0
	_live.append([l, feet + off, high, 0.0, id, look])


## The text itself (warmup.gd shows one of each). A crit is heavier, not louder: a thicker outline, the figures fattened in their own colour.
static func label(text: String, col: Color, size: Variant, scale_ui: float) -> Label:
	var l := Label.new()
	l.text = text
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var look: Array = LOOK[size] if size is StringName else [size, 0, 0, 6]
	var ls := LabelSettings.new()
	ls.font_size = int(look[0] * scale_ui)
	ls.font_color = col
	ls.outline_size = int(look[3] * scale_ui)
	ls.outline_color = Color.BLACK
	if size is StringName and size == &"big":
		ls.outline_size = maxi(2, int(2.0 * scale_ui))
		ls.outline_color = col
		ls.add_stacked_outline()
		ls.set_stacked_outline_size(0, int(look[3] * scale_ui))
		ls.set_stacked_outline_color(0, Color.BLACK)
	l.label_settings = ls
	return l
