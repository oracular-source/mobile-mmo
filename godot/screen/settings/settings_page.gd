class_name SettingsPage
extends RefCounted
## The Settings page of the Menu (js/ui.js renderSettings): the web game's rows in its order and words, the everyday ones first and
## the rest behind "More settings". Rows that only matter for one choice show only with that choice. What a value does is in
## settings_work.gd (and with whoever owns that part of the screen).
## On a PC the rows about thumbs (hand, button size, spell pad) make way for UI size.
## Left out, as nothing in Godot backs them: Detail, Copy crash report, Other players' volume and Teammate jump
## (playing together), the Developer tools switch.

const ON_OFF := [[true, "On"], [false, "Off"]]
const SIZES := [["S", "Small"], ["M", "Medium"], ["L", "Large"]]
const NEXT := {"off": "Nothing is selected for you.",
	"pick": "Selects the nearest monster already fighting you or your group, but doesn't attack it (Auto waits until you tap it or cast). Good for group dungeons.",
	"hit": "Selects the nearest monster already fighting you or your group and attacks it."}
const KEYS := [["W A S D / arrows", "walk"], ["Spell keys", "cast the spell in that slot (1 - 8 unless changed below)"],
	["Pet keys", "pick a pet, press again to send it (Shift+1 - 5, all of them Shift+6 unless changed below)"],
	["Click", "target an enemy, talk, use (like a tap)"], ["Click and drag", "steer (Movement: Joystick or Hold)"],
	["Mouse wheel", "zoom in and out"], ["Tab / Shift+Tab", "next / previous target"], ["C or B", "character and bags"], ["M", "map"], ["X", "call your horse, or send it off"], ["Z", "sit / stand"],
	["Esc", "close a window, or drop your target"],
	["Mouse over a spell or item", "what it does (hold Shift for all of it)"], ["Right-click or double-click gear", "wear it, take it off, or sell it at a shop"], ["Drag gear", "onto its slot to wear it, onto your bags to take it off"]]
const LABEL := 26


## A row of the keys' lists: what it is for on the left, its key on the right.
class KeyRow:
	extends UiTheme.TouchButton

	var key := ""

	func _draw() -> void:
		draw_style_box(UiTheme.box(UiTheme.BUTTON_DOWN if _down else UiTheme.WELL_FULL, UiTheme.FRESH if due else UiTheme.IRON_DIM), Rect2(Vector2.ZERO, size))
		var y := size.y / 2.0 + 8.0
		draw_string(get_theme_default_font(), Vector2(16, y), text, HORIZONTAL_ALIGNMENT_LEFT, size.x - 220.0, 24, UiTheme.INK)
		draw_string(get_theme_default_font(), Vector2(size.x - 196.0, y), key, HORIZONTAL_ALIGNMENT_RIGHT, 180.0, 24, UiTheme.FRESH if due else UiTheme.INK)


static func fill(window: UiWindow, pg: UiPage) -> void:
	var g := window.settings
	var w := g.work
	w.page_begins()
	_choice(window, pg, "Sound", &"sound", [[true, "On"], [false, "Mute"]])
	_volume(pg, g, "Master volume", &"allVol")
	_choice(window, pg, "Music (being tested)", &"music", ON_OFF)
	_zoom(pg, w)
	if Pc.on:
		_ui_size(pg, g)
	else:
		_choice(window, pg, "Hand", &"left", [[false, "Right"], [true, "Left"]])
		_choice(window, pg, "Button size", &"gridSize", SIZES)
	_choice(window, pg, "Auto (keep casting)", &"autoCast", ON_OFF)
	_choice(window, pg, "Enemy names", &"mobNames", ON_OFF)
	_group(pg, "Game")
	_two(pg, "Help", func() -> void:
		if window.has_method(&"go"):                 # the Menu's own Help page
			window.call(&"go", &"help"), "Change character", func() -> void:
		window.close()
		w.hud.open_start())
	var at := pg.y
	var fold := pg.button("More settings", func() -> void:
		w.more = not w.more
		window.stale())
	fold.font_size = LABEL
	fold.mark = &"open" if w.more else &"shut"
	fold.pressed.connect(func() -> void:
		if w.more:                                   # the new rows come up into view
			window.scroll.to.call_deferred(at))
	w.page_written(window, fold)
	if w.more:
		_more(window, pg, g, w)
	pg.done(false)


static func _more(window: UiWindow, pg: UiPage, g: GameSettings, w: SettingsWork) -> void:
	_group(pg, "Controls")
	if not Pc.on:
		_choice(window, pg, "Layout", &"scheme", [["grid", "Grid"], ["pad", "Spell pad"]], true)
	if g.at(&"scheme") == "pad" and not Pc.on:
		_choice(window, pg, "Pad size", &"padSize", SIZES)
		_choice(window, pg, "Flick distance", &"flick", [["short", "Short"], ["normal", "Normal"], ["long", "Long"]])
	_choice(window, pg, "Movement", &"move", [["tap", "Tap to walk"], ["joy", "Joystick"], ["hold", "Hold to walk"]], true)
	if g.at(&"move") == "joy":
		_choice(window, pg, "Drag stick", &"showJoy", [[false, "Hidden"], [true, "Visible"]])
	if window.state.player(window.me).horse.own:
		_choice(window, pg, "Auto-mount (out of fights)", &"autoMount", ON_OFF)
	_group(pg, "Combat")
	_choice(window, pg, "When my target dies", &"nextTgt", [["off", "Do nothing"], ["pick", "Select next"], ["hit", "Select + attack"]], true)
	pg.y -= 4.0
	pg.text(NEXT[g.at(&"nextTgt")], 23, UiTheme.DIM, 14.0)
	_choice(window, pg, "Auto on rooted mobs", &"autoRoot", [[true, "Hit them"], [false, "Wait"]])
	_choice(window, pg, "Mez", &"mezPick", [["target", "My target"], ["near", "Nearest add"]])
	_choice(window, pg, "Pick up", &"pickUp", [["all", "Everything"], ["nojunk", "No junk"], ["nowhite", "No junk or whites"]])
	_group(pg, "Sound")
	_volume(pg, g, "Music volume", &"musVol")
	_volume(pg, g, "Your sounds (hits, spells, loot)", &"sfxVol")
	_volume(pg, g, "Monster sounds", &"mobVol")
	_volume(pg, g, "Ambience (water, fire, critters)", &"ambVol")
	_volume(pg, g, "Town voices", &"talkVol")
	_group(pg, "Display")
	_choice(window, pg, "Minimap", &"minimap", ON_OFF)
	_choice(window, pg, "FPS counter", &"fps", ON_OFF)
	_choice(window, pg, "Map pins", &"pins", SIZES)
	_choice(window, pg, "Buffs and debuffs", &"fxRows", [[1, "One row"], [2, "Two rows"]])
	if w.pc:
		_keys(window, pg, g, w)
	_group(pg, "Problems")
	var copy: Array[UiTheme.TouchButton] = [null]
	copy[0] = pg.button("Copy FPS report", func() -> void:
		DisplayServer.clipboard_set(w.perf.text())
		copy[0].text = "Copied! Paste it in chat")
	copy[0].font_size = LABEL


static func _group(pg: UiPage, words: String) -> void:
	pg.y -= 8.0
	pg.head(words)
	pg.y -= 6.0
	pg.line()


## A few answers: beside its words when they are short, under them when they aren't (as the web decides it).
static func _choice(window: UiWindow, pg: UiPage, words: String, key: StringName, choices: Array, again := false) -> void:
	var g := window.settings
	var under := choices.size() > 2 or choices.any(func(c: Array) -> bool: return str(c[1]).length() > 8)
	pg.choice(words, choices, g.at(key), func(v: Variant) -> void:
		g.put(key, v)
		if again:                                    # other rows come or go with this one
			window.stale(), under)


static func _volume(pg: UiPage, g: GameSettings, words: String, key: StringName) -> void:
	var l := pg.text("%s %d%%" % [words, g.at(key)], LABEL, UiTheme.INK, 2.0)
	pg.slider(0, 100, 5, g.at(key), func(v: float) -> void:
		g.put(key, int(v))
		l.text = "%s %d%%" % [words, v], func(_v: float) -> void: g.work.sample(key))
	pg.y += 10.0


## How big everything on a PC's screen is. Counts when you let go: resizing under the mouse would pull the slider away from it.
static func _ui_size(pg: UiPage, g: GameSettings) -> void:
	var l := pg.text("UI size %d%%" % g.at(&"uiSize"), LABEL, UiTheme.INK, 2.0)
	pg.slider(70, 140, 5, g.at(&"uiSize"), func(v: float) -> void: l.text = "UI size %d%%" % v, func(v: float) -> void: g.put(&"uiSize", int(v)))
	pg.y += 10.0


## Far, Normal, Close and a slider with one notch per whole step (view_zoom.gd). The world glides behind the page as you slide.
static func _zoom(pg: UiPage, w: SettingsWork) -> void:
	var z := w.zoom
	var picks := [[z.normal(), "Normal"], [z.closest(), "Close"]]
	if z.farthest() < z.normal():
		picks.push_front([z.farthest(), "Far"])
	w.zoom_seg = pg.choice("Zoom (%s)" % ("or mouse wheel" if w.pc else "or pinch"), picks, z.want(), func(n: int) -> void: z.go(n), true)
	pg.y -= 6.0
	var row := Control.new()
	pg.add(row, UiSlider.H, 14.0)
	for i in 2:
		var l := UiTheme.label(row, UiTheme.BODY, UiTheme.DIM)
		l.text = ["Far", "Close"][i]
		l.position = Vector2(0.0 if i == 0 else pg.width - UiTheme.text_width(row, "Close", UiTheme.BODY), 18)
	w.zoom_bar = UiSlider.new(z.farthest(), z.closest(), 1)
	w.zoom_bar.set_value(z.want())
	w.zoom_bar.moved.connect(func(n: float) -> void: z.go(int(n)))
	row.add_child(w.zoom_bar)
	w.zoom_bar.position.x = 54
	w.zoom_bar.size = Vector2(pg.width - 54 - 74, UiSlider.H)


static func _two(pg: UiPage, a: String, press_a: Callable, b: String, press_b: Callable) -> void:
	var row := Control.new()
	pg.add(row, 82.0, 12.0)
	for i in 2:
		var t := UiTheme.TouchButton.new()
		t.text = [a, b][i]
		t.font_size = LABEL
		t.size = Vector2((pg.width - 15.0) / 2.0, 82.0)
		t.position.x = i * (t.size.x + 15.0)
		t.pressed.connect([press_a, press_b][i])
		row.add_child(t)


# ---------- A computer: its keys, and changing them ----------

static func _keys(window: UiWindow, pg: UiPage, g: GameSettings, w: SettingsWork) -> void:
	_group(pg, "Keyboard & mouse")
	for k: Array in KEYS:
		var l := UiTheme.label(pg.scroll.content, UiTheme.BODY, UiTheme.INK)
		l.text = k[0]
		l.position = Vector2(0, pg.y)
		var r := UiTheme.label(pg.scroll.content, UiTheme.BODY, UiTheme.DIM, true)
		r.text = k[1]
		pg.y = UiTheme.stack([r] as Array[Label], Vector2(250, pg.y), pg.width - 250.0, 0.0) + 4.0
	pg.text("Want to click the ground to walk? Set Movement to Tap to walk.", 23)
	var p := window.state.player(window.me)
	for which: StringName in [KeyBinds.SPELLS, KeyBinds.PETS]:
		var spells := which == KeyBinds.SPELLS
		pg.text("Spell keys" if spells else "Pet keys", 24, UiTheme.INK)
		for i: int in KeyBinds.COUNT[which]:
			var row := KeyRow.new()
			if spells:
				var a := p.ability(p.loadout[i]) if i < p.loadout.size() else null
				row.text = "%d. %s" % [i + 1, a.display_name if a else "empty"]
			else:
				row.text = "All pets" if i == 5 else "Pet %d" % (i + 1)
			row.due = w.waits(which, i)
			row.key = "Press a key..." if row.due else KeyBinds.label(g, which, i)
			row.pressed.connect(func() -> void:
				w.wait_for(which, i)
				window.stale())
			pg.add(row, 64.0, 6.0)
		if spells:
			pg.text(w.note if w.note != "" else "Click a spell, then press any key. Hold Shift for a Shift combo (Shift+Q is not Q).", 23)
		else:
			pg.text("With two or more pets out: press once to pick that pet (or all), again to send it at your target.", 23)
		pg.button("Reset to 1 - 8" if spells else "Reset to Shift+1 - Shift+6", func() -> void:
			KeyBinds.reset(g, which)
			w.note = "Spell keys are back to 1 - 8." if spells else "Pet keys are back to Shift+1 - Shift+6."
			window.stale(), false, 70.0)
