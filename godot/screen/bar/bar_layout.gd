class_name BarLayout
extends RefCounted
## Where every button under your thumbs stands (js/ui.js buildControls, sideBar, autoPill), in page px, for each size, hand and
## layout; on a PC one row along the bottom (js/pc.js pcLay). Numbers are the web game's css px; `U` turns them into page px. Only places: action_bar.gd draws and hears them.

const U := UiTheme.CSS
const GRID := {"S": [44, 38, 5, 10], "M": [54, 50, 6, 11], "L": [62, 56, 6, 12]}   # width, height, gap, letters
const BTN := {"S": 36, "M": 44, "L": 48}                                             # height of Back / Next
const SIDE := {"S": [42, 36], "M": [44, 44], "L": [50, 46]}                          # Sit and the pet buttons
const PAD := {"S": 136, "M": 160, "L": 188}
const MARGIN := 10.0                 # to the screen's side
const BASE := 120.0                  # the grid's bottom row and Sit stand this far up
const TARGET_GAP := 16.0             # so you don't hit a spell when you mean Next
const LOW := 10.0                    # sword and Menu, to the bottom edge
const LOW_H := 30.0
const MOUNT_H := 18.0
const PANEL := Vector2(196, 158)     # the sword's panel

var letters := 19                    # letter size on the buttons
var buttons: Array[BarButton] = []
var panel := Rect2()                 # where the sword's panel unfolds
var pad := Rect2()                   # the round pad's plate; empty = the grid
var _left := false
var _page := Vector2.ZERO


## pets: ids of the pets shown as portraits (two or more out, or a charmed one). map_foot: page y under the minimap.
func build(page: Vector2, settings: GameSettings, pets: Array[int], has_pet: bool, breaking: bool, horse: bool, map_foot: float) -> void:
	_page = page
	_left = settings.at(&"left")
	buttons.clear()
	var size: String = settings.at(&"gridSize")
	var g: Array = GRID.get(size, GRID.S)
	letters = roundi(g[3] * U)
	pad = Rect2()
	if Pc.on:
		_pc(pets, has_pet, breaking, horse)
		return
	if settings.at(&"scheme") == "pad":
		_round(PAD.get(settings.at(&"padSize"), PAD.M), BTN.get(size, BTN.S), map_foot, horse)
		_side(g, SIDE.get(size, SIDE.S), BASE + 168.0, pets, has_pet, breaking)
	else:
		_grid(g, BTN.get(size, BTN.S), horse)
		_side(g, SIDE.get(size, SIDE.S), -1.0, pets, has_pet, breaking)


## One row of eight in the bottom centre; the sword on its left, Sit and the pets' orders on its right, their pictures over those.
## Menu and Mount stand left of the minimap. No Back and Next: Tab does that.
func _pc(pets: Array[int], has_pet: bool, breaking: bool, horse: bool) -> void:
	const BW := 58.0
	const BH := 54.0
	const G := 5.0
	const UP := 10.0
	letters = 22
	var mid := _page.x / U / 2.0
	var y := _page.y / U - UP - BH
	var put := func(what: StringName, x: float, w: float, n := 0, row := 0, h := BH) -> void:
		_add(what, Rect2(roundf((mid + x) * U), roundf((y - row * (BH + G)) * U), roundf(w * U), roundf(h * U)), n)
	var half := (8.0 * BW + 7.0 * G) / 2.0
	for i in 8:
		put.call(&"slot", -half + i * (BW + G), BW, i)
	put.call(&"sword", -half - 2.0 * G - 50.0, 50.0)
	var x := half + 2.0 * G
	put.call(&"sit", x, 50.0)
	if has_pet:
		put.call(&"pet_attack", x + 50.0 + G, 56.0)
		put.call(&"pet_back", x + 111.0 + G, 64.0)
		var at := x
		if pets.size() > 1:
			put.call(&"pet_all", at, 40.0, 0, 1)
			at += 40.0 + G
		for id in pets:
			put.call(&"pet", at, 44.0, id, 1)
			at += 44.0 + G
		if breaking:
			put.call(&"pet_break", at, 50.0, 0, 1)
	_add(&"menu", Rect2(_page.x - Pc.MENU_X - 79.0, Pc.EDGE, 79.0, 68.0))
	if horse:
		_add(&"mount", Rect2(_page.x - Pc.MENU_X - 79.0, Pc.EDGE + 77.0, 79.0, 60.0))
	panel = Rect2(Vector2((mid - half - 2.0 * G - 50.0) * U, (y - 8.0 - PANEL.y) * U), PANEL * U)


## A box `off` css px from the edge your spell hand is on (other: from the opposite edge), `up` from the bottom.
func _at(off: float, up: float, w: float, h: float, other := false) -> Rect2:
	var x := off * U if _left != other else _page.x - (off + w) * U
	return Rect2(x, _page.y - (up + h) * U, w * U, h * U)


func _add(what: StringName, r: Rect2, n := 0, circle := false) -> void:
	buttons.append(BarButton.make(what, r, n, circle))


## Read like a page: slot 1 (the main attack) top left, then left to right, top to bottom.
func _grid(g: Array, tall: float, horse: bool) -> void:
	var w: float = g[0]
	var h: float = g[1]
	var gap: float = g[2]
	var cols := [MARGIN, MARGIN + w + gap] if _left else [MARGIN + w + gap, MARGIN]      # left column, right column
	for i in 8:
		@warning_ignore("integer_division")
		_add(&"slot", _at(cols[i % 2], BASE + (3 - i / 2) * (h + gap), w, h), i)
	var up := BASE + 4 * (h + gap) + TARGET_GAP
	_add(&"back", _at(cols[0], up, w, tall))
	_add(&"next", _at(cols[1], up, w, tall))
	_add(&"sword", _at(cols[0], LOW, w, LOW_H))
	_add(&"menu", _at(cols[1], LOW, w, LOW_H))
	if horse:
		_add(&"mount", _at(MARGIN, LOW + LOW_H + gap, 2 * w + gap, MOUNT_H))
	panel = _at(MARGIN, LOW + LOW_H + gap + MOUNT_H + 6.0, PANEL.x, PANEL.y)


## The round pad: slot 1 in the middle, five round it (clockwise from the top), two more over Sit; sword and Menu under the map.
func _round(p: float, tall: float, map_foot: float, horse: bool) -> void:
	pad = _at(12, 12, p, p)
	var mid := pad.get_center()
	var small := roundf(p * 0.27) * U
	var big := roundf(p * 0.34) * U
	_add(&"slot", Rect2(mid - Vector2(big, big) / 2.0, Vector2(big, big)), 0, true)
	var r := p * U / 2.0 - small / 2.0 - 3.0 * U
	for i in range(1, 6):
		var a := (i - 1) * TAU / 5.0
		_add(&"slot", Rect2(mid + Vector2(sin(a), -cos(a)) * r - Vector2(small, small) / 2.0, Vector2(small, small)), i, true)
	for i in [6, 7]:
		_add(&"slot", _at(8, BASE + (8 - i) * 56.0, 48, 48, true), i, true)
	_add(&"next", _at(16, p + 20.0, 66, 34))
	var foot := map_foot + 6.0 * U
	var half := Vector2(55, tall) * U
	var x := _page.x - 122.0 * U
	_add(&"sword", Rect2(Vector2(x, foot), half))
	_add(&"menu", Rect2(Vector2(x + 61.0 * U, foot), half))
	foot += half.y + 6.0 * U
	if horse:
		_add(&"mount", Rect2(x, foot, 116.0 * U, tall * U / 2.0))
		foot += tall * U / 2.0 + 6.0 * U
	panel = Rect2(Vector2(_page.x - (6.0 + PANEL.x) * U, foot), PANEL * U)


## The other side: Sit, over it the pet's orders, over those All and a picture of each pet.
func _side(g: Array, s: Array, pets_up: float, pets: Array[int], has_pet: bool, breaking: bool) -> void:
	var w: float = s[0]
	var h: float = s[1]
	var gap: float = g[2]
	_add(&"sit", _at(MARGIN, BASE, w, h, true))
	if not has_pet:
		return
	var up := pets_up if pets_up >= 0.0 else BASE + h + gap + TARGET_GAP
	_add(&"pet_back", _at(MARGIN, up, w, h, true))
	_add(&"pet_attack", _at(MARGIN, up + h + gap, w, h, true))
	up += 2 * (h + gap) + gap
	if pets.size() > 1:
		_add(&"pet_all", _at(MARGIN, up, w, h, true))
		up += h + gap
	for id in pets:
		_add(&"pet", _at(MARGIN, up, w, w, true), id)
		up += w + gap
	if breaking:
		_add(&"pet_break", _at(MARGIN, up, w, h, true))
