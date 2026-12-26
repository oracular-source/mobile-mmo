class_name GearPage
extends Control
## The bags' first page (js/ui.js renderChar, tab char): you in the middle of what you wear, your numbers, your 16 squares, coin and
## orbs, and what you can do here with all of it (sell junk, smelt, break down, orbs). Built once; `refresh` writes it again.

signal chosen(i: int)                    # a square: the worn slots first (Gear.SLOTS), then the bags
signal asked(what: StringName)           # a button

const GAP := 9.4
const LEFT: Array[StringName] = [&"head", &"neck", &"chest", &"hands", &"legs", &"feet"]
const RIGHT: Array[StringName] = [&"weapon", &"offhand", &"ring"]
const ROW := 34.0

var squares := BagSquares.new()
var doll := BagDoll.new()
var junk := ActButton.new()
var smelt := ActButton.new()
var mode := ActButton.new()
var auto := ActButton.new()
var make := ActButton.new()
var buy := ActButton.new()
var got_it := ActButton.new()
var waiting: Label
var _foot := FlowText.new(24)
var _tip: Label
var _tip_box := Rect2()
var _numbers: Array = []                 # [name, value]
var _numbers_y := 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(squares)
	add_child(doll)
	add_child(_foot)
	_tip = UiTheme.label(self, UiTheme.BODY, UiTheme.INK, true)
	waiting = UiTheme.label(self, 24, UiTheme.WARN)
	for q: Array in [[junk, &"sell_junk"], [smelt, &"smelt_all"], [mode, &"mode"], [auto, &"auto_dust"], [make, &"make_orb"], [buy, &"buy_orb"], [got_it, &"gem_tip"]]:
		add_child(q[0])
		q[0].pressed.connect(func() -> void: asked.emit(q[1]))
	got_it.text = "Got it"
	make.text = "Make orb · %d dust" % TownData.shop().dustPerOrb
	buy.text = "Buy orb · %d copper" % TownData.shop().orbPrice
	for s in Gear.SLOTS:
		squares.names.append(ItemWords.slot_name(s))
	squares.can_drag = true
	squares.chosen.connect(func(i: int) -> void: chosen.emit(i))


## screen_h: the page's height; a tall phone gets larger squares (css --slot). Returns how tall it came out.
func refresh(s: GameState, p: PlayerModel, width: float, screen_h: float, breaking: bool) -> float:
	var css := screen_h / UiTheme.CSS
	var slot := 112.0 if css >= 820.0 else 105.0 if css > 760.0 else 94.0
	if Pc.on:
		slot = 97.0
	var rects: Array[Rect2] = []
	rects.resize(Gear.SLOTS.size())
	for i in LEFT.size():
		@warning_ignore("integer_division")
		rects[Gear.SLOTS.find(LEFT[i])] = Rect2(Vector2(i % 2, i / 2) * (slot + GAP), Vector2(slot, slot))
	for i in RIGHT.size():
		rects[Gear.SLOTS.find(RIGHT[i])] = Rect2(width - slot, i * (slot + GAP), slot, slot)
	doll.position = Vector2((slot + GAP) * 2.0, 0)
	doll.size = Vector2(width - (slot + GAP) * 3.0, slot * 3.0 + GAP * 2.0)
	doll.show_you(p)
	_count(p)
	_numbers_y = doll.size.y + 12.0
	var y := _numbers_y + ceilf(_numbers.size() / 3.0) * ROW + 20.0
	y = _gem_tip(s, p, y, width)
	y = BagSquares.rows(rects, Bags.SIZE, Vector2(0, y), width, 105.0 if css >= 820.0 and not Pc.on else 94.0)
	squares.rects = rects
	squares.size = Vector2(width, y)
	squares.stars = p.keep
	squares.items.clear()
	squares.marks.clear()
	for k in Gear.SLOTS:
		squares.items.append(p.worn.get(k, {}))
		squares.marks.append("")
	for b in p.bags:
		squares.items.append(b)
		squares.marks.append(Gear.compare(p, b))
	squares.queue_redraw()
	y += 8.0
	waiting.visible = not p.over.is_empty()
	if waiting.visible:
		waiting.text = "%d more waiting: free a square" % p.over.size()
		waiting.position = Vector2(0, y)
		y += ROW + 2.0
	_foot.position = Vector2(0, y)
	_foot.set_pieces(_purse(s, p))
	y += _foot.fit(width) + 10.0
	y = _buttons(s, p, y, width, breaking)
	size = Vector2(width, y)
	queue_redraw()
	return y


func _count(p: PlayerModel) -> void:
	_numbers = [["HP", str(int(p.max_hp()))]]
	if p.cls.has_mana:
		_numbers.append(["Mana", str(int(p.max_mp()))])
	for k: StringName in ItemWords.NAMES:
		_numbers.append([ItemWords.NAMES[k], ItemWords.num(p.stat(k))])
	_numbers.append(["Crit", ItemWords.num(Rules.crit_chance(p) * 100.0) + "%"])


## The gem cutter's walk through your first enchant, until you have done one or said Got it.
func _gem_tip(s: GameState, p: PlayerModel, y: float, width: float) -> float:
	var on := Services.first_enchant(s, p)
	got_it.visible = on
	_tip_box = Rect2()
	_tip.text = ""
	if on:
		var sh := TownData.shop()
		_tip.text = Pc.words("Your first enchant\n1. Tap a piece of gear you are wearing (the squares around your picture).\n2. Tap Enchant to +1 below. It costs 1 Enchant Orb and %d copper, and it never fails.\nEach step makes the item %d%% stronger, up to +%d." % [
			sh.enchFee[0], roundi(float(sh.enchStep) * 100.0), sh.enchMax])
	var end := UiTheme.stack([_tip] as Array[Label], Vector2(15, y + 12), width - 30.0, 0.0)
	if not on:
		return y
	got_it.position = Vector2(15, end + 10)
	got_it.size = Vector2(width - 30.0, ActButton.H)
	_tip_box = Rect2(0, y, width, end + 10 + ActButton.H + 15 - y)
	return _tip_box.end.y + 14.0


static func _purse(s: GameState, p: PlayerModel) -> Array:
	var used := p.bags.filter(func(b: Dictionary) -> bool: return not b.is_empty()).size()
	var orbs := Bags.in_squares(p, &"orb1")
	var ink := Color("#c9c4b8")
	var out: Array = [["Bags %d/%d      " % [used, Bags.SIZE], ink], ["%d copper      " % p.copper, UiTheme.COPPER]]
	if orbs or p.dust or p.stone.orb or Services.can_buy_orb(s, p):
		out.append(["Orbs %d · Dust %d/%d      " % [orbs, p.dust, TownData.shop().dustPerOrb], ink])
	if orbs and not Services.can_enchant(s, p):
		out.append(["Enchant at the gem cutter", UiTheme.DIM])
	return out


func _buttons(s: GameState, p: PlayerModel, y: float, width: float, breaking: bool) -> float:
	junk.visible = Services.can_sell(s, p)
	if junk.visible:
		var c := Services.junk_worth(p)
		junk.off = c == 0
		junk.text = "Sell all junk · %d copper" % c if c > 0 else "No junk to sell"
	smelt.visible = Services.can_smith(s, p)
	if smelt.visible:
		var got := Services.smelt_worth(p)
		smelt.off = got.n == 0
		smelt.text = "Smelt blues and pinks (%d) · %d dust + %d copper" % [got.n, got.dust, got.copper] if got.n > 0 else "No blues or pinks to smelt"
	mode.visible = p.stone.orb > 0
	mode.warn = breaking
	mode.text = Pc.words("Tap gear to break down · Done") if breaking else "Break down gear…"
	auto.visible = mode.visible
	auto.text = "Auto: " + String(TownWords.AUTO[p.auto_dust]).to_lower()
	make.visible = p.dust >= int(TownData.shop().dustPerOrb)
	buy.visible = Services.can_buy_orb(s, p)
	for row: Array in [[junk], [smelt], [mode, auto], [make, buy]]:
		var on := row.filter(func(b: ActButton) -> bool: return b.visible)
		if on.is_empty():
			continue
		var wide := on.map(func(b: ActButton) -> float: return b.room())
		var each := (width - 11.0 * (on.size() - 1)) / on.size()
		var x := 0.0
		for i in on.size():                  # even halves, unless one's words need more
			var w: float = each if on.size() == 1 or wide.max() <= each else wide[i] + (width - 11.0 - wide[0] - wide[1]) / 2.0
			on[i].position = Vector2(roundf(x), y)
			on[i].size = Vector2(roundf(w), ActButton.H)
			on[i].queue_redraw()
			x += w + 11.0
		y += ActButton.H + 11.0
	return y


func _draw() -> void:
	var font := get_theme_default_font()
	var third := (size.x + 22.0) / 3.0
	for i in _numbers.size():
		@warning_ignore("integer_division")
		var at := Vector2(i % 3 * third + 8.0, _numbers_y + i / 3 * ROW + 25.0)
		draw_string(font, at, _numbers[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 24, UiTheme.DIM)
		draw_string(font, at, _numbers[i][1], HORIZONTAL_ALIGNMENT_RIGHT, third - 36.0, 24, UiTheme.INK)
	if _tip_box.has_area():
		draw_style_box(UiTheme.box(Color("#1c1c21"), Color("#6a665c")), _tip_box)
