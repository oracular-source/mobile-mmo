extends MonkScript
## The Drowned Prior (Dungeon 1's flooded chamber). world.js:605-673.
## Grasp of the Deep: ripples on three spots (under you, where you're heading, beside you), then pale hands come up: on one
## you're hit and slowed hard. And while he stands in water, his drowned dead climb out of it to join him, two a fight.
##
## For the screen, on top of monk.gd's:  cast.spots (Array of Vector2), GRASP.r (a spot is an ellipse r wide, 0.6 r tall),
##   risen (monster ids of the dead he called). The sinking picture is 2.71 s; the kill counts 0.3 s before its end.
## Events: grasp_lands {mob, spots, caught (player ids)}, rises {mob (the dead one), by, x, y}; the hit is spell_hurt and slowed.

const GRASP := {"first": 5.0, "every": 9.0, "dur": 1.5, "r": 15.0, "slow": 3.5, "x": 0.6, "ahead": 1.0, "side": 26.0}
const MIRE_SLOW := 0.35
const RISEN := {"first": 12.0, "every": 18.0, "max": 2, "total": 2, "lv": 14}   # max up at once, total a fight
const LEAVE := 2.41                  # world.js vanishT: the wail and the sinking (js/data/boss8.js), less 0.3

var risen: Array[int] = []
var rise_cd: float = RISEN.first
var rise_n: int = 0


func _init() -> void:
	kind = &"grasp"
	first = GRASP.first
	every = GRASP.every
	near_px = 160.0
	finale_px = 200.0
	leave_secs = LEAVE
	cd = first


func _begin(s: GameState, _m: MobModel, v: Actor) -> void:
	var at := v.pos()
	var f := v.face.normalized()
	var side := -1.0 if s.rng.next() < 0.5 else 1.0
	var spots: Array[Vector2] = [at]
	if f != Vector2.ZERO:                            # about a second of walking on
		spots.append(_fit(s, at, at + f * s.tuning.player_speed * GRASP.ahead))
	var across := Vector2(-f.y if f.y != 0.0 else 1.0, f.x * 0.6)
	spots.append(_fit(s, at, at + across * side * GRASP.side))
	cast = {"name": "Grasp of the Deep", "t": 0.0, "dur": GRASP.dur, "boss": true, "kind": kind, "spots": spots}


## A spot inside a wall slides back toward them.
static func _fit(s: GameState, at: Vector2, q: Vector2) -> Vector2:
	for i in 4:
		if not s.map.blocked(q.x, q.y):
			break
		q = (q + at) / 2.0
	return q


## world.js:645 graspLand: each player still on a spot, once however many they stand on.
func _land(s: GameState, m: MobModel, c: Dictionary) -> void:
	var caught: Array[int] = []
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if not p.dead and c.spots.any(func(q: Vector2) -> bool: return on_spot(p.pos(), q)):
			caught.append(pid)
	s.events.emit(&"grasp_lands", {"mob": m.id, "spots": c.spots, "caught": caught})
	for pid in caught:
		Bosses.slow(s, s.players[pid], MIRE_SLOW, GRASP.slow)
		Bosses.spell_hit(s, m, s.players[pid], (8.0 + 2.0 * m.lv) * GRASP.x * (FINALE_DMG if finale else 1.0), "Grasp of the Deep")


static func on_spot(at: Vector2, q: Vector2) -> bool:
	return Vector2((at.x - q.x) / GRASP.r, (at.y - q.y) / (GRASP.r * 0.6)).length() <= 1.0


## world.js:656 riseDead. The map is asked each time: his chamber floods and drains while you're in it.
func _fight_tick(s: GameState, m: MobModel, v: Actor, dt: float) -> void:
	if not s.map.slow_at(m.x, m.y):
		return
	rise_cd -= dt
	if rise_cd > 0.0:
		return
	rise_cd = RISEN.every
	risen = risen.filter(func(id: int) -> bool: return _up(s, id))
	if risen.size() >= RISEN.max or rise_n >= RISEN.total:
		return
	rise_n += 1
	var at := m.pos()
	for i in 8:
		var an := s.rng.next() * 6.283
		var q := m.pos() + Vector2(cos(an) * s.rng.rr(18, 34), sin(an) * s.rng.rr(12, 22))
		if not s.map.blocked(q.x, q.y):
			at = q
			break
	var o := Bosses.call_up(s, &"dead", at, RISEN.lv, v as PlayerModel)
	o.sp.group = m.sp.group
	o.sp.no_loot = true
	risen.append(o.id)
	s.events.emit(&"rises", {"mob": o.id, "by": m.id, "x": at.x, "y": at.y})


static func _up(s: GameState, id: int) -> bool:
	var o := s.mob(id)
	return o != null and not o.dead


## Home again: the dead he called sink back too, so the next try starts the same.
func reset(s: GameState, m: MobModel) -> void:
	super(s, m)
	for id in risen:
		if _up(s, id):
			Bosses.vanish_quietly(s, s.mob(id))
	risen.clear()
	rise_cd = RISEN.first
	rise_n = 0
