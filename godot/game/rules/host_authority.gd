class_name HostAuthority
extends Authority
## Runs the whole game here: solo play, the host phone, the headless sim. Each step: apply the queued intents (each
## checked first), tick the players, bring back monsters whose time is up, think for every monster, run game-time timers,
## advance the clock. Same order as the web game's update() (js/update.js), with the input reading moved out to intents.

var _inbox: Array = []               # [player id, Intent], in arrival order


func submit(player_id: int, intent: Intent) -> void:
	_inbox.append([player_id, intent])


func step(dt: float) -> void:
	var s := state
	var box := _inbox
	_inbox = []
	for pair: Array in box:
		var p := s.player(pair[0])
		if p:
			_apply(p, pair[1])
	for pid: int in s.players:
		PlayerTick.tick(s, s.players[pid], dt)
	for sp in s.spawns:
		if sp.mob == null and sp.timer < INF:
			sp.timer -= dt
			if sp.timer <= 0.0:
				s.spawn(sp)
	for m: MobModel in s.mobs.duplicate():
		if not m.dead:
			MonsterBehaviours.tick_mob(s, m, dt)
	_run_timers()
	s.time += dt
	s.tick_n += 1


## Checks an intent and applies it. Anything a player can't do right now is refused here (and told, by an event).
func _apply(p: PlayerModel, it: Intent) -> void:
	var s := state
	if p.dead and it.kind != Intent.Kind.RESPAWN:
		return
	match it.kind:
		Intent.Kind.MOVE_TO:
			if p.stun_t <= 0.0:
				p.goal = it.at
				p.sit = false
				p.stuck_t = 0.0
		Intent.Kind.STEER:
			p.steer = it.at
			if it.at != Vector2.ZERO:
				p.goal = Vector2.INF
				p.sit = false
		Intent.Kind.STOP:
			p.goal = Vector2.INF
			p.steer = Vector2.ZERO
		Intent.Kind.SET_TARGET:
			var m := s.mob(it.target_id)
			p.target_id = m.id if m and not m.dead else -1
		Intent.Kind.CAST_SLOT:
			if it.slot >= 0 and it.slot < p.loadout.size() and p.loadout[it.slot] != &"":
				Cast.try_cast(s, p, p.ability(p.loadout[it.slot]), Cast.Source.TAP)
		Intent.Kind.CAST_ABILITY:
			if it.target_id >= 0:
				var m := s.mob(it.target_id)
				if m and not m.dead:
					p.target_id = m.id
			Cast.try_cast(s, p, p.ability(it.ability_id), Cast.Source.BOT)
		Intent.Kind.AUTO_ATTACK:
			p.auto_attack = it.on
		Intent.Kind.SIT:
			p.sit = it.on
			if p.sit:
				p.goal = Vector2.INF
		Intent.Kind.RESPAWN:
			if p.dead:
				Combat.respawn(s, p)


func _run_timers() -> void:
	var s := state
	if s.timers.is_empty():
		return
	var due: Array[Dictionary] = []
	var keep: Array[Dictionary] = []
	for t in s.timers:
		(due if t.at <= s.time else keep).append(t)
	s.timers = keep
	for t in due:
		if t.kind == &"remove_mob":
			var m := s.mob(t.data.mob)
			if m:
				s.mobs.erase(m)
