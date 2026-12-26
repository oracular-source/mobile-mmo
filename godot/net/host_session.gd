class_name HostSession
extends RefCounted
## The host's half of playing together: friends' characters live in this phone's GameState like the host's own, their requests go
## in through the same Authority, and after every step what changed goes out to them. Rules code knows nothing of it.
## A guest walks on their own phone and says where they stand; here their character walks after that spot through the ordinary
## rules, so walls, casts broken by walking and the rest work as always.

const EVERY := 2                     # rules ticks between packets: 15 a second
const FAR_EVERY := 30                # monsters nobody is near: once a second
const NEAR := 420.0                  # map px
const JUMP := 8.0                    # moved more than this in one tick = the rules put them there (blink, respawn)
const LOST := 40.0                   # this far from where they say they are: put there
const LATE_S := 0.4                  # stood still this long and still not there: put there
const SILENT_S := 30.0
const MAX := 2                       # the pilot: two phones (NET.max is 8)
## What a friend may ask for in the pilot. The rest (townsfolk, the stone, the Dev buttons) stays on their own phone's world.
const MAY: Array[Intent.Kind] = [Intent.Kind.SET_TARGET, Intent.Kind.CAST_SLOT, Intent.Kind.CAST_ABILITY, Intent.Kind.AUTO_ATTACK, Intent.Kind.SIT,
	Intent.Kind.RESPAWN, Intent.Kind.WEAR, Intent.Kind.UNWEAR, Intent.Kind.PET, Intent.Kind.OPTION, Intent.Kind.OPTION_VALUE, Intent.Kind.TARGET_STEP,
	Intent.Kind.SET_SLOT, Intent.Kind.SWAP_SLOTS, Intent.Kind.PICK_FORK, Intent.Kind.MOUNT, Intent.Kind.WINDOW]

var state: GameState
var auth: Authority
var link: NetLink
var me := -1
var guests := {}                     # who (the line) -> {pid, at, moving, head, seq, late, heard}
var joined: Callable                 # (PlayerModel): someone came in
var left: Callable                   # (words)
var _was := {}                       # "p3", "o3", "m17", "q9" -> what they were last sent
var _events: Array = []
var _own := {}                       # pid -> events only they need
var _known := {}                     # ids of monsters and pets the guests have
var _tick := 0
var _before := {}


func _init(s: GameState, a: Authority, l: NetLink, my_id: int) -> void:
	state = s
	auth = a
	link = l
	me = my_id
	s.held = true
	s.events.listen(_hear)


func close() -> void:
	for who: int in guests.keys():
		_out(who, "")
	state.held = false
	state.events.listeners.erase(_hear)
	link.close()


func _hear(kind: StringName, d: Dictionary) -> void:
	if guests.is_empty():
		return
	var e := [kind, NetCodec.enc(d)]
	if kind in NetCodec.OWN_EVENTS and d.has("player"):
		if d.player != me:
			(_own.get_or_add(d.player, []) as Array).append(e)
	else:
		_events.append(e)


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
	elif m[0] in ["at", "ask"] and m.size() >= 5:
		_at(g, m)
		if m[0] == "ask" and m.size() == 6:
			_ask(g, m[5])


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
	var p := SaveSchema.unpack_here(state, load(PlayerSwitch.CLASSES % m[2]), m[3], state.time - float(m[4]))
	Travel.place(state, p, state.paths.nearest_open(p, state.player(me).pos() + Vector2(16, 6)))
	Combat.arrive_safe(state, p)
	guests[who] = {"pid": p.id, "at": p.pos(), "moving": false, "head": Vector2.ZERO, "seq": 0, "late": 0.0, "heard": 0.0}
	_was.clear()                                 # everybody is told everything once more: simple, and joining is rare
	_known.clear()
	link.send(who, var_to_bytes(["welcome", p.id, state.map.id, state.time, p.pos(), me]))
	if joined.is_valid():
		joined.call(p)


## ["at" / "ask", which jump of ours they have seen, spot, walking, which way]
func _at(g: Dictionary, m: Array) -> void:
	if m[1] is int and m[1] == g.seq and m[2] is Vector2 and (m[2] as Vector2).is_finite() and m[3] is bool and m[4] is Vector2 and (m[4] as Vector2).is_finite():
		g.at = m[2]
		g.moving = m[3]
		g.head = (m[4] as Vector2).limit_length(1.0)


func _ask(g: Dictionary, packed: Variant) -> void:
	var i := NetCodec.unpack_intent(packed)
	var p := state.player(g.pid)
	if i == null or p == null or not i.kind in MAY:
		return
	if not g.moving and i.kind != Intent.Kind.RESPAWN:   # they stand still there: a spell mustn't break on our last few steps
		_put(p, g.at)
	auth.submit(p.id, i)


# ---------- Round every rules tick ----------

func before_step(dt: float) -> void:
	for who: int in guests.keys():
		var g: Dictionary = guests[who]
		g.heard += dt
		if g.heard > SILENT_S:
			_out(who, "lost the connection")
			continue
		var p := state.player(g.pid)
		_follow(p, g, dt)
		_before[g.pid] = p.pos()


func _follow(p: PlayerModel, g: Dictionary, dt: float) -> void:
	p.goal = Vector2.INF
	p.steer = Vector2.ZERO
	if p.dead:
		return
	var off := p.pos().distance_to(g.at)
	g.late = 0.0 if g.moving or off < 0.5 else float(g.late) + dt
	if off > LOST or g.late > LATE_S:
		_put(p, g.at)
	elif g.moving:
		p.steer = (g.at + g.head * 8.0 - p.pos()).normalized()   # a little ahead of him, so the last steps don't turn back
		p.sit = false
	elif off >= 0.5:
		if off < 2.5:
			_put(p, g.at)
		else:
			p.steer = (g.at - p.pos()).normalized()


func _put(p: PlayerModel, at: Vector2) -> void:
	if not state.map.blocked(at.x, at.y):
		p.x = at.x
		p.y = at.y


func after_step() -> void:
	for who: int in guests:
		var g: Dictionary = guests[who]
		var p := state.player(g.pid)
		if p.pos().distance_to(_before.get(g.pid, p.pos())) > JUMP:
			g.seq += 1
			g.at = p.pos()
			g.moving = false
			(_own.get_or_add(g.pid, []) as Array).append([&"@jump", {"seq": g.seq, "at": g.at}])
	_tick += 1
	if _tick % EVERY == 0 and not guests.is_empty():
		_send()


func _send() -> void:
	var all := {"t": state.time, "p": {}, "m": {}, "q": {}, "e": _events}
	var ids := {}
	for pid: int in state.players:
		var p: PlayerModel = state.players[pid]
		var c := _moved("p%d" % pid, p, _public(p))
		if not c.is_empty():
			if c.has("lvl") or not _known.has(pid):
				c["cls"] = p.cls.id
			all.p[pid] = c
		ids[pid] = true
		for q in p.pets:
			ids[q.id] = true
			c = _moved("q%d" % q.id, q, NetCodec.fields(q, NetCodec.PET_HOME))
			if not c.is_empty():
				all.q[q.id] = c
	for m in state.mobs:
		ids[m.id] = true
		if _known.has(m.id) and not _near(m) and (_tick / EVERY + m.id) % (FAR_EVERY / EVERY) != 0:
			continue
		var c := _moved("m%d" % m.id, m, NetCodec.fields(m, NetCodec.MOB_HOME))
		if not _known.has(m.id):
			c["type"] = m.type
			c["sp"] = m.sp.index if m.sp and state.spawns.has(m.sp) else -1
		if not c.is_empty():
			all.m[m.id] = c
	var gone := _known.keys().filter(func(id: int) -> bool: return not ids.has(id))
	if not gone.is_empty():
		all["gone"] = gone
		for id: int in gone:
			for k: String in ["p", "o", "m", "q"]:
				_was.erase(k + str(id))
	_known = ids
	for k: String in ["grounds", "hazards"]:
		var v: Variant = NetCodec.enc(state.get(k))
		if _was.get(k) != v:
			_was[k] = v
			all[k] = v
	var packet := var_to_bytes(["all", all])
	for who: int in guests:
		var p := state.player(guests[who].pid)
		var own := NetCodec.changes(p, NetCodec.OWN, _was.get_or_add("o%d" % p.id, {}))
		var mine: Array = _own.get(p.id, [])
		if not own.is_empty() or not mine.is_empty():
			link.send(who, var_to_bytes(["own", own, mine]))
		link.send(who, packet)
	_events = []
	_own.clear()


## A model's changes, its spot as one value.
func _moved(key: String, a: Actor, list: Array[StringName]) -> Dictionary:
	var was: Dictionary = _was.get_or_add(key, {})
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


func _near(m: MobModel) -> bool:
	if m.state == &"chase" or m.dead:
		return true
	for who: int in guests:
		if m.pos().distance_to(state.player(guests[who].pid).pos()) < NEAR:
			return true
	return false


# ---------- Going ----------

func _out(who: int, why: String) -> void:
	if not guests.has(who):
		return
	var p := state.player(guests[who].pid)
	guests.erase(who)
	if why != "left the game":
		link.send(who, var_to_bytes(["bye"]))
	link.drop(who)
	_own.erase(p.id)
	_before.erase(p.id)
	PlayerSwitch.take_out(state, p)
	if why != "" and left.is_valid():
		left.call("%s %s." % [p.cls.display_name, why])
