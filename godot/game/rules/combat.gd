class_name Combat
extends RefCounted
## Hits, threat, getting hurt, dying. Static functions on a GameState; they emit events and never touch a screen.

const ROOT_BREAK := 0.25             # combat.js:20
const GROUP_PULL := 70.0             # combat.js:105: a pack joins from this far
const SOUL_MAX := 20                 # mobs.js SOUL_MAX: a safety cap, every soul is kept


## Who a monster goes for: the living player with the most threat on it (combat.js victim; solo that's always you).
## A packmate pulled in without any threat yet goes for the nearest player.
static func victim(s: GameState, m: MobModel) -> PlayerModel:
	var best: PlayerModel = null
	var bt := 0.0
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		var th: float = m.threat.get(pid, 0.0)
		if not p.dead and th > bt:
			bt = th
			best = p
	if best:
		return best
	var bd := INF
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if not p.dead and m.dist_to(p) < bd:
			bd = m.dist_to(p)
			best = p
	return best


## Monsters fighting this player right now (combat.js fightingMe).
static func fighting(s: GameState, p: PlayerModel) -> Array[MobModel]:
	var out: Array[MobModel] = []
	for m in s.mobs:
		if not m.dead and m.state == &"chase" and m.lost <= 0.0 and victim(s, m) == p:
			out.append(m)
	return out


## fx.js inCombat, per player: something is fighting you, or fighting after you hit it.
static func in_combat(s: GameState, p: PlayerModel) -> bool:
	for m in s.mobs:
		if not m.dead and m.state == &"chase" and (m.threat.get(p.id, 0.0) > 0.0 or victim(s, m) == p):
			return true
	return false


## combat.js:93 engage: it turns on you (and its pack with it).
static func engage(s: GameState, m: MobModel, p: PlayerModel) -> void:
	if m.dead or p.dead or m.state == &"drift":      # a candle wisp never turns to fight (combat.js:95)
		return
	arrive_end(s, p)
	m.threat[p.id] = m.threat.get(p.id, 0.0) + 1.0
	if m.state != &"chase":
		m.state = &"chase"
		if p.target_id < 0:
			p.target_id = m.id
		s.events.emit(&"notice", {"mob": m.id, "player": p.id})
	if m.sp and m.sp.group != "":
		for o in s.mobs:
			if o != m and not o.dead and o.sp and o.sp.group == m.sp.group and o.state != &"chase" and o.calm <= 0.0 and o.dist_to(m) < GROUP_PULL:
				o.state = &"chase"
				s.events.emit(&"joins", {"mob": o.id})


static func def_threat(p: PlayerModel) -> float:
	return float(p.cls.params.get("defThreat", 1.0)) if p.buff(&"stance") > 0.0 else 1.0


## combat.js:112 hitMob for a player's hit. melee: a weapon skill, which the level-gap cut leaves whole (LVGAP.melee).
static func hit_mob(s: GameState, m: MobModel, dmg: float, kind: StringName, label: String, p: PlayerModel, melee: bool = false) -> void:
	if m.dead:
		return
	var t := s.tuning
	if m.crack > 0.0:
		dmg *= 1.2
	dmg *= float(p.cls.params.get("tierX", 1.0))      # BAL3: one damage dial per class, every hit and DoT
	var lg := t.lvgap
	if float(lg.x) > 0.0 and not (melee and float(lg.melee) == 0.0 and (kind == &"direct" or kind == &"shatter")):
		var ld := m.lv - p.lvl
		if ld > 0:
			if float(lg.miss) > 0.0 and s.rng.next() < float(lg.miss) * ld:
				s.events.emit(&"miss", {"mob": m.id, "player": p.id, "label": label})
				return
			dmg *= maxf(0.2, 1.0 - float(lg.x) * ld)
	var crit := false
	if kind != &"song" and kind != &"shield" and s.rng.next() < Rules.crit_chance(p):
		crit = true
		dmg *= t.crit_x
	var n := maxi(1, Rules.js_round(dmg))
	m.hp -= n
	m.pdmg += n
	m.threat[p.id] = m.threat.get(p.id, 0.0) + n * def_threat(p)
	s.events.emit(&"hit", {"mob": m.id, "player": p.id, "dmg": n, "crit": crit, "kind": kind, "label": label})
	engage(s, m, p)
	if m.mez > 0.0:
		m.mez = 0.0
	if kind == &"direct" and m.def.params.has("shell"):   # combat.js:142: Ironshell pulls in; you're told why once
		s.events.emit(&"glances", {"mob": m.id, "player": p.id, "first": not m.glanced.has(p.id)})
		m.glanced[p.id] = true
	if kind == &"direct":
		m.lost = 0.0
		if m.root > 0.0 and s.rng.next() < ROOT_BREAK:
			m.root = 0.0
	if m.boss and m.boss.hurt_to(s, m, p):
		return
	if m.hp <= 0.0:
		KillPayout.kill(s, m, p)


## combat.js:234 hurtPlayerNow: a monster's melee hit on you, the Warrior's passives, armour, a chance to break a cast.
## o: a special hit (the Boar Boss's charge): x times its swing, its own roll [low, high], no_dodge, what = its name.
static func hurt_player(s: GameState, m: MobModel, p: PlayerModel, o: Dictionary = {}) -> void:
	var t := s.tuning
	var dmg := (m.def.damage + m.def.damage_per_level * m.lv) * float(o.get("x", 1.0))
	var roll: Array = o.get("roll", [0.7, 1.25])
	dmg *= s.rng.rr(roll[0], roll[1])
	var ld := m.lv - p.lvl
	dmg *= (1.0 + 0.15 * ld) if ld > 0 else maxf(0.7, 1.0 + 0.05 * ld)
	if p.buff(&"stance") > 0.0:
		dmg *= p.stance_x if p.stance_x > 0.0 else t.stance_take
	dmg = tank_mods(s, p, dmg)
	dmg *= 100.0 / (100.0 + (p.cls.armor_class + p.stat(&"armor_class")) * 4.0)
	if p.sit:
		dmg *= 1.25
		p.sit = false
	var n := maxi(1, Rules.js_round(dmg))
	p.hp -= n
	p.set_pose(&"hurt", s.time)
	s.events.emit(&"hurt", {"player": p.id, "mob": m.id, "dmg": n, "what": o.get("what", "")})
	if p.casting() and s.rng.next() < t.cast_push:
		p.cast = {}
		s.events.emit(&"interrupted", {"player": p.id})
	if p.hp <= 0.0 and not last_stand(s, p):
		player_die(s, p, m)


## combat.js:284 tankMods: Hold the Line (less per hit the more are on you), Last Stand's cut.
static func tank_mods(s: GameState, p: PlayerModel, dmg: float) -> float:
	var hold: float = p.cls.params.get("holdLine", 0.0)
	if hold > 0.0:
		dmg *= 1.0 - hold * mini(int(p.cls.params.get("holdMax", 4)), maxi(1, fighting(s, p).size()))
	if p.buff(&"laststand") > 0.0:
		dmg *= 1.0 - float(p.cls.params.lastStand.dr)
	return dmg


## combat.js:275 lastStand: once a fight, a killing blow leaves you at 1 HP and you can't fall for a few seconds.
static func last_stand(s: GameState, p: PlayerModel) -> bool:
	if p.buff(&"laststand") > 0.0:
		p.hp = 1.0
		return true
	if not p.cls.params.has("lastStand") or p.ls_used:
		return false
	p.hp = 1.0
	p.ls_used = true
	p.buffs[&"laststand"] = float(p.cls.params.lastStand.dur)
	s.events.emit(&"last_stand", {"player": p.id})
	return true


## combat.js:290 playerDie: you fall; every fight on you ends and the monsters walk home. A soul keeps the XP it cost.
static func player_die(s: GameState, p: PlayerModel, m: MobModel) -> void:
	var t := s.tuning
	p.hp = 0.0
	p.dead = true
	p.dead_at = s.time
	p.cast = {}
	p.goal = Vector2.INF
	p.target_id = -1
	p.sit = false
	p.auto_attack = false
	p.set_pose(&"dead", s.time)
	var loss := 0
	var first := false
	if p.lvl > t.soul_free_lv and p.lvl < t.level_cap and not p.xp_frozen:   # combat.js:433 soulLoss
		loss = maxi(0, mini(p.xp, Rules.js_round(t.need(p.lvl) * t.soul_xp)))
		if loss > 0:
			p.xp -= loss
			first = not p.soul_told
			p.soul_told = true
			_leave_soul(s, p, loss)
	for o in s.mobs:
		if o.dead:
			continue
		o.threat.erase(p.id)
		o.dots = o.dots.filter(func(d: Dictionary) -> bool: return d.by != p.id)
		if victim(s, o) != null and o.threat.size() > 0:
			continue   # another player still holds it
		o.root = 0.0
		o.snare = 0.0
		o.stun = 0.0
		o.lost = 0.0
		if o.state == &"chase":
			o.state = &"return"
	p.buffs.clear()
	p.ls_used = false
	p.death = {"player": p.id, "by": m.id if m else -1, "by_name": m.def.display_name if m else "", "soul_xp": loss,
		"souls": p.souls.size(), "first_soul": first, "free": p.lvl <= t.soul_free_lv}
	s.events.emit(&"died", p.death)


## combat.js:436 soulDrop: every death keeps its own soul; past the cap the oldest one's XP joins the new one, never lost.
static func _leave_soul(s: GameState, p: PlayerModel, xp: int) -> void:
	if p.souls.size() >= SOUL_MAX:
		xp += int(p.souls.pop_front().xp)
	p.souls.append({"area": s.map.id, "x": p.x, "y": p.y, "xp": xp, "born": s.time})


## combat.js:418 respawnPlayer: back at the area's start with half health, safe for a moment.
static func respawn(s: GameState, p: PlayerModel) -> void:
	Travel.place(s, p, s.map.start)
	p.hp = Rules.js_round(p.max_hp() * 0.5)
	p.mp = Rules.js_round(p.max_mp() * 0.5)
	p.dead = false
	p.death = {}
	p.at_exit = -1
	arrive_safe(s, p)
	s.events.emit(&"respawned", {"player": p.id})


## combat.js:81 arriveSafe: for a few seconds nothing notices you, and monsters already close stay calm.
static func arrive_safe(s: GameState, p: PlayerModel) -> void:
	if s.map.zone == "arena":
		arrive_end(s, p)
		return
	var a := s.tuning.arrive
	p.arrive_t = s.time + float(a.grace)
	p.arriving = true
	for m in s.mobs:
		if m.dead:
			continue
		var d := m.dist_to(p)
		if d < Rules.notice_range(s.tuning, m, p.lvl, s.map.zone) + float(a.pad):
			m.arr_calm = true
			m.arr_d = d
			m.wx = m.x
			m.wy = m.y


static func arrive_end(s: GameState, p: PlayerModel) -> void:
	if not p.arriving:
		return
	p.arriving = false
	p.arrive_t = 0.0
	for m in s.mobs:
		m.arr_calm = false


## combat.js:91 arriveHold.
static func arrive_hold(s: GameState, m: MobModel, p: PlayerModel) -> bool:
	if not p.arriving:
		return false
	if s.time < p.arrive_t:
		return true
	if not m.arr_calm:
		return false
	var d := m.dist_to(p)
	var r := Rules.notice_range(s.tuning, m, p.lvl, s.map.zone)
	if d > r + float(s.tuning.arrive.pad) or d < minf(m.arr_d, r) * float(s.tuning.arrive.close):
		m.arr_calm = false
		return false
	return true
