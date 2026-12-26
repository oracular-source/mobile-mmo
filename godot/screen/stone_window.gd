class_name StoneWindow
extends UiWindow
## The Seeing Stone's window (js/ui.js renderOrb, js/quest.js questCard): the quest with both parts and their Turn in
## buttons, orbs and dust, and what the stone breaks as you pick it up. Opened by the rules (`open_window`, "stone") or by
## open(). It sits low, so there is room above it for the wizard's words.

signal turn_in_pressed(part: StringName)
signal make_orb_pressed
signal auto_pressed(level: int)

const STONE_PX := 4.0
const SHARE := 0.47                       # of the page's height, at most (css max-height 47vh)
const AUTO_NEVER := " Only gear as you pick it up. Never what you wear, starred items, pinks, purples or enchanted items."
const ALL_DONE := "Brother Iris is gone. The wizard will call you when he needs you again."
const BOTH := "Both parts count at the same time; turn each in here as soon as it's done."
const GEM_TIP := "First time?\nTake your Enchant Orb to the gem cutter in Town 1 and tap them. They will walk you through your first enchant."
const DUST_TIP := "Break down gear you don't need (tap it in your bags) to get dust. Enchanting itself happens at the gem cutter."

var _face := Control.new()                # the stone in the title bar
var _seen_eye := -1
var _turn_in := {}                        # part -> its button, while it has one


func _build() -> void:
	title = "Seeing Stone"
	fits = true
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.draw.connect(_draw_face)
	_panel.add_child(_face)


func _heads() -> void:
	super()
	if _title:
		_face.position = Vector2(_title.position.x - 8.0, 16)
		_title.position.x += 60.0


func layout(page_size: Vector2) -> void:
	panel_h = roundf(page_size.y * SHARE)
	super(page_size)


func _heard(kind: StringName, d: Dictionary) -> void:
	super(kind, d)
	if kind in [&"quest_changed", &"town_changed", &"bags_changed", &"level_up"]:
		stale()


func _watch(_d: float) -> void:
	if SeeingStone.eye() != _seen_eye:
		_seen_eye = SeeingStone.eye()
		_face.queue_redraw()


func _draw_face() -> void:
	var s := maxf(0.01, _face.get_global_transform_with_canvas().get_scale().x)
	SeeingStone.draw(_face, SeeingStone.Frame.REST, SeeingStone.eye(), Rect2(Vector2.ZERO, Vector2.ONE * SeeingStone.CELL * maxf(1.0, roundf(STONE_PX * s)) / s))


func _fill(top: bool) -> void:
	var p := state.player(me)
	if p == null:
		return
	_turn_in.clear()
	var pg := UiPage.new(scroll)
	var q := Quests.current(p)
	pg.y = 4.0 - UiPage.HEAD_GAP
	pg.head("Quest" if q.is_empty() else "Quest: " + str(q.name))
	pg.text(ALL_DONE if q.is_empty() else str(q.intro), UiPage.BODY, UiTheme.INK)
	for part in Quests.PARTS:
		if Quests.has_part(q, part):
			_part(pg, p, q, part)
	if not q.is_empty():
		pg.y += 10.0
		var all := Quests.PARTS.all(func(k: StringName) -> bool: return not Quests.has_part(q, k) or Quests.done(p, k))
		pg.text(BOTH + ("" if all else " The map marks where to go."), 24, UiTheme.DIM, 16.0)
	if not p.stone.gem_tip:
		pg.note(GEM_TIP)
	var need := int(TownData.shop().dustPerOrb)
	pg.head("Orbs and dust")
	pg.text("Orbs %d · Dust %d/%d" % [Bags.in_squares(p, &"orb1"), p.dust, need], UiPage.BODY, UiTheme.rarity_color(&"orb"))
	var make := pg.button("Make orb · %d dust" % need, func() -> void: make_orb_pressed.emit())
	make.font_size = UiPage.BODY
	if p.dust < need:
		make.modulate.a = 0.45
		make.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pg.text(DUST_TIP, 24)
	pg.head("Auto-disenchant")
	var choices: Array = []
	for i in TownWords.AUTO.size():
		choices.append([i, TownWords.AUTO[i]])
	var seg := UiSeg.new(choices, p.auto_dust)
	seg.font_size = 23
	seg.picked.connect(func(v: Variant) -> void: auto_pressed.emit(int(v)))
	pg.add(seg, 82.0)
	pg.text(TownWords.AUTO_WHAT[p.auto_dust] + (AUTO_NEVER if p.auto_dust > 0 else ""), 24)
	pg.done(top)


## One part of the quest: its words and count, and what it pays or the button that hands it in.
func _part(pg: UiPage, p: PlayerModel, q: Dictionary, part: StringName) -> void:
	var words := Quests.count_text(q[String(part)], int(p.quest[Quests.COUNT[part]]))
	var pay := Quests.xp(state, p, part)
	if Quests.turned_in(p, part):
		pg.pair(words, "turned in", UiTheme.DIM, UiTheme.DIM)
	elif Quests.done(p, part):
		_turn_in[part] = pg.pair_button(words, "Turn in · %d XP" % pay, func() -> void: turn_in_pressed.emit(part))
	else:
		pg.pair(words, "%d XP" % pay, UiTheme.COPPER)
