class_name StableWindow
extends UiWindow
## The stable master's window (js/mount.js horseCard): what a horse costs and what is still missing, the Buy button, the four
## colours as pictures; once it's yours, how it works. He does the talking in the talk panel. Also the words the log, the
## banner and the pop over your head say about horses. Written again only when something in it changed.

signal buy_pressed
signal coat_pressed(coat: StringName)

const COAT_H := 134.0
const GAP := 11.0

var _coats: Array[CoatButton] = []
var _buy: UiTheme.TouchButton
var _shown: Array = []                   # what it was last written from


## One horse colour: its picture and name, edged when it's yours.
class CoatButton:
	extends UiTheme.TouchButton

	var coat := ""

	func _draw() -> void:
		draw_style_box(UiTheme.box(Color("#26221a") if main else UiTheme.BUTTON, UiTheme.COPPER if main else UiTheme.IRON), Rect2(Vector2.ZERO, size))
		var to := get_global_transform_with_canvas()          # whole screen pixels, as UiTheme.draw_icon
		var s := maxf(0.01, to.get_scale().x)
		var zoom := maxf(1.0, floorf(134.0 * s / 35.0)) / s
		var at := to.affine_inverse() * (to * Vector2(size.x / 2.0, size.y - 38.0)).round()
		if HorsePics.tex:
			draw_set_transform(at, 0.0, Vector2(zoom, zoom))
			HorsePics.of("back_%s_e" % coat).put(self, Vector2.ZERO, 0)
			draw_set_transform(Vector2.ZERO)
		var w := UiTheme.text_width(self, text, UiTheme.BODY)
		draw_string(get_theme_default_font(), Vector2((size.x - w) / 2.0, size.y - 11.0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.BODY, Color.WHITE if main else UiTheme.INK)


func _build() -> void:
	title = "Stable master"
	fits = true
	panel_h = 760.0                      # a little more than the web's 47%, so Buy is in sight without sliding


## You walked off (as far as his talk panel lets you), or something it shows changed. A few comparisons a frame, only while open.
func _watch(_delta: float) -> void:
	var p := state.player(me)
	var f := Folk.here(state, &"stable")
	if p == null or p.dead or f == null or f.pos().distance_to(p.pos()) > Talk.FAR:
		close()
	elif _now(p) != _shown:
		stale()


func _heard(kind: StringName, d: Dictionary) -> void:
	super(kind, d)
	if kind == &"area_changed":
		close()


static func _now(p: PlayerModel) -> Array:
	return [p.horse.own, p.horse.coat, p.horse.auto, p.copper, Mounts.iris_down(p)]


static func _can_buy(p: PlayerModel) -> bool:
	return not p.horse.own and Mounts.iris_down(p) and p.copper >= Mounts.price()


func _fill(top: bool) -> void:
	var p := state.player(me)
	if p == null:
		return
	if not _warming:
		HorsePics.ready_up()
	_shown = _now(p)
	var own: bool = p.horse.own == 1
	var pg := UiPage.new(scroll)
	pg.y = 4.0 - UiPage.HEAD_GAP
	pg.head("Your horse" if own else "A horse")
	if own:
		pg.pair("Speed", "%sx" % str(Mounts.speed()))
		pg.text("Tap Mount (top right) or stay out of fights for %s seconds and you climb on by yourself. A hit, a spell or an attack gets you off." % str(TownData.horse().autoMount), 24)
	else:
		var short := Mounts.price() - p.copper
		var dead := Mounts.iris_down(p)
		pg.pair("Speed", "%sx, comes when you call" % str(Mounts.speed()))
		pg.pair("Price", "%s copper" % _num(Mounts.price()), UiTheme.COPPER)
		pg.pair("You have", "%s copper%s" % [_num(p.copper), " · %s to go" % _num(short) if short > 0 else ""], UiTheme.WARN if short > 0 else UiTheme.BETTER)
		pg.pair("Brother Iris", "Dead" if dead else "Must be killed first", UiTheme.BETTER if dead else UiTheme.WARN)
	pg.head("Which one today?" if own else "Pick one")
	_pick_coat(pg, p)
	if own:
		_buy = null
	else:
		_buy = pg.button("Buy horse", func() -> void:
			if _can_buy(state.player(me)):
				buy_pressed.emit())
		_buy.font_size = UiPage.BODY
		_buy.modulate.a = 1.0 if _can_buy(p) else 0.45
	pg.done(top)


func _pick_coat(pg: UiPage, p: PlayerModel) -> void:
	_coats.clear()
	var all: Array = TownData.horse().coats
	var w := (pg.width - GAP * (all.size() - 1)) / all.size()
	for i in all.size():
		var b := CoatButton.new()
		b.coat = all[i][0]
		b.text = all[i][1]
		b.main = b.coat == p.horse.coat
		b.position = Vector2(i * (w + GAP), pg.y)
		b.size = Vector2(w, COAT_H)
		b.pressed.connect(func() -> void: coat_pressed.emit(StringName(b.coat)))
		scroll.content.add_child(b)
		_coats.append(b)
	pg.y += COAT_H + 19.0


static func _num(n: int) -> String:
	var t := str(n)
	for i in range(t.length() - 3, 0, -3):
		t = t.insert(i, ",")
	return t


# ---------- What is said about horses ----------

## The log's line for an event, "" = nothing to say.
static func words(kind: StringName, d: Dictionary, p: PlayerModel) -> String:
	match kind:
		&"mounted":
			return "" if d.why == &"auto" else "You whistle, and your horse is there."
		&"dismounted":
			return {&"manual": "You send your horse off. It comes back after your next fight, or tap Mount.",
				&"hit": "The hit knocks you off your horse!"}.get(d.why, "")
		&"mount_refused":
			return "You can't call your horse in a fight." if d.why == &"fight" else "Your horse won't follow you down here."
		&"horse_refused":
			return "The horse costs %d copper; you have %d." % [Mounts.price(), p.copper] if d.why == &"copper" else ""
		&"horse_changed":
			if d.what == &"bought":
				return "You buy your first horse for %d copper! Tap Mount (top right) to ride; a hit knocks you off." % Mounts.price()
			if d.what == &"dev":
				return "Dev: you own a horse now. It comes by itself after a few calm seconds."
	return ""


## The big banner for an event: [title, line, colour], [] = none.
static func banner(kind: StringName, d: Dictionary) -> Array:
	if kind == &"horse_changed" and d.what == &"bought":
		return ["Your first horse", "Tap Mount, or stay out of fights for %s seconds" % str(TownData.horse().autoMount), UiTheme.RARITY[&"orb"]]
	return []
