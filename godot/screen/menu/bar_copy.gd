class_name BarCopy
extends Control
## The small copy of your eight buttons beside the spell list (js/ui.js renderBook #slots), in the places they have on screen,
## so a slot is always in view while you pick. Slots are tapped, or carried onto each other.

signal slot_tapped(i: int)
signal lifted(id: StringName, at: Vector2)
signal carried(at: Vector2)
signal dropped(at: Vector2)

const SLOT := Vector2(92, 77)
const STEP := Vector2(103, 88)
const WIDE := 195.0
const HIGH := 341.0

var _slots: Array[Slot] = []


func _init() -> void:
	size = Vector2(WIDE, HIGH)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i in 8:
		var q := Slot.new()
		@warning_ignore("integer_division")
		q.position = Vector2(i % 2, i / 2) * STEP
		q.size = SLOT
		q.tapped.connect(slot_tapped.emit.bind(i))
		q.lifted.connect(func(at: Vector2) -> void: lifted.emit(q.ability.id, at))
		q.carried.connect(carried.emit)
		q.dropped.connect(dropped.emit)
		add_child(q)
		_slots.append(q)


## selected: the spell picked in the list or here; while there is one, every slot asks for it.
func show_bar(p: PlayerModel, selected: StringName) -> void:
	for i in 8:
		var q := _slots[i]
		q.ability = p.ability(p.loadout[i]) if i < p.loadout.size() else null
		q.can_lift = q.ability != null
		q.picked = q.ability != null and q.ability.id == selected
		q.asks = selected != &""
		q.queue_redraw()


## Which slot is under a spot on the screen, -1 = none. Lights it up.
func over(at: Vector2) -> int:
	var hit := -1
	for i in 8:
		var q := _slots[i]
		var on := at.is_finite() and Rect2(Vector2.ZERO, q.size).has_point(q.get_global_transform().affine_inverse() * at)
		if on:
			hit = i
		if on != q.under:
			q.under = on
			q.queue_redraw()
	return hit


## A spell as it stands on a button: its picture over its short name. Also what hangs on the finger while you carry it.
static func draw_small(on: Control, a: AbilityDef) -> void:
	var font := on.get_theme_default_font()
	SpellChip.spell_pic(on, a, Vector2(on.size.x / 2.0, 26), 38.0)
	var x := maxf(2.0, (on.size.x - UiTheme.text_width(on, a.short_name, 19)) / 2.0)
	on.draw_string(font, Vector2(x, on.size.y - 16), a.short_name, HORIZONTAL_ALIGNMENT_LEFT, on.size.x - 4.0, 19, UiTheme.INK)


class Slot:
	extends DragTap
	var ability: AbilityDef
	var picked := false
	var asks := false
	var under := false

	func _draw() -> void:
		draw_style_box(UiTheme.box(Color("#2c2820") if under or picked else UiTheme.WELL,
			UiTheme.FRESH if under or picked else Color("#8a7a4a") if asks else UiTheme.IRON), Rect2(Vector2.ZERO, size))
		if ability:
			BarCopy.draw_small(self, ability)
