class_name Targeting
extends RefCounted
## Who you're fighting, without tapping them: Next and Back (js/ui.js nextTarget, backTarget), the Tab key (tabTarget), what
## happens when your target dies (js/update.js autoNext), and the settings about it. A player nobody told any settings (the sims) keeps
## the plain defaults: nothing is picked, Auto only when asked. Event: `no_targets` {player, tab}.

const NEXT_REACH := 130.0            # about a phone screen (js/ui.js)
const PICK_REACH := 160.0            # js/update.js autoNext
const TAB_FORGETS := 4.0             # seconds without Tab: it starts again from the nearest


## Lying in the ground, waiting: you can't pick what you can't see (js/world.js unseen). Bones and roosting bats show.
static func unseen(m: MobModel) -> bool:
	return m.lying > 0.0 and m.def.death != &"bones" and not BatWays.is_bat(m)


## Next (1) or Back (-1). Both walk the same nearest-first list, so you can step either way and never get lost.
## sees: half the screen in map px, for the Tab key.
static func step(s: GameState, p: PlayerModel, dir: int, sees := Vector2.ZERO) -> void:
	if sees != Vector2.ZERO:
		_tab(s, p, dir, sees)
		return
	var list := _near(s, p, func(m: MobModel) -> bool: return m.dist_to(p) < NEXT_REACH)
	if list.is_empty():
		s.events.emit(&"no_targets", {"player": p.id, "tab": false})
		return
	var i := _index(list, p.target_id)
	if dir < 0:
		p.target_id = list[-1 if i < 0 else i - 1].id
	else:
		p.target_id = list[(i + 1) % list.size()].id


## Tab goes to the nearest one you haven't been to yet, so moving monsters can't bounce it between the same two; once round
## them all it starts again. Shift+Tab goes back to the one before.
static func _tab(s: GameState, p: PlayerModel, dir: int, sees: Vector2) -> void:
	var w := maxf(NEXT_REACH, sees.x)
	var h := maxf(NEXT_REACH, sees.y)
	var list := _near(s, p, func(m: MobModel) -> bool:
		return absf(m.x - p.x) <= w and absf(m.y - p.y) <= h and s.map.sight_clear(p.x, p.y, m.x, m.y))
	if list.is_empty():
		s.events.emit(&"no_targets", {"player": p.id, "tab": true})
		return
	if s.time - p.tab_at > TAB_FORGETS:
		p.tab_seen.clear()
	p.tab_at = s.time
	p.tab_seen = p.tab_seen.filter(func(id: int) -> bool: return _index(list, id) >= 0)
	if _index(list, p.target_id) >= 0 and not p.tab_seen.has(p.target_id):
		p.tab_seen.append(p.target_id)
	if dir < 0:
		if p.tab_seen.size() > 1:
			p.tab_seen.pop_back()
			p.target_id = p.tab_seen[-1]
		else:
			step(s, p, -1)
		return
	var fresh := list.filter(func(m: MobModel) -> bool: return not p.tab_seen.has(m.id))
	if fresh.is_empty():
		p.tab_seen.clear()
		if p.target_id >= 0:
			p.tab_seen.append(p.target_id)
		fresh = list.filter(func(m: MobModel) -> bool: return m.id != p.target_id)
	p.target_id = (list[0] if fresh.is_empty() else fresh[0]).id
	p.tab_seen.append(p.target_id)


## Living monsters you can see that pass `ok`, nearest first.
static func _near(s: GameState, p: PlayerModel, ok: Callable) -> Array[MobModel]:
	var list: Array[MobModel] = []
	for m in s.mobs:
		if not m.dead and not unseen(m) and ok.call(m):
			list.append(m)
	list.sort_custom(func(a: MobModel, b: MobModel) -> bool: return a.dist_to(p) < b.dist_to(p))
	return list


static func _index(list: Array[MobModel], id: int) -> int:
	for i in list.size():
		if list[i].id == id:
			return i
	return -1


## Every tick, before Auto swings: your target just died, so pick the nearest one already fighting (never a new pull). "pick"
## holds it: Auto leaves it alone until you tap it or cast. "hit" goes straight on.
static func tick(s: GameState, p: PlayerModel) -> void:
	var was := p.prev_id
	p.prev_id = p.target_id
	if p.held_id != p.target_id:
		p.held_id = -1
	if was < 0 or p.next_tgt == &"off" or p.dead:
		return
	var old := s.mob(was)
	if old == null or not old.dead:
		return
	var now := s.mob(p.target_id)
	if now and not now.dead:
		return
	var list := _near(s, p, func(m: MobModel) -> bool:
		return m.state == &"chase" and m.mez <= 0.0 and m.dist_to(p) < PICK_REACH and not _making_entrance(m))
	if list.is_empty():
		return
	var m := list[0]
	p.target_id = m.id
	p.prev_id = m.id
	if p.next_tgt == &"pick":
		p.held_id = m.id
	elif m.root <= 0.0 or p.auto_root:
		Cast.try_cast(s, p, p.main_attack(), Cast.Source.AUTO)


## Brother Iris, still rising.
static func _making_entrance(m: MobModel) -> bool:
	return m.boss is Iris and (m.boss as Iris).entrance != &""


## A setting the rules must know (GameSettings.FOR_RULES), as text.
static func option(s: GameState, p: PlayerModel, what: StringName, value: String) -> void:
	match what:
		&"nextTgt":
			p.next_tgt = StringName(value)
		&"autoCast":
			p.auto_always = value == "true"
			p.auto_attack = p.auto_always
		&"autoRoot":
			p.auto_root = value == "true"
		&"mezPick":
			p.mez_nearest_add = value == "near"
		&"pickUp":
			p.pick_up = StringName(value)
		&"autoMount":
			if p.horse.auto != int(value == "true"):
				Mounts.set_auto(s, p, value == "true")
