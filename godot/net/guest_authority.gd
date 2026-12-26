class_name GuestAuthority
extends Authority
## A friend's phone in someone else's game. The host runs every monster and every hit; this puts what the host says into our own
## GameState, so the screen, the sound and the HUD read it exactly as when playing alone. Only our own walking happens here at
## once (the same steps the rules use), and we tell the host where we stand.

const SAY_EVERY := 2                 # ticks between "I'm here"
const STILL_EVERY := 30              # the same while standing
const GLIDE := 3                     # ticks to slide someone to their newest spot (packets come every 2)
const SNAP := 48.0
const MINE_POSES: Array[StringName] = [&"idle", &"walk", &"sit"]   # these we decide ourselves
## Our own requests the host doesn't take yet: townsfolk, the stone and the Dev buttons wait until we're home.
const LATER: Array[Intent.Kind] = [Intent.Kind.TAP_FOLK, Intent.Kind.TALK, Intent.Kind.SERVICE, Intent.Kind.TURN_IN, Intent.Kind.STONE, Intent.Kind.STABLE,
	Intent.Kind.DEV]

var link: NetLink
var me: int
var roster: Array = []               # everybody in the game, wherever they are (HostSession.roster)
var quiet := 0.0                     # seconds since the host's last word
var _inbox: Array = []
var _seq := 0
var _host_t := 0.0
var _aim := {}                       # id -> [spot, ticks left]
var _pose := {"pose": &"idle", "pose_at": 0.0, "pose_till": 0.0}   # ours, as the host last had it
var _ticks := 0
var _still := false


func _init(s: GameState, l: NetLink, my_id: int, host_time: float) -> void:
	super(s)
	link = l
	me = my_id
	_host_t = host_time


func data(m: Array) -> void:
	quiet = 0.0
	_inbox.append(m)


func submit(player_id: int, it: Intent) -> void:
	var p := state.player(me)
	if p == null or player_id != me:
		return
	if it.kind in LATER:
		if it.kind != Intent.Kind.TALK:
			state.events.emit(&"together_wait", {"player": me})
		return
	if it.kind in [Intent.Kind.MOVE_TO, Intent.Kind.STEER, Intent.Kind.STOP]:
		if not p.dead:
			HostAuthority.walk_intent(state, p, it)
		return
	if it.kind == Intent.Kind.SIT and it.on:
		p.goal = Vector2.INF
	if it.kind == Intent.Kind.CAST_SLOT and p.has_goal() and it.slot >= 0 and it.slot < p.loadout.size():
		var a := p.ability(p.loadout[it.slot])
		if a and a.cast_time > 0.0:                  # a cast bar stops a walk (cast.gd), and must do so before we take another step
			p.goal = Vector2.INF
	link.send(0, var_to_bytes(["ask"] + _here(p) + [NetCodec.pack_intent(it)]))


func _here(p: PlayerModel) -> Array:
	var walking := not p.dead and (p.steer != Vector2.ZERO or p.has_goal())
	return [_seq, p.pos(), walking, p.heading if walking else Vector2.ZERO, p.exit_tap]


func step(dt: float) -> void:
	var s := state
	var news := _inbox
	_inbox = []
	quiet += dt
	for m: Array in news:
		if m[0] == "own" and m.size() == 3:
			_own(m[1], m[2])
		elif m[0] == "all" and m.size() == 2:
			_all(m[1])
		elif m[0] == "area" and m.size() == 6:
			_area(m)
		elif m[0] == "who" and m.size() == 2:
			roster = m[1]
	_host_t += dt
	var off := _host_t - s.time
	s.time = _host_t if absf(off) > 0.5 else s.time + dt + clampf(off * 0.1, -dt * 0.5, dt)
	s.tick_n += 1
	var p := s.player(me)
	if p == null:
		return
	_walk(p, dt)
	_glide(dt)
	_clocks(p, dt)
	Explored.tick(s, p)
	_ticks += 1
	var here := _here(p)
	if _ticks % (SAY_EVERY if here[2] or not _still else STILL_EVERY) == 0:
		_still = not here[2]
		link.send(0, var_to_bytes(["at"] + here))


## Our own steps, as PlayerTick has them.
func _walk(p: PlayerModel, dt: float) -> void:
	p.moved = false
	if p.dead:
		return
	if p.stun_t > 0.0:
		p.stun_t = maxf(0.0, p.stun_t - dt)
		p.goal = Vector2.INF
		p.steer = Vector2.ZERO
	var run := PlayerTick.run_speed(state, p, dt)
	PlayerTick.steer_step(state, p, run, dt)
	PlayerTick.goal_step(state, p, run, dt)
	if p.moved:
		p.sit = false
	if not p.casting() and not p.lying:
		p.settle_pose(state.time, MonsterBehaviours.POSE_HOLD)
	if p.sit and not p.moved and p.pose == &"idle":
		p.pose = &"sit"


## Everyone else slides to where the host last had them.
func _glide(dt: float) -> void:
	for id: int in _aim.keys():
		var a := _actor(id)
		if a == null:
			_aim.erase(id)
			continue
		var g: Array = _aim[id]
		if g[1] > 0:
			a.x += (g[0].x - a.x) / g[1]
			a.y += (g[0].y - a.y) / g[1]
			g[1] -= 1
		if a.moved:
			a.walk += dt


## The clocks you watch run on between packets.
func _clocks(p: PlayerModel, dt: float) -> void:
	p.gcd = maxf(0.0, p.gcd - dt)
	p.swing_t = maxf(0.0, p.swing_t - dt)
	for k: StringName in p.cds:
		p.cds[k] = maxf(0.0, p.cds[k] - dt)
	for pid: int in state.players:
		var q: PlayerModel = state.players[pid]
		for k: StringName in q.buffs:
			q.buffs[k] = maxf(0.0, q.buffs[k] - dt)
		if q.casting():
			q.cast.time += dt * float(q.cast.speed)


func _actor(id: int) -> Actor:
	if state.players.has(id):
		return state.players[id]
	for pid: int in state.players:
		for q: PetModel in state.players[pid].pets:
			if q.id == id:
				return q
	return state.mob(id)


# ---------- The host's packets ----------

func _own(c: Dictionary, events: Array) -> void:
	var p := state.player(me)
	if p == null:
		return
	for f: StringName in c:
		if f in NetCodec.OWN:
			NetCodec.put(p, f, NetCodec.dec(c[f], state, p))
	for e: Array in events:
		if e[0] == &"@jump":                         # the rules moved us: a blink, a respawn
			_seq = e[1].seq
			p.x = e[1].at.x
			p.y = e[1].at.y
			p.goal = Vector2.INF
			p.steer = Vector2.ZERO
			p.wp = {}
		else:
			if e[0] == &"bar_opened":                # we lifted it: open for good in our own game too
				state.gates[str(e[1].id)] = 1
			state.events.emit(e[0], NetCodec.dec(e[1], state, p))


## Our character walked into another area: that one's map, empty, and then the host's word for what is in it. The event makes the
## screen draw it, as when playing alone.
## ["area", which, the host's clock, where we stand, which jump this is, the trip as area_changed tells it]
func _area(m: Array) -> void:
	var s := state
	var p := s.player(me)
	var steer := p.steer
	enter(s, m[1])
	s.players = {me: p}
	_aim.clear()
	_seq = m[4]
	_host_t = m[2]
	s.time = m[2]
	Travel.place(s, p, m[3])
	if m[5].get("joined", false):                    # over a joined border: still walking the way we were
		p.steer = steer
	s.events.emit(&"area_changed", m[5])


## That area, with nobody in it: its monsters and what has been opened there are the host's to tell.
static func enter(s: GameState, area: String) -> bool:
	s.forget_areas()
	if not s.enter_area(area):
		return false
	s.mobs.clear()
	return true


func _all(d: Dictionary) -> void:
	_host_t = d.t
	for id: int in d.p:
		_player(id, d.p[id])
	for id: int in d.m:
		_mob(id, d.m[id])
	for id: int in d.q:
		_pet(id, d.q[id])
	for id: int in d.get("gone", []):
		_gone(id)
	if d.has("only"):
		var keep: Array = d.only
		var had: Array = state.players.keys() + state.mobs.map(func(m: MobModel) -> int: return m.id)
		for pid: int in state.players:
			had.append_array(state.players[pid].pets.map(func(q: PetModel) -> int: return q.id))
		for id: int in had:
			if not keep.has(id):
				_gone(id)
	if d.has("place"):
		NetCodec.put_place(d.place, state)
	for k: String in ["grounds", "hazards"]:
		if d.has(k):
			(state.get(k) as Array).assign(NetCodec.dec(d[k], state, null))
	for e: Array in d.e:
		state.events.emit(e[0], NetCodec.dec(e[1], state, null))


func _player(id: int, c: Dictionary) -> void:
	var p := state.player(id)
	if p == null:
		if not c.has("cls") or not PlayerSwitch.has_class(c.cls):
			return
		p = PlayerModel.new()
		p.id = id
		p.cls = load(PlayerSwitch.CLASSES % c.cls)
		p.abilities = {}
		state.players[id] = p
	if c.has(&"lvl") or c.has(&"fork_pick"):         # first: a cast below may name an ability
		p.lvl = c.get(&"lvl", p.lvl)
		if c.has(&"fork_pick"):
			p.fork_pick = c[&"fork_pick"]
		p.rebuild_abilities()
	var was_dead := p.dead
	for f: StringName in c:
		if f in [&"cls", &"at"] or f in NetCodec.HOME:
			continue
		if id == me:
			if f in [&"moved", &"face", &"dir"] and (p.steer != Vector2.ZERO or p.has_goal()) or f == &"moved":
				continue
			if _pose.has(String(f)):
				_pose[String(f)] = c[f]
				continue
		NetCodec.put(p, f, NetCodec.dec(c[f], state, p))
	if id != me:
		_to(p, c)
		return
	if (c.has(&"pose") or c.has(&"pose_at")) and not _pose.pose in MINE_POSES:
		p.pose = _pose.pose
		p.pose_at = _pose.pose_at
	if c.has(&"pose_till"):
		p.pose_till = _pose.pose_till
	if was_dead and not p.dead:
		p.set_pose(&"idle", state.time)


func _mob(id: int, c: Dictionary) -> void:
	var m := state.mob(id)
	if m == null:
		if not c.has("type"):
			return
		m = MobModel.new()
		m.id = id
		m.type = c.type
		m.def = state.monster_def(c.type)
		m.boss = Bosses.make(c.type)
		if int(c.sp) >= 0 and int(c.sp) < state.spawns.size():
			m.sp = state.spawns[int(c.sp)]
			m.sp.mob = m
		m.x = c.at.x
		m.y = c.at.y
		state.mobs.append(m)
	for f: StringName in c:
		if f == &"boss":
			if m.boss:
				NetCodec.put_all(m.boss, c[f], state)
		elif not f in [&"type", &"sp", &"at"] and not f in NetCodec.MOB_HOME:
			NetCodec.put(m, f, NetCodec.dec(c[f], state, null))
	_to(m, c)


func _pet(id: int, c: Dictionary) -> void:
	var q := _actor(id) as PetModel
	if q == null:
		var owner := state.player(int(c.get(&"owner_id", -1)))
		if owner == null:
			return
		q = PetModel.new()
		q.id = id
		q.x = c.at.x
		q.y = c.at.y
		owner.pets.append(q)
	for f: StringName in c:
		if f != &"at" and not f in NetCodec.PET_HOME:
			NetCodec.put(q, f, NetCodec.dec(c[f], state, null))
	_to(q, c)


func _to(a: Actor, c: Dictionary) -> void:
	if not c.has("at"):
		return
	var at: Vector2 = c.at
	if a.pos().distance_to(at) > SNAP:
		a.x = at.x
		a.y = at.y
		_aim[a.id] = [at, 0]
	else:
		_aim[a.id] = [at, GLIDE]


func _gone(id: int) -> void:
	if id == me:
		return
	state.players.erase(id)
	for m in state.mobs:
		if m.id == id:
			state.mobs.erase(m)
			break
	for pid: int in state.players:
		var pets: Array[PetModel] = state.players[pid].pets
		for q: PetModel in pets.duplicate():
			if q.id == id:
				pets.erase(q)
