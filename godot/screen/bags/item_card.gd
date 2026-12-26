class_name ItemCard
extends Control
## The card at the foot of the bags (js/ui.js detailStrip) and under a Journal item (journalCard): what it is, its stats, how it
## compares to what you wear, and what you can do with it. Equip leads; Break down and Destroy stand apart on the right in red. A long
## one scrolls its words; the buttons always stay in sight. It only shows and says `act`; bags_window.gd asks the rules.

signal act(what: StringName)             # wear, unwear, enchant, move_enchant, sell, star, unstar, break_down, destroy, shut

const PAD := 15.0
const PIC := 60.0

var wear := ActButton.new()              # Equip / Take off
var enchant := ActButton.new()
var move := ActButton.new()
var sell := ActButton.new()
var star := ActButton.new()
var scrap := ActButton.new()             # Break down, or Smelt at the smith
var destroy := ActButton.new()
var shut := ActButton.new()              # the Journal's Close
var why: Label                           # why the last tap did nothing
var _all: Array[ActButton] = [enchant, wear, move, sell, star, shut, scrap, destroy]
var _id := &""
var _name: Label
var _sub: Label
var _body := UiScroll.new()
var _stats := FlowText.new()
var _vs := FlowText.new()
var _trick: Label
var _note: Label


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	_name = UiTheme.label(self, UiTheme.HEAD, UiTheme.INK, true)
	_sub = UiTheme.label(self, UiTheme.BODY, UiTheme.DIM, true)
	add_child(_body)
	_body.content.add_child(_stats)
	_body.content.add_child(_vs)
	_trick = UiTheme.label(_body.content, UiTheme.BODY, ItemWords.TRICK, true)
	_note = UiTheme.label(_body.content, UiTheme.BODY, UiTheme.DIM, true)
	why = UiTheme.label(_body.content, UiTheme.BODY, UiTheme.WARN, true)
	enchant.main = true
	scrap.warn = true
	destroy.warn = true
	destroy.text = "Destroy"
	sell.text = "Sell"
	shut.text = "Close"
	for b in _all:
		add_child(b)
	for q: Array in [[enchant, &"enchant"], [move, &"move_enchant"], [sell, &"sell"], [scrap, &"break_down"], [destroy, &"destroy"], [shut, &"shut"]]:
		q[0].pressed.connect(func() -> void: act.emit(q[1]))
	wear.pressed.connect(func() -> void: act.emit(&"wear" if wear.main else &"unwear"))
	star.pressed.connect(func() -> void: act.emit(&"unstar" if star.star == 2 else &"star"))


func _clear(id: StringName) -> void:
	_id = id
	for b in _all:
		b.visible = false
	for l: Label in [_name, _sub, _trick, _note, why]:
		l.text = ""
	_stats.set_pieces([])
	_vs.set_pieces([])
	queue_redraw()


## Only words: what just happened, or why not (the log is behind the window).
func say(text: String, color: Color) -> void:
	_clear(&"")
	_sub.text = text
	_sub.add_theme_color_override("font_color", color)


## slot: it is worn there; empty = it is in your bags.
func show_item(s: GameState, p: PlayerModel, b: Dictionary, slot: StringName) -> void:
	var id := StringName(b.id)
	var it := UiTheme.item(id)
	var e: int = b.get("e", 0)
	var n: int = b.get("n", 1)
	_clear(id)
	_head(TownWords.named(id, e) + ("" if n == 1 else " ×%d" % n), it)
	if it == null:
		destroy.visible = true
		return
	var gear := it.slot != &""
	var what := "%s · %s%s" % [ItemWords.slot_name(it.slot), it.rarity, ItemWords.level(b.get("lv", 0))] if gear else it.description if it.description != "" else "Junk"
	_sub.text = what + (" · worn" if slot != &"" else " · sells for %d copper" % (it.value * n))
	if gear:
		_stats.set_pieces(FlowText.words(ItemWords.stats(b), UiTheme.INK) + ([["(+%s%%)" % ItemWords.num(e * float(TownData.shop().enchStep) * 100.0), UiTheme.DIM]] if e > 0 and slot != &"" else []))
		_trick.text = ItemWords.trick(p, it)
		_star(p.keep.has(id))
	if slot != &"":
		wear.visible = true
		wear.main = false
		wear.text = "Take off"
		_enchant(s, p, e)
	elif gear:
		_in_bags(s, p, b, it, p.keep.has(id))
	else:
		sell.visible = Services.can_sell(s, p)
		destroy.visible = true


## PC: the same card to look at while the mouse is on an item: no buttons, and what the mouse can do with it.
func look(s: GameState, p: PlayerModel, b: Dictionary, slot: StringName, keys: String, worn := false) -> void:
	show_item(s, p, b, slot)
	for a in _all:
		a.visible = false
	if worn:
		_sub.text = "You wear · " + _sub.text.trim_suffix(" · worn")
		_note.text = ""
	if keys != "":
		_note.text += ("\n" if _note.text != "" else "") + keys


func _in_bags(s: GameState, p: PlayerModel, b: Dictionary, it: ItemDef, starred: bool) -> void:
	wear.main = true
	wear.text = "Equip"
	wear.visible = Gear.can_wear(p, it.id)
	if wear.visible:
		_vs.set_pieces(ItemWords.against(p, b, it.slot))
	else:
		why.text = "Your class can't use this."
	var fee := Services.move_fee(p, b)       # so a new drop never feels like losing your +4
	if fee >= 0 and wear.visible:
		var e: int = p.worn[it.slot].e
		if Services.can_enchant(s, p):
			move.visible = true
			move.text = "Equip with +%d" % e
			move.sub = "%d copper" % fee
		else:
			_note.text = "At the gem cutter you can move your +%d onto this." % e
	if starred:
		_note.text += ("\n" if _note.text != "" else "") + "Starred: kept safe from selling, breaking down and auto-disenchant."
		return
	sell.visible = Services.can_sell(s, p)
	var smith := Services.smith_for(b) if Services.can_smith(s, p) else {}
	scrap.visible = true
	scrap.text = "Break down" if smith.is_empty() else "Smelt"
	scrap.sub = "%d dust" % Services.dust_for(b) if smith.is_empty() else "%d dust + %d copper" % [smith.dust, smith.copper]


## One orb and a fee that grows with each step; only at the gem cutter.
func _enchant(s: GameState, p: PlayerModel, e: int) -> void:
	var top := int(TownData.shop().enchMax)
	enchant.off = e >= top
	enchant.main = e < top
	enchant.sub = ""
	if e >= top:
		enchant.visible = true
		enchant.text = "+%d (max)" % top
	elif Services.can_enchant(s, p):
		var fee := Services.enchant_fee(p, e)
		enchant.visible = true
		enchant.text = "Enchant to +%d" % (e + 1)
		enchant.sub = "1 orb + %d copper" % fee if fee > 0 else "1 orb, no charge"
	elif Bags.in_squares(p, &"orb1") > 0:
		_note.text = "Enchant it at the gem cutter in Town 1."


func _star(on: bool) -> void:
	star.visible = true
	star.star = 2 if on else 1
	star.text = "Unstar" if on else "Star"


## A Journal item: the same lines, nothing to press but Close. Stats as that monster's drop has them, and what they grow to.
func show_found(p: PlayerModel, id: StringName, from: MonsterDef, got: bool) -> void:
	var it := UiTheme.item(id)
	_clear(id)
	_head(it.display_name, it)
	var lv := from.levels.y
	var gear := it.slot != &""
	_sub.text = "%s%s%s · from %s\n%s" % [ItemWords.slot_name(it.slot) + " · " if gear else "", it.rarity, ItemWords.level(lv), JournalPage.cap(from.display_name),
		"Found" if got else "Not found yet"]
	if gear:
		_stats.set_pieces(FlowText.words(ItemWords.stats({"id": id, "lv": lv}), UiTheme.INK))
		_trick.text = ItemWords.trick(p, it)
		if lv > 0 and lv < Gear.CAP:
			_note.text = "Stats grow with item level (the level of the mob that dropped it). At Lv %d: %s" % [Gear.CAP, ItemWords.stats({"id": id, "lv": Gear.CAP})]
	else:
		_note.text = it.description
	shut.visible = true


func _head(words: String, it: ItemDef) -> void:
	_name.text = words
	_name.add_theme_color_override("font_color", UiTheme.rarity_color(it.rarity) if it else UiTheme.INK)
	_sub.add_theme_color_override("font_color", UiTheme.DIM)


## Lays it out; `most` is how tall it may be before its words scroll. Returns its height.
func fit(width: float, most := INF) -> float:
	var inner := width - PAD * 2.0
	var x := PAD + (PIC + PAD if _id != &"" else 0.0)
	var y := UiTheme.stack([_name, _sub] as Array[Label], Vector2(x, PAD - 3.0), width - x - PAD, 0.0)
	y = maxf(y, PAD + PIC) if _id != &"" else y
	var in_y := 0.0
	for f: FlowText in [_stats, _vs]:
		if f.visible:
			f.position = Vector2(0, in_y)
			in_y += f.fit(inner - 10.0) + 2.0
	in_y = UiTheme.stack([_trick, _note, why] as Array[Label], Vector2(0, in_y), inner - 10.0, 2.0)
	var foot := ActButton.flow(_all, Vector2(PAD, 0), inner)
	var free := most - y - PAD - (foot + 12.0 if foot > 0.0 else 0.0) - 8.0
	_body.position = Vector2(PAD, y + 6.0)
	_body.size = Vector2(inner, clampf(in_y, 0.0, maxf(free, 60.0)))
	_body.fit(in_y, true)
	_body.visible = in_y > 0.0
	_body.mouse_filter = MOUSE_FILTER_STOP if _body.most() > 0.0 else MOUSE_FILTER_IGNORE   # all of it shows: a slide belongs to the page
	if in_y > 0.0:
		y += 6.0 + _body.size.y
	if foot > 0.0:
		ActButton.flow(_all, Vector2(PAD, y + 12.0), inner)
		y += 12.0 + foot
	size = Vector2(width, y + PAD)
	queue_redraw()
	return size.y


## Every letter and sign once, for the warm-up behind the veil.
func show_letters() -> void:
	_clear(&"gravemail")
	for l: Label in [_name, _sub, _trick, _note, why]:
		l.text = UiTheme.LETTERS
	_stats.set_pieces([[&"up"], [UiTheme.LETTERS, UiTheme.INK]])
	for b in _all:
		b.visible = true
	star.star = 2
	star.text = "Star"
	wear.text = "Equip"
	scrap.text = "Break down"
	scrap.sub = UiTheme.LETTERS


func _draw() -> void:
	draw_style_box(UiTheme.box(Color("#1c1c21"), UiTheme.IRON), Rect2(Vector2.ZERO, size))
	if _id != &"":
		UiTheme.draw_icon(self, _id, Vector2(PAD + PIC / 2.0, PAD + PIC / 2.0), 66.0)
