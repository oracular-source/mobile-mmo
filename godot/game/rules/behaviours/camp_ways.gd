class_name CampWays
extends RefCounted
## How monsters fight together: Greyfang's howl, the chapel camps' shout, the chanter's song.

const PACK_REACH := 70.0             # combat.js engage: a group's own come from this far
const HOWL_REACH := 260.0            # Greyfang's howl carries much farther
const HOWL_S := 0.88
const CAMP_CALL := 128.0             # js/world.js: a shout reaches the nearest other camp this close
const CHANT_X := 1.25                # under a chanter's song a monster hits this much harder
const CHANT_EVERY := 7.0
const CHANT_FIRST := 2.0
const CHANT_DUR := 6.0
const CHANT_REACH := 90.0
const CHANT_S := 0.88


## Every CHANT_EVERY seconds of a fight it sings, and its camp (itself too) hits harder for a while. It keeps fighting.
class Chant:
	extends MonsterBehaviours.Behaviour

	func think(s: GameState, m: MobModel, _v: Actor, _d: float, _spd: float, dt: float, _b: BehaviourDef) -> bool:
		m.mem.chant = float(m.mem.get("chant", CHANT_FIRST)) - dt
		if m.mem.chant > 0.0:
			return false
		m.mem.chant = CHANT_EVERY
		for o in s.mobs:
			if not o.dead and (o == m or (m.sp.group != "" and o.sp.group == m.sp.group)) and o.dist_to(m) < CHANT_REACH:
				o.chant_t = CHANT_DUR
		m.play(&"chant", s.time, CHANT_S)
		s.events.emit(&"chants", {"mob": m.id})
		return false


## How far a fight that starts with m pulls its group in. The first time, Greyfang throws back his head.
static func pull_reach(s: GameState, m: MobModel) -> float:
	if not m.def.params.has("howl"):
		return PACK_REACH
	if not m.mem.has("howled"):
		m.mem.howled = true
		m.play(&"howl", s.time, HOWL_S)
		s.events.emit(&"howls", {"mob": m.id})
	return HOWL_REACH


## combat.js engage's last line, js/world.js campCall: the first of a camp to be pulled shouts, and the nearest other camp
## comes running if no wall stands between. One shout a camp, and the camp that answers doesn't shout again.
static func pulled(s: GameState, m: MobModel, p: PlayerModel) -> void:
	if not m.def.params.has("camp") or m.sp.group == "":
		return
	var mine := s.mobs.filter(func(o: MobModel) -> bool: return not o.dead and o.sp.group == m.sp.group)
	if mine.any(func(o: MobModel) -> bool: return o.mem.has("shouted")):
		return
	for o: MobModel in mine:
		o.mem.shouted = true
	var best: MobModel = null
	var bd := CAMP_CALL
	for o in s.mobs:
		if o.dead or not o.def.params.has("camp") or o.sp.group == m.sp.group or o.sp.group == "" or o.state != &"idle":
			continue
		if o.dist_to(m) < bd and not s.map.wall_between(m.pos(), o.pos()):
			bd = o.dist_to(m)
			best = o
	if best == null:
		return
	s.events.emit(&"shouts", {"mob": m.id})
	for o in s.mobs:
		if not o.dead and o.sp.group == best.sp.group:
			o.mem.shouted = true
	for o in s.mobs:
		if not o.dead and o.sp.group == best.sp.group:
			Combat.engage(s, o, p)
