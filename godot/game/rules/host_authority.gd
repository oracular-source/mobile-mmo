class_name HostAuthority
extends Authority
## Runs the whole game here: solo play, the host phone, the headless sim. Each step: apply the queued intents (each
## checked first), tick the players, bring back monsters whose time is up, think for every monster, run game-time timers,
## advance the clock. Same order as the web game's update() (js/update.js), with the input reading moved out to intents.

var dev := false                     # the developer panel may act (Intent.dev)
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
		Talk.tick(s, s.players[pid])
		if not s.players[pid].visitor:                # a friend's own tour goes on at home
			Tutorial.tick(s, s.players[pid], dt)
		Quests.tick(s, s.players[pid])
	Folk.tick(s, dt)
	GroundEffects.tick(s, dt)
	for sp in s.spawns:
		if sp.mob == null and sp.timer < INF:
			sp.timer -= dt
			if sp.timer <= 0.0 and not Bosses.holds_respawn(s, sp):
				s.spawn(sp)
	for m: MobModel in s.mobs.duplicate():
		if not m.dead:
			MonsterBehaviours.tick_mob(s, m, dt)
	FireWays.tick(s, dt)
	if s.run.finale:
		s.run.finale.tick(s, dt)
	_run_timers()
	AreaRooms.tick(s, dt)
	NextDoor.tick(s, dt)
	s.time += dt
	s.tick_n += 1
	Travel.apply(s)


## Checks an intent and applies it. Anything a player can't do right now is refused here (and told, by an event).
func _apply(p: PlayerModel, it: Intent) -> void:
	var s := state
	if p.dead and it.kind != Intent.Kind.RESPAWN:
		return
	match it.kind:
		Intent.Kind.MOVE_TO, Intent.Kind.STEER, Intent.Kind.STOP:
			if it.kind == Intent.Kind.MOVE_TO and it.on and Summon.tapped(s, p, it.at):
				return
			walk_intent(s, p, it)
		Intent.Kind.SET_TARGET:
			var m := s.mob(it.target_id)
			if m == null:
				m = Pets.charmed_mob(p, it.target_id)   # your charmed one can be picked, to break the charm
			p.target_id = m.id if m and not m.dead else -1
			p.held_id = -1
		Intent.Kind.CAST_SLOT:
			if it.slot >= 0 and it.slot < p.loadout.size() and p.loadout[it.slot] != &"":
				p.held_id = -1                         # a spell you tap lets Auto go on the one picked for you
				if Cast.unqueue(s, p, p.loadout[it.slot]):
					return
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
				if it.slot == 1:
					p.cast = {}
		Intent.Kind.WEAR:
			Gear.wear(s, p, it.slot)
		Intent.Kind.UNWEAR:
			Gear.unwear(s, p, it.ability_id)
		Intent.Kind.SUMMON:
			Summon.use_key(s, p)
		Intent.Kind.PET:
			Pets.order(s, p, it.ability_id, it.target_id)
		Intent.Kind.OPTION:
			if it.ability_id == &"mez_nearest_add":
				p.mez_nearest_add = it.on
			elif it.ability_id == &"auto_mount":
				Mounts.set_auto(s, p, it.on)
		Intent.Kind.RESPAWN:
			if p.dead:
				Combat.respawn(s, p)
		Intent.Kind.LEAVE_RUN:
			s.run.leave(s, p)
		Intent.Kind.TAP_FOLK:
			Folk.tapped(s, p, it.ability_id)
		Intent.Kind.TALK:
			Talk.answer(s, p, it.ability_id, it.slot)
		Intent.Kind.WINDOW:
			p.window = it.ability_id
			p.window_pick = it.gear_slot
		Intent.Kind.SERVICE:
			Services.act(s, p, it.ability_id, it.slot, it.gear_slot)
		Intent.Kind.TURN_IN:
			Quests.turn_in(s, p, it.ability_id)
		Intent.Kind.STONE:
			Quests.stone_tapped(s, p)
		Intent.Kind.MOUNT:
			Mounts.toggle(s, p)
		Intent.Kind.TARGET_STEP:
			Targeting.step(s, p, it.slot, it.at)
		Intent.Kind.SET_SLOT:
			Loadout.assign(s, p, it.slot, it.ability_id)
		Intent.Kind.SWAP_SLOTS:
			Loadout.swap(s, p, it.slot, it.target_id)
		Intent.Kind.PICK_FORK:
			Loadout.pick_fork(s, p, it.slot, it.ability_id)
		Intent.Kind.OPTION_VALUE:
			Targeting.option(s, p, it.ability_id, String(it.gear_slot))
		Intent.Kind.FRIEND:
			Friends.tap(s, p, it.target_id)
		Intent.Kind.STABLE:
			Mounts.act(s, p, it.ability_id, it.gear_slot)
		Intent.Kind.DEV:
			if dev:
				_dev(p, String(it.ability_id))


## Where to walk. Also run by a guest's phone for its own player (net/guest_authority.gd).
static func walk_intent(s: GameState, p: PlayerModel, it: Intent) -> void:
	match it.kind:
		Intent.Kind.MOVE_TO:
			if p.stun_t <= 0.0:
				p.exit_tap = Travel.tapped_pit(s.map, it.at) if it.on else -1
				p.goal = s.paths.nearest_open(p, it.at) if it.on else it.at
				p.folk_goal = &""
				p.sit = false
				p.stuck_t = 0.0
		Intent.Kind.STEER:
			p.steer = it.at
			if it.at != Vector2.ZERO:
				p.heading = it.at
				p.goal = Vector2.INF
				p.exit_tap = -1
				p.sit = false
		Intent.Kind.STOP:
			p.goal = Vector2.INF
			p.steer = Vector2.ZERO


## The developer panel, through the real rules functions so a test here tests the game.
func _dev(p: PlayerModel, what: String) -> void:
	var s := state
	if what == "level" and p.lvl < s.tuning.level_cap:
		p.xp = s.tuning.need(p.lvl)
		Progress.level_ups(s, p)
		p.xp = s.tuning.need(p.lvl) >> 1             # some XP in hand, so a death has something to put in a soul
	elif what == "gear":
		for id: StringName in [&"rsword", &"ishield", &"gwblade", &"kite", &"gravemail", &"gwhelm", &"barrowgreaves"]:
			Bags.give(s, p, id, 1, 5)
		Bags.give(s, p, &"severed_paw", 2, 1)          # to try calling Gnawbone
	elif what == "purples":
		DevTools.purples(s, p)
	elif what == "horse":
		DevTools.horse(s, p)
	elif what == "die":
		Combat.player_die(s, p, null)
	elif what == "quest":
		DevTools.finish_quest(s, p)
	elif s.worlds and (what == "tour" or what.begins_with("boss:")):   # these rebuild areas under a friend's feet
		s.events.emit(&"together_wait", {"player": p.id})
	elif what == "tour":
		DevTools.tour(s, p)
	elif what.begins_with("boss:"):
		DevTools.boss(s, p, StringName(what.trim_prefix("boss:")))
	elif what.begins_with("goto:"):
		s.travel = {"player": p.id, "to": what.trim_prefix("goto:"), "at": ""}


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
		elif t.kind == &"call":                       # a boss script's own "a moment later": fn(state)
			t.data.fn.call(s)
