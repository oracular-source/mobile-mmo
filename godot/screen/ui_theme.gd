class_name UiTheme
extends RefCounted
## The one home for the HUD windows' colours, sizes and boxes, so the full Grave-iron look (MENU1) later changes here
## only. Values are the web game's (css/menu.css, css/bags.css): blackened iron, charcoal, plain text; gold only for
## coin and things that wait for you. Sizes are page px (the 720-wide page), 1.875 x the web game's.

const INK := Color("#e8e4da")            # normal text
const DIM := Color("#a19d93")            # side notes
const PANEL := Color(0.067, 0.067, 0.082, 0.96)
const WELL := Color("#0d0d10")           # an empty square
const WELL_FULL := Color("#17171b")      # a square with something in it
const WELL_PICKED := Color("#2a2a30")
const BUTTON := Color("#1b1b20")
const BUTTON_DOWN := Color("#2a2a31")
const MAIN := Color("#3a3a42")           # the one button that matters on a panel
const MAIN_DOWN := Color("#4c4c56")
const IRON := Color("#45454c")
const IRON_DIM := Color("#2e2e35")
const IRON_INNER := Color("#24242a")
const BONE := Color("#a8a296")           # edge of the main button
const PICKED := Color("#d8d2c4")
const COPPER := Color("#d9b64a")
const WARN := Color("#f0766a")
const FRESH := Color("#ffd27a")          # something new is waiting
const BETTER := Color("#5fdf6f")
const DEATH := Color("#ff6b6b")
const SOUL := Color("#b0d8ff")

## js/data/items.js RAR.
const RARITY := {&"junk": Color("#9a9a9a"), &"common": Color("#e8e2cf"), &"uncommon": Color("#5fdf6f"),
	&"rare": Color("#5fa8ff"), &"named": Color("#ff9de2"), &"purple": Color("#b57bff"), &"key": Color("#e8c060"), &"orb": Color("#7fe0d8")}

const CSS := 1.875                       # page px per css px of the web game: 384 css px across his phone
const EDGE := 3                          # panel edge
const TITLE := 30
const HEAD := 26
const BODY := 22
const SMALL := 20                        # nothing smaller than this: phone text
const PAD := 14.0

## Every letter the windows write, for warm(): a phone makes each letter at each size the first time it is shown.
const LETTERS := "ABCDEFGHIJKLM NOPQRSTUVWXYZ abcdefghijklm nopqrstuvwxyz 0123456789 +-.,:/%'()×·"
const WARM_FRAMES := 4

const SHEET := "res://assets/icons/items"

static var _sheet: Texture2D
static var _boxes: Dictionary = {}       # item id -> Rect2 on the sheet
static var _defs: Dictionary = {}        # item id -> ItemDef or null
static var _styles: Dictionary = {}


## Level-gap colour (EverQuest "con", js/fx.js con): green two or more below you, blue, white (even), yellow, red.
static func con(gap: int) -> Color:
	return [Color("#5fbf5f"), Color("#5fa8ff"), Color("#f2f2f2"), Color("#ffd23f"), Color("#ff4d4d")][clampi(gap + 2, 0, 4)]


static func rarity_color(rarity: StringName) -> Color:
	return RARITY.get(rarity, INK)


## The item's record, loaded once. null = not exported for this build yet.
static func item(id: StringName) -> ItemDef:
	if not _defs.has(id):
		var path := "res://game/data/generated/items/%s.tres" % id
		_defs[id] = load(path) as ItemDef if ResourceLoader.exists(path) else null
	return _defs[id]


static func item_name(id: StringName) -> String:
	var it := item(id)
	return it.display_name if it else String(id).capitalize()


## Draws an item's picture in the middle of a square, as big as fits in `room`, at a whole number of SCREEN pixels per
## picture pixel and on a whole screen pixel: the page itself is scaled to the phone, so whole page px would come out
## uneven. False = no picture for it (the caller writes the name instead, as the web game does).
static func draw_icon(on: Control, id: StringName, center: Vector2, room: float) -> bool:
	_load_sheet()
	if not _boxes.has(id):
		return false
	var box: Rect2 = _boxes[id]
	var to_screen := on.get_global_transform_with_canvas()
	var s := maxf(0.01, to_screen.get_scale().x)
	var zoom := maxf(1.0, floorf(room * s / box.size.x + 0.01))
	var size := box.size * zoom / s
	var at := to_screen.affine_inverse() * (to_screen * (center - size / 2.0)).round()
	on.draw_texture_rect_region(_sheet, Rect2(at, size), box)
	return true


static func _load_sheet() -> void:
	if _sheet:
		return
	_sheet = load(SHEET + ".png")
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SHEET + ".json"))
	for k: String in d:
		_boxes[StringName(k)] = Rect2(d[k][0], d[k][1], d[k][2], d[k][3])


## One flat box with an edge, made once per look and shared.
static func box(fill: Color, edge: Color, width: int = 2) -> StyleBoxFlat:
	var key := [fill, edge, width]
	if not _styles.has(key):
		var b := StyleBoxFlat.new()
		b.bg_color = fill
		b.border_color = edge
		b.set_border_width_all(width)
		b.set_corner_radius_all(4)
		_styles[key] = b
	return _styles[key]


## A window's charcoal plate: iron edge with a thin darker line inside it.
static func draw_panel(on: Control) -> void:
	var r := Rect2(Vector2.ZERO, on.size)
	on.draw_style_box(box(PANEL, IRON, EDGE), r)
	on.draw_rect(r.grow(-EDGE - 1), IRON_INNER, false, 2.0)


## Puts the labels that have something to say under each other and hides the rest. Returns where the next thing goes.
static func stack(labels: Array[Label], at: Vector2, width: float, gap: float) -> float:
	var y := at.y
	for l in labels:
		l.visible = l.text != ""
		if not l.visible:
			continue
		var h := l.get_theme_font(&"font").get_multiline_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, width, l.get_theme_font_size(&"font_size")).y
		l.position = Vector2(at.x, y)
		l.size = Vector2(width, h)
		y += h + gap
	return y


## Loads every exported item's record and the picture sheet, so no drop has to read a file mid-fight.
static func warm_items() -> void:
	_load_sheet()
	for id: StringName in _boxes:
		item(id)


## A window that is only being warmed up: nearly invisible, and no touch lands on it.
static func ghost(c: Control, on: bool) -> void:
	c.modulate.a = 0.02 if on else 1.0
	c.mouse_behavior_recursive = Control.MOUSE_BEHAVIOR_DISABLED if on else Control.MOUSE_BEHAVIOR_INHERITED


static func label(parent: Node, font_size: int, color: Color, wrap: bool = false) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_constant_override("line_spacing", 0)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	parent.add_child(l)
	return l


## Text with a dark edge, for text on pictures or straight on the world.
static func draw_text(on: Control, text: String, at: Vector2, font_size: int, color: Color) -> void:
	var font := on.get_theme_default_font()
	on.draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 5, Color.BLACK)
	on.draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)


static func text_width(on: Control, text: String, font_size: int) -> float:
	return on.get_theme_default_font().get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x


## A plain iron button that hears real touches (a mouse counts as one, project setting). Godot's own Button only hears
## the FIRST finger, so it would be dead while another thumb is steering.
class TouchButton:
	extends Control

	signal pressed

	var text := "":
		set(v):
			text = v
			queue_redraw()
	var font_size := BODY
	var main := false                    # the panel's one important button
	var due := false:                    # something waits behind it: gold words, gold edge
		set(v):
			due = v
			queue_redraw()
	var mark := &"":                     # a drawn sign: x and back instead of words; open and shut (a small arrow) before them
		set(v):
			mark = v
			queue_redraw()
	var _down := false
	var _from := Vector2.ZERO

	func _gui_input(e: InputEvent) -> void:
		var in_scroll := UiScroll.around(self)               # inside a sliding page: a slide scrolls it instead
		if e is InputEventScreenDrag and in_scroll:
			accept_event()
			var y: float = (get_global_transform() * e.position).y
			if _down and absf(e.position.y - _from.y) > UiScroll.SLOP:
				_down = false
				queue_redraw()
				in_scroll.hand_over(e.index, y)
			else:
				in_scroll.slide(e.index, y)
			return
		if not e is InputEventScreenTouch:
			return
		accept_event()
		if e.pressed:
			_down = true
			_from = e.position
		else:
			if in_scroll:
				in_scroll.let_go(e.index)
			if _down:
				_down = false
				if Rect2(Vector2.ZERO, size).has_point(e.position):
					pressed.emit()
		queue_redraw()

	func _sign() -> void:
		var c := size / 2.0
		if mark == &"x":
			draw_line(c + Vector2(-9, -9), c + Vector2(9, 9), INK, 3.0, true)
			draw_line(c + Vector2(9, -9), c + Vector2(-9, 9), INK, 3.0, true)
		elif mark == &"back":
			draw_polyline(PackedVector2Array([c + Vector2(6, -12), c + Vector2(-6, 0), c + Vector2(6, 12)]), INK, 3.5, true)
		elif mark == &"open" or mark == &"shut":
			var at := Vector2(34, size.y / 2.0)
			var arrow := PackedVector2Array([Vector2(-7, -5), Vector2(7, -5), Vector2(0, 7)])
			draw_colored_polygon(Transform2D(-PI / 2.0 if mark == &"shut" else 0.0, at) * arrow, FRESH if due else DIM)

	func _draw() -> void:
		var fill := (MAIN_DOWN if _down else MAIN) if main else (BUTTON_DOWN if _down else BUTTON)
		draw_style_box(UiTheme.box(fill, Color("#8a7a4a") if due else BONE if main else IRON), Rect2(Vector2.ZERO, size))
		_sign()
		if text != "":
			var font := get_theme_default_font()
			var w := UiTheme.text_width(self, text, font_size)
			var y := (size.y + font.get_ascent(font_size) - font.get_descent(font_size)) / 2.0
			var x := 60.0 if mark == &"open" or mark == &"shut" else (size.x - w) / 2.0
			draw_string(font, Vector2(x, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, FRESH if due else Color.WHITE if main else INK)
