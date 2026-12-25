class_name MobSpells
extends RefCounted
## Monsters that cast (js/world.js mobCast, healThink, interruptCast, mobSpellHit): a bar fills while it stands still, then
## the spell goes off. Stun, sleep or fear stops it; out of range or behind a wall it misses. The cast lives in m.casting =
## {kind, name, t, dur, ...}: the screen shows the pose and the bar from it.

const HEAL_REACH := 130.0
const RELEASE := 0.26                # how long the pose of a spell going off plays (the pictures are 0.23-0.26 s)
const COLOURS := {"Ash Bolt": Color("#ff9a4a"), "Ember Bolt": Color("#ff8a3c"), "Cinder Lash": Color("#ffb060")}


## The ashcaller's Ash Bolt, the summoner's Cinder Lash, Brother Tallow's Ember Bolt. params: name, first and every
## (seconds), dur, range, x (damage against one melee hit) or boss (8 + 2 a level instead), far (only at someone this far
## past its reach), col.
class CastSpell:
	extends MonsterBehaviours.Behaviour

	func think(s: GameState, m: MobModel, v: Actor, _d: float, _spd: float, dt: float, b: BehaviourDef) -> bool:
		var c := b.params
		if m.casting.get("kind") == &"bolt":
			m.casting.t += dt
			var foe := s.player(m.casting.foe)
			if foe:
				MobSpells.look_at(m, foe)
			if m.casting.t < m.casting.dur:
				return true
			m.casting = {}
			m.mem.bolt = float(c.every)
			m.play(&"bolt", s.time, RELEASE)
			_land(s, m, foe, c)
			return false
		if not m.casting.is_empty():
			return false
		m.mem.bolt = float(m.mem.get("bolt", c.first)) - dt
		if m.mem.bolt > 0.0 or not v is PlayerModel:
			return false
		var d := m.dist_to(v)
		if d >= float(c.range) or (c.has("far") and d <= m.reach() + float(c.far)) or not s.map.sight_clear(m.x, m.y, v.x, v.y):
			return false
		m.casting = {"kind": &"bolt", "name": c.name, "t": 0.0, "dur": float(c.dur), "foe": v.id, "boss": c.has("boss")}
		s.events.emit(&"mob_cast", {"mob": m.id, "player": v.id, "name": c.name, "boss": c.has("boss")})
		return true

	func _land(s: GameState, m: MobModel, p: PlayerModel, c: Dictionary) -> void:
		if p == null or p.dead:
			return
		var why := &"" if m.dist_to(p) <= float(c.range) else &"range"
		if why == &"" and not s.map.sight_clear(m.x, m.y, p.x, p.y):
			why = &"wall"
		s.events.emit(&"mob_bolt", {"mob": m.id, "player": p.id, "name": c.name, "missed": why, "col": c.get("col", "#ff9a4a")})
		if why == &"":
			var dmg: float = 8.0 + 2.0 * m.lv if c.has("boss") else (m.def.damage + m.def.damage_per_level * m.lv) * float(c.x)
			MobSpells.hit(s, m, p, dmg, c.name)


## The fen mender: when one of its group is hurt below a share of its health it casts a heal on the worst off. Never itself.
class HealSpell:
	extends MonsterBehaviours.Behaviour

	func think(s: GameState, m: MobModel, _v: Actor, _d: float, _spd: float, dt: float, b: BehaviourDef) -> bool:
		var h := b.params
		if m.casting.get("kind") == &"heal":
			m.casting.t += dt
			if m.casting.t < m.casting.dur:
				return true
			var who := s.mob(m.casting.who)
			m.casting = {}
			m.mem.heal = float(h.every)
			m.play(&"heal", s.time, RELEASE)
			if who and not who.dead:
				var n := Rules.js_round(who.maxhp * float(h.x))
				who.hp = minf(who.maxhp, who.hp + n)
				s.events.emit(&"mob_healed", {"mob": who.id, "by": m.id, "amount": n})
			return false
		if not m.casting.is_empty():
			return false
		m.mem.heal = float(m.mem.get("heal", h.first)) - dt
		if m.mem.heal > 0.0 or m.sp.group == "":
			return false
		var hurt: MobModel = null
		for o in s.mobs:
			if o != m and not o.dead and o.sp.group == m.sp.group and o.dist_to(m) < HEAL_REACH and o.hp < o.maxhp * float(h.below) \
					and (hurt == null or o.hp / o.maxhp < hurt.hp / hurt.maxhp):
				hurt = o
		if hurt == null:
			return false
		m.casting = {"kind": &"heal", "name": h.name, "t": 0.0, "dur": float(h.dur), "who": hurt.id, "boss": h.has("boss")}
		s.events.emit(&"mob_cast", {"mob": m.id, "player": -1, "name": h.name, "on": hurt.id, "boss": h.has("boss")})
		return true


static func look_at(m: MobModel, v: Actor) -> void:
	m.dir = 1 if v.x > m.x else -1
	if v.pos() != m.pos():
		m.face = (v.pos() - m.pos()).normalized()


## Once a tick, before anything can hold it still: a stunned, sleeping, frightened or no longer fighting caster stops.
static func check(s: GameState, m: MobModel) -> void:
	if m.casting.is_empty():
		return
	var fear: Variant = m.get(&"fear")
	if not (m.mez > 0.0 or m.stun > 0.0 or (fear is float and fear > 0.0) or m.state != &"chase"):
		return
	var heal: bool = m.casting.kind == &"heal"
	for b in m.def.behaviours:                       # the wait before it tries again (a broken heal comes back sooner)
		if heal and b.kind == &"heal_cast":
			m.mem.heal = float(b.params.every) * 0.6
		elif not heal and b.kind == &"cast":
			m.mem.bolt = float(b.params.every)
	s.events.emit(&"mob_cast_broken", {"mob": m.id, "name": m.casting.name})
	m.casting = {}


## js/world.js mobSpellHit: a spell or a burn from a monster. No armour; the level gap, a chanter's song, the Warrior's
## passives. (Shields that soak: Defence.absorb of branch g-classes belongs right before the health goes.)
static func hit(s: GameState, m: MobModel, p: PlayerModel, base: float, label: String, gap := true) -> void:
	var dmg := base * s.rng.rr(0.85, 1.15)
	var ld := m.lv - p.lvl
	if gap:                                       # the King's Bone Throw leaves the level gap out
		dmg *= (1.0 + 0.15 * ld) if ld > 0 else maxf(0.7, 1.0 + 0.05 * ld)
	if m.chant_t > 0.0:
		dmg *= CampWays.CHANT_X
	var n := maxi(1, Rules.js_round(Combat.tank_mods(s, p, dmg)))
	p.hp -= n
	p.set_pose(&"hurt", s.time)
	s.events.emit(&"hurt", {"player": p.id, "mob": m.id, "dmg": n, "spell": label})
	if p.hp <= 0.0 and not Combat.last_stand(s, p):
		Combat.player_die(s, p, m)


## What a melee hit does besides hurting: an ash wisp's touch burns mana too (js/combat.js hurtPlayerNow, def.drain).
static func touch(s: GameState, m: MobModel, p: PlayerModel, dmg: int) -> void:
	var drain := float(m.def.params.get("drain", 0.0))
	if drain > 0.0 and p.mp > 0.0:
		var lost := minf(p.mp, Rules.js_round(dmg * drain))
		p.mp -= lost
		s.events.emit(&"mana_burned", {"player": p.id, "mob": m.id, "amount": lost})
