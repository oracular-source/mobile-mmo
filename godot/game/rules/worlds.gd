class_name Worlds
extends RefCounted
## Friends in different areas. One GameState is one area's live world; the host's phone keeps one for every area somebody is in and
## hands players over as they travel (Travel asks here instead of moving the area under everyone's feet). `main` is the host's own:
## the screen holds on to that object, so when the host moves on, what was in it moves out to another GameState, not the host.
##
## An area never runs twice: whoever arrives joins the ones already there. Dungeon 1 counts as one place: everyone in it is on the same
## floor, and changes floor together. What areas remember (opened chests, unbarred gates) is one memory for all of them.

var main: GameState
var host: int                        # the host's own player: always in `main`
var others: Array[GameState] = []
var auths := {}                      # GameState -> its HostAuthority
var moved: Callable                  # (from, to): what was in one GameState is now in the other
var made: Callable                   # (state)
var ended: Callable                  # (state)


func _init(s: GameState, a: Authority, host_id: int) -> void:
	main = s
	host = host_id
	auths[s] = a
	s.worlds = self


func close() -> void:
	for w in others.duplicate():
		_end(w)
	main.worlds = null
	GroupSize.fit(main)


func all() -> Array[GameState]:
	var out: Array[GameState] = [main]
	out.append_array(others)
	return out


func of(pid: int) -> GameState:
	for w in all():
		if w.players.has(pid):
			return w
	return null


## The areas the host isn't in, right after the host's own has stepped.
func step(dt: float) -> void:
	for w in others.duplicate():
		if others.has(w):
			w.time = main.time - dt              # one clock for all of them
			auths[w].step(dt)
			w.time = main.time


## A friend leaves the game.
func take_out(p: PlayerModel) -> void:
	var w := of(p.id)
	if w == null:
		return
	_let_go(w, p)
	if w != main and w.players.is_empty():
		_end(w)
	else:
		GroupSize.fit(w)


## Travel's asked trip, between ticks.
func trip(from: GameState, p: PlayerModel, t: Dictionary) -> void:
	if not AreaStore.has(t.to) or t.to == from.map.id:   # (only the Dev button asks for where you already are)
		return
	var was := Travel.leaving(from, p)
	var inside := from.map.instance
	var to_inside := _inside(from, t.to)
	if inside and to_inside:                         # stairs in the dungeon: everyone here goes along
		_floor(from, p, t, was)
		return
	var there: GameState = null
	for w in all():
		if w != from and w.map and (w.map.id == t.to or to_inside and w.map.instance):
			there = w
	if there == null and from.players.size() == 1:   # nobody stays, nobody waits: as when you play alone
		Travel.go(from, p, t.to, t.at, t)
		return
	var alone := from.players.size() == 1
	var run := from.run
	if alone and from.rooms:
		run.leaving(from)
	_let_go(from, p)
	if p.id == host:
		if not alone:
			_shift(from, _fresh())               # the ones who stay keep their world, in a GameState of its own
		elif run.on:
			run.close(from)
		if there:
			_shift(there, main)
			_drop(there)
		else:
			main.players[p.id] = p
			main.enter_area(t.to)
		there = main
	elif there == null:
		there = _fresh()
		there.players[p.id] = p
		there.enter_area(t.to)
	there.players[p.id] = p
	if inside:
		run.settle(there, p)                     # souls and the last chest come out with you
	Travel.land(there, p, was, t.to if there.map.id == t.to else "", t.at, t if there.map.id == t.to else {})
	GroupSize.fit(there)
	if p.id != host:
		if from != main and from.players.is_empty():
			if run.on:
				run.close(from)
			_end(from)
		else:
			GroupSize.fit(from)


func _floor(w: GameState, p: PlayerModel, t: Dictionary, was: Dictionary) -> void:
	var before := {}
	for pid: int in w.players:
		before[pid] = was if pid == p.id else Travel.leaving(w, w.players[pid])
	if not w.enter_area(t.to):
		return
	for pid: int in w.players:
		Travel.land(w, w.players[pid], before[pid], t.to, t.at, t if pid == p.id else {})


## Is that area a floor of the dungeon? (Its map says so once loaded.)
func _inside(s: GameState, area: String) -> bool:
	return s.has_instance(area)


## Out of that world: nothing there keeps fighting them. Their pets live on them and come along.
func _let_go(w: GameState, p: PlayerModel) -> void:
	w.players.erase(p.id)
	GroundEffects.remove_all(w, p.id)
	for m in w.mobs:
		m.threat.erase(p.id)
		m.pet_threat.erase(p.id)
		if m.state == &"chase" and not Combat.hated(m):
			m.state = &"return"


func _fresh() -> GameState:
	var w := GameState.new(main.tuning)
	w.rng.seed_to(main.rng.pick(range(1, 1000000)))
	w.share(main)
	w.worlds = self
	var a := HostAuthority.new(w)
	auths[w] = a
	others.append(w)
	if made.is_valid():
		made.call(w)
	return w


## Everything in one world, whoever is in it included, into another.
func _shift(from: GameState, to: GameState) -> void:
	if from.run.on:
		from.run.rehear(from, to)
	to.take_all(from)
	if moved.is_valid():
		moved.call(from, to)


func _end(w: GameState) -> void:
	if w.run.on:
		w.run.close(w)
	_drop(w)


func _drop(w: GameState) -> void:
	others.erase(w)
	auths.erase(w)
	w.worlds = null
	if ended.is_valid():
		ended.call(w)
