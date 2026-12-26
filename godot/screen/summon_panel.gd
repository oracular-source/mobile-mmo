class_name SummonPanel
extends Control
## "Summon Old Gnawbone?": asked when you walk up to a named's spot with its key, or tap it while you stand there
## (js/world.js offerSummon). The game never stops for it: it sits under the bars at the top, clear of you and the pile
## (css #promptUI), and goes away when you say no, walk off, die or leave. Holds the words for summoning; hud.gd logs them.

signal summon_pressed

const PANEL_W := 525.0                   # css #promptUI: 280 wide
const SIDE := 19.0
const TOP := Minimap.AT_Y + Minimap.SIZE.y + 6.0   # page px: under the minimap
const BUTTON_H := 82.0
const GAP := 11.0
const WALK_OFF := 32.0                   # map px from where it was asked (world.js:238 promptWatch: 2 tiles)

## js/world.js:304 SUMMON_TEXT, by the object on the map: `hint` with no key in your bags, `act` as you lay it down.
const TEXT := {
	&"throne": {"hint": "The throne sits empty. A crown shard from the crypt's skeletons could call its king back.",
		"act": "You set the crown shard on the throne. The bones in the dark begin to stir..."},
	&"straw_bed": {"hint": "A wallow of trampled straw and churned mud. A curled tusk from a thornback boar might call back whatever sleeps here.",
		"act": "You toss the curled tusk into the straw. Deep in the cave, something huge snorts and stamps..."},
	&"gnaw_pile": {"hint": "A heap of gnawed bones. A severed paw from the tunnel rats might draw out whatever made it.",
		"act": "You toss the severed paw onto the bones. Something huge scrabbles in the walls..."},
}

var state: GameState
var me := -1
var _panel: Control
var _title: Label
var _line: Label
var _yes: UiTheme.TouchButton
var _no: UiTheme.TouchButton
var _asked_at := Vector2.ZERO
var _warming := false


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel = Control.new()
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.visible = false
	_panel.draw.connect(func() -> void: UiTheme.draw_panel(_panel))
	add_child(_panel)
	_title = UiTheme.label(_panel, 24, UiTheme.INK, true)
	_line = UiTheme.label(_panel, UiTheme.BODY, UiTheme.INK, true)
	for l: Label in [_title, _line]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_yes = _button("Summon", true)
	_no = _button("Not now", false)
	_yes.pressed.connect(func() -> void:
		close()
		summon_pressed.emit())
	_no.pressed.connect(close)
	s.events.listen(_on_event)


func layout(page_size: Vector2) -> void:
	size = page_size
	_panel.position = Vector2(roundf((page_size.x - PANEL_W) / 2.0), Pc.NOTE_Y + 220.0 if Pc.on else TOP)


func covers(page_pos: Vector2) -> bool:
	return is_open() and Rect2(_panel.position, _panel.size).has_point(page_pos)


func is_open() -> bool:
	return _panel != null and _panel.visible and not _warming


func close() -> void:
	if not _warming:
		_panel.visible = false


## Draws it once, nearly invisible, so the first real one costs nothing (see DeathPanel.warm).
func warm() -> void:
	if _panel.visible:
		return
	_warming = true
	UiTheme.ghost(self, true)
	_title.text = UiTheme.LETTERS + "?"
	_line.text = UiTheme.LETTERS
	_fit()
	_panel.visible = true
	for i in UiTheme.WARM_FRAMES:
		await get_tree().process_frame
	if _warming:                             # a real question in the meantime has already taken over
		_end_warm()


func _end_warm() -> void:
	_warming = false
	_panel.visible = false
	UiTheme.ghost(self, false)


func _ask(d: Dictionary) -> void:
	if _warming:
		_end_warm()
	_title.text = "Summon %s?" % state.monster_def(d.type).display_name
	_line.text = "Uses one %s (you have %d). It comes out fighting." % [UiTheme.item_name(d.key), d.have]
	_asked_at = state.player(me).pos()
	_fit()
	_panel.visible = true


## What the log says when you come to a spot and there is nothing to ask ("" = the panel asks).
static func spot_line(s: GameState, d: Dictionary) -> String:
	var who := s.monster_def(d.type).display_name
	if d.up:
		return who + " is already here."
	if d.have > 0:
		return ""
	return TEXT.get(d.object, {}).get("hint", "You need a %s to summon %s." % [UiTheme.item_name(d.key).to_lower(), who])


static func act_line(d: Dictionary) -> String:
	return TEXT.get(d.object, {}).get("act", "You use the %s." % UiTheme.item_name(d.key))


func _process(_delta: float) -> void:
	if is_open() and state.player(me).pos().distance_to(_asked_at) > WALK_OFF:
		close()


func _on_event(kind: StringName, d: Dictionary) -> void:
	if kind == &"summoned":                  # anyone's key: he's out, so there is nothing left to ask
		close()
	if d.get("player", -1) != me:
		return
	if kind == &"summon_spot":
		if d.have > 0 and not d.up:
			_ask(d)
		else:
			close()
	elif kind == &"died" or kind == &"area_changed":
		close()


func _button(text: String, main: bool) -> UiTheme.TouchButton:
	var b := UiTheme.TouchButton.new()
	b.main = main
	b.text = text
	b.font_size = 26
	b.size = Vector2((PANEL_W - SIDE * 2 - GAP) / 2.0, BUTTON_H)
	_panel.add_child(b)
	return b


func _fit() -> void:
	var y := UiTheme.stack([_title, _line], Vector2(SIDE, 14), PANEL_W - SIDE * 2, 4) + 10
	_yes.position = Vector2(SIDE, y)
	_no.position = Vector2(SIDE + _yes.size.x + GAP, y)
	_panel.size = Vector2(PANEL_W, y + BUTTON_H + SIDE)
	_panel.queue_redraw()
