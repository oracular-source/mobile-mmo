class_name GroupPage
extends RefCounted
## The Menu's Group page (MPGODOT1's pilot): Host shows a code, Join takes one. The letters are buttons, because Godot's own
## text box doesn't bring up a phone's keyboard in the browser.

const LETTERS := "ABCDEFGHJKMNPQRSTUVWXYZ"   # no I, L or O: easy to read out loud
const ACROSS := 6
const KEY_H := 76.0
const GAP := 9.0

static var typing := false
static var typed := ""


static func fill(w: MenuWindow, pg: UiPage) -> void:
	var party: Party = w.party
	if party == null or not party.works():
		pg.text("Playing together works in the browser version.", 25, UiTheme.INK)
		return
	if party.now == Party.OFF:
		_off(w, pg, party)
		return
	typing = false
	if party.now == Party.OPENING or party.now == Party.JOINING:
		pg.text(party.note, 27, UiTheme.INK, 18.0)
		pg.button("Cancel", party.leave)
		return
	if party.is_host():
		pg.text("Your code", 24, UiTheme.DIM, 0.0)
		pg.text(" ".join(party.code.split()), 72, UiTheme.FRESH, 6.0)
		if party.now == Party.WAITING:
			pg.text("On the other phone: open the same page, Menu, Group, Join, and tap these letters.", 25, UiTheme.INK, 16.0)
			pg.text("Keep this phone's screen on. The game runs here.", 22, UiTheme.DIM, 16.0)
	else:
		pg.text("You are in your friend's game.", 27, UiTheme.INK, 12.0)
	if party.note != "" and party.now == Party.ON:
		pg.text(party.note, 24, UiTheme.FRESH, 12.0)
	for f: Dictionary in party.friends():
		pg.pair("%s, level %d" % [name_of(f), f.lvl], place_of(f))
	if not party.friends().is_empty():
		pg.text("Tap your friend, or their row under your health, to send them your heals. Tap again to heal yourself.", 22, UiTheme.DIM, 6.0)
	pg.y += 10.0
	pg.button("Close my game" if party.is_host() else "Leave", party.leave)


static func _off(w: MenuWindow, pg: UiPage, party: Party) -> void:
	if party.note != "":
		pg.text(party.note, 25, Color("#ff8a80") if party.bad else UiTheme.FRESH, 14.0)
	if typing:
		_keys(w, pg, party)
		return
	pg.text("Two phones, any area, together or apart. In the same area you fight the same monsters (tougher for two), and you both get the XP and your own loot.", 25, UiTheme.INK, 16.0)
	pg.button("Host", party.host, true)
	pg.button("Join", func() -> void:
		typing = true
		typed = ""
		party.note = ""
		w.stale())
	pg.text("In the dungeon everyone takes the stairs together. Healers can heal a friend: tap them. Not yet: more than two players. If you join, the townsfolk wait until you are home.", 22, UiTheme.DIM)


static func _keys(w: MenuWindow, pg: UiPage, party: Party) -> void:
	pg.text("The code on the other phone", 24, UiTheme.DIM, 0.0)
	pg.text(" ".join((typed + "____").left(4).split()), 60, UiTheme.FRESH, 10.0)
	var kw := (pg.width - GAP * (ACROSS - 1)) / ACROSS
	for i in LETTERS.length() + 1:
		var b := UiTheme.TouchButton.new()
		b.text = LETTERS[i] if i < LETTERS.length() else "<"
		b.font_size = 32
		pg.scroll.content.add_child(b)
		b.position = Vector2((kw + GAP) * (i % ACROSS), pg.y + (KEY_H + GAP) * (i / ACROSS))
		b.size = Vector2(kw, KEY_H)
		b.pressed.connect(func() -> void:
			if i == LETTERS.length():
				typed = typed.left(-1)
			elif typed.length() < 4:
				typed += LETTERS[i]
			if typed.length() == 4 and i < LETTERS.length():
				typing = false
				party.join(typed)
			w.stale())
	pg.y += (KEY_H + GAP) * ceilf((LETTERS.length() + 1) / float(ACROSS)) + 8.0
	pg.button("Back", func() -> void:
		typing = false
		w.stale())


static func name_of(f: Dictionary) -> String:
	return f.name if f.get("name", "") != "" else (load(PlayerSwitch.CLASSES % f.cls) as ClassDef).display_name


static func place_of(f: Dictionary) -> String:
	return str(Places.of(f.area).get("name", f.area))
