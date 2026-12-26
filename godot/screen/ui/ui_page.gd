class_name UiPage
extends RefCounted
## Fills a UiScroll from the top down, so a page is a list of lines and nobody works out positions by hand:
##   var pg := UiPage.new(scroll)
##   pg.head("Controls"); pg.choice("Movement", [["joy", "Joystick"], ["tap", "Tap to walk"]], now, func(v): ...)
##   pg.done()
## Everything made is thrown away by the next UiPage on the same scroll; hold on to what a line returns to change it in place.

const HEAD_GAP := 22.0
const GAP := 8.0
const BODY := 26
const SIDE_W := 322.0                    # a short choice stands beside its words this wide (web 172 px)

var scroll: UiScroll
var y := 4.0
var width: float


func _init(into: UiScroll) -> void:
	scroll = into
	width = into.size.x - UiScroll.BAR - 9.0
	for c in into.content.get_children():
		c.visible = false
		c.queue_free()


func add(c: Control, h := -1.0, gap := GAP) -> Control:
	if c.get_parent() == null:
		scroll.content.add_child(c)
	c.position = Vector2(0, y)
	c.size = Vector2(width, h if h >= 0.0 else c.size.y)
	y += c.size.y + gap
	return c


## Words over the full width, as many lines as they need.
func text(words: String, font_size := UiTheme.SMALL, color := UiTheme.DIM, gap := GAP) -> Label:
	var l := UiTheme.label(scroll.content, font_size, color, true)
	l.text = Pc.words(words)
	y = UiTheme.stack([l] as Array[Label], Vector2(0, y), width, 0.0) + gap
	return l


func head(words: String) -> Label:
	y += HEAD_GAP
	return text(words, UiTheme.BODY, UiTheme.DIM)


func line() -> void:
	var r := ColorRect.new()
	r.color = UiTheme.IRON_DIM
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add(r, 2.0)


## Words on the left and what goes with them on the right, a thin line under both (css .qrow). Returns both labels.
func pair(words: String, beside: String, color := UiTheme.INK, words_color := UiTheme.INK) -> Array[Label]:
	var r := UiTheme.label(scroll.content, BODY, color)
	r.text = beside
	var w := UiTheme.text_width(r, beside, BODY)
	r.position = Vector2(width - w, y + 8.0)
	var l := _beside(words, w, 60.0)
	l.add_theme_color_override("font_color", words_color)
	return [l, r]


## The same with a gold-edged button there: something waits for you.
func pair_button(words: String, on_button: String, press: Callable) -> UiTheme.TouchButton:
	var b := UiTheme.TouchButton.new()
	b.text = on_button
	b.font_size = BODY
	b.due = true
	b.pressed.connect(press)
	scroll.content.add_child(b)
	b.size = Vector2(UiTheme.text_width(b, on_button, BODY) + 46.0, 82.0)
	b.position = Vector2(width - b.size.x, y + 7.0)
	_beside(words, b.size.x, 98.0)
	return b


func _beside(words: String, taken: float, least: float) -> Label:
	var l := UiTheme.label(scroll.content, BODY, UiTheme.INK, true)
	l.text = words
	var h := UiTheme.stack([l] as Array[Label], Vector2(0, y), width - taken - 15.0, 0.0) - y
	var tall := maxf(least, h + 16.0)
	l.position.y = y + roundf((tall - h) / 2.0)
	y += tall
	line()
	y -= GAP
	return l


## Words on a plate of their own (css .gemtip).
func note(words: String) -> void:
	var plate := Panel.new()
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.add_theme_stylebox_override("panel", UiTheme.box(UiTheme.WELL_FULL, UiTheme.IRON))
	scroll.content.add_child(plate)
	var l := UiTheme.label(scroll.content, 24, UiTheme.INK, true)
	l.text = Pc.words(words)
	var end := UiTheme.stack([l] as Array[Label], Vector2(15, y + 12.0), width - 30.0, 0.0) + 12.0
	plate.position = Vector2(0, y)
	plate.size = Vector2(width, end - y)
	y = end + GAP


func button(words: String, press: Callable, main := false, h := 82.0) -> UiTheme.TouchButton:
	var b := UiTheme.TouchButton.new()
	b.text = words
	b.main = main
	b.pressed.connect(press)
	add(b, h)
	return b


## A setting with a few answers: beside its words when it's short, under them when it isn't (stack).
func choice(words: String, choices: Array, now: Variant, pick: Callable, stack := false) -> UiSeg:
	var seg := UiSeg.new(choices, now)
	seg.picked.connect(func(v: Variant) -> void:
		seg.turn_on(v)
		pick.call(v))
	if stack:
		text(words, 26, UiTheme.INK, 6.0)
		add(seg, UiSeg.H, 14.0)
		return seg
	var l := UiTheme.label(scroll.content, 26, UiTheme.INK)
	l.text = words
	l.position = Vector2(0, y + 18.0)
	scroll.content.add_child(seg)
	seg.position = Vector2(width - SIDE_W, y)
	seg.size = Vector2(SIDE_W, UiSeg.H)
	y += UiSeg.H + GAP
	return seg


func slider(low: float, high: float, by: float, now: float, move: Callable, done_with := Callable()) -> UiSlider:
	var s := UiSlider.new(low, high, by)
	s.set_value(now)
	s.moved.connect(move)
	if done_with.is_valid():
		s.let_go.connect(done_with)
	add(s, UiSlider.H)
	return s


## The page is full: tells the scroll how tall it came out.
func done(top := true) -> void:
	scroll.fit(y + 4.0, top)
