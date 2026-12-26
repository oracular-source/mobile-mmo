class_name Folk
extends RefCounted
## The townsfolk: who stands where, walking up to one you tapped, what a tap does (js/world.js nearFolk, folkWalk, folkWalkUp;
## js/ui.js folkTap, folkOpen). What they sell or do is services.gd, quests.gd, mounts.gd; how they talk is talk.gd.

const REACH := 40.0                  # world.js FOLK_REACH: close enough to talk and trade
## Whose tap opens which window (the screen hears `open_window`).
const WINDOW := {&"wizard": &"stone", &"stable": &"stable", &"bank": &"bank", &"gems": &"bags", &"marrow": &"bags", &"smith": &"bags"}


## The area's own townsfolk, fresh at their stations (GameState.enter_area).
static func enter(s: GameState) -> void:
	s.folk.clear()
	for n: Dictionary in s.map.npcs:
		add(s, StringName(n.kind), Vector2(n.x, n.y))


static func add(s: GameState, kind: StringName, at: Vector2, visiting := false) -> FolkModel:
	var f := FolkModel.new()
	f.kind = kind
	f.name = TownData.folk(kind).get("name", String(kind))
	f.x = at.x
	f.y = at.y
	f.visiting = visiting
	s.folk.append(f)
	return f


static func here(s: GameState, kind: StringName) -> FolkModel:
	for f in s.folk:
		if f.kind == kind:
			return f
	return null


static func near(s: GameState, p: PlayerModel, kind: StringName) -> bool:
	var f := here(s, kind)
	return f != null and f.pos().distance_to(p.pos()) < REACH


## Walk from spot to spot in straight lines (map px), then call `then`. speed 0 = their own pace.
static func walk(f: FolkModel, points: Array[Vector2], speed := 0.0, then := Callable()) -> void:
	f.path = points.duplicate()
	f.speed = speed if speed > 0.0 else float(TownData.folk(f.kind).get("pace", 34.0))
	f.hold = false
	f.walked = 0.0
	f.then = then


static func tick(s: GameState, dt: float) -> void:
	for f: FolkModel in s.folk.duplicate():
		if f.path.is_empty() or f.hold:
			continue
		var left := f.speed * dt
		while left > 0.0 and not f.path.is_empty():
			var d := f.path[0] - f.pos()
			var n := d.length()
			if n > 0.01:                             # diagonals use the nearest of the four views
				f.view = (&"e" if d.x > 0 else &"w") if absf(d.x) >= absf(d.y) else (&"s" if d.y > 0 else &"n")
			var at := f.path[0] if n <= left else f.pos() + d / n * left
			f.x = at.x
			f.y = at.y
			if n <= left:
				f.path.pop_front()
			left -= n
		f.walked += dt * f.speed / float(TownData.folk(f.kind).get("pace", 34.0))
		if f.path.is_empty() and f.then.is_valid():
			var fn := f.then
			f.then = Callable()
			fn.call(s)


## You tapped one: talk if you're there, else walk up first (Intent.tap_folk).
static func tapped(s: GameState, p: PlayerModel, kind: StringName) -> void:
	var f := here(s, kind)
	if f == null:
		return
	if f.pos().distance_to(p.pos()) < REACH:
		p.folk_goal = &""
		open(s, p, f)
		return
	if p.stun_t > 0.0:
		return
	p.goal = s.paths.nearest_open(p, f.pos() + Vector2(0, 10))
	p.sit = false
	p.stuck_t = 0.0
	p.folk_goal = kind


## Once per player tick: arrived at the one you tapped?
static func walk_up(s: GameState, p: PlayerModel) -> void:
	if p.folk_goal == &"":
		return
	var f := here(s, p.folk_goal)
	if f == null or p.steer != Vector2.ZERO:
		p.folk_goal = &""
	elif f.pos().distance_to(p.pos()) < REACH - 6.0:
		p.folk_goal = &""
		p.goal = Vector2.INF
		open(s, p, f)
	elif not p.has_goal():
		p.folk_goal = &""


static func open(s: GameState, p: PlayerModel, f: FolkModel) -> void:
	p.dir = 1 if f.x > p.x else -1
	p.face = (f.pos() - p.pos()).normalized() if f.pos() != p.pos() else p.face
	if Tutorial.on(p) and Tutorial.folk_tapped(s, p, f):
		return
	if f.kind == &"wizard" and (not p.stone.orb or not p.stone.gift):
		Quests.wizard_gift(s, p, f)
		return
	var say := ""                                    # what they'd say right now, before a window marks it as heard
	match f.kind:
		&"wizard":
			say = Quests.news(s, p)
		&"stable":
			say = Mounts.greeting(s, p)
		&"gems", &"smith":
			say = Services.greeting(s, p, f.kind)
	var win: StringName = WINDOW.get(f.kind, &"")
	if win != &"":
		open_window(s, p, win)
	if say == "":
		var lines: Array = TownData.folk(f.kind).lines
		say = lines[p.chatter % lines.size()]        # in turn, not the shared dice: talking must never change a fight's rolls
		p.chatter += 1
	Talk.open(s, p, f, [say], {"win": win})


## The rules ask the screen for a window; it answers with Intent.window when you close it or pick something in it.
static func open_window(s: GameState, p: PlayerModel, win: StringName) -> void:
	p.window = win
	p.window_pick = &""
	s.events.emit(&"open_window", {"player": p.id, "window": win})
