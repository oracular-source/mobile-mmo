class_name BankPage
extends Control
## The bank (js/ui.js renderChar, tab bank): the vault's 24 squares, shared by every character on this phone, over your own 16. One
## tap moves a thing across, but only at the banker; anywhere else you can look.

signal moved(what: StringName, square: int)   # bank_out, bank_in

const TWICE_MS := 500                    # a double tap must not send two things

var squares := BagSquares.new()
var why := ""                            # why the last tap did nothing
var _here := false
var _used := 0
var _bags_y := 0.0
var _last := -1
var _last_ms := 0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(squares)
	squares.chosen.connect(_tap)
	squares.quick.connect(_tap)              # right-click moves it too


func refresh(s: GameState, p: PlayerModel, width: float, screen_h: float) -> float:
	_here = Services.at_bank(s, p)
	var cell := 105.0 if screen_h / UiTheme.CSS >= 820.0 and not Pc.on else 94.0
	var rects: Array[Rect2] = []
	var y := BagSquares.rows(rects, Bags.BANK_SIZE, Vector2(0, 42), width, cell)
	_bags_y = y + 19.0
	y = BagSquares.rows(rects, Bags.SIZE, Vector2(0, _bags_y + 42.0), width, cell)
	squares.rects = rects
	squares.size = Vector2(width, y)
	squares.stars = p.keep
	squares.items = p.bank + p.bags
	_used = p.bank.filter(func(b: Dictionary) -> bool: return not b.is_empty()).size()
	squares.queue_redraw()
	size = Vector2(width, y)
	queue_redraw()
	return y


func _tap(i: int) -> void:
	if squares.items[i].is_empty() or not _here:
		return
	if i == _last and Time.get_ticks_msec() - _last_ms < TWICE_MS:
		return
	_last = i
	_last_ms = Time.get_ticks_msec()
	why = ""
	if i < Bags.BANK_SIZE:
		moved.emit(&"bank_out", i)
	else:
		moved.emit(&"bank_in", i - Bags.BANK_SIZE)


func _draw() -> void:
	var font := get_theme_default_font()
	draw_string(font, Vector2(0, 26), "Bank %d/%d" % [_used, Bags.BANK_SIZE], HORIZONTAL_ALIGNMENT_LEFT, -1, 24, UiTheme.INK)
	draw_string(font, Vector2(0, 26), why if why != "" else Pc.words("Tap to move items") if _here else "Visit the banker in Town 1",
		HORIZONTAL_ALIGNMENT_RIGHT, size.x, 24, UiTheme.WARN if why != "" else UiTheme.DIM)
	draw_string(font, Vector2(0, _bags_y + 26), "Your bags", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, UiTheme.INK)
