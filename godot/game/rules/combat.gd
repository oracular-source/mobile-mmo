class_name Combat
extends RefCounted
## Hits, threat, getting hurt, dying. Static functions on a GameState; they emit events and never touch a screen.

const GROUP_PULL := 70.0             # combat.js:105: a pack joins from this far
const SOUL_MAX := 20                 # mobs.js SOUL_MAX: a safety cap, every soul is kept


## Who a monster goes for (combat.js victim), the one place that decides it: a decoy close by, else the living player or
## the pets with the most threat on it. Returns a PlayerModel, a PetModel or a DecoyModel; null when nobody is left.
## A packmate pulled in without any threat yet goes for the nearest player.
static func victim(s: GameState, m: MobModel) -> Actor:
	var best: Actor = null
	var bt := 0.0
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if p.dead:
			continue
		if p.decoy and m.dist_to(p.decoy) < DecoyModel.PULL:
			return p.decoy
		var th: float = m.threat.get(pid, 0.0)
		if th > bt:
			bt = th
			best = p
		var pet_th: float = m.pet_threat.get(pid, 0.0)
		if pet_th > maxf(th, bt) and not p.pets.is_empty():
			bt = pet_th
			var q := Pets.by_id(p, m.pet_id)
			best = q if q else p.pets[0]
	if best:
		return best
	var bd := INF
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if not p.dead and m.dist_to(p) < bd:
			bd = m.dist_to(p)
			best = p
	return best


## The player behind a victim: themselves, or the owner of the pet or decoy.
static func owner_of(s: GameState, v: Actor) -> PlayerModel:
	return v as PlayerModel if v is PlayerModel else s.player(v.get("owner_id"))


## This player's fight: they, or their pet, have threat on it, or it is after them.
static func hates(s: GameState, m: MobModel, p: PlayerModel) -> bool:
	return m.threat.get(p.id, 0.0) > 0.0 or m.pet_threat.get(p.id, 0.0) > 0.0 or victim(s, m) == p


## Does anyone still have threat on it?
static func hated(m: MobModel) -> bool:
	return m.threat.values().any(func(t: float) -> bool: return t > 0.0) or m.pet_threat.values().any(func(t: float) -> bool: return t > 0.0)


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
		if not m.dead and m.state == &"chase" and hates(s, m, p):
			return true
	return false


## combat.js:93 engage: it turns on you (and its pack with it). pet: it was your pet that started it.
static func engage(s: GameState, m: MobModel, p: PlayerModel, pet: PetModel = null) -> void:
	if m.dead or p.dead or m.state == &"drift":      # a candle wisp never turns to fight (combat.js:95)
		return
	arrive_end(s, p)
	var reach := CampWays.pull_reach(s, m)
	var hate := m.pet_threat if pet else m.threat
	hate[p.id] = hate.get(p.id, 0.0) + 1.0
	if m.state != &"chase":
		m.state = &"chase"
		if p.target_id < 0:
			p.target_id = m.id
		s.events.emit(&"notice", {"mob": m.id, "player": p.id, "pet": pet.id if pet else -1})
	if m.sp and m.sp.group != "":
		for o in s.mobs:
			if o != m and not o.dead and o.sp and o.sp.group == m.sp.group and o.state != &"chase" and o.calm <= 0.0 and o.dist_to(m) < reach:
				o.state = &"chase"
				s.events.emit(&"joins", {"mob": o.id})
	CampWays.pulled(s, m, p)


static func def_threat(p: PlayerModel) -> float:
	return float(p.cls.params.get("defThreat", 1.0)) if p.buff(&"stance") > 0.0 else 1.0


## combat.js:112 hitMob for a player's hit. melee: a weapon skill, which the level-gap cut leaves whole (LVGAP.melee).
## bonus: your main attack's extra kicked in (a rooted target, a stance): the number is orange. sure_crit: Ambush, already doubled. pet: it was this pet of theirs that hit, so
## the threat is the pet's.
static func hit_mob(s: GameState, m: MobModel, dmg: float, kind: StringName, label: String, p: PlayerModel, melee: bool = false,
		bonus: bool = false, pet: PetModel = null, sure_crit := false) -> void:
	if m.dead:
		return
	var t := s.tuning
	if m.mark > 0.0:
		dmg *= m.mark                                  # Hunter's Mark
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
	if pet:
		m.pet_id = pet.id
		m.pet_threat[p.id] = m.pet_threat.get(p.id, 0.0) + n * pet.threat_x + (0.0 if m.pet_hit else Pets.FIRST_HIT_THREAT)
		m.pet_hit = true
	else:
		m.threat[p.id] = m.threat.get(p.id, 0.0) + n * def_threat(p)
	s.events.emit(&"hit", {"mob": m.id, "player": p.id, "dmg": n, "crit": crit or sure_crit, "kind": kind, "label": label, "bonus": bonus,
		"pet": pet.id if pet else -1})
	engage(s, m, p, pet)
	if m.mez > 0.0 and m.mez_deep:
		m.mez_deep = false                            # Deep Sleep: the first hit only stirs it
	elif m.mez > 0.0:
		m.mez = 0.0
		s.events.emit(&"woke", {"mob": m.id})
	if kind == &"direct" and m.def.params.has("shell"):   # combat.js:142: Ironshell pulls in; you're told why once
		s.events.emit(&"glances", {"mob": m.id, "player": p.id, "first": not m.glanced.has(p.id)})
		m.glanced[p.id] = true
	if kind == &"direct":
		m.lost = 0.0
		if m.root > 0.0 and s.rng.next() < (m.root_brk if m.root_brk > 0.0 else t.root_break):
			m.root = 0.0
	if m.boss and m.boss.hurt_to(s, m, p):
		return
	if m.hp <= 0.0:
		KillPayout.kill(s, m, p)


## A confused monster's swing at another (Evade's brawl): it does no threat and earns nobody anything.
static func hit_by_mob(s: GameState, m: MobModel, from: MobModel, credit: PlayerModel) -> void:
	var dmg := (from.def.damage + from.def.damage_per_level * from.lv) * s.rng.rr(0.7, 1.25) * Defence.weak_share(from)
	var n := maxi(1, Rules.js_round(dmg))
	m.hp -= n
	m.odmg += n
	m.mez = 0.0
	s.events.emit(&"brawl", {"mob": m.id, "by": from.id, "dmg": n})
	if m.hp <= 0.0:
		KillPayout.kill(s, m, credit)


## by: the player who did it, when it wasn't yourself.
static func heal(s: GameState, p: PlayerModel, amount: int, label: String, crit := false, by := -1) -> void:
	p.hp = minf(p.max_hp(), p.hp + amount)
	s.events.emit(&"healed", {"player": p.id, "amount": amount, "crit": crit, "label": label, "by": by if by >= 0 else p.id})


## combat.js:234 hurtPlayerNow: a monster's melee hit on you, the class's defences, armour, a chance to break a cast.
## o: a special hit (the Boar Boss's charge): x times its swing, its own roll [low, high], no_dodge, what = its name.
static func hurt_player(s: GameState, m: MobModel, p: PlayerModel, o: Dictionary = {}) -> void:
	if not o.get("no_dodge", false) and Defence.avoids(s, p, m):
		return
	var t := s.tuning
	var dmg := (m.def.damage + m.def.damage_per_level * m.lv) * float(o.get("x", 1.0))
	var roll: Array = o.get("roll", [0.7, 1.25])
	dmg *= s.rng.rr(roll[0], roll[1])
	var ld := m.lv - p.lvl
	dmg *= (1.0 + 0.15 * ld) if ld > 0 else maxf(0.7, 1.0 + 0.05 * ld)
	if m.chant_t > 0.0:
		dmg *= CampWays.CHANT_X
	if p.buff(&"stance") > 0.0:
		dmg *= p.stance_x if p.stance_x > 0.0 else t.stance_take
	dmg *= Defence.share(s, p, m)
	dmg = tank_mods(s, p, dmg)
	var ac := p.cls.armor_class + p.stat(&"armor_class") + (Rules.WARD_AC if p.buff(&"ward") > 0.0 else 0.0)
	dmg *= 100.0 / (100.0 + ac * 4.0)
	if p.sit:
		dmg *= 1.25
		p.sit = false
	dmg = Tricks.harden(s, p, dmg)
	var n := maxi(1, Rules.js_round(dmg))
	if p.ward_t > 0.0 and n >= p.max_hp() * Defence.BIG_HIT:   # Warding Renew
		p.ward_t = 0.0
		s.events.emit(&"warded", {"player": p.id, "mob": m.id})
		return
	n = Rules.js_round(Defence.absorb(s, p, Pets.share_hit(s, p, n, m)))   # Elemental Link, then your shields
	p.hp -= n
	if n > 0:
		p.set_pose(&"hurt", s.time)
	s.events.emit(&"hurt", {"player": p.id, "mob": m.id, "dmg": n, "what": o.get("what", "")})
	Defence.strike_back(s, p, m)
	unhide(s, p)
	MobSpells.touch(s, m, p, n)
	if p.casting() and s.rng.next() < t.cast_push:
		p.cast = {}
		s.events.emit(&"interrupted", {"player": p.id})
	if p.hp <= 0.0 and not last_stand(s, p):
		player_die(s, p, m)


static func unhide(s: GameState, p: PlayerModel) -> void:
	if p.hidden():
		p.buffs[&"hide"] = 0.0
		s.events.emit(&"buff_off", {"player": p.id, "buff": &"hide"})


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
	p.auto_attack = p.auto_always
	Pets.owner_died(s, p)
	Feign.stand(s, p)
	p.decoy = null
	p.songs.clear()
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
		o.pet_threat.erase(p.id)
		o.pet_hit = false
		o.dots = o.dots.filter(func(d: Dictionary) -> bool: return d.by != p.id)
		if victim(s, o) != null and (o.threat.size() > 0 or o.pet_threat.size() > 0):
			continue   # another player still holds it
		o.root = 0.0
		o.snare = 0.0
		o.stun = 0.0
		o.fear = 0.0
		o.lost = 0.0
		if o.state == &"chase":
			o.state = &"return"
	p.forget_fight()
	GroundEffects.remove_all(s, p.id)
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
