class_name Talk
extends RefCounted
## One conversation per player (js/talk.js): `PlayerModel.talk`, empty when nobody talks. It never stops the game. The screen
## shows the line that's on (Talk.line) and answers with Intent.talk(&"next" / &"pick" / &"close"); the rules decide when it
## goes on or ends, so a test can play it with no screen.
##
## open(s, p, speaker, lines, opts)
##   speaker  a FolkModel standing here: it closes when you walk off (FAR) or change area; or a kind (&"wizard"): a voice
##            from afar, through the Seeing Stone, that stays wherever you go. Your death closes either.
##   lines    texts and/or {text, who, auto, wait, act}: who = another speaker (a FolkModel); auto = seconds until it goes on by
##            itself; wait = a tap does nothing, the rules call next(); act = something they do, not say (italics, no voice)
##   opts     auto (the same for every line), buttons (on the last line, instead of a tap), win (the window that goes with it:
##            closing that window closes the talk), then: fn(state, player, finished, pick) once, after it closes.
## Events: `talk_line` {player, kind, name, text, act, far, i} for each line as it shows, `talk_closed` {player}.

const FAR := 80.0                    # talk.js TALK_FAR, map px from everyone in the talk


static func open(s: GameState, p: PlayerModel, speaker: Variant, lines: Array, opts := {}) -> void:
	close(s, p)
	var out: Array[Dictionary] = []
	for l: Variant in lines:
		var d: Dictionary = {"text": l} if l is String else (l as Dictionary).duplicate()
		if d.get("who") == null:
			d.who = speaker
		out.append(d)
	p.talk = {"lines": out, "i": 0, "area": s.map.id, "until": 0.0}
	p.talk.merge(opts)
	_show(s, p)


static func is_open(p: PlayerModel) -> bool:
	return not p.talk.is_empty()


static func line(p: PlayerModel) -> Dictionary:
	return p.talk.lines[p.talk.i] if is_open(p) else {}


static func is_last(p: PlayerModel) -> bool:
	return is_open(p) and p.talk.i == p.talk.lines.size() - 1


## The buttons to show now ([] = none).
static func buttons(p: PlayerModel) -> Array:
	return p.talk.get("buttons", []) if is_last(p) else []


## Will a tap on the panel move it on? (The panel's "Tap to go on" hint.) A last line over its own window isn't one: the
## window is what's next, though a tap still closes it.
static func hints_tap(p: PlayerModel) -> bool:
	var l := line(p)
	return not (_auto(p, l) > 0.0 or l.get("wait", false) or not buttons(p).is_empty() or (is_last(p) and p.talk.get("win", &"") != &""))


static func next(s: GameState, p: PlayerModel) -> void:
	if not is_open(p):
		return
	if is_last(p):
		_end(s, p, true, -1)
	else:
		p.talk.i += 1
		_show(s, p)


static func close(s: GameState, p: PlayerModel) -> void:
	_end(s, p, false, -1)


## From the screen: "next" (a tap on the panel), "pick" (a button), "close".
static func answer(s: GameState, p: PlayerModel, what: StringName, pick: int) -> void:
	if not is_open(p):
		return
	match what:
		&"next":
			if not line(p).get("wait", false) and buttons(p).is_empty():
				next(s, p)
		&"pick":
			if pick >= 0 and pick < buttons(p).size():
				_end(s, p, true, pick)
		&"close":
			close(s, p)


## Once per player tick (also while dead: death ends a talk).
static func tick(s: GameState, p: PlayerModel) -> void:
	if not is_open(p):
		return
	var who: Variant = line(p).who
	var win: StringName = p.talk.get("win", &"")
	if p.dead or (win != &"" and p.window != win) or (who is FolkModel and (s.map.id != p.talk.area or not _someone_near(p))):
		close(s, p)
	elif p.talk.until > 0.0 and s.time >= p.talk.until:
		next(s, p)


static func _someone_near(p: PlayerModel) -> bool:
	return p.talk.lines.any(func(l: Dictionary) -> bool:
		return l.who is FolkModel and (l.who as FolkModel).pos().distance_to(p.pos()) <= FAR)


static func _auto(p: PlayerModel, l: Dictionary) -> float:
	return float(l.get("auto", p.talk.get("auto", 0.0)))


static func _show(s: GameState, p: PlayerModel) -> void:
	var l := line(p)
	var a := _auto(p, l)
	p.talk.until = s.time + a if a > 0.0 else 0.0
	var f := l.who as FolkModel if l.who is FolkModel else null
	var kind: StringName = f.kind if f else StringName(l.who)
	s.events.emit(&"talk_line", {"player": p.id, "kind": kind, "name": TownData.folk(kind).name, "text": l.text,
		"act": bool(l.get("act", false)), "far": f == null, "i": p.talk.i})


static func _end(s: GameState, p: PlayerModel, finished: bool, pick: int) -> void:
	if not is_open(p):
		return
	var t := p.talk
	p.talk = {}
	s.events.emit(&"talk_closed", {"player": p.id})
	if t.has("then"):
		t.then.call(s, p, finished, pick)
