class_name Party
extends Node
## Playing together, as the game's main scene and the Group page see it: Host, Join, Leave, who is here and what to say about it.
## Holds the line (NetLink) and whichever half this phone is: HostSession (the game runs here) or GuestAuthority (it runs there).
## MPGODOT1's pilot: two phones, the crossroads, walking and fighting. slice.gd makes one and steps the rules through it.

signal changed                       # the Group page has something new to show

const AREA := "crossroads"           # the pilot's one area
const QUIET_S := 6.0                 # the host hasn't spoken: say so
const GONE_S := 30.0                 # ...and this long: home

enum { OFF, OPENING, WAITING, JOINING, ON }

var now := OFF
var code := ""
var note := ""                       # what is happening, or what went wrong
var bad := false                     # ...in red
var slice: Node
var make_link: Callable              # a test hands in its own line
var _link: NetLink
var _host: HostSession
var _guest: GuestAuthority
var _quiet := false


func setup(s: Node) -> void:
	slice = s
	slice.state.events.listen(func(kind: StringName, d: Dictionary) -> void:
		if d.get("player", -1) != slice.me:
			return
		if kind == &"together_stay":
			slice.hud.say("You are playing together: this test stays at the crossroads. Leave the group to travel (Menu, Group).", UiTheme.FRESH)
		elif kind == &"together_wait":
			slice.hud.say("That waits until you are back in your own game. This test is for walking and fighting.", UiTheme.FRESH))


func works() -> bool:
	return make_link.is_valid() or WebLink.works()


func is_guest() -> bool:
	return _guest != null


func is_host() -> bool:
	return _host != null


## Everyone else in the game with you.
func friends() -> Array[PlayerModel]:
	var out: Array[PlayerModel] = []
	if now == ON:
		for pid: int in slice.state.players:
			if pid != slice.me:
				out.append(slice.state.players[pid])
	return out


# ---------- What the Group page asks ----------

func host() -> void:
	if now != OFF:
		return
	if slice.state.map.id != AREA:
		_say_bad("Walk to the crossroads first: this test only works there.")
		return
	_start(OPENING, "Opening your game...")
	_link.host()


func join(with: String) -> void:
	if now != OFF:
		return
	if with.length() != 4:
		_say_bad("Type the 4 letters from the other phone.")
		return
	code = with
	_start(JOINING, "Looking for game %s..." % with)
	_link.join(with)


## You leave, or change class: back to your own game.
func leave(why := "", is_bad := false) -> void:
	if now == OFF:
		return
	var was_guest := _guest != null
	if was_guest:
		_link.send(0, var_to_bytes(["bye"]))
		_link.drop(0)
	if _host:
		_host.close()
	else:
		_link.close()
	_link = null
	_host = null
	_guest = null
	now = OFF
	code = ""
	note = why
	bad = is_bad
	if was_guest:
		_home()
	if why != "":
		slice.hud.say(why, Color("#ff8a80") if is_bad else UiTheme.FRESH)
	changed.emit()


func _start(what: int, words: String) -> void:
	_link = make_link.call() if make_link.is_valid() else WebLink.new()
	now = what
	note = words
	bad = false
	changed.emit()


func _say_bad(words: String) -> void:
	note = words
	bad = true
	changed.emit()


# ---------- Every frame, every tick ----------

## slice.gd's rules tick.
func step(dt: float) -> void:
	if _host:
		_host.before_step(dt)
	slice.auth.step(dt)
	if _host:
		_host.after_step()


func _process(_delta: float) -> void:
	if _link == null:
		return
	for n: Array in _link.take():
		_news(n)
		if _link == null:
			return
	if _guest:
		if _guest.quiet > GONE_S:
			leave("The other phone stopped answering. You are back in your own game.", true)
		elif (_guest.quiet > QUIET_S) != _quiet:
			_quiet = not _quiet
			note = "Waiting for the other phone..." if _quiet else ""
			slice.hud.say(note if _quiet else "The other phone is back.", UiTheme.FRESH)
			changed.emit()


func _news(n: Array) -> void:
	match n[0]:
		"step":
			if now != ON:
				note = n[1]
				changed.emit()
		"fail":
			leave(n[1], true)
		"code":
			code = n[1]
			_host = HostSession.new(slice.state, slice.auth, _link, slice.me)
			_host.joined = _came
			_host.left = _went
			now = WAITING
			note = "Waiting for a friend."
			changed.emit()
		"open":
			if now == JOINING:
				_knock()
		"close":
			if _host:
				_host.closed(n[1])
			elif _guest:
				leave("Lost the other phone. You are back in your own game.", true)
			elif now == JOINING:
				leave("Could not reach that game.", true)
		"data":
			if _host:
				_host.data(n[1], n[2])
			else:
				_from_host(n[2])


# ---------- Host ----------

func _came(p: PlayerModel) -> void:
	HeroSet.of(p.cls.id)
	now = ON
	note = ""
	slice.hud.say("%s (level %d) joined your game." % [p.cls.display_name, p.lvl], UiTheme.BETTER)
	slice.hud.banner.show_words("%s joined" % p.cls.display_name, "You are playing together", UiTheme.BETTER)
	changed.emit()


func _went(words: String) -> void:
	now = WAITING
	note = "Waiting for a friend."
	slice.hud.say(words, UiTheme.FRESH)
	changed.emit()


# ---------- Guest ----------

## The line is open: who we are, and our character as it is saved.
func _knock() -> void:
	note = "Found it. Coming in..."
	changed.emit()
	slice.keeper.save_now()
	var p: PlayerModel = slice.state.player(slice.me)
	var mine := SaveSchema.pack(slice.state, p)
	mine.erase("explored")                       # big, and stays on this phone
	_link.send(0, var_to_bytes(["hello", BuildStamp.ID, p.cls.id, mine, slice.state.time]))


func _from_host(packet: PackedByteArray) -> void:
	var m: Variant = bytes_to_var(packet) if packet.size() >= 8 else null
	if not m is Array or m.is_empty():
		return
	match m[0]:
		"no":
			leave(str(m[1]), true)
		"bye":
			leave("The other phone closed its game. You are back in your own.")
		"welcome":
			if now == JOINING and m.size() == 6:
				_into(m)
		_:
			if _guest:
				_guest.data(m)


## Into the host's game: the same GameState (every listener holds it), emptied, with the host's word for everything in it.
## ["welcome", our id, area, the host's clock, where we stand, the host's id]
func _into(m: Array) -> void:
	var s: GameState = slice.state
	var p := s.player(slice.me)
	Talk.close(s, p)                             # the wizard was in the middle of a sentence: he waits at home
	if not s.enter_area(m[2]):
		leave("That area isn't on this phone.", true)
		return
	s.players.clear()
	s.mobs.clear()                               # the host's monsters come instead
	p.pets.clear()
	p.decoy = null
	Travel.place(s, p, m[4])
	p.id = m[1]
	p.visitor = true
	s.players[p.id] = p
	s.time = m[3]
	_guest = GuestAuthority.new(s, _link, p.id, m[3])
	slice.auth = _guest
	slice.router.auth = _guest
	now = ON
	note = ""
	PlayerSwitch.follow(slice, p.id)
	slice.show_area()
	slice.hud.windows.close()
	slice.hud.banner.show_words("Playing together", "You are in your friend's game", UiTheme.BETTER)
	slice.hud.say("You joined. The monsters here are shared, and you both get paid for every kill.", UiTheme.BETTER)
	changed.emit()


## Back to our own game, with everything we earned.
func _home() -> void:
	slice.keeper.save_now()
	var s: GameState = slice.state
	var cls: StringName = s.player(slice.me).cls.id
	s.players.clear()
	s.mobs.clear()
	slice.auth = HostAuthority.new(s)
	slice.auth.dev = true
	slice.router.auth = slice.auth
	PlayerSwitch.follow(slice, PlayerSwitch.load_player(s, slice.keeper, cls))
	slice.show_area()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and _link:
		_link.close()
