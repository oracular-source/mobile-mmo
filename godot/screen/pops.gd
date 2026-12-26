extends Control
## Floating numbers and words over heads (damage, misses, heals, "Stunned", "Level 4!"), a listener on GameState.events.
## A monster's hit shows when its bite picture lands (the smear beat after the damage tick), not on the tick itself.
## Screen space: placed through the camera each frame, so text stays crisp at any zoom.

const RISE := 14.0                # game px a number floats up
const LIFE := 1.0

var state: GameState
var actors: Node
var me := -1
var ui := 1.0                     # HUD scale (hud.gd)
var wait_for := Callable()        # (event, data) -> seconds until what he sent arrives, -1 = nothing flies (FxHome.number_wait)
var _wait: Array = []             # [show at (game time), id, text, colour, size]
var _live: Array = []             # [Label, world feet, height, age, id]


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
				_add(_lands(kind, d), d.mob, str(int(round(d.dmg))) + ("!" if d.crit else ""), Color("#ffe066") if d.crit else Color.WHITE, 30 if d.crit else 24)
		&"hurt":
			if d.player == me:
				var v: ActorView = actors.view(d.mob)
				var late: float = float(v.pics.bite_t.smear) if v and v.pics else 0.0
				_add(late, me, str(int(round(d.dmg))), Color("#ff6b5b"), 24)
		&"miss":
			if d.player == me:
				_add(maxf(0.0, _flies(kind, d)), d.mob, "miss", Color("#b8b8b8"), 20)
		&"healed":
			if d.player == me or d.get("by", -1) == me:      # a friend you heal shows it too
				_add(maxf(0.0, _flies(kind, d)) if d.player == me else 0.0, d.player, "+%d" % int(round(d.amount)), Color("#7ee081"), 24)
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


func _add(delay: float, id: int, text: String, col: Color, size: int) -> void:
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
		var at: Vector2 = ct * (p[1] + Vector2(0, -p[2] - 4.0 - RISE * p[3]))
		l.position = at - l.size * 0.5
		l.modulate.a = clampf(1.6 - p[3] * 1.6, 0.0, 1.0)
		if p[3] > LIFE:
			l.queue_free()
			_live.erase(p)


func _spawn(id: int, text: String, col: Color, size: int) -> void:
	var v: ActorView = actors.view(id)
	if v:
		_show(id, v.feet(), v.height(), text, col, size)


func _show(id: int, feet: Vector2, high: float, text: String, col: Color, size: int) -> void:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", int(size * ui))
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", int(6 * ui))
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(l)
	# Words over the same head close together stack upward instead of on top of each other.
	var lift := 0.0
	for q in _live:
		if q[4] == id and q[3] < 0.5:
			lift += 9.0
	_live.append([l, feet - Vector2(0, lift), high, 0.0, id])
