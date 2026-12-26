class_name DeathPanel
extends Control
## "You have died": who killed you, what it cost (the web game's words, combat.js soulDrop) and the one big Respawn
## button. It shows on the died event, and also from the state at setup, so a player who loads in dead still gets it.
## It waits for his fall to finish and sits above him, so you see him go down (owner, Dec 20).

signal respawn_pressed

const PANEL_W := 412.0                   # css #deathUI: 220 wide
const SIDE := 20.0
const FALL_S := 1.6                      # his fall, then a moment lying there, before the panel covers anything
const CLEAR := 110.0                     # page px kept clear above the middle of the screen, where he lies
const TIP := "You lost your soul. Go back to where you fell to reclaim it."

var state: GameState
var me := -1
var _panel: Control
var _killer: Label
var _soul: Label
var _tip: Label
var _button: UiTheme.TouchButton
var _title: Label
var _warming := false
var _waiting := false


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel = Control.new()
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.visible = false
	_panel.draw.connect(func() -> void: UiTheme.draw_panel(_panel))
	add_child(_panel)
	_title = _line(UiTheme.TITLE, UiTheme.DEATH)
	_title.text = "You have died"
	_killer = _line(UiTheme.BODY, UiTheme.INK)
	_soul = _line(UiTheme.BODY, UiTheme.INK)
	_tip = _line(UiTheme.BODY, UiTheme.SOUL)
	_button = UiTheme.TouchButton.new()
	_button.main = true
	_button.text = "Respawn"
	_button.font_size = 24
	_button.size = Vector2(PANEL_W - SIDE * 2, 82)
	_button.pressed.connect(func() -> void: respawn_pressed.emit())
	_panel.add_child(_button)
	s.events.listen(_on_event)
	var p := s.player(me)
	if p and p.dead:
		var d: Variant = p.get(&"death")
		show_death(d if d is Dictionary else {})


func layout(page_size: Vector2) -> void:
	size = page_size
	# Under the bars, over his head: he lies in the middle of the screen.
	_panel.position = Vector2(roundf((page_size.x - PANEL_W) / 2.0), maxf(190.0, roundf(page_size.y / 2.0 - CLEAR - _panel.size.y)))


func covers(page_pos: Vector2) -> bool:
	return _panel != null and _panel.visible and not _warming and Rect2(_panel.position, _panel.size).has_point(page_pos)


## Draws the whole panel once, nearly invisible, so the first death doesn't stop the game while the phone gets its
## letters ready. Call after layout(), behind the loading veil.
func warm() -> void:
	if _panel.visible:
		return
	_warming = true
	UiTheme.ghost(self, true)
	_killer.text = UiTheme.LETTERS
	_soul.text = soul_line({"soul_xp": 1234567890, "souls": 2}, 5)
	_tip.text = TIP
	_fit()
	_panel.visible = true
	for i in UiTheme.WARM_FRAMES:
		await get_tree().process_frame
	if _warming:                             # a real death in the meantime has already taken over
		_end_warm()


func _end_warm() -> void:
	_warming = false
	_panel.visible = false
	UiTheme.ghost(self, false)


## Fills the panel from a died event's data (or PlayerModel.death, the same thing).
## Another character took over (class switch): not this one's death any more.
func hide_panel() -> void:
	_panel.visible = false


func show_death(d: Dictionary) -> void:
	_waiting = false
	if _warming:
		_end_warm()
	var by: String = d.get("by_name", "")
	_killer.text = "Slain by " + by if by != "" else ""
	_soul.text = soul_line(d, state.tuning.soul_free_lv + 1)
	_tip.text = TIP if d.get("first_soul", false) else ""
	_fit()
	_panel.visible = true


static func soul_line(d: Dictionary, first_costly_level: int) -> String:
	if d.is_empty():
		return ""
	if d.get("free", false):
		return "Free deaths until level %d: nothing lost." % first_costly_level
	var held: int = d.get("soul_xp", 0)
	if held <= 0:
		return "Nothing lost: no experience into this level yet."
	var souls: int = d.get("souls", 1)
	return "Your soul stays where you fell, holding %d XP. Touch it to get it back." % held + ("\nSouls waiting: %d." % souls if souls > 1 else "")


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me:
		return
	if kind == &"died":
		_waiting = true
		await get_tree().create_timer(FALL_S).timeout
		if _waiting:                         # not already up again (the Dev button, another way back)
			show_death(d)
	elif kind == &"respawned":
		_waiting = false
		if not _warming:
			_panel.visible = false


func _line(font_size: int, color: Color) -> Label:
	var l := UiTheme.label(_panel, font_size, color, true)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.size = Vector2(PANEL_W - SIDE * 2, 0)
	return l


## Stacks the lines that have something to say; the panel is as tall as they need. Runs once per death.
func _fit() -> void:
	var y := UiTheme.stack([_title, _killer, _soul, _tip], Vector2(SIDE, 15), PANEL_W - SIDE * 2, 6)
	_button.position = Vector2(SIDE, y + 10)
	_panel.size = Vector2(PANEL_W, y + 10 + _button.size.y + SIDE)
	_panel.queue_redraw()
	layout(size)
