class_name Tutorial
extends RefCounted
## The wizard meets a brand-new character at the crossroads campfire, gives them the Seeing Stone, walks them round everyone
## in Town 1 and lets them put on and enchant a ring by doing it (js/tutorial.js). Words and routes: TownData.tut().
##
## p.tut.s is the step: "" (never had one), "hi", "ask" ("I know" / "Show me", from the second character on), "skip", "stone",
## "walk" (he leads the way to stop p.tut.n), "stop" (everyone talks there), "done". It is saved, so closing the game, dying or
## playing another class picks up at the same step. A talk cut short starts again from its first line; what you have already
## done in a lesson skips itself. What isn't saved is in p.tour (tour_model.gd). Never rolls the dice.
##
## Everything here is about the player it is handed, but his BODY stands in GameState.folk, which everyone in the area shares:
## fine alone. With friends each player on the tour needs a wizard only they see and hear.
##
## Events: `tut_changed` {player, s, n} (saves); `tut_gift` {player, what, id}: stone, ring, ring_worn, orbs, or bag_mark (look
## at your bags); `close_window` {player, window}: he shuts it for you.

const WIZARD := &"wizard"
const CROSS := "crossroads"
const TOWN := "town1"
const EARLY: Array[String] = ["hi", "ask", "skip", "stone"]   # before he sets off: you're both by the campfire
const HEAR := 60.0                   # map px: he starts talking once you're this close
const BACK_Y := 30.0                 # tiles: waiting inside the gate, you're lost only north of this
const CAMP_TILE := Vector2i(23, 27)  # where the map points when he isn't in your area: his campfire, or Town 1's gate
const GATE_TILE := Vector2i(25, 40)


static func on(p: PlayerModel) -> bool:
	return p.tut.s != "" and p.tut.s != "done"


## A brand-new character, or the Dev menu's "Wizard's tour" (what you own and your quests stay as they are). again: another
## character on this phone has been through it, so he asks first.
static func start(s: GameState, p: PlayerModel, again: bool) -> void:
	p.tut = {"s": "hi", "n": 0, "called": {}}
	p.tour = TourModel.new()
	resume(s, p, again)
	_changed(s, p)


## A saved character comes back into the game. Before he set off, the scene at the campfire is set up again; after that you
## carry on from where you stood.
static func resume(s: GameState, p: PlayerModel, again: bool) -> void:
	p.tour.again = again
	p.tut.n = clampi(p.tut.n, 0, _tour().size() - 1)
	if p.tut.s not in EARLY:
		return
	if s.map.id != CROSS:
		s.enter_area(CROSS)
	Travel.place(s, p, _px(TownData.tut().you))
	p.dir = 1
	p.face = Vector2.RIGHT
	p.at_exit = -1
	p.exit_guard = -1
	_stand(s, p, _px(TownData.tut().him))
	Combat.arrive_safe(s, p)


static func tick(s: GameState, p: PlayerModel, dt: float) -> void:
	if not on(p) or p.dead:
		return
	var w := Folk.here(s, WIZARD)
	if w != p.tour.him:                              # another area, or this one afresh: he starts from the stop before
		p.tour.him = w
		p.tour.led = false
		p.tour.here = -1
	match p.tut.s:
		"walk":
			_lost(s, p, _lead(s, p, w, dt), dt)
		"stop":
			_lost(s, p, _host(s, p, w) if s.map.id == TOWN else null, dt)
		_:
			_welcome(s, p, w)


## Nothing picks a fight with you while he shows you round (js/combat.js noticeRange). Hit something and it fights back.
static func peaceful(s: GameState, p: PlayerModel) -> bool:
	return on(p) and s.map.id in [CROSS, TOWN]


# ---------- What the rest of the game asks ----------

## You tapped a townsperson. True = the tour handled it. During it nobody else talks: whoever has a window still opens it,
## without a word, and never over a talk.
static func folk_tapped(s: GameState, p: PlayerModel, f: FolkModel) -> bool:
	if f.kind == WIZARD:
		_ask_him(s, p, f)
		return true
	if p.tut.s == "stop" and _stop(p).lines.any(func(l: Dictionary) -> bool: return l.get("who", "") == String(f.kind)):
		var w := Folk.here(s, WIZARD)
		if w:
			_ask_him(s, p, w)
		return true
	if s.map.id not in [CROSS, TOWN]:
		return false
	if f.kind in [&"stable", &"bank", &"gems", &"marrow"] and not Talk.is_open(p):
		Folk.open_window(s, p, Folk.WINDOW[f.kind])
	return true


## The Seeing Stone was tapped (or the quest line beside it) during the tour. Quests.stone_tapped asks here first.
static func stone_tapped(s: GameState, p: PlayerModel) -> void:
	if not on(p):
		return
	var w := Folk.here(s, WIZARD)
	if w and w.pos().distance_to(p.pos()) < float(TownData.tut().far):
		_ask_him(s, p, w)
	elif not Talk.is_open(p):
		_call(s, p)


## At the gem cutter during the tour: the two enchants are free and work anywhere by the stall.
static func free_enchant(p: PlayerModel) -> bool:
	return p.tut.s == "stop" and _stop(p).has("teach")


## At the banker during the tour: the bank opens wherever you stand.
static func at_bank(p: PlayerModel) -> bool:
	return p.tut.s == "stop" and _stop(p).has("bank")


## The quest line under your health while the tour is on; "" until you carry the stone.
static func goal(p: PlayerModel) -> String:
	if not on(p) or p.tut.s in ["hi", "ask"] or not p.stone.orb:
		return ""
	return "Follow the wizard" if p.tut.s == "walk" else str(_stop(p).goal) if p.tut.s == "stop" else "Talk to the wizard"


## What to tap next, for the glow: portrait, bag:<item id>, wear, worn:ring, enchant, close, or empty. It works the way out
## from wherever you are, so a wrong tap or a closed window only moves the glow.
static func hint(p: PlayerModel) -> StringName:
	if p.visitor:                                    # in a friend's game: the tour waits at home
		return &""
	var l := _line(p)
	if l.has("bag"):
		return &"portrait"
	if not l.has("do"):
		return &""
	if l.do == "shut":
		return &"close"
	if p.window != &"bags":
		return &"portrait"
	if _wears_ring(p):
		return &"enchant" if p.window_pick == &"ring" else &"worn:ring"
	var id := _ring(p)
	if Bags.in_squares(p, id) == 0:
		return &""                                   # no free square for it yet
	return &"wear" if p.window_pick == id else StringName("bag:" + id)


## Where he is, for the map: {area, x, y} in tiles, {} = no tour. In the other area, the way there.
static func mark(s: GameState, p: PlayerModel) -> Dictionary:
	if not on(p):
		return {}
	var w := Folk.here(s, WIZARD)
	var early: bool = p.tut.s in EARLY
	if w and (s.map.id == CROSS if early else s.map.id == TOWN or p.tut.s == "walk"):
		return {"area": s.map.id, "x": floori(w.x / GameMap.T), "y": floori(w.y / GameMap.T)}
	var at := CAMP_TILE if early else GATE_TILE
	return {"area": CROSS, "x": at.x, "y": at.y}


# ---------- The steps ----------

## By the campfire: he talks whenever you're near.
static func _welcome(s: GameState, p: PlayerModel, w: FolkModel) -> void:
	if p.tut.s == "skip" and p.talk.has("tour") and p.talk.i >= 1:
		_skip_gifts(s, p)                            # as he says so
	if s.map.id != CROSS:
		return
	if w == null:
		w = _stand(s, p, _px(TownData.tut().him))
	if not Talk.is_open(p) and w.pos().distance_to(p.pos()) < HEAR:
		_say(s, p, w)


## The walk: he leads, and stops to wait when you fall behind. At the crossroads he walks through the gate and waits just
## inside; go into town ahead of him and he's already there. Returns him, null = not here.
static func _lead(s: GameState, p: PlayerModel, w: FolkModel, dt: float) -> FolkModel:
	var t := TownData.tut()
	var n: int = p.tut.n
	var in_town := s.map.id == TOWN
	if not in_town and (s.map.id != CROSS or n > 0):
		return null
	p.tour.walk_t += dt
	var way := _way(_stop(p).way if in_town else t.cross)
	if w == null and not in_town and not p.tour.through:
		w = _stand(s, p, way[_nearest(way, p.pos())])
	if w == null:
		return null
	if not w.walking() and not p.tour.led:
		if in_town and (n == 0 or p.tour.here != n - 1):   # just inside the gate, or at the stop before
			_stand(s, p, way[0] if n == 0 else _end_of(n - 1))
		p.tour.led = true
		var from := (0 if n > 0 else 1) if in_town else _nearest(way, w.pos()) + 1
		var pid := p.id
		Folk.walk(w, way.slice(from), s.tuning.player_speed, func(st: GameState) -> void: _arrived(st, st.player(pid)))
	if w.walking():
		w.hold = w.pos().distance_to(p.pos()) > float(t.go if w.hold else t.wait)
	if n == 0 and p.tour.walk_line < t.walk.size() and p.tour.walk_t >= float(t.walk[p.tour.walk_line].at) and not Talk.is_open(p):
		Talk.open(s, p, w, [t.walk[p.tour.walk_line].text], {"auto": float(t.walkRead)})
		p.tour.walk_line += 1
	return w


static func _arrived(s: GameState, p: PlayerModel) -> void:
	if p == null or p.tut.s != "walk":
		return
	if s.map.id == TOWN:
		p.tour.here = p.tut.n
		_go(s, p, "stop")
	else:
		p.tour.through = true                        # he stands there until you're over the line too


## At a stop: they talk once you're there, and a line that teaches something waits until you've done it.
static func _host(s: GameState, p: PlayerModel, w: FolkModel) -> FolkModel:
	if w == null:
		return null
	if p.tour.here != p.tut.n:                       # the game was closed here: he's still at the same stop
		p.tour.here = p.tut.n
		_stand(s, p, _end_of(p.tut.n))
	var st := _stop(p)
	if not Talk.is_open(p) and w.pos().distance_to(p.pos()) < HEAR and (st.has("teach") or st.has("bank") or p.window == &""):
		_say(s, p, w)
	var l := _line(p)
	if l.is_empty():
		return w
	_hand_over(s, p)
	match l.get("give", ""):
		"close":
			if not p.tour.bags_shut:
				p.tour.bags_shut = true
				if p.window != &"":
					s.events.emit(&"close_window", {"player": p.id, "window": p.window})
					p.window = &""
					p.window_pick = &""
		"bank":
			if not p.tour.bank_shown:                # opens by itself for a quick look
				p.tour.bank_shown = true
				Folk.open_window(s, p, &"bank")
	if l.has("bag") and not p.tour.bag_mark:
		p.tour.bag_mark = true
		s.events.emit(&"tut_gift", {"player": p.id, "what": &"bag_mark", "id": &""})
	# Right after putting the ring on, its card is already open: then the next line says just "Now tap Enchant."
	var i: int = p.talk.i + 1
	if i < st.lines.size() and st.lines[i].has("open"):
		p.talk.lines[i].text = _words(p, st.lines[i])
	if l.has("do") and _done(p, l.do):
		Talk.next(s, p)
	return w


## Opens (or picks up again) the talk this step is on.
static func _say(s: GameState, p: PlayerModel, w: FolkModel) -> void:
	var t := TownData.tut()
	match p.tut.s:
		"hi":
			_talk(s, p, w, t.hi, func(st: GameState, q: PlayerModel, _pick: int) -> void:
				_go(st, q, "ask" if q.tour.again else "stone")
				_say(st, q, w))
		"ask":
			_talk(s, p, w, [t.ask], func(st: GameState, q: PlayerModel, pick: int) -> void:
				_go(st, q, "skip" if pick == 0 else "stone")
				_say(st, q, w), t.askBtn)
		"skip":
			_talk(s, p, w, t.skip, func(st: GameState, q: PlayerModel, _pick: int) -> void:
				_skip_gifts(st, q)
				q.stone.gem_tip = 1
				if w.visiting:                       # through the gate and on to his orb by himself
					Folk.walk(w, _way(t.cross.slice(1) + t.alone), 0.0, func(g: GameState) -> void: g.folk.erase(Folk.here(g, WIZARD)))
				_end(st, q))
		"stone":
			_give_stone(s, p)
			_talk(s, p, w, t.stone, func(st: GameState, q: PlayerModel, _pick: int) -> void:
				q.tour.walk_t = 0.0
				q.tour.walk_line = 0
				q.tour.through = false
				_go(st, q, "walk"))
		"stop":
			var lines: Array = _stop(p).lines.map(func(l: Dictionary) -> Dictionary:
				var f := Folk.here(s, StringName(l.get("who", "wizard")))
				return {"who": f if f else w, "text": _words(p, l), "wait": l.has("do"), "act": l.has("act")})
			_talk(s, p, w, lines, func(st: GameState, q: PlayerModel, _pick: int) -> void:
				if q.tut.n < _tour().size() - 1:
					_go(st, q, "walk", q.tut.n + 1)
				else:
					Folk.walk(w, _way(t.home))       # back to his orb
					_end(st, q))


## One of the step's own talks. then: only when it was read to the end, and still on that step.
static func _talk(s: GameState, p: PlayerModel, w: FolkModel, lines: Array, then: Callable, buttons := []) -> void:
	var step: String = p.tut.s
	var opts := {"tour": true, "then": func(st: GameState, q: PlayerModel, finished: bool, pick: int) -> void:
		if finished and q.tut.s == step:
			then.call(st, q, pick)}
	if not buttons.is_empty():
		opts.buttons = buttons
	Talk.open(s, p, w, lines, opts)


## You tapped him: a word on the walk, else the talk he's here for.
static func _ask_him(s: GameState, p: PlayerModel, w: FolkModel) -> void:
	if Talk.is_open(p):
		return
	if p.tut.s == "walk":
		Talk.open(s, p, w, [TownData.tut().nag], {"auto": 2.0})
	else:
		_say(s, p, w)


## Wandered off: he calls you back through the stone, once outside and once in town. Never in a fight.
static func _lost(s: GameState, p: PlayerModel, w: FolkModel, dt: float) -> void:
	var t := TownData.tut()
	var off := not (p.tour.through and s.map.id == CROSS and p.y > BACK_Y * GameMap.T)
	if w:
		off = w.pos().distance_to(p.pos()) > float(t.far)
	p.tour.far_t = p.tour.far_t + dt if off else 0.0
	var where := "town" if s.map.id == TOWN else "out"
	if p.tour.far_t > float(t.farT) and not p.tut.called.has(where) and not Talk.is_open(p) and not Combat.in_combat(s, p):
		p.tut.called[where] = 1
		_changed(s, p)
		_call(s, p)


static func _call(s: GameState, p: PlayerModel) -> void:
	var t := TownData.tut()
	Talk.open(s, p, WIZARD, [t.lostTown if s.map.id == TOWN else t.lost], {"auto": float(t.walkRead) + 1.0})


static func _go(s: GameState, p: PlayerModel, step: String, n := -1) -> void:
	p.tut.s = step
	if n >= 0:
		p.tut.n = n
	p.tour.far_t = 0.0
	p.tour.led = false
	_changed(s, p)


## The tour is over; his real quests take it from here.
static func _end(s: GameState, p: PlayerModel) -> void:
	p.stone.gift = 1
	_go(s, p, "done")


static func _changed(s: GameState, p: PlayerModel) -> void:
	s.events.emit(&"tut_changed", {"player": p.id, "s": p.tut.s, "n": p.tut.n})


# ---------- What he gives you ----------

static func _gift(s: GameState, p: PlayerModel, what: StringName, id: StringName = &"") -> void:
	s.events.emit(&"tut_gift", {"player": p.id, "what": what, "id": id})


static func _give_stone(s: GameState, p: PlayerModel) -> void:
	if p.tour.stone:
		return
	p.tour.stone = true
	if not p.stone.orb:
		p.stone.orb = 1
		p.stone.seen = 1
	_gift(s, p, &"stone")
	_changed(s, p)


## "I know": the stone, and the ring already enchanted twice, on your finger if that is bare.
static func _skip_gifts(s: GameState, p: PlayerModel) -> void:
	if p.tour.stone:
		return
	_give_stone(s, p)
	var id := _ring(p)
	if _wears_ring(p) or Bags.in_squares(p, id) > 0:
		return
	var ring := {"id": id, "n": 1, "lv": 0, "e": 2}
	if not p.worn.has(&"ring"):
		p.worn[&"ring"] = ring
		Gear.refresh(p)
		s.events.emit(&"worn_changed", {"player": p.id, "slot": &"ring", "id": id, "how": &"wear", "was": &""})
		_gift(s, p, &"ring_worn", id)
	elif Bags._place(p, ring, Bags.item(id)):
		s.events.emit(&"bags_changed", {"player": p.id})


## The ring and the orbs he has handed over so far. Checked all through the gem cutter's lesson, so selling, breaking down or
## losing one can't leave you stuck: you get another as soon as there is a free square.
static func _hand_over(s: GameState, p: PlayerModel) -> void:
	if not _stop(p).has("teach"):
		return
	var id := _ring(p)
	if _past(p, "ring") and not _wears_ring(p) and Bags.in_squares(p, id) == 0 and _give(s, p, id, 1) and not p.tour.ring:
		p.tour.ring = true
		_gift(s, p, &"ring", id)
	var need := 2 - _ring_e(p) - Bags.in_squares(p, &"orb1") if _past(p, "orbs") else 0
	if need > 0 and _give(s, p, &"orb1", need) and not p.tour.orbs:
		p.tour.orbs = true
		_gift(s, p, &"orbs", &"orb1")


static func _past(p: PlayerModel, what: String) -> bool:
	return p.talk.i >= _stop(p).lines.find_custom(func(l: Dictionary) -> bool: return l.get("give", "") == what)


## Into a square or not at all. On purpose not through the stone's "break it down as I pick it up": it would eat his ring,
## and no `loot` event: he says what it is, and the drop card would lie over the lesson.
static func _give(s: GameState, p: PlayerModel, id: StringName, n: int) -> bool:
	if not Bags._place(p, {"id": id, "n": n, "lv": 0}, Bags.item(id)):
		return false
	s.events.emit(&"bags_changed", {"player": p.id})
	return true


# ---------- Small questions ----------

static func _done(p: PlayerModel, what: String) -> bool:
	match what:
		"shut":
			return p.window not in [&"bank", &"bags"]
		"bags":
			return _wears_ring(p) or p.window == &"bags"
		"equip":
			return _wears_ring(p)
	return _wears_ring(p) and _ring_e(p) >= (1 if what == "ench1" else 2)


static func _ring(p: PlayerModel) -> StringName:
	return &"tring_int" if TownData.tut().ring.int.has(String(p.cls.id)) else &"tring_str"


static func _wears_ring(p: PlayerModel) -> bool:
	return p.worn.get(&"ring", {}).get("id", &"") == _ring(p)


static func _ring_e(p: PlayerModel) -> int:
	return int(p.worn[&"ring"].get("e", 0)) if _wears_ring(p) else 0


static func _words(p: PlayerModel, l: Dictionary) -> String:
	return l.open if l.has("open") and p.window == &"bags" and p.window_pick == &"ring" else l.text


static func _tour() -> Array:
	return TownData.tut().tour


static func _stop(p: PlayerModel) -> Dictionary:
	return _tour()[p.tut.n]


## The tour's line that is on now, {} = none.
static func _line(p: PlayerModel) -> Dictionary:
	return _stop(p).lines[p.talk.i] if p.tut.s == "stop" and p.talk.has("tour") else {}


static func _px(tile: Array) -> Vector2:
	return Vector2(tile[0], tile[1]) * GameMap.T


static func _way(tiles: Array) -> Array[Vector2]:
	var out: Array[Vector2] = []
	for q: Array in tiles:
		out.append(_px(q))
	return out


static func _end_of(n: int) -> Vector2:
	return _px(_tour()[n].way[-1])


## The spot on a route nearest to `at`, never its last: there is always some way left to go.
static func _nearest(way: Array[Vector2], at: Vector2) -> int:
	var best := 0
	for i in way.size():
		if way[i].distance_to(at) < way[best].distance_to(at):
			best = i
	return mini(best, way.size() - 2)


## Puts him somewhere, standing. At the crossroads he's a visitor; in town he's the one who lives there.
static func _stand(s: GameState, p: PlayerModel, at: Vector2) -> FolkModel:
	var w := Folk.here(s, WIZARD)
	if w == null:
		w = Folk.add(s, WIZARD, at, true)
	w.path.clear()
	w.then = Callable()
	w.hold = false
	w.x = at.x
	w.y = at.y
	p.tour.him = w
	return w
