class_name SkeletonKing
extends BossScript
## The Skeleton King (boss1, Dungeon 1's crypt). He walks up and swings like any monster, and on top of that:
## - Bone Throw (world.js:378 bossThink): 3 s in, then 5 s after each: he stands still 2 s, then the bone hits whoever he
##   threw it at, unless they are out of range by then. A stun, sleep or fear breaks it off.
## - His head (world.js:414 kingHeadStart): at half health he grips his skull (1.32 s), rips it off, and three bats burst
##   out of his neck. The move's clock runs even while he is stunned. Bats: king_bat.gd.
##
## For the screen (fields): cast {name, t, dur, bone, who, thrown}; head_on (tearing or torn), head_t (seconds into the
##   move), head_out (he fights on, headless), bats, back (where living bats were when he died: they fly home from there).
## Events: boss_cast {mob, player, name, dur}, bone_launch {mob, player, far, secs}, bone_land {mob, player, how: hit/miss/
##   dodge}, spell_hurt, boss_interrupted, king_grips {mob}, king_rip {mob}, king_bats {mob}, king_head_off {mob},
##   king_bat_out {mob, bat, i}, king_bats_home {mob, back: [Vector2]}, king_whole {mob} (reset).

const FIRST := 3.0                    # world.js:352 BOLT
const EVERY := 5.0
const CAST_S := 2.0
const RANGE := 110.0
const FLIGHT := 0.32                  # anim.js:8 BONE_FLIGHT: it leaves his hand this long before it lands
const RIP := 1.32                     # king8.js khT: the skull comes off
const BORN := RIP + 0.12 + 0.03       # the first bat leaves his neck
const OUT := RIP + 0.12 + 0.2 + 0.14  # he fights on
const STAGGER := 0.06                 # king8.js KH_STAGGER: the gap between bats
const BATS := 3                       # mobs.js:150 KING_BATS.solo, the same count in a group since v0.335

var bolt := FIRST                     # seconds to the next Bone Throw
var head_on := false                  # the move has started
var head_t := 0.0
var head_out := false
var bats: Array[MobModel] = []
var back: Array[Vector2] = []


func owns() -> Array[StringName]:
	return [&"boss_think"]


func clock(s: GameState, m: MobModel, dt: float) -> void:
	if head_on:
		_head_tick(s, m, dt)
	if not cast.is_empty() and (m.lost > 0.0 or m.state != &"chase"):   # update.js:156: the fight slipped away mid-cast
		held(s, m)


func interrupted(_s: GameState, _m: MobModel, _c: Dictionary) -> void:
	bolt = EVERY


func think(s: GameState, m: MobModel, v: Actor, _d: float, _spd: float, dt: float) -> bool:
	if m.aslow > 0.0 and m.slow_cast and m.aslow_x > 0.0:
		dt /= m.aslow_x                              # world.js:382: a slowed mind casts slower and waits longer
	if head_on and not head_out:
		return true
	if not head_on and cast.is_empty() and m.hp < m.maxhp / 2.0:
		head_on = true
		head_t = 0.0
		s.events.emit(&"king_grips", {"mob": m.id})
		return true
	if not cast.is_empty():
		return _bone(s, m, dt)
	bolt -= dt
	var foe := Bosses.foe(s, m, v)
	if bolt <= 0.0 and foe and m.dist_to(foe) < RANGE and (s.map.zone == "arena" or s.map.sight_clear(m.x, m.y, foe.x, foe.y)):
		cast = {"name": "Bone Throw", "t": 0.0, "dur": CAST_S, "boss": true, "bone": true, "who": foe.id, "thrown": false}
		s.events.emit(&"boss_cast", {"mob": m.id, "player": foe.id, "name": cast.name, "dur": CAST_S})
		return true
	return false


## The bone in his hand. True while he holds it up.
func _bone(s: GameState, m: MobModel, dt: float) -> bool:
	cast.t += dt
	var p := s.player(cast.who)
	if not cast.thrown and cast.t >= CAST_S - FLIGHT:
		cast.thrown = true
		var slow := m.aslow_x if m.aslow > 0.0 and m.slow_cast and m.aslow_x > 0.0 else 1.0
		s.events.emit(&"bone_launch", {"mob": m.id, "player": cast.who, "far": p == null or m.dist_to(p) > RANGE, "secs": FLIGHT * slow})
	if cast.t < CAST_S:
		return true
	cast = {}
	bolt = EVERY
	var how := &"hit"
	if p == null or p.dead or m.dist_to(p) > RANGE:
		how = &"miss"
	elif p.buff(&"deflect") > 0.0:
		how = &"dodge"
	s.events.emit(&"bone_land", {"mob": m.id, "player": p.id if p else -1, "how": how})
	if how == &"hit":
		Bosses.spell_hit(s, m, p, 8.0 + 2.0 * m.lv, "Bone Throw", false)
	return m.state != &"chase" or p == null or p.dead   # it killed them: no swing at a body


## world.js:417 kingHeadTick: the rip, the bats one after the other, then he is free again.
func _head_tick(s: GameState, m: MobModel, dt: float) -> void:
	var was := head_t
	head_t += dt
	if was < RIP and head_t >= RIP:
		s.events.emit(&"king_rip", {"mob": m.id})
	if was < BORN and head_t >= BORN:
		s.events.emit(&"king_bats", {"mob": m.id})
	if not head_out and head_t >= OUT:
		head_out = true
		s.events.emit(&"king_head_off", {"mob": m.id})
	while bats.size() < BATS and head_t >= BORN + bats.size() * STAGGER:
		_bat_out(s, m, bats.size())


func _bat_out(s: GameState, m: MobModel, i: int) -> void:
	var at := Vector2(Rules.js_round(m.x) + (0 if m.dir < 0 else -1), m.y + 2.0)
	if s.map.blocked(at.x, at.y):
		at = m.pos()
	var b := Bosses.call_up(s, &"kbat", at, m.lv, null)
	b.threat = m.threat.duplicate()                  # after whoever he is fighting
	b.at_pull = true
	b.atk = 1.0 + 0.25 * i
	(b.boss as KingBat).setup(m, i, BATS)
	bats.append(b)
	s.events.emit(&"king_bat_out", {"mob": m.id, "bat": b.id, "i": i})


## world.js:444 kingDeathBats: the living ones leave the fight at once; he pays out as normal.
func died(s: GameState, m: MobModel, _p: PlayerModel) -> bool:
	back.clear()
	for b in bats:
		if not b.dead:
			back.append(b.pos())
	_bats_gone(s)
	s.events.emit(&"king_bats_home", {"mob": m.id, "back": back.duplicate()})
	return false


## world.js:448 kingHeadReset: bats gone, head back on, the move can happen again.
func reset(s: GameState, m: MobModel) -> void:
	super(s, m)
	_bats_gone(s)
	bats.clear()
	bolt = FIRST
	head_t = 0.0
	head_out = false
	if head_on:
		head_on = false
		s.events.emit(&"king_whole", {"mob": m.id})


func _bats_gone(s: GameState) -> void:
	for b in bats:
		Bosses.vanish_quietly(s, b)
