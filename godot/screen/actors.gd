extends Node
## Keeps one ActorView per player and monster in the game state: adds views for new ones, moves bodies to the floor
## when they fall, lets a removed body finish its death and fade. Answers "which monster is under this spot?" for the
## input router. Reads the state only.

const SEEN := 60.0                 # px past the screen's edge a monster next door keeps its body (js/past.js PAST.pad)
const MOB_PICS := "res://assets/%s/%s.json"

var state: GameState
var world: Node2D                 # world_view.gd
var views := {}                   # model id -> ActorView
var _past := {}                   # model id -> true: seen over a joined border (rules/next_door.gd), looks only
var _bodies: Array[ActorView] = []
var _folk_was := {}               # FolkModel -> where they stood before this tick
var _alpha := 1.0


func setup(s: GameState, w: Node2D) -> void:
	state = s
	world = w


## A new area: every body and picture from the old one goes.
func clear(w: Node2D) -> void:
	for v: ActorView in views.values() + _bodies:
		v.queue_free()
	views.clear()
	_past.clear()
	_bodies.clear()
	world = w


func view(id: int) -> ActorView:
	return views.get(id)


## Before each rules tick: every view notes where its body stands, for drawing between ticks.
func remember() -> void:
	for v: ActorView in views.values():
		v.remember()
	_folk_was.clear()
	for f in state.folk:
		_folk_was[f] = f.pos()


## Where a townsperson is drawn between two ticks (area_bits.gd), map px.
func folk_spot(f: FolkModel) -> Vector2:
	var was: Vector2 = _folk_was.get(f, f.pos())
	return was.lerp(f.pos(), _alpha) if was.distance_to(f.pos()) < 24.0 else f.pos()


func sync(delta: float, alpha := 1.0) -> void:
	_alpha = alpha
	for v: ActorView in views.values():
		v.alpha = alpha
	var seen := {}
	for pid: int in state.players:
		seen[pid] = true
		_ensure(state.players[pid], "").update_view(delta)
		for q: PetModel in (state.players[pid] as PlayerModel).pets:
			seen[q.id] = true
			_ensure(q, MOB_PICS % [q.look, q.look]).update_view(delta)
	for m in state.mobs:
		seen[m.id] = true
		var look := "drown" if _drowned(m) else String(m.def.look_id if m.def.look_id != &"" else m.type)
		var v := _ensure(m, MOB_PICS % [look, look])
		if m.dead and v.get_parent() != world.floor_layer and v.lies():
			v.reparent(world.floor_layer)
		v.update_view(delta)
	_next_door(seen, delta)
	for id: int in views.keys():
		if not seen.has(id):
			var v: ActorView = views[id]
			views.erase(id)
			if _past.erase(id):                 # out of sight over there
				v.queue_free()
				continue
			if v.model is PlayerModel:          # a player who left (a class switch): gone at once, no body
				v.queue_free()
				continue
			v.gone = true
			_bodies.append(v)
	for b in _bodies.duplicate():
		if b.get_parent() != world.floor_layer and b.lies():
			b.reparent(world.floor_layer)
		b.update_view(delta)
		if b.modulate.a <= 0.0:
			_bodies.erase(b)
			b.queue_free()


## Their pictures, ready before the first one comes into view (slice.gd asks while the screen is black; warmup.gd then shows them once).
func ready_next_door() -> void:
	for n: Array in NextDoor.seen_from(state):
		for path in looks_of((n[0] as GameState).map):
			SpriteSet.get_set(path)


## The picture sets of every monster that lives on a map.
func looks_of(m: GameMap) -> Array[String]:
	var out: Array[String] = []
	for s: Dictionary in m.spawns:
		var def := state.monster_def(StringName(s.type))
		var look := String(def.look_id if def.look_id != &"" else StringName(s.type))
		if not out.has(MOB_PICS % [look, look]):
			out.append(MOB_PICS % [look, look])
	return out


## Monsters over a joined border, in their own area's state, drawn where our ground picture has that spot. Only those near the screen
## have a body; the wider margin to lose it keeps one at the edge from coming and going.
func _next_door(seen: Dictionary, delta: float) -> void:
	if state.next.is_empty():
		return
	var ct := get_viewport().get_canvas_transform()
	var view := ct.affine_inverse() * get_viewport().get_visible_rect()
	for n: Array in NextDoor.seen_from(state):
		var w: GameState = n[0]
		var to: Vector2 = world.origin + n[1]
		for m in w.mobs:
			if m.dead or not view.grow(SEEN + (40.0 if _past.has(m.id) else 0.0)).has_point(m.pos() + to):
				continue
			seen[m.id] = true
			if not views.has(m.id):
				var look := String(m.def.look_id if m.def.look_id != &"" else m.type)
				var v := ActorView.new()
				world.sorted.add_child(v)
				v.setup(m, w, to, SpriteSet.get_set(MOB_PICS % [look, look]))
				v.alpha = _alpha
				views[m.id] = v
				_past[m.id] = true
			views[m.id].update_view(delta)


## js/rise2.js drownIs: Dungeon 1's corpses and skeletons down in the cistern, and the ones round the Prior, are drowned monks.
func _drowned(m: MobModel) -> bool:
	return m.type in [&"dead", &"cskel"] and (state.map.id == "dungeon1_f2" or state.map.id == "dungeon1" and m.sp and m.sp.group == "g_prior")


func _ensure(m: Actor, pics: String) -> ActorView:
	var v: ActorView = views.get(m.id)
	if v == null:
		v = ActorView.new()
		world.sorted.add_child(v)
		v.setup(m, state, world.origin, SpriteSet.get_set(pics))
		if m is MobModel and (m as MobModel).climb > 0.0:
			v.hole = world.hole_near(v.feet())
		views[m.id] = v
	return v


## The living monster under a map spot, nearest first (web input.js mobAt: room = max(12, height*0.8) round its middle).
func mob_at(p: Vector2, room := 1.0) -> MobModel:
	var best: MobModel = null
	var bd := INF
	for m in state.mobs:
		if m.dead:
			continue
		var v := view(m.id)
		var h := v.height() if v else 12.0
		var d := p.distance_to(Vector2(m.x, m.y - h / 2.0))
		if d < maxf(12.0, h * 0.8) * room and d < bd:
			bd = d
			best = m
	return best
