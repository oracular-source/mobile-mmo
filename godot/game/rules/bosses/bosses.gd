class_name Bosses
extends RefCounted
## Which monster has which boss script, and the few things every script needs.

## Monster id -> its script. One line per boss (paths, so a script that isn't written yet costs nothing).
const SCRIPTS := {
	&"malrec": "res://game/rules/bosses/iris.gd",
	&"iris": "res://game/rules/bosses/iris.gd",      # the converter gives him his new name (ID_RENAME)
	&"cwisp": "res://game/rules/bosses/candle_wisp.gd",
	&"prior": "res://game/rules/bosses/prior.gd",
	&"bellringer": "res://game/rules/bosses/bellringer.gd",
	&"boss1": "res://game/rules/bosses/skeleton_king.gd",
	&"kbat": "res://game/rules/bosses/king_bat.gd",
	&"boarboss": "res://game/rules/bosses/boar_boss.gd",
}


static func make(id: StringName) -> BossScript:
	var path: String = SCRIPTS.get(id, "")
	return (load(path) as GDScript).new() if path != "" else null


## Whether a boss's fight keeps this spawn from coming back yet (the respawn loop asks when its clock runs out).
static func holds_respawn(s: GameState, sp: SpawnPoint) -> bool:
	for m in s.mobs:
		if m.boss and not m.dead and m.boss.holds_respawn(m, sp):
			return true
	return false


## The player a boss aims a special move at: whoever it is after, but never a pet (then the living player it hates most,
## or the nearest one).
static func foe(s: GameState, m: MobModel, v: Actor) -> PlayerModel:
	if v is PlayerModel:
		return null if v.dead else v
	var best: PlayerModel = null
	for pid: int in s.players:
		var p: PlayerModel = s.players[pid]
		if p.dead:
			continue
		var more: float = m.threat.get(pid, 0.0) - (m.threat.get(best.id, 0.0) if best else 0.0)
		if best == null or more > 0.0 or (more == 0.0 and m.dist_to(p) < m.dist_to(best)):
			best = p
	return best


## world.js:550 mobSpellHit: a monster's spell on a player. No armour and no dodge; the level gap and the tank passives count
## (gap false: a spell the level gap doesn't touch, the King's Bone Throw).
static func spell_hit(s: GameState, m: MobModel, p: PlayerModel, base: float, label: String, gap := true) -> void:
	if p.dead:
		return
	var dmg := base * s.rng.rr(0.85, 1.15)
	var ld := m.lv - p.lvl
	if gap:
		dmg *= (1.0 + 0.15 * ld) if ld > 0 else maxf(0.7, 1.0 + 0.05 * ld)
	var n := maxi(1, Rules.js_round(Combat.tank_mods(s, p, dmg)))
	p.hp -= n
	s.events.emit(&"spell_hurt", {"player": p.id, "mob": m.id, "dmg": n, "label": label})
	if p.hp <= 0.0 and not Combat.last_stand(s, p):
		Combat.player_die(s, p, m)


## Slowed: walks at `x` of their speed for `secs` (a stronger or longer slow already on them stays).
static func slow(s: GameState, p: PlayerModel, x: float, secs: float) -> void:
	p.slow_x = minf(p.slow_x, x) if p.slow_t > 0.0 else x
	p.slow_t = maxf(p.slow_t, secs)
	s.events.emit(&"slowed", {"player": p.id, "x": x, "secs": secs})


## Gone without a kill (a called bat, a candle wisp): no XP, no loot, no line in the log.
static func vanish_quietly(s: GameState, o: MobModel) -> void:
	if o.dead:
		return
	o.dead = true
	o.hp = 0.0
	if o.sp:
		o.sp.timer = INF
		o.sp.mob = null
	for pid: int in s.players:
		if s.players[pid].target_id == o.id:
			s.players[pid].target_id = -1
	s.events.emit(&"mob_gone", {"mob": o.id})
	s.add_timer(0.0, &"remove_mob", {"mob": o.id})


## A helper the boss calls up: never comes back by itself, already fighting `p`.
static func call_up(s: GameState, type: StringName, at: Vector2, lv: int, p: PlayerModel) -> MobModel:
	var sp := SpawnPoint.new()
	sp.type = type
	sp.x = at.x
	sp.y = at.y
	sp.lv = Vector2i(lv, lv)
	sp.no_respawn = true
	var o := s.spawn(sp)
	o.state = &"chase"
	if p:
		o.threat[p.id] = 1.0
	return o
