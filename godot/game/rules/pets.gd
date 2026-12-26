class_name Pets
extends RefCounted
## Every pet rule (combat.js raisePet, charmMob, updatePet, hurtPet): calling one, what it does each tick, your orders,
## getting hurt, and a charm breaking. The web game kept `pet` and `pet2` as globals and swapped them so the second could
## run the first one's code; here a pet is always a parameter and an owner simply has a list.

const CHASE_SPEED := 38.0
const FOLLOW_SPEED := 40.0
const CATCH_UP_SPEED := 52.0
const FOLLOW_FROM := 30.0            # starts back to your side past this; one threshold for both made it jitter
const CATCH_UP_FROM := 60.0
const SWING_REACH := 12.0
const BASH_REACH := 14.0
const TAUNT_REACH := 60.0
const HELP_RANGE := 90.0             # picks fights this close to you on its own
const LOST_AT := 240.0               # farther than this it is simply back beside you
const NOTICED_X := 0.8               # update.js:157: monsters notice a pet from a bit less far than you
const REST_HEAL := 0.02              # share of its health a second out of a fight
const FIRST_HIT_THREAT := 20.0
const DAMAGE_PER_INT := 0.03         # classes.js STATS.pet
const SPLASH_REACH := 20.0           # Wildfire


# --- calling and losing them -------------------------------------------------------------------------------------------

static func main(p: PlayerModel) -> PetModel:
	return p.pets[0] if not p.pets.is_empty() else null


## The pet Burnout and Detonate work on (and, not a sword, the ones Mend does).
static func main_summon(p: PlayerModel) -> PetModel:
	var q := main(p)
	return q if q and q.is_summon() else null


## combat.js raisePet: its numbers come from the ability's `pet` record (none = the Necromancer's skeleton) at your level.
static func summon(s: GameState, p: PlayerModel, def: Dictionary) -> void:
	if def.is_empty():
		def = s.tuning.raw.SKELETON
	for q: PetModel in p.pets.duplicate():
		if q.is_charm():
			release_charm(s, p, q)                   # a new pet is how you let a charmed one go early
		else:
			_gone(s, p, q, &"replaced")
	var sides: Array = [1, -1] if def.has("pair") else [1]
	for side: int in sides:
		var q := _make(s, p, def)
		q.x = p.x - 12.0 * p.dir * side
		q.y = p.y + 4.0
		if s.map.blocked(q.x, q.y):
			q.x = p.x
			q.y = p.y
		p.pets.append(q)
		s.events.emit(&"pet_summoned", {"player": p.id, "pet": q.id, "name": q.name, "look": q.look, "x": q.x, "y": q.y,
			"say": def.get("say", "")})


static func _make(s: GameState, p: PlayerModel, def: Dictionary) -> PetModel:
	var q := PetModel.new()
	q.id = s.new_id()
	q.owner_id = p.id
	q.name = def.name
	q.look = StringName(def.img)
	q.lv = p.lvl
	q.maxhp = Rules.js_round(def.hp[0] + def.hp[1] * p.lvl)
	q.hp = q.maxhp
	q.dmg = def.dmg[0] + def.dmg[1] * p.lvl
	q.ac = def.ac + p.lvl
	q.rate = def.get("atk", 1.8)
	q.threat_x = def.get("threat", 3.0)
	q.life = def.get("life", 0.0)
	q.burn = def.burn[0] + def.burn[1] * p.lvl if def.has("burn") else 0.0
	q.boom = def.get("boom", 1.0)
	q.boom_stun = def.get("boomStun", 0.0)
	q.bash = def.get("bash", {})
	q.taunt = def.get("taunt", 0.0)
	q.tap = def.get("tap", 0.0)
	q.dir = p.dir
	q.face = p.face
	return q


## It leaves the world. why: slain, faded (its time was up), replaced, exploded, owner_died, left_behind.
static func _gone(s: GameState, p: PlayerModel, q: PetModel, why: StringName) -> void:
	p.pets.erase(q)
	# Monsters stop caring about it. With a second pet out, only the ones that were after this one do; a new pet called in
	# its place takes over what it held.
	for m in s.mobs:
		if why == &"replaced":
			break
		if p.pets.is_empty() or m.pet_id == q.id or m.pet_id < 0:
			m.pet_threat.erase(p.id)
	s.events.emit(&"pet_died" if why == &"slain" else &"pet_gone",
		{"player": p.id, "pet": q.id, "name": q.name, "why": why, "x": q.x, "y": q.y})


static func dismiss(s: GameState, p: PlayerModel, q: PetModel, why: StringName) -> void:
	_gone(s, p, q, why)


## You fell: summons vanish, a charmed monster walks home.
static func owner_died(s: GameState, p: PlayerModel) -> void:
	for q: PetModel in p.pets.duplicate():
		if q.is_charm():
			release_charm(s, p, q, true)
		else:
			_gone(s, p, q, &"owner_died")


## world.js:266: you walked into another area. Summons come along; a charmed monster belongs to the place you left.
static func owner_moved(s: GameState, p: PlayerModel) -> void:
	for q: PetModel in p.pets.duplicate():
		if q.is_charm():
			_gone(s, p, q, &"left_behind")
	for i in p.pets.size():
		_beside(p, p.pets[i], -10.0 if i == 0 else 10.0)


static func _beside(p: PlayerModel, q: PetModel, dx: float) -> void:
	q.x = p.x + dx
	q.y = p.y + 4.0
	q.target_id = -1
	q.wp = {}


# --- your orders (the pet bar) -------------------------------------------------------------------------------------------

## combat.js petAttack, petBackOff, breakCharm. pet_id -1 = all of them.
static func order(s: GameState, p: PlayerModel, what: StringName, pet_id: int) -> void:
	var who: Array[PetModel] = p.pets.filter(func(q: PetModel) -> bool: return pet_id < 0 or q.id == pet_id)
	if who.is_empty():
		return
	match what:
		&"attack":
			var t := s.mob(p.target_id)
			for q in who:
				q.hold = false
				if t and not t.dead:
					q.target_id = t.id
					q.ordered_id = t.id               # asleep or not: your call to wake it
					q.sent_id = t.id if who.size() > 1 or pet_id >= 0 else -1
					q.follow = false
		&"back_off":
			for q in who:
				q.hold = true
				q.follow = true
				q.target_id = -1
				q.ordered_id = -1
				q.sent_id = -1
		&"break_charm":
			for q in who:
				if q.is_charm():
					release_charm(s, p, q)
	s.events.emit(&"pet_order", {"player": p.id, "pet": pet_id, "order": what, "target": p.target_id})


# --- charm ---------------------------------------------------------------------------------------------------------------

## combat.js charmMob: the monster leaves the enemy list and fights for you. A summon already out fights on beside it.
static func charm(s: GameState, p: PlayerModel, m: MobModel, secs: float, thrall: float) -> void:
	for q: PetModel in p.pets.duplicate():
		if q.is_charm():
			release_charm(s, p, q)
	s.mobs.erase(m)
	for o in s.mobs:
		o.pet_threat.erase(p.id)
	for pid: int in s.players:
		if s.players[pid].target_id == m.id:
			s.players[pid].target_id = -1
	var q := PetModel.new()
	q.id = s.new_id()
	q.owner_id = p.id
	q.charmed = m
	q.name = m.def.display_name.trim_prefix("a ").trim_prefix("an ")
	q.look = m.def.look_id
	q.lv = m.lv
	q.x = m.x
	q.y = m.y
	q.dir = m.dir
	q.face = m.face
	q.hp = m.hp
	q.maxhp = m.maxhp
	q.dmg = (m.def.damage + m.def.damage_per_level * m.lv) * float(s.tuning.raw.CHARM_X)
	q.ac = 6.0 + m.lv
	q.rate = s.tuning.mob_swing
	q.charm_t = secs
	q.charm_max = secs
	q.thrall = thrall
	p.pets.push_front(q)
	s.events.emit(&"charmed", {"player": p.id, "mob": m.id, "pet": q.id, "secs": secs})


## combat.js releaseCharm: it comes back where the pet stood, with the pet's health, and goes for you. calmly: you died.
static func release_charm(s: GameState, p: PlayerModel, q: PetModel, calmly := false) -> void:
	var m := q.charmed
	p.pets.erase(q)
	m.clear_effects()
	m.x = q.x
	m.y = q.y
	m.wp = {}
	m.hp = maxf(1.0, Rules.js_round(q.hp))
	m.threat = {}
	m.pet_threat = {}
	m.pet_hit = false
	s.mobs.append(m)
	if calmly or p.dead:
		m.state = &"return"
	elif q.thrall > 0.0:
		m.state = &"idle"
		m.mez = q.thrall
		m.calm = q.thrall + 6.0
		m.wx = m.x
		m.wy = m.y
	else:
		m.state = &"chase"
		m.threat[p.id] = 999.0
		m.atk = 1.0
	s.events.emit(&"charm_broke", {"player": p.id, "mob": m.id, "pet": q.id, "asleep": m.mez > 0.0, "angry": m.state == &"chase"})


## The monster under one of this player's charms, by its own id, so you can target it (and break the charm by attacking).
static func charmed_mob(p: PlayerModel, mob_id: int) -> MobModel:
	for q in p.pets:
		if q.is_charm() and q.charmed.id == mob_id:
			return q.charmed
	return null


static func by_id(p: PlayerModel, pet_id: int) -> PetModel:
	for q in p.pets:
		if q.id == pet_id:
			return q
	return null


static func holder_of(p: PlayerModel, m: MobModel) -> PetModel:
	for q in p.pets:
		if q.charmed == m:
			return q
	return null


# --- getting hurt, getting healed ------------------------------------------------------------------------------------------

## combat.js hurtPet: a monster's melee hit on a pet.
static func hit_by_mob(s: GameState, m: MobModel, q: PetModel) -> void:
	var n := (m.def.damage + m.def.damage_per_level * m.lv) * s.rng.rr(0.7, 1.25) * 100.0 / (100.0 + q.ac * 4.0) * Defence.weak_share(m)
	hurt(s, s.player(q.owner_id), q, maxi(1, Rules.js_round(n)), m)


static func hurt(s: GameState, p: PlayerModel, q: PetModel, n: int, m: MobModel = null) -> void:
	q.hp -= n
	q.set_pose(&"hurt", s.time)
	s.events.emit(&"pet_hurt", {"player": p.id, "pet": q.id, "mob": m.id if m else -1, "dmg": n})
	if q.hp > 0.0:
		return
	if q.is_charm():                                  # the monster dies with it: no XP, its spawn clock starts
		var c := q.charmed
		c.dead = true
		if c.sp:
			c.sp.mob = null
			c.sp.timer = INF if c.sp.no_respawn else Rules.respawn_time(c)
	_gone(s, p, q, &"slain")


static func heal(s: GameState, q: PetModel, n: int, label := "") -> void:
	q.hp = minf(q.maxhp, q.hp + n)
	s.events.emit(&"pet_healed", {"player": q.owner_id, "pet": q.id, "amount": n, "label": label})


## Elemental Link: your summon takes half of a melee hit. Returns what is left for you.
static func share_hit(s: GameState, p: PlayerModel, dmg: float, m: MobModel) -> float:
	var q := main_summon(p)
	if p.buff(&"link") <= 0.0 or q == null or dmg <= 1.0:
		return dmg
	var half := int(floor(dmg / 2.0))
	hurt(s, p, q, half, m)
	return dmg - half


# --- each tick ---------------------------------------------------------------------------------------------------------------

static func tick(s: GameState, p: PlayerModel, dt: float) -> void:
	if p.steal_t > 0.0:
		p.steal_t -= dt
	for q: PetModel in p.pets.duplicate():
		if p.pets.has(q):
			_tick_one(s, p, q, q != p.pets[0], dt)


## combat.js updatePetOne. second: it isn't the main pet, so it looks after what the main one leaves loose.
static func _tick_one(s: GameState, p: PlayerModel, q: PetModel, second: bool, dt: float) -> void:
	q.moved = false
	q.atk = maxf(0.0, q.atk - dt)
	if p.buff(&"burnout") > 0.0 and p.pet_drain > 0.0 and not second:
		q.hp = maxf(1.0, q.hp - q.maxhp * p.pet_drain * dt)
	if q.is_charm():
		q.charm_t -= dt
		if q.charm_t <= 0.0:
			release_charm(s, p, q)
			return
	if q.life > 0.0:
		q.life -= dt
		if q.life <= 0.0:
			_gone(s, p, q, &"faded")
			return
	_taunt_back(s, p, q, dt)
	_pick_target(s, p, q, second)
	var t := s.mob(q.target_id)
	_stone_fist(s, q, t, dt)
	if t:
		_fight(s, p, q, t, dt)
	else:
		_heel(s, p, q, dt)
	if q.dist_to(p) > LOST_AT:
		_beside(p, q, 0.0)
	if q.is_charm():                                  # the monster under the charm goes where the pet goes
		q.charmed.x = q.x
		q.charmed.y = q.y
		q.charmed.hp = q.hp
		q.charmed.dir = q.dir
	q.settle_pose(s.time, MonsterBehaviours.POSE_HOLD)


static func _pick_target(s: GameState, p: PlayerModel, q: PetModel, second: bool) -> void:
	var t := s.mob(q.target_id)
	if t == null or t.dead or (t.mez > 0.0 and q.ordered_id != t.id):   # never wakes a sleeper on its own
		q.target_id = -1
	if q.hold:
		return
	if second:
		var other := p.pets[0].target_id
		if (q.target_id < 0 or q.target_id == other) and not (q.sent_id >= 0 and q.sent_id == q.target_id):
			var loose := nearest(s, p, HELP_RANGE, func(m: MobModel) -> bool: return awake_and_fighting(m) and m.id != other and on_owner(m, p))
			if loose:
				q.target_id = loose.id
	if q.target_id < 0:
		var mine := s.mob(p.target_id)
		if mine and awake_and_fighting(mine):
			q.target_id = mine.id
			return
		# the nearest to the pet of what is near you
		var near := nearest(s, q, INF, func(m: MobModel) -> bool: return awake_and_fighting(m) and m.dist_to(p) < HELP_RANGE)
		if near:
			q.target_id = near.id


static func _fight(s: GameState, p: PlayerModel, q: PetModel, t: MobModel, dt: float) -> void:
	if q.dist_to(t) > SWING_REACH:
		s.paths.path_to(q, t.x, t.y, CHASE_SPEED, dt)
		return
	q.dir = 1 if t.x > q.x else -1
	if t.pos() != q.pos():
		q.face = (t.pos() - q.pos()).normalized()
	if q.atk > 0.0:
		return
	q.atk = q.rate / _haste(s, p, t)
	q.set_pose(&"swing", s.time)
	s.events.emit(&"pet_swing", {"player": p.id, "pet": q.id, "mob": t.id})
	var roll: Array = s.tuning.raw.ROLL.pet
	var hit := q.dmg * s.rng.rr(roll[0], roll[1]) * (1.0 + p.stat(&"intelligence") * DAMAGE_PER_INT) * q.first_hit
	q.first_hit = 1.0
	var near_it: Array[MobModel] = []
	if p.buff(&"burnout") > 0.0 and p.pet_splash > 0.0:
		near_it = s.mobs_within(t.pos(), SPLASH_REACH, false, t)
	Combat.hit_mob(s, t, hit * (1.0 - t.def.armor), &"melee", q.name, p, false, false, q)
	for o in near_it:
		Combat.hit_mob(s, o, hit * p.pet_splash * (1.0 - o.def.armor), &"melee", q.name, p, false, false, q)
	if q.tap > 0.0:
		Combat.heal(s, p, maxi(1, Rules.js_round(hit * (1.0 - t.def.armor) * q.tap)), q.name)
	if q.burn > 0.0 and not t.dead:
		var b: Dictionary = s.tuning.raw.PET_BURN
		DotKinds.put(t, {"id": &"burn", "name": "Burn", "t": float(b.t), "next": float(b.first), "dmg": q.burn, "by": p.id, "pet": q.id})


## How much faster it swings: Burnout, and the Enchanter's passive (it steals speed from what you slowed, and keeps it a while).
static func _haste(s: GameState, p: PlayerModel, t: MobModel) -> float:
	var pa := p.cls.passive
	if pa.get("kind") == "steal" and t.aslow > 0.0:
		var slow := t.aslow_x if t.aslow_x > 0.0 else s.tuning.aslow_default
		p.steal_x = minf(pa.max, (slow - 1.0) * float(pa.get("k", 0.5)))
		p.steal_t = pa.t
	var x := 1.0
	if p.buff(&"burnout") > 0.0:
		x *= p.pet_haste if p.pet_haste > 0.0 else 1.3
	if p.steal_t > 0.0:
		x *= 1.0 + p.steal_x
	return x


static func _heel(s: GameState, p: PlayerModel, q: PetModel, dt: float) -> void:
	var d := q.dist_to(p)
	if d > FOLLOW_FROM:
		q.follow = true
	if q.follow:
		var spot := Vector2(p.x - 12.0 * p.dir, p.y + 4.0)
		if s.paths.path_to(q, spot.x, spot.y, CATCH_UP_SPEED if d > CATCH_UP_FROM else FOLLOW_SPEED, dt) or q.pos().distance_to(spot) < 6.0:
			q.follow = false
	q.hp = minf(q.maxhp, q.hp + q.maxhp * REST_HEAL * dt)


## Bone Knight, Ghoul: every few seconds it takes back one monster that turned on you.
static func _taunt_back(s: GameState, p: PlayerModel, q: PetModel, dt: float) -> void:
	if q.taunt <= 0.0:
		return
	q.taunt_t -= dt
	if q.taunt_t > 0.0:
		return
	var m := nearest(s, p, INF, func(o: MobModel) -> bool: return awake_and_fighting(o) and on_owner(o, p) and o.dist_to(q) < TAUNT_REACH)
	if m == null:
		return
	q.taunt_t = q.taunt
	m.pet_threat[p.id] = m.threat.get(p.id, 0.0) + 30.0
	m.pet_id = q.id
	if s.mob(q.target_id) == null:
		q.target_id = m.id
	s.events.emit(&"taunted", {"mob": m.id, "player": p.id, "pet": q.id})


## The Earth elemental's stone fist: saved until what it fights starts a cast, which the short stun breaks.
static func _stone_fist(s: GameState, q: PetModel, t: MobModel, dt: float) -> void:
	if q.bash.is_empty():
		return
	q.bash_t = maxf(0.0, q.bash_t - dt)
	if t == null or t.dead or not t.is_casting() or q.bash_t > 0.0 or q.dist_to(t) > BASH_REACH:
		return
	q.bash_t = q.bash.cd
	t.stun = maxf(t.stun, q.bash.dur)
	s.events.emit(&"stunned", {"mob": t.id, "secs": t.stun, "pet": q.id})


# --- small questions the rules above and the kinds share ----------------------------------------------------------------------

static func awake_and_fighting(m: MobModel) -> bool:
	return not m.dead and m.state == &"chase" and m.mez <= 0.0


## It hates you at least as much as your pets.
static func on_owner(m: MobModel, p: PlayerModel) -> bool:
	return m.threat.get(p.id, 0.0) >= m.pet_threat.get(p.id, 0.0)


static func nearest(s: GameState, to: Actor, reach: float, ok: Callable) -> MobModel:
	var best: MobModel = null
	var bd := reach
	for m in s.mobs:
		var d := m.dist_to(to)
		if d < bd and ok.call(m):
			bd = d
			best = m
	return best
