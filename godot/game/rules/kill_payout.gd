class_name KillPayout
extends RefCounted
## A kill, in named steps (combat.js killMob + mobPay, which did all of this and called the UI, the quest log, the net and
## the save in one function). Callers make one call; each step has one job:
##   1. fall: it's dead; its spawn's clock starts; its body is cleared away after a moment (a game-time timer). What was
##      on it moves on (a leaping plague, a living bomb).
##   2. payout: XP, coin, loot, level-ups for the player who earned it.
##   3. notice: one "mob_killed" event with everything above; screen, sound, net and save listen to it.
##   4. world reactions: whatever the world hangs on a kill (journal, quest credit, later seals and finales).

const RATS := ["rat", "crat", "trat", "brat", "palerat", "gnaw"]   # combat.js RAT_TYPES
const BODY_STAYS := 0.8              # combat.js:230: removed 800 ms after it falls


static func kill(s: GameState, m: MobModel, p: PlayerModel) -> void:
	_fall(s, m)
	DotKinds.on_death(s, m)
	if m.boss and m.boss.died(s, m, p):
		return
	pay_later(s, m, p)


## The rewards on their own: Brother Iris's wait for his finale.
static func pay_later(s: GameState, m: MobModel, p: PlayerModel) -> void:
	var pay := _payout(s, m, p)
	_notice(s, m, p, pay)
	_world_reactions(s, m, p)
	for pid: int in s.players:                       # playing together: every friend here is paid too, with their own loot
		if pid != p.id:
			_friend(s, m, s.players[pid])


## The same kill for a friend: XP, coin, loot, journal and quest, but the monster falls (and the world hears of it) once.
static func _friend(s: GameState, m: MobModel, p: PlayerModel) -> void:
	var pay := _payout(s, m, p)
	pay["shared"] = true
	_notice(s, m, p, pay)
	_tally(s, m, p)
	Quests.killed(s, m, p)


static func _fall(s: GameState, m: MobModel) -> void:
	m.dead = true
	m.hp = 0.0
	m.set_pose(&"dead", s.time)
	if m.sp:
		m.sp.timer = INF if m.sp.no_respawn else Rules.respawn_time(m)
		m.sp.mob = null
	s.add_timer(BODY_STAYS, &"remove_mob", {"mob": m.id})


static func _payout(s: GameState, m: MobModel, p: PlayerModel) -> Dictionary:
	var t := s.tuning
	var share := 1.0
	if m.gn > 1:
		share = float(t.group_xp[mini(t.group_xp.size() - 1, m.gn)])
	var xp := Rules.xp_pay(t, m.lv, m.def, p.lvl, s.map.xp_area, share)
	var credit := m.pdmg >= m.odmg                   # combat.js:206: the guards didn't do most of it
	if p.lvl >= t.level_cap or not credit:
		xp = 0
	var out := {"xp": xp, "coin": 0, "items": [], "levels": []}
	if xp > 0 and not p.xp_frozen:
		p.xp += xp
	if credit and m.def.gives_xp and not m.no_loot and not (m.sp and m.sp.no_loot):
		var coin := Rules.kill_coin(t, s.rng, m.lv)
		p.copper += coin
		out.coin = coin
		var items := LootRoller.roll(s, m, p, s.map.zone)
		for id: StringName in items:
			Bags.give(s, p, id, 1, m.lv)
		out.items = items
	if p.target_id == m.id:
		p.target_id = -1
	if not p.xp_frozen:
		out.levels = Progress.level_ups(s, p, true)
	return out


static func _notice(s: GameState, m: MobModel, p: PlayerModel, pay: Dictionary) -> void:
	var data := {"mob": m.id, "type": m.type, "lv": m.lv, "player": p.id}
	data.merge(pay)
	s.events.emit(&"mob_killed", data)
	for lv: int in pay.get("levels", []):
		Progress.emit_level(s, p, lv)


static func _world_reactions(s: GameState, m: MobModel, p: PlayerModel) -> void:
	for t: Dictionary in p.tricks:                   # the Gnawed Ring (combat.js:203): a rat killed heals a little
		if t.has("rats") and String(m.type) in RATS and not p.dead:
			var h := maxi(1, Rules.js_round(p.max_hp() * float(t.rats)))
			p.hp = minf(p.max_hp(), p.hp + h)
			s.events.emit(&"healed", {"player": p.id, "amount": h})
	_tally(s, m, p)
	for f in s.world_reactions:
		f.call(s, m, p)


static func _tally(_s: GameState, m: MobModel, p: PlayerModel) -> void:
	p.kills[m.type] = int(p.kills.get(m.type, 0)) + 1
	if not p.first_kill.has(m.type):
		p.first_kill[m.type] = Time.get_date_string_from_system(true)
