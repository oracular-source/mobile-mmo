class_name HostSession
extends RefCounted
## The host's half of playing together: friends' characters live in this phone's game like the host's own, their requests go
## in through the same Authority, and after every step what changed goes out to them. Rules code knows nothing of it, except that
## travel asks Worlds who goes where: every area somebody is in runs here, and each friend hears only of the one they are in (Room).
## A guest walks on their own phone and says where they stand; here their character walks after that spot through the ordinary
## rules, so walls, casts broken by walking and the rest work as always.

const EVERY := 2                     # rules ticks between packets: 15 a second
const FAR_EVERY := 30                # monsters nobody is near: once a second
const NEAR := 420.0                  # map px
const JUMP := 8.0                    # moved more than this in one tick = the rules put them there (blink, respawn)
const LOST := 40.0                   # this far from where they say they are: put there
const LATE_S := 0.4                  # stood still this long and still not there: put there
const SILENT_S := 30.0
const MAX := 2                       # two phones for now (NET.max is 8)
## What a friend may ask for. The rest (townsfolk, the stone, the Dev buttons) stays on their own phone's world.
const MAY: Array[Intent.Kind] = [Intent.Kind.SET_TARGET, Intent.Kind.CAST_SLOT, Intent.Kind.CAST_ABILITY, Intent.Kind.AUTO_ATTACK, Intent.Kind.SIT,
	Intent.Kind.RESPAWN, Intent.Kind.WEAR, Intent.Kind.UNWEAR, Intent.Kind.PET, Intent.Kind.OPTION, Intent.Kind.OPTION_VALUE, Intent.Kind.TARGET_STEP,
	Intent.Kind.SET_SLOT, Intent.Kind.SWAP_SLOTS, Intent.Kind.PICK_FORK, Intent.Kind.MOUNT, Intent.Kind.WINDOW, Intent.Kind.SUMMON, Intent.Kind.LEAVE_RUN,
	Intent.Kind.FRIEND]


## One area somebody is in, and what the friends in it have been told.
class Room:
	extends RefCounted
	var state: GameState
	var was := {}                    # "p3", "m17", "q9", "place" -> what they were last sent
	var events: Array = []
	var known := {}                  # ids of the monsters, pets and players they have
	var full := true                 # someone is new here: say everything once more
	var hear: Callable


var worlds: Worlds
var link: NetLink
var me := -1
var guests := {}                     # who (the line) -> {pid, at, moving, head, tap, seq, late, heard, trip}
var joined: Callable                 # (PlayerModel): someone came in
var left: Callable                   # (words)
var roster: Array = []               # everybody, wherever they are: {pid, cls, lvl, k, dead, area}
var _rooms := {}                     # GameState -> Room
var _own := {}                       # pid -> events only they need
var _own_was := {}                   # pid -> their own fields, as last sent
var _tick := 0
var _before := {}


func _init(s: GameState, a: Authority, l: NetLink, my_id: int) -> void:
	link = l
	me = my_id
	worlds = Worlds.new(s, a, my_id)
	worlds.made = _open_room
	worlds.ended = _close_room
	worlds.moved = _move_room
	_open_room(s)


func close() -> void:
	for who: int in guests.keys():
		_out(who, "")
	worlds.close()
	_close_room(worlds.main)
	link.close()


func _open_room(s: GameState) -> void:
	var r := Room.new()
	r.state = s
	r.hear = _hear.bind(r)
	s.events.listen(r.hear)
	_rooms[s] = r


func _close_room(s: GameState) -> void:
	if _rooms.has(s):
		s.events.listeners.erase(_rooms[s].hear)
		_rooms.erase(s)


## What was in one GameState is in another now: what its people know of it goes along.
func _move_room(from: GameState, to: GameState) -> void:
	var a: Room = _rooms[from]
	var b: Room = _rooms[to]
	b.was = a.was
	b.known = a.known
	b.events = a.events
	b.full = a.full
	a.was = {}
	a.known = {}
	a.events = []
	a.full = true


func _hear(kind: StringName, d: Dictionary, r: Room) -> void:
	if guests.is_empty():
		return
	if kind == &"area_changed":
		r.full = true
		for who: int in guests:
			if guests[who].pid == d.player:
				guests[who].trip = d.duplicate()
		return
	var e := [kind, NetCodec.enc(d)]
	if kind in NetCodec.OWN_EVENTS and d.has("player"):
		if d.player != me:
			(_own.get_or_add(d.player, []) as Array).append(e)
	else:
		r.events.append(e)


# ---------- What comes in (between ticks) ----------

func closed(who: int) -> void:
	_out(who, "lost the connection")


func data(who: int, packet: PackedByteArray) -> void:
	var m: Variant = bytes_to_var(packet) if packet.size() >= 8 else null
	if not m is Array or m.is_empty() or not m[0] is String:
		return
	if m[0] == "hello" and m.size() == 5:
		_hello(who, m)
		return
	var g: Dictionary = guests.get(who, {})
	if g.is_empty():
		return
	g.heard = 0.0
	if m[0] == "bye":
		_out(who, "left the game")
	elif m[0] in ["at", "ask"] and m.size() >= 6:
		_at(g, m)
		if m[0] == "ask" and m.size() == 7:
			_ask(g, m[6])


## ["hello", build, class, their saved character, their clock]
func _hello(who: int, m: Array) -> void:
	if guests.has(who):
		return
	var no := ""
	if m[1] != BuildStamp.ID:
		no = "You are on different builds (%s and %s). Both reload the page, then try again." % [str(m[1]).left(16), BuildStamp.ID]
	elif guests.size() >= MAX - 1:
		no = "That game is full."
	elif not m[2] is StringName or not PlayerSwitch.has_class(m[2]) or not m[3] is Dictionary or not (m[4] is float or m[4] is int):
		no = "That character could not come in."
	if no != "":
		link.send(who, var_to_bytes(["no", no]))
		link.drop(who)
		return
	var s := worlds.main
	var p := SaveSchema.unpack_here(s, load(PlayerSwitch.CLASSES % m[2]), m[3], s.time - float(m[4]))
	Travel.place(s, p, s.paths.nearest_open(p, s.player(me).pos() + Vector2(16, 6)))
	Combat.arrive_safe(s, p)
	GroupSize.fit(s)
	guests[who] = {"pid": p.id, "at": p.pos(), "moving": false, "head": Vector2.ZERO, "tap": -1, "seq": 0, "late": 0.0, "heard": 0.0, "trip": {}}
	(_rooms[s] as Room).full = true
	link.send(who, var_to_bytes(["welcome", p.id, s.map.id, s.time, p.pos(), me]))
	_tell_roster()
	if joined.is_valid():
		joined.call(p)


## ["at" / "ask", which jump of ours they have seen, spot, walking, which way, the hole they tapped]
func _at(g: Dictionary, m: Array) -> void:
	if m[1] is int and m[1] == g.seq and g.trip.is_empty() and m[2] is Vector2 and (m[2] as Vector2).is_finite() and m[3] is bool \
			and m[4] is Vector2 and (m[4] as Vector2).is_finite() and m[5] is int:
		g.at = m[2]
		g.moving = m[3]
		g.head = (m[4] as Vector2).limit_length(1.0)
		g.tap = m[5]


func _ask(g: Dictionary, packed: Variant) -> void:
	var i := NetCodec.unpack_intent(packed)
	var s := worlds.of(g.pid)
	if i == null or s == null or not i.kind in MAY:
		return
	if not g.moving and i.kind != Intent.Kind.RESPAWN:   # they stand still there: a spell mustn't break on our last few steps
		_put(s, s.player(g.pid), g.at)
	(worlds.auths[s] as Authority).submit(g.pid, i)


# ---------- Round every rules tick ----------

func before_step(dt: float) -> void:
	for who: int in guests.keys():
		var g: Dictionary = guests[who]
		g.heard += dt
		if g.heard > SILENT_S:
			_out(who, "lost the connection")
			continue
		var s := worlds.of(g.pid)
		_follow(s, s.player(g.pid), g, dt)
		_before[g.pid] = s.player(g.pid).pos()


func _follow(s: GameState, p: PlayerModel, g: Dictionary, dt: float) -> void:
	p.goal = Vector2.INF
	p.steer = Vector2.ZERO
	if p.dead:
		return
	p.exit_tap = g.tap if g.tap < s.map.exits.size() else -1
	var off := p.pos().distance_to(g.at)
	g.late = 0.0 if g.moving or off < 0.5 else float(g.late) + dt
	if off > LOST or g.late > LATE_S:
		_put(s, p, g.at)
	elif g.moving:
		p.steer = (g.at + g.head * 8.0 - p.pos()).normalized()   # a little ahead of him, so the last steps don't turn back
		p.sit = false
	elif off >= 0.5:
		if off < 2.5:
			_put(s, p, g.at)
		else:
			p.steer = (g.at - p.pos()).normalized()


func _put(s: GameState, p: PlayerModel, at: Vector2) -> void:
	if not s.map.blocked(at.x, at.y):
		p.x = at.x
		p.y = at.y


## After the host's own area has stepped: the others, then what everyone must hear.
func after_step(dt: float) -> void:
	worlds.step(dt)
	for who: int in guests:
		var g: Dictionary = guests[who]
		var p := worlds.of(g.pid).player(g.pid)
		if not g.trip.is_empty():
			_arrived(who, g, p)
		elif p.pos().distance_to(_before.get(g.pid, p.pos())) > JUMP:
			g.seq += 1
			g.at = p.pos()
			g.moving = false
			(_own.get_or_add(g.pid, []) as Array).append([&"@jump", {"seq": g.seq, "at": g.at}])
	_tick += 1
	if _tick % 30 == 0:
		_tell_roster()
	if _tick % EVERY == 0:
		for r: Room in _rooms.values():
			_send(r)


## They walked into another area: before anything about it.
func _arrived(who: int, g: Dictionary, p: PlayerModel) -> void:
	g.seq += 1
	g.at = p.pos()
	g.moving = false
	g.tap = -1
	var s := worlds.of(p.id)
	link.send(who, var_to_bytes(["area", s.map.id, s.time, p.pos(), g.seq, g.trip]))
	g.trip = {}
	_own_was.erase(p.id)
	_tell_roster()


func _tell_roster() -> void:
	roster = []
	for s in worlds.all():
		for pid: int in s.players:
			var p: PlayerModel = s.players[pid]
			roster.append({"pid": pid, "name": p.char_name, "cls": p.cls.id, "lvl": p.lvl, "k": snappedf(p.hp / maxf(1.0, p.max_hp()), 0.01), "dead": p.dead, "area": s.map.id})
	for who: int in guests:
		link.send(who, var_to_bytes(["who", roster]))


func _send(r: Room) -> void:
	var s := r.state
	var here := guests.keys().filter(func(who: int) -> bool: return s.players.has(guests[who].pid))
	if here.is_empty():
		r.events = []
		r.full = true                                # whoever comes next is new
		return
	if r.full:
		r.was = {}
	var all := {"t": s.time, "p": {}, "m": {}, "q": {}, "e": r.events}
	var ids := {}
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		var c := _moved(r, "p%d" % pid, p, _public(p))
		if not c.is_empty():
			if r.full or c.has(&"lvl") or not r.known.has(pid):
				c["cls"] = p.cls.id
			all.p[pid] = c
		ids[pid] = true
		for q in p.pets:
			ids[q.id] = true
			c = _moved(r, "q%d" % q.id, q, NetCodec.fields(q, NetCodec.PET_HOME))
			if not c.is_empty():
				all.q[q.id] = c
	for m in s.mobs:
		ids[m.id] = true
		var new := r.full or not r.known.has(m.id)
		if not new and not _near(s, m) and (_tick / EVERY + m.id) % (FAR_EVERY / EVERY) != 0:
			continue
		var c := _moved(r, "m%d" % m.id, m, NetCodec.fields(m, NetCodec.MOB_HOME))
		if new:
			c["type"] = m.type
			c["sp"] = m.sp.index if m.sp and s.spawns.has(m.sp) else -1
		if m.boss:
			var b := NetCodec.plain(m.boss)
			_news(r, "b%d" % m.id, b)
			if not b.is_empty():
				c["boss"] = b
		if not c.is_empty():
			all.m[m.id] = c
	var gone := r.known.keys().filter(func(id: int) -> bool: return not ids.has(id))
	if r.full:                                       # someone who was here before may still hold them
		all["only"] = ids.keys()
	elif not gone.is_empty():
		all["gone"] = gone
	for id: int in gone:
		for k: String in ["p", "m", "q", "b"]:
			r.was.erase(k + str(id))
	r.known = ids
	r.full = false
	for k: String in ["grounds", "hazards"]:
		var v: Variant = NetCodec.enc(s.get(k))
		if r.was.get(k) != v:
			r.was[k] = v
			all[k] = v
	var place := NetCodec.place(s)
	_news(r, "place", place)
	if not place.is_empty():
		all["place"] = place
	var packet := var_to_bytes(["all", all])
	for who: int in here:
		var p := s.player(guests[who].pid)
		var own := NetCodec.changes(p, NetCodec.OWN, _own_was.get_or_add(p.id, {}))
		var mine: Array = _own.get(p.id, [])
		if not own.is_empty() or not mine.is_empty():
			link.send(who, var_to_bytes(["own", own, mine]))
		link.send(who, packet)
		_own.erase(p.id)
	r.events = []


## Leaves in `now` only what differs from last time.
func _news(r: Room, key: String, now: Dictionary) -> void:
	var was: Dictionary = r.was.get_or_add(key, {})
	for k: Variant in now.keys():
		if was.has(k) and was[k] == now[k]:
			now.erase(k)
		else:
			was[k] = now[k].duplicate(true) if now[k] is Dictionary or now[k] is Array else now[k]


## A model's changes, its spot as one value.
func _moved(r: Room, key: String, a: Actor, list: Array[StringName]) -> Dictionary:
	var was: Dictionary = r.was.get_or_add(key, {})
	var c := NetCodec.changes(a, list, was)
	var at := a.pos().snappedf(0.1)
	if was.get("at") != at:
		was["at"] = at
		c["at"] = at
	return c


static var _pub: Array[StringName] = []


static func _public(p: PlayerModel) -> Array[StringName]:
	if _pub.is_empty():
		_pub.assign(NetCodec.fields(p, NetCodec.HOME).filter(func(f: StringName) -> bool: return not f in NetCodec.OWN))
	return _pub


func _near(s: GameState, m: MobModel) -> bool:
	if m.state == &"chase" or m.dead or m.boss:
		return true
	for who: int in guests:
		var p := s.player(guests[who].pid)
		if p and m.pos().distance_to(p.pos()) < NEAR:
			return true
	return false


# ---------- Going ----------

func _out(who: int, why: String) -> void:
	if not guests.has(who):
		return
	var s := worlds.of(guests[who].pid)
	var p := s.player(guests[who].pid)
	guests.erase(who)
	if why != "left the game":
		link.send(who, var_to_bytes(["bye"]))
	link.drop(who)
	_own.erase(p.id)
	_own_was.erase(p.id)
	_before.erase(p.id)
	worlds.take_out(p)
	_tell_roster()
	if why != "" and left.is_valid():
		left.call("%s %s." % [p.called(), why])
