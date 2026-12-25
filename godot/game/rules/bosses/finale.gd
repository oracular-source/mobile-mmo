class_name Finale
extends RefCounted
## The end of Dungeon 1 (js/world.js:873-966): Brother Iris falls, and the Bellringer and the Drowned Prior come back for
## him, weaker, taking turns with their big moves, while black water fills the sanctum and drags you toward the Prior.
## Kill the Prior first and the water drains away; kill the Bellringer first and you wade to the end. When both are down
## Brother Iris pays out and the dungeon is cleared. Die (everyone) or leave, and the water sinks and the two go; walking
## back into the sanctum starts it again.
##
## One object per run, DungeonRun.finale; HostAuthority ticks it after the monsters. It has its own ground rule: wading is
## slower while it is on.
## What the screen reads: state ("on" / "armed" = waiting for you to walk back in / "done"), at (where he stood: the chest
##   and stairs), body (where he fell: the souls leave from there), bell and prior (mob ids; while MobModel.climb > 0 they
##   are still taking shape: RISING seconds, hide them), turn ("toll"/"grasp") and turn_cd (seconds until it may begin),
##   bell_foot (px: the Bellringer's fallen bell, solid from bell_lands on),
##   water (true while the sanctum is flooded or flooding), flood (rules/dungeon/flood.gd: which tiles, how far along).
## Events: finale_starts {x, y, body_x, body_y, bell, prior}, finale_drains, finale_aborted, finale_won, bell_lands {foot}, the flood's own, then the kill's
##   own mob_killed, then dungeon_cleared (DungeonRun.cleared).
## Looks left to the screen (js/malrec_finale.js): the two souls, the watching eye, its glances and its flight.

const HP_X := 0.75                   # FINALE.hp; their softer hits (FINALE.dmg) are monk.gd's
const GAP := 4.0                     # seconds between one's move and the other's
const FIRST := 2.5
const PASS := 3.0                    # the one whose turn it is can't reach you: the other gets it
const RISE := 3.0                    # the water is in, wall to wall
const DRAG := 10.0                   # px a second toward the Prior, for anyone standing in it
const DRAG_NEAR := 20.0
const WADE := 0.5
const SIDE := Vector2(44, 14)        # where they come back: either side of where he stood
const RISING := {&"bellringer": 3.0, &"prior": 3.12}        # malrec_finale_fx.js soul.solid + lag
const GROUP := "finale"
const BELL_FALLS := 0.71             # boss8.js death: his bell is down this long after he is
const BELL_FOOT := Rect2i(-16, -7, 34, 8)                   # anim.js bellSolid: the foot of its last picture, round where he fell

var state: StringName = &"on"
var at := Vector2.ZERO
var body := Vector2.ZERO
var lv: int = 15
var bell: int = -1
var prior: int = -1
var turn: StringName = &"toll"
var turn_cd: float = FIRST
var water: bool = false
var flood: Flood                     # the room's (AreaRooms ticks it); its own on a bare map
var bell_foot := Rect2i()            # px: his fallen bell, solid now; no size = not down
var _bell_was := PackedByteArray()
var _bell_t: float = 0.0
var _iris: MobModel                  # paid out at the end
var _killer: int = -1
var _area: GameMap
var _paths: Pathing


## Brother Iris fell: true if this room holds a finale, and his payout now waits for its end.
static func start_after(s: GameState, m: MobModel, p: PlayerModel) -> bool:
	if s.map.finale.is_empty():
		return false
	var f := Finale.new()
	f._iris = m
	f._killer = p.id if p else -1
	f._area = s.map
	f._paths = s.paths
	f.flood = s.rooms.flood if s.rooms else Flood.new(s.map)
	f.at = Vector2(m.hx, m.hy)
	f.body = m.pos()
	f.lv = m.lv
	for pid: int in s.players:
		if s.players[pid].target_id == m.id:
			s.players[pid].target_id = -1
	s.run.finale = f
	f._begin(s)
	return true


func _begin(s: GameState) -> void:
	_bell_away()
	state = &"on"
	turn = &"toll"
	turn_cd = FIRST
	bell = _call_back(s, &"bellringer", -1.0)
	prior = _call_back(s, &"prior", 1.0)
	_paths.slow_x = WADE
	_water_in(s)
	s.events.emit(&"finale_starts", {"x": at.x, "y": at.y, "body_x": body.x, "body_y": body.y, "bell": bell, "prior": prior})


func _call_back(s: GameState, type: StringName, side: float) -> int:
	var spot := at + Vector2(SIDE.x * side, SIDE.y)
	if s.map.blocked(spot.x, spot.y):
		spot.x = at.x
	var b := Bosses.call_up(s, type, spot, lv, s.player(_killer))
	b.sp.group = GROUP
	b.maxhp = Rules.js_round(b.maxhp * HP_X)
	b.hp = b.maxhp
	b.climb = RISING[type]                           # can be hit, doesn't act yet
	if b.boss:
		b.boss.set(&"finale", true)
		b.boss.set(&"turns", self)
	return b.id


# ------------------------------------------------------------------- taking turns (prior.gd and bellringer.gd ask here)

## finaleTurn: may this one ("toll" or "grasp") begin its move now?
func may_cast(kind: StringName) -> bool:
	return turn_cd <= 0.0 and (turn == kind or _other_gone)


## finaleNext: its move is over (or was broken off): the other one's turn, after a gap.
func did_cast(kind: StringName) -> void:
	turn = &"grasp" if kind == &"toll" else &"toll"
	turn_cd = GAP


var _other_gone := false             # one of the two is down, so the last one needn't wait its turn


# ------------------------------------------------------------------------------------------------------------ each tick

func tick(s: GameState, dt: float) -> void:
	if s.map != _area:                               # waiting on another floor
		return
	if s.rooms == null:
		flood.tick(s, dt)
	_bell_tick(s, dt)
	if state == &"done":
		return
	if state == &"armed":
		if _someone_inside(s):
			_begin(s)
		return
	if not _anyone_alive(s):
		_abort(s)
		return
	turn_cd -= dt
	if turn_cd < -PASS:
		turn = &"grasp" if turn == &"toll" else &"toll"
		turn_cd = 0.0
	var pr := _alive(s, prior)
	var be := _alive(s, bell)
	_other_gone = pr == null or be == null
	if pr and water:
		_drag(s, pr, dt)
	if pr == null and be and water:                  # he brought the water, so it goes with him (kill order matters)
		water = false
		flood.drain(s, at)
		s.events.emit(&"finale_drains", {"x": at.x, "y": at.y})
	if pr == null and be == null:
		_won(s)


## The Bellringer's bell stays where it fell, and you walk round it, until you leave or he stands again.
func _bell_tick(s: GameState, dt: float) -> void:
	if _bell_t <= 0.0:
		var b := s.mob(bell)
		if state != &"armed" and b and b.dead and not bell_foot.has_area():
			_bell_t = BELL_FALLS
			bell_foot = Rect2i(Vector2i(floori(b.x), floori(b.y)) + BELL_FOOT.position, BELL_FOOT.size)\
				.intersection(Rect2i(0, 0, _area.w_px, _area.h_px))
		return
	_bell_t -= dt
	if _bell_t > 0.0:
		return
	_bell_was = _area.stand_here(bell_foot)
	s.events.emit(&"bell_lands", {"foot": bell_foot})
	for e: Actor in s.players.values() + s.mobs:         # nobody is left standing inside it
		if bell_foot.has_point(Vector2i(floori(e.x), floori(e.y))):
			e.y = bell_foot.end.y + 1.0 if not _area.blocked(e.x, bell_foot.end.y + 1.0) else bell_foot.position.y - 2.0


func _bell_away() -> void:
	if not _bell_was.is_empty():
		_area.take_away(bell_foot, _bell_was)
	_bell_was = PackedByteArray()
	bell_foot = Rect2i()
	_bell_t = 0.0


## finishFinale: now Brother Iris's death counts. The water, if it is still in, stays.
func _won(s: GameState) -> void:
	state = &"done"
	_paths.slow_x = s.tuning.wade
	if water:
		flood.hurry(RISE)                        # won while it was still coming in
	s.events.emit(&"finale_won", {"x": at.x, "y": at.y})
	var p := s.player(_killer)
	if p == null:
		p = s.players.values()[0]
	KillPayout.pay_later(s, _iris, p)
	var chest := {}
	for pid: int in s.players:
		chest[pid] = LootRoller.iris_chest(s, s.players[pid])
	s.run.cleared(s, at, chest)                       # the chest and the stairs out; it says dungeon_cleared


## Walking out, before the monsters are cleared (DungeonRun.leaving).
func leaving(s: GameState) -> void:
	if s.map != _area:
		return
	if state == &"on":
		_abort(s)
	_bell_away()


## finaleAbort: the two go, the water sinks back at once, and it waits for you in the sanctum.
func _abort(s: GameState) -> void:
	state = &"armed"
	_paths.slow_x = s.tuning.wade
	for id: int in [bell, prior]:
		var m := _alive(s, id)
		if m:
			if m.boss:
				m.boss.reset(s, m)                   # whatever it called up goes with it
			Bosses.vanish_quietly(s, m)
	if water:
		water = false
		flood.sink_now(s)
	s.events.emit(&"finale_aborted", {})


## Every open floor tile of the sanctum but the ring round the middle (none today: ring 0). The farthest from the middle
## first, the doorway sooner: it pours in at the door and the dry ground closes in (world.js:917-927).
func _water_in(s: GameState) -> void:
	var r := _area.finale
	var room := Rect2i(int(r.x0), int(r.y0), int(r.x1) - int(r.x0) + 1, int(r.y1) - int(r.y0) + 1)
	var middle := Vector2(room.position + room.end) / 2.0
	var door := Vector2(middle.x, room.end.y)
	var ring: float = r.get("ring", 3)
	var tiles: Array[Dictionary] = []
	var far := ring + 0.01
	var far_door := 0.01
	for t in Flood.dry_floor(_area, room):
		var c := Vector2(t) + Vector2(0.5, 0.5)
		if c.distance_to(middle) <= ring:
			continue
		tiles.append({"x": t.x, "y": t.y, "d": c.distance_to(middle), "dd": c.distance_to(door)})
		far = maxf(far, tiles[-1].d)
		far_door = maxf(far_door, tiles[-1].dd)
	for q in tiles:
		q.at = maxf(0.0, RISE * (1.0 - (q.d - ring) / (far - ring)) - RISE * 0.3 * (1.0 - q.dd / far_door))
	water = true
	flood.start_rise(s, tiles)


## The water drags everyone standing in it toward the Prior. It doesn't turn them round.
func _drag(s: GameState, pr: MobModel, dt: float) -> void:
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if p.dead or p.stun_t > 0.0 or not s.map.slow_at(p.x, p.y) or p.dist_to(pr) <= DRAG_NEAR:
			continue
		var was := [p.dir, p.face, p.walk, p.moved]
		s.paths.step_toward(p, pr.x, pr.y, DRAG, dt)
		p.dir = was[0]
		p.face = was[1]
		p.walk = was[2]
		p.moved = was[3]


static func _alive(s: GameState, id: int) -> MobModel:
	var m := s.mob(id)
	return m if m and not m.dead else null


static func _anyone_alive(s: GameState) -> bool:
	return s.players.values().any(func(p: PlayerModel) -> bool: return not p.dead)


## Well inside, not on the doorstep (its last two rows).
func _someone_inside(s: GameState) -> bool:
	var r := _area.finale
	return s.players.values().any(func(p: PlayerModel) -> bool:
		var t := Vector2i(floori(p.x / GameMap.T), floori(p.y / GameMap.T))
		return not p.dead and t.x >= int(r.x0) and t.x <= int(r.x1) and t.y >= int(r.y0) and t.y <= int(r.y1) - 2)
