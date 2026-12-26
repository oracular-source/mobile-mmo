class_name ActionBar
extends Control
## Everything under your thumbs: the eight spells, Back and Next, Sit, the pet's buttons and pictures, the sword, Menu and Mount
## (js/ui.js buildControls and the ctrlEls part of js/render.js ui()). Reads the player each frame, draws only what changed, and
## asks for things with `asked` (an Intent; the input router sends it). Where things stand: bar_layout.gd. How they're drawn:
## bar_paint.gd. A page-sized Control that only feels its own buttons, so one node hears every finger.
##   arrange(true)  drag a spell onto another to swap, or tap two; the Menu button reads Done (the Spells page calls this)

signal asked(intent: Intent)
signal log_pressed
signal menu_pressed
signal said(text: String, color: Color)

const FLASH_MS := 160
const NEW_MS := 12000                # a spell you just learned glows this long, or until you press it
const DRAG_AT := 15.0                # page px a finger moves before it drags a spell
const PAD_TAP := 22.0                # and before a press on the round pad is no longer a tap
const FLICK := {"short": 41.0, "normal": 60.0, "long": 86.0}
const GLOW_MS := 60                  # the moving edges are drawn this often: nobody sees more
const DUE_MS := 500
const SECS := 41                     # letter size of the seconds
const LAID_BY: Array[StringName] = [&"scheme", &"left", &"gridSize", &"padSize"]

var state: GameState
var settings: GameSettings           # set before setup
var me := -1
var minimap: Control                 # with the round pad, sword and Menu stand under it
var arranging := false
var panel := SwordPanel.new()
## Key names on the buttons: only with a keyboard. (Not Godot's own touch screen question: with a mouse acting as a finger it says yes.)
var show_keys := false

var _lay := BarLayout.new()
var _faces := Control.new()          # plates and pictures
var _shades := Control.new()         # the cooldown's shade: changes most, so it's by itself
var _words := Control.new()
var _glow := Control.new()           # what moves: queued, new, a waiting skill choice, arranging
var _page := Vector2.ZERO
var _made_of := []                   # what the layout was built from
var _new := {}                       # ability id -> ms until it stops glowing
var _pet := -1                       # the pet you picked, -1 = all
var _break := -1                     # the charmed pet whose Break charm shows
var _pet_pics := {}                  # look -> [Texture2D, Rect2]
var _drag := {}                      # arranging: {finger, slot, from, at, moved}
var _picked := -1                    # arranging: the first of two taps
var _pad := {}                       # the round pad: {finger, from, slot, fired, moved}
var _due := false
var _due_at := 0
var _glow_at := 0
var _glowing := false
var _warm := 0


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_STOP
	for layer: Control in [_faces, _shades, _words, _glow]:
		layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(layer)
	_faces.draw.connect(_draw_faces)
	_shades.draw.connect(func() -> void:
		for b in _lay.buttons:
			BarPaint.shade(_shades, b))
	_words.draw.connect(_draw_words)
	_glow.draw.connect(_draw_glow)
	add_child(panel)
	panel.setup(settings)
	panel.log_pressed.connect(func() -> void:
		_draw_again()
		log_pressed.emit())
	panel.said.connect(func(t: String, c: Color) -> void: said.emit(t, c))
	settings.changed.connect(func(key: StringName) -> void:
		if key in [&"spellKeys", &"petKeys"]:
			_words.queue_redraw()
		if key in LAID_BY:
			_made_of = [])
	s.events.listen(_on_event)


func layout(page: Vector2) -> void:
	_page = page
	size = page
	show_keys = Pc.on
	for layer: Control in [_faces, _shades, _words, _glow]:
		layer.size = page
	_made_of = []


func set_me(id: int) -> void:
	me = id
	_new.clear()
	_pet = -1
	_break = -1
	_due_at = 0
	panel.visible = false
	arrange(false)
	_made_of = []


## Draws every letter and picture a fight can bring once, nearly invisible, so none is made mid-fight (warmup.gd's reason).
func warm() -> void:
	_warm = UiTheme.WARM_FRAMES


func covers(p: Vector2) -> bool:
	if panel.visible and _lay.panel.has_point(p) or _lay.pad.has_area() and p.distance_to(_lay.pad.get_center()) < _lay.pad.size.x / 2.0:
		return true
	return _lay.buttons.any(func(b: BarButton) -> bool: return b.has(p))


## The round spell pad instead of the grid (a setting).
func round_pad() -> bool:
	return _lay != null and _lay.pad.has_area()


## Where one of them stands, page px (tests, the tour). An empty box = not there now.
func spot(what: StringName, n := 0) -> Rect2:
	for b in _lay.buttons:
		if b.what == what and b.n == n:
			return b.box
	return Rect2()


func _has_point(p: Vector2) -> bool:
	return not _drag.is_empty() or not _pad.is_empty() or covers(p)


# --- each frame ----------------------------------------------------------------------------------------------------------

func refresh() -> void:
	var p := state.player(me)
	if p == null:
		return
	var now := Time.get_ticks_msec()
	_rebuild(p)
	if now >= _due_at:
		_due_at = now + DUE_MS
		_due = Loadout.fork_due(p) != null
	for id: StringName in _new.keys():
		if now > _new[id]:
			_new.erase(id)
	var faces := false
	var shades := false
	var words := false
	_glowing = arranging or _due
	for b in _lay.buttons:
		var look := 0
		if b.what == &"slot":
			look = _slot_look(p, b)
			var h := _shade_of(p, b)
			if h != b.shade:
				b.shade = h
				shades = true
			var secs := ceili(p.cds.get(b.ab.id, 0.0)) if b.ab and p.cds.get(b.ab.id, 0.0) > 0.05 else 0
			var cost := roundi(Rules.mana_cost(state.tuning, p.cls, b.ab, p.lvl)) if b.ab and b.ab.mana > 0.0 else 0
			if secs != b.secs or cost != b.cost:
				b.secs = secs
				b.cost = cost
				words = true
		else:
			look = _other_look(p, b)
		if now < b.flash_until:
			look |= BarButton.FLASH
		if look != b.look:
			b.look = look
			faces = true
			words = true
	if _warm > 0:
		_warm -= 1
		faces = true
		words = true
	if faces:
		_faces.queue_redraw()
	if shades:
		_shades.queue_redraw()
	if words:
		_words.queue_redraw()
	if _pet_bars_moved(p):
		_faces.queue_redraw()
	if _glowing and now - _glow_at >= GLOW_MS or not _glowing and _glow_at > 0:
		_glow_at = now if _glowing else 0
		_glow.queue_redraw()


## Builds the buttons again when something about which there are has changed, not every frame.
func _rebuild(p: PlayerModel) -> void:
	var pets: Array[int] = []
	var charm := false
	for q in p.pets:
		pets.append(q.id)
		charm = charm or q.is_charm()
	if _pet >= 0 and (not pets.has(_pet) or pets.size() < 2):
		_pet = -1
	var broken := Pets.by_id(p, _break) if _break >= 0 else null
	if broken == null or not broken.is_charm():
		_break = -1
	var row: Array[int] = []
	if (pets.size() > 1 or charm) and not p.dead:
		row = pets
	var foot := minimap.position.y + minimap.size.y if minimap else 0.0
	var made := [row, not p.pets.is_empty() and not p.dead, _break, p.horse.own == 1, foot]
	if made == _made_of:
		return
	_made_of = made
	_lay.build(_page, settings, row, made[1], _break >= 0, made[3], foot)
	panel.position = _lay.panel.position
	panel.size = _lay.panel.size
	_take_bar(p)
	_draw_again()


## Which ability is on which button.
func _take_bar(p: PlayerModel) -> void:
	for b in _lay.buttons:
		if b.what == &"slot":
			b.ab = p.ability(p.loadout[b.n]) if b.n < p.loadout.size() and p.loadout[b.n] != &"" else null


func _draw_again() -> void:
	for layer: Control in [_faces, _shades, _words, _glow]:
		layer.queue_redraw()


func _slot_look(p: PlayerModel, b: BarButton) -> int:
	var id: StringName = p.loadout[b.n] if b.n < p.loadout.size() else &""
	var a := p.ability(id) if id != &"" else null
	if a != b.ab:                                # a swap, a level or a skill choice changed what's on it
		b.ab = a
		_draw_again()
	if a == null:
		return 0
	var look := 0
	var cd: float = p.cds.get(id, 0.0)
	if p.lvl < a.level:
		look |= BarButton.LOCKED
	elif a.mana > 0.0 and p.mp < Rules.mana_cost(state.tuning, p.cls, a, p.lvl):
		look |= BarButton.NO_MANA
	if cd > 0.05:
		look |= BarButton.COOLING
	if not p.queued.is_empty() and (p.queued.a as AbilityDef).id == id:
		look |= BarButton.QUEUED
		_glowing = true
	if p.songs.has(id):
		look |= BarButton.PLAYING
	if p.quick_until > state.time and cd <= 0.0 and String(id) != str((p.cls.params.get("combo", {}) as Dictionary).get("main", "")):
		look |= BarButton.COMBO
	if _new.has(id):
		look |= BarButton.FRESH
		_glowing = true
	if arranging and _picked == b.n:
		look |= BarButton.PICKED
	return look


## How high the shade still stands: its own wait or the one all skills share, whichever is longer. The main attack has its own clock.
func _shade_of(p: PlayerModel, b: BarButton) -> int:
	if b.ab == null or p.lvl < b.ab.level:
		return 0
	var full := Tricks.cooldown(p, b.ab)
	var part: float = p.cds.get(b.ab.id, 0.0) / full if full > 0.0 else 0.0
	if Cast.is_main(p, b.ab):
		part = maxf(part, p.swing_t / state.tuning.gcd)
	elif not b.ab.off_gcd:
		part = maxf(part, p.gcd / state.tuning.gcd)
	return roundi(clampf(part, 0.0, 1.0) * (b.box.size.y - (0.0 if b.round_one else BarPaint.EDGE * 2.0)))


func _other_look(p: PlayerModel, b: BarButton) -> int:
	var lit := false
	var dim := arranging and not b.what in [&"sword", &"menu", &"mount"]
	match b.what:
		&"sit":
			lit = p.sit
		&"pet_back":
			lit = p.pets.any(func(q: PetModel) -> bool: return q.hold and _pet in [-1, q.id])
		&"pet_all":
			lit = _pet < 0
		&"pet":
			var q := Pets.by_id(p, b.n)
			lit = _pet == b.n
			dim = dim or q != null and q.hold
		&"sword":
			lit = panel.visible
		&"menu":
			lit = arranging or _due
		&"mount":
			lit = p.riding
	return (BarButton.LIT if lit else 0) | (BarButton.DIM if dim else 0)


## The pets' small health bars, a page px at a time.
func _pet_bars_moved(p: PlayerModel) -> bool:
	var moved := false
	for b in _lay.buttons:
		if b.what == &"pet":
			var q := Pets.by_id(p, b.n)
			var w := roundi((b.box.size.x - 8.0) * clampf((q.charm_t / maxf(0.01, q.charm_max)) if q.is_charm() else q.hp / q.maxhp, 0.0, 1.0)) if q else 0
			if w != b.shade:
				b.shade = w
				moved = true
	return moved


# --- drawing -------------------------------------------------------------------------------------------------------------

func _draw_faces() -> void:
	if _lay.pad.has_area():
		_faces.draw_circle(_lay.pad.get_center(), _lay.pad.size.x / 2.0, Color(0.05, 0.045, 0.07, 0.45), true, -1.0, true)
		_faces.draw_arc(_lay.pad.get_center(), _lay.pad.size.x / 2.0 - 2.0, 0, TAU, 72, Color(0.79, 0.635, 0.153, 0.45), 4.0, true)
	for b in _lay.buttons:
		_plate(b)
	for b in _lay.buttons:                                       # pictures after all the plates: one sheet, one draw
		if b.what == &"slot" and b.ab:
			_picture(b)
	for b in _lay.buttons:
		match b.what:
			&"sword":
				UiIcons.draw(_faces, "h_sword", Color.WHITE, b.box.get_center(), 48)
			&"menu":
				if not arranging:
					UiIcons.draw(_faces, "h_menu", Color.WHITE, b.box.get_center(), 44)
			&"mount":
				UiIcons.draw(_faces, "h_horse", Color.WHITE, b.box.get_center() - Vector2(0 if Pc.on else 32, 0), 40)
			&"pet":
				_pet_picture(b)
			&"back", &"next":
				_arrow(b)
	if _warm > 0:                                                 # the greyed pictures too: a new one means a fresh sheet
		for b in _lay.buttons:
			if b.ab:
				UiIcons.draw(_faces, String(b.ab.icon), _greyed(b.ab.color), b.box.get_center(), 28, Color(1, 1, 1, 0.02))


func _plate(b: BarButton) -> void:
	var look := b.look
	var alpha := 0.4 if look & BarButton.LOCKED else 0.45 if look & BarButton.DIM and b.what != &"pet" else 1.0
	var empty := b.what == &"slot" and b.ab == null
	if b.round_one:
		var rim := BarPaint.GOLD if look & (BarButton.FLASH | BarButton.FRESH | BarButton.PICKED | BarButton.QUEUED) else Color("#7fd1a0") if look & BarButton.PLAYING \
			else UiTheme.COPPER.darkened(0.1) if b.n == 0 else Color("#6b5a2e")
		BarPaint.disc(_faces, b, rim, Color("#6a5a28") if look & BarButton.FLASH else Color("#2b2419") if b.n == 0 else Color("#1f1b26"), 0.5 if empty else alpha)
		return
	if empty and not look & BarButton.PICKED:
		_faces.draw_rect(b.box.grow(-BarPaint.CUT), Color(BarPaint.FACE, 0.5))
		BarPaint.frame(_faces, b.box, UiTheme.IRON_DIM)
		return
	var rim := BarPaint.RIM_MAIN if b.what == &"slot" and b.n == 0 else BarPaint.RIM
	var face := BarPaint.FACE
	if look & BarButton.LIT:
		rim = BarPaint.RIM_DOWN if b.what in [&"sword", &"mount"] else BarPaint.RIM_LIT
		face = Color("#2a2618") if b.what in [&"pet", &"pet_all"] else Color("#26262b") if b.what in [&"sword", &"mount"] else face
	if b.what == &"pet_break":
		rim = Color("#a0507a")
	if look & BarButton.PICKED:
		rim = BarPaint.GOLD
		face = Color("#3a3420")
	elif look & BarButton.FLASH:
		rim = BarPaint.RIM_DOWN
		face = BarPaint.FACE_DOWN
	elif look & BarButton.FRESH:
		rim = BarPaint.GOLD
	if look & BarButton.QUEUED:
		rim = BarPaint.RIM_LIT
	BarPaint.plate(_faces, b.box, rim, face, alpha)
	if look & BarButton.PLAYING:
		BarPaint.frame(_faces, b.box.grow(-BarPaint.EDGE), Color("#7fd1a0"), 4.0, 0.0)
	if look & BarButton.COMBO:
		_faces.draw_rect(Rect2(b.box.position.x + 4, b.box.end.y - 10, b.box.size.x - 8, 6), BarPaint.GOLD)


## Its middle: the picture and the name under it stand in the middle together.
func _picture(b: BarButton) -> void:
	var alpha := (0.4 if b.look & BarButton.LOCKED else 1.0) * (0.5 if b.look & BarButton.COOLING else 1.0)
	var c := _greyed(b.ab.color) if b.look & BarButton.NO_MANA else b.ab.color
	var at := b.box.get_center() - Vector2(0, _name_h() / 2.0)
	if not UiIcons.draw(_faces, String(b.ab.icon), c, at, _picture_room(b), Color(1, 1, 1, alpha)):
		_faces.draw_rect(Rect2(at - Vector2(11, 11), Vector2(22, 22)), Color(c, alpha))


## The line its name takes, and how far under the button's middle that line's middle is.
func _name_h() -> float:
	return _lay.letters * 1.1 + 2.0


func _name_y(b: BarButton) -> float:
	return floorf(_picture_room(b) / 14.0) * 7.0 + 1.0                # pictures are 14 px with their edge, at whole sizes


func _picture_room(b: BarButton) -> float:
	return 34.0 if b.round_one else maxf(28.0, minf(b.box.size.y - _lay.letters - 13.0, b.box.size.x - 41.0))


static func _greyed(c: Color) -> Color:
	var g := c.get_luminance()
	return c.lerp(Color(g, g, g), 0.75) * Color(0.6, 0.6, 0.6)


func _arrow(b: BarButton) -> void:
	var back := b.what == &"back"
	var x := b.box.position.x + 11.0 if back else b.box.end.x - 11.0
	var d := 9.0 if back else -9.0
	var y := b.box.get_center().y
	_faces.draw_colored_polygon(PackedVector2Array([Vector2(x, y), Vector2(x + d, y - 8), Vector2(x + d, y + 8)]),
		Color(BarPaint.RIM_DOWN, 0.45 if b.look & BarButton.DIM else 1.0))


## A pet's own picture, head and shoulders, its number, and a thin bar: its health, or how long a charm still holds.
func _pet_picture(b: BarButton) -> void:
	var q := Pets.by_id(state.player(me), b.n)
	if q == null:
		return
	var pic := _pic_of(q)
	var r := b.box
	if not pic.is_empty():
		var cut: Rect2 = pic[1]
		var px := 1.0 / maxf(0.01, _faces.get_global_transform_with_canvas().get_scale().x)       # one screen pixel, in page px
		var zoom := maxf(1.0, floorf(minf((r.size.x - 11.0) / cut.size.x, 3.0 * UiTheme.CSS) / px)) * px
		var tall := minf(cut.size.y, floorf((r.size.y - 17.0) / zoom))
		var wide := cut.size.x * zoom
		_faces.draw_texture_rect_region(pic[0], Rect2(roundf(r.get_center().x - wide / 2.0), r.position.y + 6.0, wide, tall * zoom),
			Rect2(cut.position, Vector2(cut.size.x, tall)), Color(1, 1, 1, 0.5 if q.hold else 1.0))
	_faces.draw_rect(Rect2(r.position.x + 4, r.end.y - 12, r.size.x - 8, 8), Color("#09090c"))
	var low := q.is_charm() and q.charm_t < 5.0 or q.life > 0.0 and q.life < 5.0
	_faces.draw_rect(Rect2(r.position.x + 4, r.end.y - 12, b.shade, 8), Color("#ff4d4d") if low else Color("#ff9de2") if q.is_charm() else Color("#7fd1a0"))


## [picture, the part of it that isn't empty], looked up once per look.
func _pic_of(q: PetModel) -> Array:
	if not _pet_pics.has(q.look):
		var out := []
		var pics := SpriteSet.get_set("res://assets/%s/%s.json" % [q.look, q.look])
		if pics:
			var d := pics.dir("e")
			var t: Texture2D = (d.stand if not d.stand.is_empty() else d.walk)[0]
			out = [(t as AtlasTexture).atlas, (t as AtlasTexture).region] if t is AtlasTexture else [t, Rect2(t.get_image().get_used_rect())]
		_pet_pics[q.look] = out
	return _pet_pics[q.look]


func _draw_words() -> void:
	var w := BarPaint.Words.new(get_theme_default_font())
	var p := state.player(me)
	for b in _lay.buttons:
		var mid := b.box.get_center()
		var ink := UiTheme.INK
		if b.look & BarButton.DIM:
			ink = Color(ink, 0.45)
		match b.what:
			&"slot":
				_slot_words(w, b)
			&"back":
				w.put("Back", mid + Vector2(8, 0), _lay.letters, ink, b.box.size.x - 26.0)
			&"next":
				w.put("Next", mid - Vector2(8, 0), _lay.letters, ink, b.box.size.x - 26.0)
			&"sit":
				w.put("Stand" if b.look & BarButton.LIT else "Sit", mid, _lay.letters, BarPaint.GOLD if b.look & BarButton.LIT else ink)
			&"pet_attack":
				w.put("Attack", mid, _lay.letters, ink, b.box.size.x - 10.0)
			&"pet_back":
				w.put("Back off", mid, _lay.letters, BarPaint.GOLD if b.look & BarButton.LIT else ink, b.box.size.x - 10.0)
			&"pet_all":
				w.put("All", mid, 21, BarPaint.GOLD if b.look & BarButton.LIT else ink)
			&"pet_break":
				w.put("Break", mid - Vector2(0, 11), 20, Color("#ff9de2"))
				w.put("charm", mid + Vector2(0, 11), 20, Color("#ff9de2"))
			&"pet":
				for i in p.pets.size():
					if p.pets[i].id == b.n:
						w.put(str(i + 1), b.box.position + Vector2(13, 14), 19, UiTheme.DIM)
			&"menu":
				if arranging:
					w.put("Done", mid, 24, BarPaint.GOLD)
			&"mount":
				if Pc.on:
					w.put("X", b.box.position + Vector2(13, 14), 19, UiTheme.DIM)
				else:
					w.put("Mount", mid + Vector2(18, 0), 19, ink)
	w.draw(_words)
	if _warm > 0:
		_words.draw_string_outline(get_theme_default_font(), Vector2(40, 60), "0123456789", HORIZONTAL_ALIGNMENT_LEFT, -1, SECS, 4, Color(0, 0, 0, 0.02))
		_words.draw_string(get_theme_default_font(), Vector2(40, 60), "0123456789", HORIZONTAL_ALIGNMENT_LEFT, -1, SECS, Color(1, 1, 1, 0.02))


func _slot_words(w: BarPaint.Words, b: BarButton) -> void:
	var mid := b.box.get_center()
	if b.ab == null:
		w.put("empty", mid, _lay.letters, Color("#6f6c67"))
		return
	var dull := b.look & (BarButton.COOLING | BarButton.NO_MANA) != 0
	var alpha := 0.4 if b.look & BarButton.LOCKED else 1.0
	w.put(b.ab.short_name, mid + Vector2(0, _name_y(b)), 17 if b.round_one else _lay.letters, Color(BarPaint.DIM_INK if dull else UiTheme.INK, alpha), b.box.size.x - 8.0)
	if b.cost > 0 and not b.round_one:
		w.put(str(b.cost), Vector2(b.box.end.x - 7, b.box.position.y + 15), 19, Color(BarPaint.NO_MANA if b.look & BarButton.NO_MANA else BarPaint.MANA, alpha), INF, true)
	if show_keys and not b.round_one:
		var key := _short(KeyBinds.label(settings, KeyBinds.SPELLS, b.n))
		w.put(key, b.box.position + Vector2(8.0 + UiTheme.text_width(self, key, 19) / 2.0, 15), 19, UiTheme.DIM)
	if b.secs > 0:
		w.put(str(b.secs), mid - Vector2(0, 7), SECS if not b.round_one else 28, Color.WHITE)


## A key's name in the corner of a button: Shift+Q reads s-Q.
static func _short(key: String) -> String:
	return key.replace("Shift+", "s-").replace("Alt+", "a-").left(6)


## Only what moves, and only while something does.
func _draw_glow() -> void:
	if not _glowing:
		return
	var t := Time.get_ticks_msec() / 1000.0
	for b in _lay.buttons:
		if b.look & BarButton.FRESH:                              # css newsp: once a second
			_pulse(b.box, t, 1.0, 5.6)
		if b.what == &"menu" and _due and not arranging:           # css skpulse
			_pulse(b.box, t, 1.2, 3.8)
			BarPaint.frame(_glow, b.box, Color(BarPaint.GOLD, 0.5 - 0.5 * cos(t / 1.2 * TAU)))
		if b.round_one:
			if arranging:
				_glow.draw_arc(b.box.get_center(), b.box.size.x / 2.0 + 4.0, 0, TAU, 40, BarPaint.GOLD, 2.0)
		elif b.look & BarButton.QUEUED:
			BarPaint.dashes(_glow, b.box.grow(-6), fmod(t / 0.8 * 45.0, 44.0), Color("#ffd35a"), 4.0)
		elif arranging and b.what == &"slot":
			BarPaint.dashes(_glow, b.box.grow(3), 0.0, BarPaint.GOLD, 2.0)
	if not _drag.is_empty() and _drag.moved:
		_ghost()


func _pulse(r: Rect2, t: float, secs: float, wide: float) -> void:
	var k := 0.5 - 0.5 * cos(t / secs * TAU)
	BarPaint.frame(_glow, r.grow(2.0 + wide * k), Color(BarPaint.GOLD, 0.15 + 0.2 * k), 2.0 + wide * k)
	BarPaint.frame(_glow, r.grow(2.0), Color(BarPaint.GOLD, 0.4 + 0.5 * k), 2.0)


## The spell under your finger while you drag it.
func _ghost() -> void:
	var a := _ab_of(_drag.slot)
	var r := Rect2(_drag.at - Vector2(43, 43), Vector2(86, 86))
	BarPaint.plate(_glow, r, BarPaint.GOLD)
	var w := BarPaint.Words.new(get_theme_default_font())
	if a:
		UiIcons.draw(_glow, String(a.icon), a.color, r.get_center() - Vector2(0, 11), 46)
	w.put(a.short_name if a else "empty", r.get_center() + Vector2(0, 24 if a else 0), 19, UiTheme.INK, 78)
	w.draw(_glow)


# --- fingers -------------------------------------------------------------------------------------------------------------

## A tap anywhere else folds the sword's panel away; the tap still does its own job.
func _input(e: InputEvent) -> void:
	if panel.visible and e is InputEventScreenTouch and e.pressed:
		var p: Vector2 = get_global_transform_with_canvas().affine_inverse() * e.position
		if not _lay.panel.has_point(p) and not spot(&"sword").has_point(p):
			fold()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventScreenDrag:
		accept_event()
		if not _drag.is_empty() and e.index == _drag.finger:
			_drag.at = e.position
			_drag.moved = _drag.moved or e.position.distance_to(_drag.from) > DRAG_AT
			_glow_at = 1                                        # the ghost follows every move
		elif not _pad.is_empty() and e.index == _pad.finger:
			_pad_move(e.position)
	elif e is InputEventScreenTouch:
		accept_event()
		if e.pressed:
			_press(e.index, e.position)
		elif not _drag.is_empty() and e.index == _drag.finger:
			_drop(e.position)
		elif not _pad.is_empty() and e.index == _pad.finger:
			if not _pad.fired and not _pad.moved:
				_cast(_pad.slot)
			_pad = {}


func _under(p: Vector2) -> BarButton:
	for i in range(_lay.buttons.size()):
		if _lay.buttons[i].has(p):
			return _lay.buttons[i]
	return null


func _press(finger: int, at: Vector2) -> void:
	var b := _under(at)
	if arranging:
		if b and b.what == &"slot" and _drag.is_empty():
			_drag = {"finger": finger, "slot": b.n, "from": at, "at": at, "moved": false}
		elif b and b.what == &"menu":
			arrange(false)
		elif b and b.what == &"sit":
			sit()
		return
	if _lay.pad.has_area() and (b == null or b.what == &"slot" and b.n < 6):
		if _pad.is_empty():
			_pad = {"finger": finger, "from": at, "slot": b.n if b else 0, "fired": false, "moved": false}
		return
	if b == null:
		return
	if not b.what in [&"slot", &"sword", &"menu", &"mount"]:
		b.flash_until = Time.get_ticks_msec() + FLASH_MS
	match b.what:
		&"slot":
			_cast(b.n)
		&"back":
			asked.emit(Intent.target_step(-1))
		&"next":
			asked.emit(Intent.target_step(1))
		&"sit":
			sit()
		&"pet_attack":
			asked.emit(Intent.pet(&"attack", _pet))
		&"pet_back":
			asked.emit(Intent.pet(&"back_off", _pet))
		&"pet_all":
			_pet = -1
		&"pet":
			var p := state.player(me)
			_pet = b.n if p.pets.size() > 1 else -1
			var q := Pets.by_id(p, b.n)
			if q and q.is_charm():
				_break = -1 if _break == b.n else b.n        # a charmed one's picture also shows Break charm
		&"pet_break":
			asked.emit(Intent.pet(&"break_charm", _break))
			_break = -1
		&"mount":
			asked.emit(Intent.mount())
		&"sword":
			panel.visible = not panel.visible
		&"menu":
			fold()
			menu_pressed.emit()


## A button of the bar, pressed by a finger or its key.
func _cast(slot: int) -> void:
	asked.emit(Intent.cast_slot(slot))
	for b in _lay.buttons:
		if b.what == &"slot" and b.n == slot:
			b.flash_until = Time.get_ticks_msec() + FLASH_MS
			if b.ab:
				_new.erase(b.ab.id)


## A flick on the round pad: the spell whose direction is closest, five sectors.
func _pad_move(at: Vector2) -> void:
	var d: Vector2 = at - _pad.from
	_pad.moved = _pad.moved or d.length() > PAD_TAP
	if not _pad.fired and d.length() >= FLICK.get(settings.at(&"flick"), 60.0):
		_pad.fired = true
		_cast(1 + roundi(fposmod(atan2(d.x, -d.y), TAU) / (TAU / 5.0)) % 5)


func sit() -> void:
	var p := state.player(me)
	if p and not p.dead:
		asked.emit(Intent.sit(not p.sit, true))
		said.emit("You stand up." if p.sit else "You sit down.", UiTheme.DIM)


## A pet's key: the first press picks that pet (5 = all of them), pressing it again sends it at your target (js/input.js petKey).
func pet_key(i: int) -> void:
	var p := state.player(me)
	if p == null or p.dead or p.pets.is_empty() or i < 5 and i >= p.pets.size():
		return
	var want := -1 if i >= 5 or p.pets.size() == 1 else p.pets[i].id
	if want == _pet:
		asked.emit(Intent.pet(&"attack", _pet))
	else:
		_pet = want


## Folds the sword's panel away. True if it was open.
func fold() -> bool:
	var was := panel.visible
	panel.visible = false
	return was


# --- arranging -----------------------------------------------------------------------------------------------------------

func arrange(on: bool) -> void:
	if on == arranging:
		return
	arranging = on
	_drag = {}
	_pad = {}
	_picked = -1
	fold()
	if on:
		said.emit("Arrange: drag a spell onto another to swap, or tap two spells. Tap Done when finished.", UiTheme.FRESH)
	_draw_again()


func _drop(at: Vector2) -> void:
	var from: int = _drag.slot
	var b := _under(at)
	if _drag.moved:
		if b and b.what == &"slot":
			_swap(from, b.n)
		_picked = -1
	elif _picked < 0:
		_picked = from
	else:
		_swap(_picked, from)
		_picked = -1
	_drag = {}
	_glow_at = 1


func _swap(a: int, b: int) -> void:
	if a != b:
		asked.emit(Intent.swap_slots(a, b))


func _ab_of(slot: int) -> AbilityDef:
	var p := state.player(me)
	return p.ability(p.loadout[slot]) if p.loadout[slot] != &"" else null


# --- what the rules say --------------------------------------------------------------------------------------------------

func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me:
		return
	match kind:
		&"level_up":
			for id: StringName in d.learned:
				_new[id] = Time.get_ticks_msec() + NEW_MS
		&"no_targets":
			said.emit("No targets in sight." if d.tab else "No targets nearby.", UiTheme.DIM)
		&"bar_refused":
			said.emit("Your main slot needs a spell.", UiTheme.DEATH)
		&"unqueued":
			said.emit("%s unqueued." % state.player(me).ability(d.ability).display_name, UiTheme.DIM)
		&"cast_failed":
			if d.why == &"no_mana":
				said.emit("Not enough mana for %s." % state.player(me).ability(d.ability).display_name, UiTheme.DEATH)
		&"pet_order":
			_say_order(d)


## js/combat.js petAttack, petBackOff.
func _say_order(d: Dictionary) -> void:
	var p := state.player(me)
	var who := p.pets.filter(func(q: PetModel) -> bool: return d.pet < 0 or q.id == d.pet)
	if who.is_empty():
		return
	var many := who.size() > 1
	var n: String = "pets" if many else who[0].name
	var t := state.mob(d.target)
	if d.order == &"back_off":
		said.emit("Your %s off." % ("pets back" if many else n + " backs"), UiTheme.PICKED)
	elif d.order == &"attack" and t and not t.dead:
		said.emit("Your %s %s for %s%s." % [n, "go" if many else "goes", t.def.display_name, ", waking it" if t.mez > 0.0 else ""], UiTheme.PICKED)
	elif d.order == &"attack":
		said.emit("Your %s %s ready to fight." % [n, "are" if many else "is"], UiTheme.PICKED)
