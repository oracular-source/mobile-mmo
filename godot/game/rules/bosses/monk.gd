class_name MonkScript
extends BossScript
## What Dungeon 1's two monks share (prior.gd, bellringer.gd): one telegraphed cast on a clock, wailing and vanishing at a
## quarter of their health instead of dying (world.js:859-909 vanishMob), and coming back softer in Brother Iris's finale.
##
## For the screen (fields on MobModel.boss):
##   cast          {name, t, dur, boss, kind, ...}: the bar, empty when not casting
##   cd            seconds to the next cast
##   vanished, vanish_t0, vanish_secs    leaving: from which game time, and how long until the kill counts. The pose is
##                 "vanish" (pose_at = vanish_t0); the monster leaves GameState.mobs at once, so draw it from the event
##   finale        a returning one
## Events:
##   boss_cast {mob, name, dur, ...the move's own}     boss_interrupted {mob, name}
##   boss_vanished {mob, type, x, y, hx, hy, secs}     then, secs later, the ordinary mob_killed for the same mob id

const VANISH_AT := 0.25              # world.js VANISH.at: the share of health he leaves at
const FINALE_DMG := 0.75             # world.js FINALE.dmg: a returning one hits softer
const BROKEN := 0.6                  # world.js:379 interruptCast: a broken cast comes back after this share of the wait

var cd: float = 0.0
var vanished := false
var vanish_t0: float = 0.0
var vanish_secs: float = 0.0

## Brother Iris's finale sets these two right after spawning him (his health is the finale's too: FINALE.hp).
## turns has may_cast(kind: StringName) -> bool and did_cast(kind: StringName) (world.js finaleTurn, finaleNext).
var finale := false
var turns: Object = null
var _softened := false

# Each monk sets these in _init.
var kind: StringName                 # his cast: grasp or toll
var first: float                     # seconds into the fight before the first one
var every: float
var near_px: float                   # he only starts it with someone this close
var finale_px: float                 # the same in the finale
var leave_secs: float                # how long his wail and vanishing take, before the kill counts


func owns() -> Array[StringName]:
	return [kind]


## The cast's start: fill in cast. Called when its time has come.
func _begin(_s: GameState, _m: MobModel, _v: Actor) -> void:
	pass


## The cast is done: what it does.
func _land(_s: GameState, _m: MobModel, _c: Dictionary) -> void:
	pass


## Anything else on its own clock during the fight (the Prior's risen dead).
func _fight_tick(_s: GameState, _m: MobModel, _v: Actor, _dt: float) -> void:
	pass


## Something more as he vanishes (the Bellringer's last toll).
func _leaving(_s: GameState, _m: MobModel) -> void:
	pass


func clock(s: GameState, m: MobModel, _dt: float) -> void:
	if finale and not _softened:
		_soften(m)
	if not cast.is_empty() and (m.state != &"chase" or m.lost > 0.0):   # update.js:153: nobody left to cast at
		held(s, m)


## world.js graspThink / tollThink.
func think(s: GameState, m: MobModel, v: Actor, _d: float, _spd: float, dt: float) -> bool:
	if v == null:
		return false
	_fight_tick(s, m, v, dt)
	if not cast.is_empty():
		cast.t += dt
		if cast.t < cast.dur:
			return true
		var c := cast
		cast = {}
		cd = every
		if finale and turns:
			turns.did_cast(kind)
		_land(s, m, c)
		return m.state != &"chase" or Combat.victim(s, m) != v   # it killed them: no swing at a body
	var d := _nearest(s, m)
	if finale:
		if turns == null or not turns.may_cast(kind) or d > finale_px:
			return false
	else:
		cd -= dt
		if cd > 0.0 or d >= near_px:
			return false
	_begin(s, m, v)
	var e := cast.duplicate()
	e.merge({"mob": m.id})
	s.events.emit(&"boss_cast", e)
	return true


func interrupted(_s: GameState, _m: MobModel, _c: Dictionary) -> void:
	cd = every * BROKEN
	if finale and turns:
		turns.did_cast(kind)


## combat.js:146: at a quarter of his health he wails and is gone, however hard the hit was.
func hurt_to(s: GameState, m: MobModel, p: PlayerModel) -> bool:
	if finale or vanished or m.hp > m.maxhp * VANISH_AT:
		return false
	vanished = true
	vanish_t0 = s.time
	vanish_secs = leave_secs
	cast = {}
	m.dead = true                    # out of the fight at once; the kill itself counts when he's gone
	m.set_pose(&"vanish", s.time)
	for pid: int in s.players:
		if s.players[pid].target_id == m.id:
			s.players[pid].target_id = -1
	s.events.emit(&"boss_vanished", {"mob": m.id, "type": m.type, "x": m.x, "y": m.y, "hx": m.hx, "hy": m.hy, "secs": vanish_secs})
	_leaving(s, m)
	s.add_timer(0.0, &"remove_mob", {"mob": m.id})
	s.add_timer(vanish_secs, &"call", {"fn": _counts.bind(m, p), "settle": true})   # bound to m, so he outlives the monster list
	return true


## The kill: XP, his drop, and the world's reactions (the doors, the water).
func _counts(s: GameState, m: MobModel, p: PlayerModel) -> void:
	KillPayout.kill(s, m, p)


func reset(s: GameState, m: MobModel) -> void:
	super(s, m)
	cd = first


## A returning one: three quarters of the damage (combat.js:246 for swings; the Toll is worked out from the same numbers),
## and nothing to loot. His own copy of the numbers, so the type's stay as they are.
func _soften(m: MobModel) -> void:
	_softened = true
	m.def = m.def.duplicate()
	m.def.damage *= FINALE_DMG
	m.def.damage_per_level *= FINALE_DMG
	if m.sp:
		m.sp.no_loot = true
		m.sp.no_respawn = true


## net.js:602 foeDist: how far the nearest living player is.
static func _nearest(s: GameState, m: MobModel) -> float:
	var best := INF
	for pid: int in s.players:
		if not s.players[pid].dead:
			best = minf(best, m.dist_to(s.players[pid]))
	return best
