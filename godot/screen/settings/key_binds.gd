class_name KeyBinds
extends RefCounted
## Which key casts each slot and picks each pet, on a computer (js/state.js spellKeys, petKeys; js/ui.js bindSpellKey). A key is
## where it sits on the keyboard, with Shift or Alt held or not; the settings keep a list of {key, shift, alt}, {} = none.
##   KeyBinds.hit(settings, KeyBinds.SPELLS, event) -> the slot 0-7 this press casts, -1 = none
##   KeyBinds.label(settings, KeyBinds.SPELLS, 3) -> "4"

const SPELLS := &"spellKeys"
const PETS := &"petKeys"                  # pets 1 to 5, the sixth is all of them
const COUNT := {SPELLS: 8, PETS: 6}
## Keys that already do something; Shift doesn't free them.
const TAKEN := {KEY_W: "walking", KEY_A: "walking", KEY_S: "walking", KEY_D: "walking", KEY_UP: "walking", KEY_DOWN: "walking",
	KEY_LEFT: "walking", KEY_RIGHT: "walking", KEY_TAB: "targeting", KEY_ESCAPE: "closing windows", KEY_C: "your character window", KEY_M: "the map",
	KEY_Z: "sitting", KEY_X: "your horse", KEY_F5: "the browser", KEY_F11: "the browser", KEY_F12: "the browser"}
const ALONE: Array[int] = [KEY_SHIFT, KEY_CTRL, KEY_ALT, KEY_META, KEY_CAPSLOCK, KEY_NUMLOCK]     # wait for the real key


static func default_of(which: StringName, i: int) -> Dictionary:
	return {"key": KEY_1 + i, "shift": which == PETS, "alt": false}


static func list(g: GameSettings, which: StringName) -> Array:
	var saved: Array = g.at(which)
	if saved.size() == COUNT[which]:
		return saved
	var out := []
	for i: int in COUNT[which]:
		out.append(default_of(which, i))
	return out


static func same(a: Dictionary, b: Dictionary) -> bool:
	return not a.is_empty() and not b.is_empty() and int(a.key) == int(b.key) and bool(a.shift) == bool(b.shift) and bool(a.alt) == bool(b.alt)


## The number pad counts as the top row.
static func of(e: InputEventKey) -> Dictionary:
	var k: int = e.physical_keycode if e.physical_keycode != KEY_NONE else e.keycode
	if k >= KEY_KP_0 and k <= KEY_KP_9:
		k = k - KEY_KP_0 + KEY_0
	return {"key": k, "shift": e.shift_pressed, "alt": e.alt_pressed}


static func hit(g: GameSettings, which: StringName, e: InputEventKey) -> int:
	if e.ctrl_pressed or e.meta_pressed:      # the browser's own
		return -1
	var b := of(e)
	var all := list(g, which)
	for i in all.size():
		if same(all[i], b):
			return i
	return -1


static func label(g: GameSettings, which: StringName, i: int) -> String:
	return words(list(g, which)[i])


static func words(b: Dictionary) -> String:
	if b.is_empty():
		return ""
	return ("Alt+" if b.alt else "") + ("Shift+" if b.shift else "") + OS.get_keycode_string(int(b.key))


static func row_name(which: StringName, i: int) -> String:
	return "slot %d" % (i + 1) if which == SPELLS else "all pets" if i == 5 else "pet %d" % (i + 1)


## Gives a row a new key. Spells and pets share one pool: whoever had it gets this row's old one. Returns what to say.
static func bind(g: GameSettings, which: StringName, i: int, b: Dictionary) -> String:
	var lists := {SPELLS: list(g, SPELLS).duplicate(true), PETS: list(g, PETS).duplicate(true)}
	var old: Dictionary = lists[which][i]
	var swapped := ""
	for w: StringName in lists:
		for j: int in lists[w].size():
			if swapped == "" and not (w == which and j == i) and same(lists[w][j], b):
				lists[w][j] = old
				swapped = ", %s is now %s" % [row_name(w, j), words(old)]
	lists[which][i] = b
	for w: StringName in lists:
		g.put(w, lists[w])
	var said := "%s%s is now %s%s." % ["Swapped: " if swapped != "" else "", row_name(which, i), words(b), swapped]
	return said.left(1).to_upper() + said.substr(1)


## Back to 1 - 8 (or Shift+1 - 6); a key of the other list that stood on one of those goes back to its own too.
static func reset(g: GameSettings, which: StringName) -> void:
	var other := PETS if which == SPELLS else SPELLS
	var theirs := list(g, other).duplicate(true)
	for j in theirs.size():
		for i: int in COUNT[which]:
			if same(theirs[j], default_of(which, i)):
				theirs[j] = default_of(other, j)
	for j in theirs.size():                    # that place may be taken by another of theirs: then none
		for k in j:
			if same(theirs[j], theirs[k]):
				theirs[j] = {}
	g.put(other, theirs)
	g.put(which, [])
