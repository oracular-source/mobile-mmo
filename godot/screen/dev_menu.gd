class_name DevMenu
extends Control
## The test buttons, folded behind one small "Dev" button at the right, under the minimap: the FPS report, a level up, a trip, a
## death, a fresh start. They ask the rules through the same door as every tap (Intent.dev), so nothing is faked here.

const ITEMS := [["report", "Copy FPS report"], ["class", "Class"], ["level", "+1 level"], ["gear", "Give me gear"], ["purples", "Give me dungeon loot"], ["horse", "Horse"], ["bosses", "Bosses"], ["quest", "Finish quest step"], ["tour", "Wizard's tour"], ["trip", "Tunnel / crossroads"], ["die", "Die here"], ["over", "Start over"]]
const SIZE := Vector2(250, 54)
const BTN := Vector2(66, 46)
const TOP := Vector2(720 - Minimap.RIGHT - BTN.x, Minimap.AT_Y + Minimap.SIZE.y + 24.0)   # under the minimap and the build id

var hud: Control
var _toggle: Button
var _list: Array[Button] = []
var _sure := false                # "Start over" was pressed once


## On a PC: in the column left of the minimap, under Menu and Mount.
static func pc_place(page: Vector2) -> Vector2:
	return Vector2(page.x - Pc.MENU_X, 168.0) - Vector2(TOP.x + BTN.x, TOP.y)


func setup(h: Control) -> void:
	hud = h
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_toggle = _button("Dev", TOP, BTN)
	_toggle.modulate.a = 0.7
	_toggle.pressed.connect(func() -> void: _open(not _list[0].visible))
	for i in ITEMS.size():
		var b := _button(ITEMS[i][1], TOP + Vector2(BTN.x - SIZE.x, 52 + i * (SIZE.y + 6)), SIZE)
		b.pressed.connect(_press.bind(String(ITEMS[i][0]), b))
		_list.append(b)
	_open(false)


func _button(text: String, at: Vector2, sz: Vector2) -> Button:
	var b := Button.new()
	b.text = text
	b.position = at
	b.size = sz
	b.focus_mode = Control.FOCUS_NONE            # or the space bar and arrows would press it on a PC
	b.add_theme_font_size_override("font_size", 20)
	add_child(b)
	return b


func _open(on: bool) -> void:
	_sure = false
	for i in _list.size():
		_list[i].visible = on
		_list[i].text = ITEMS[i][1]


func covers(p: Vector2) -> bool:
	for b: Button in [_toggle] + _list:
		if b.visible and Rect2(b.position, b.size).has_point(p):
			return true
	return false


func _press(what: String, b: Button) -> void:
	match what:
		"report":
			if hud.perf:
				DisplayServer.clipboard_set(hud.perf.text())
				b.text = "Copied! Paste it in chat"
		"level", "die", "gear", "purples", "quest", "tour", "horse":
			hud.dev_pressed.emit(what)
			if what in ["die", "tour"]:
				_open(false)
		"class":
			_open(false)
			hud.open_start()
		"bosses":
			_open(false)
			hud.bosses.open()
		"trip":
			hud.dev_pressed.emit("goto:crossroads" if hud.state.map.id == "rat_tunnel" else "goto:rat_tunnel")
			_open(false)
		"over":
			if _sure:
				hud.start_over.emit()
			else:
				_sure = true
				b.text = "Sure? Tap again"
