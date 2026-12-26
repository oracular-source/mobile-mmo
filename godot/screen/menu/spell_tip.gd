class_name SpellTip
extends Control
## PC: what the spell under the mouse does (js/pc.js spellTipShow), over its button on the bar or beside the Menu for one in the
## Spells list. The same words and numbers as its Details card (SpellInfo), cut to what you'd check mid-fight; Shift shows all.
## A short wait first, so sweeping the mouse across the bar doesn't flash cards.

const W := 525.0                         # css #stip: 280 wide
const PAD := 18.0
const WAIT_S := 0.18
const GAP := 15.0
const MORE := ["Stacking", "Crit", "Crit heal", "Power"]      # rows kept for Shift

var state: GameState
var hud: Control
var _id := &""
var _at := Rect2()                       # what it belongs to, page px
var _beside := false                     # beside that instead of over it
var _t := 0.0
var _shown := []


func setup(s: GameState, h: Control) -> void:
	state = s
	hud = h
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func hide_now() -> void:
	visible = false
	_id = &""
	_shown = []


func _process(delta: float) -> void:
	if not Pc.on:
		if visible:
			hide_now()
		return
	var was := _id
	_find()
	if _id == &"" or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		_t = 0.0
		visible = false
		_shown = []
		return
	if _id != was and not visible:
		_t = 0.0
	_t += delta
	if _t < WAIT_S:
		return
	var p := state.player(hud.me)
	var now := [_id, _at, Input.is_key_pressed(KEY_SHIFT), p.lvl, p.worn.hash()]
	if now != _shown:
		_shown = now
		_write(p, p.ability(_id), now[2])
	visible = true


## The spell under the mouse and where it stands.
func _find() -> void:
	_id = &""
	var c := get_viewport().gui_get_hovered_control()
	if c == null or hud.start.visible:
		return
	if c == hud.bar and not hud.bar.arranging:
		var b: BarButton = hud.bar._under(hud.bar.get_local_mouse_position())
		if b and b.what == &"slot" and b.ab:
			_id = b.ab.id
			_at = b.box
			_beside = false
		return
	var chip := (c if c is SpellChip else c.get_parent()) as SpellChip
	if chip and not hud.menu.card.is_open():
		_id = chip.ability.id
		_at = Rect2(hud.menu._panel.position.x, (hud.get_global_transform().affine_inverse() * chip.global_position).y, 0, 0)
		_beside = true


func _write(p: PlayerModel, a: AbilityDef, all: bool) -> void:
	for c in get_children():
		remove_child(c)
		c.queue_free()
	if a == null:
		return
	var i := SpellInfo.new(state, p, a, maxi(p.lvl, a.level))
	var name_l := UiTheme.label(self, 26, Color.WHITE)
	name_l.text = a.display_name
	name_l.position = Vector2(PAD + 62.0, 12)
	var side := Loadout.fork_name(p, a.id)
	var tag := UiTheme.label(self, 23, UiTheme.DIM)
	tag.text = a.tag + (" · " + side if side != "" else "")
	tag.position = Vector2(PAD + 62.0, 44)
	var what := UiTheme.label(self, 23, UiTheme.INK, true)
	what.text = SpellCard._plain(i.what)
	var inner := W - PAD * 2.0
	var y := UiTheme.stack([what] as Array[Label], Vector2(PAD, 86), inner, 0.0) + 8.0
	var rows := i.rows if all else i.rows.filter(func(r: Array) -> bool: return not r[0] in MORE).map(func(r: Array) -> Array: return [r[0], _brief(r[1])])
	y = _part(UiRows.new(SpellCard._plain_rows(rows)), y, inner)
	if all:
		y = _part(UiRows.points((i.rules + i.common).map(SpellCard._plain), Color("#d6d6d6")), y + 8.0, inner)
	else:
		var more := UiTheme.label(self, 21, UiTheme.DIM)
		more.text = "Shift: more"
		more.position = Vector2(PAD, y + 8.0)
		y += 38.0
	size = Vector2(W, y + PAD - 4.0)
	var page: Vector2 = hud.size
	var at := Vector2(_at.position.x - GAP - W, _at.position.y) if _beside else Vector2(_at.get_center().x - W / 2.0, _at.position.y - GAP - size.y)
	position = at.clamp(Vector2(8, 8), (page - size - Vector2(8, 8)).max(Vector2(8, 8))).round()
	queue_redraw()


func _part(r: UiRows, y: float, inner: float) -> float:
	r.position = Vector2(PAD, y)
	add_child(r)
	r.fit(inner)
	return y + r.size.y


## Without the asides in brackets, as you'd read it mid-fight.
static func _brief(t: String) -> String:
	var cut := RegEx.create_from_string(" \\([^)]*\\)|, ≈[^,]* with crits| mana$")
	return cut.sub(t, "", true)


func _draw() -> void:
	UiTheme.draw_panel(self)
	var p := state.player(hud.me)
	var a := p.ability(_shown[0]) if p and not _shown.is_empty() else null
	if a:
		SpellChip.spell_pic(self, a, Vector2(PAD + 24.0, 44), 48.0)
