class_name Loadout
extends RefCounted
## What is on your eight buttons and which side of each skill choice you took (js/ui.js assign, swapSlots, renderForks).


## The Spells page: a learned ability onto a button. One that is already on the bar trades places; "" empties the button.
## The main button must always hold something. Events: `bar_changed` {player}, `bar_refused` {player}.
static func assign(s: GameState, p: PlayerModel, slot: int, ab_id: StringName) -> void:
	if slot < 0 or slot >= p.loadout.size():
		return
	if ab_id == &"":
		if slot == 0:
			s.events.emit(&"bar_refused", {"player": p.id})
		else:
			p.loadout[slot] = &""
			s.events.emit(&"bar_changed", {"player": p.id})
		return
	var a := p.ability(ab_id)
	if a == null or p.lvl < a.level:
		return
	var was := p.loadout.find(ab_id)
	if was >= 0:
		swap(s, p, was, slot)
		return
	p.loadout[slot] = ab_id
	s.events.emit(&"bar_changed", {"player": p.id})


## Two buttons trade places (arranging).
static func swap(s: GameState, p: PlayerModel, a: int, b: int) -> void:
	if a == b or mini(a, b) < 0 or maxi(a, b) >= p.loadout.size():
		return
	if mini(a, b) == 0 and p.loadout[maxi(a, b)] == &"":
		s.events.emit(&"bar_refused", {"player": p.id})
		return
	var t := p.loadout[a]
	p.loadout[a] = p.loadout[b]
	p.loadout[b] = t
	s.events.emit(&"bar_changed", {"player": p.id})


## Takes one side of a skill choice (js/ui.js forkbox click). The first pick is free anywhere, swapping it later needs a
## campfire. Says `fork_picked` {level, side, name, ability, first}, or `fork_refused` {why: &"locked" (level) or &"no_fire"}.
static func pick_fork(s: GameState, p: PlayerModel, level: int, side: StringName) -> void:
	var f := fork_at(p, level)
	var o := side_of(f, side)
	if o == null or fork_side(p, level) == side:
		return
	if p.lvl < level:
		s.events.emit(&"fork_refused", {"player": p.id, "why": &"locked", "level": level})
		return
	var first := not p.fork_pick.has(level)
	if not first and not near_fire(s, p):
		s.events.emit(&"fork_refused", {"player": p.id, "why": &"no_fire", "level": level})
		return
	p.fork_pick[level] = String(side)                # text, as the save has it
	p.rebuild_abilities()
	s.events.emit(&"fork_picked", {"player": p.id, "level": level, "side": side, "name": o.display_name,
		"ability": f.ability_id, "first": first})


## The first choice you have reached and not made, null = none (js/state.js forkDue).
static func fork_due(p: PlayerModel) -> ForkDef:
	for f in p.cls.forks:
		if p.lvl >= f.level and not p.fork_pick.has(f.level):
			return f
	return null


static func fork_at(p: PlayerModel, level: int) -> ForkDef:
	for f in p.cls.forks:
		if f.level == level:
			return f
	return null


static func side_of(f: ForkDef, side: StringName) -> ForkOptionDef:
	if f:
		for o in f.options:
			if o.id == side:
				return o
	return null


## Which side you took at a level, "" = none yet.
static func fork_side(p: PlayerModel, level: int) -> StringName:
	return StringName(p.fork_pick.get(level, ""))


## The name of the choice that is on an ability now, "" = none (the web's a.fork). A later choice for the same one wins.
static func fork_name(p: PlayerModel, ab_id: StringName) -> String:
	var out := ""
	for f in p.cls.forks:
		if f.ability_id == ab_id and p.lvl >= f.level:
			var o := side_of(f, fork_side(p, f.level))
			out = o.display_name if o else out
	return out


## By a campfire, or the chapel's shrine: where a choice can be swapped (js/world.js nearFire).
static func near_fire(s: GameState, p: PlayerModel) -> bool:
	return s.map != null and s.map.fires.any(func(f: Vector3) -> bool: return p.pos().distance_to(Vector2(f.x, f.y)) < f.z)
