class_name PlayerTick
extends RefCounted
## A player's own half of the tick (update.js:7-100): walking a move order, the cast bar and
## clocks, regen, heals over time, songs, pets, buffs running down.

const STUCK_END := 0.5               # update.js:39: a walk that stops getting anywhere ends after half a second


static func tick(s: GameState, p: PlayerModel, dt: float) -> void:
	p.moved = false
	if p.dead:
		Mounts.off(s, p, &"dead")
		return
	if p.stun_t > 0.0:
		p.stun_t = maxf(0.0, p.stun_t - dt)
		p.goal = Vector2.INF
		p.steer = Vector2.ZERO
	var run := run_speed(s, p, dt)
	var steering := steer_step(s, p, run, dt)
	var walking := p.has_goal() or steering
	Feign.tick(s, p, dt, walking)
	goal_step(s, p, run, dt)
	HitKinds.tick_late(s, p, dt)
	Cast.tick(s, p, dt, walking)
	if not walking:
		var t := s.mob(p.target_id)
		if t and not t.dead and t.pos().distance_to(p.pos()) < 40.0 and t.pos() != p.pos():
			p.face = (t.pos() - p.pos()).normalized()
	var fight := Combat.in_combat(s, p)
	var fire := 2.0 if p.sit and Loadout.near_fire(s, p) else 1.0   # update.js:65: sitting by a campfire doubles your rest
	if fire > 1.0 and not p.warmed:
		s.events.emit(&"warmed", {"player": p.id})
	p.warmed = fire > 1.0
	if not fight:
		p.ls_used = false                            # Last Stand comes back once the fight is over
		var mx := p.max_hp()
		p.hp = minf(mx, p.hp + mx * (0.12 if p.sit else 0.05) * fire * dt)   # out of a fight: ~5% a second, 12% sitting
		var mm := p.max_mp()
		p.mp = minf(mm, p.mp + mm * (0.12 if p.sit else 0.05) * fire * dt)
	elif p.cls.has_mana:                             # in a fight mana trickles back, four times as fast sitting
		p.mp = minf(p.max_mp(), p.mp + Rules.fight_regen(s.tuning, p) * (4.0 if p.sit else 1.0) * fire * dt)
	if p.ally_id >= 0 and s.player(p.ally_id) == null:   # they went somewhere else
		p.ally_id = -1
	HealKinds.tick_hots(s, p, dt)
	for k: StringName in p.buffs:
		p.buffs[k] = maxf(0.0, p.buffs[k] - dt)
	_timers(s, p, dt)
	Passives.tick(s, p)
	Songs.tick(s, p, dt)
	if p.decoy:
		p.decoy.t -= dt
		if p.decoy.t <= 0.0:
			p.decoy = null
			s.events.emit(&"decoy_off", {"player": p.id})
	Progress.soul_tick(s, p)
	Summon.tick(s, p)
	Folk.walk_up(s, p)
	Mounts.tick(s, p, dt)
	Pets.tick(s, p, dt)
	Travel.tick(s, p, dt)
	if not p.visitor:                                # a friend's own phone keeps their map
		Explored.tick(s, p)
	if not p.casting() and not p.lying:
		p.settle_pose(s.time, MonsterBehaviours.POSE_HOLD)
	if p.sit and not p.moved and p.pose == &"idle":
		p.pose = &"sit"


## The three steps of a walk. A guest's phone runs the same three for its own player, so walking never waits for the host
## (net/guest_authority.gd).
static func run_speed(s: GameState, p: PlayerModel, dt: float) -> float:
	var pace := s.tuning.player_speed
	if p.slow_t > 0.0:
		p.slow_t -= dt
		pace *= p.slow_x
	var run := Rules.run_speed(s.tuning, p) * Songs.run_speed(s, p)
	return run * pace / s.tuning.player_speed      # a boss's slow (the Prior's water) on top


## A held direction: straight that way. True while one is held.
static func steer_step(s: GameState, p: PlayerModel, run: float, dt: float) -> bool:
	if p.steer == Vector2.ZERO:
		return false
	s.paths.step_toward(p, p.x + p.steer.x * 32.0, p.y + p.steer.y * 32.0, run, dt)
	p.face = p.steer
	p.heading = p.steer
	return true


## A walk to a spot, round what is in the way.
static func goal_step(s: GameState, p: PlayerModel, run: float, dt: float) -> void:
	if not p.has_goal():
		return
	var ox := p.x
	var oy := p.y
	if s.paths.path_to(p, p.goal.x, p.goal.y, run, dt):
		p.goal = Vector2.INF
	else:
		var went := Vector2(p.x - ox, p.y - oy)
		var md := went.length()
		if md > 0.01:
			p.heading = went / md
		p.stuck_t = p.stuck_t + dt if md < run * dt * 0.2 else 0.0
		if p.stuck_t > STUCK_END:
			p.goal = Vector2.INF
			p.stuck_t = 0.0
			s.events.emit(&"walk_stuck", {"player": p.id})


## Shields and fork charges running out (update.js:78-89).
static func _timers(s: GameState, p: PlayerModel, dt: float) -> void:
	p.ward_t = maxf(0.0, p.ward_t - dt)
	p.spare_t = maxf(0.0, p.spare_t - dt)
	if p.over_shield_t > 0.0:
		p.over_shield_t -= dt
		if p.over_shield_t <= 0.0:
			p.over_shield = 0.0
	if p.kidney_t > 0.0:
		p.kidney_t -= dt
		if p.kidney_t <= 0.0:
			p.kidney = 0
	if not p.wrath.is_empty():                       # Divine Wrath: the aura ends in a blast
		p.wrath.t -= dt
		if p.wrath.t <= 0.0:
			var w := p.wrath
			p.wrath = {}
			s.events.emit(&"wrath", {"player": p.id, "r": w.r})
			for m in s.mobs_within(p.pos(), w.r):
				var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
				Combat.hit_mob(s, m, w.dmg * (1.5 if m.def.undead else 1.0) * roll * (1.0 - m.def.armor), &"direct", "Divine Wrath", p)
	if not p.mana_drain.is_empty():                  # Mind Drain: mana back while your slow holds
		var m := s.mob(p.mana_drain.mob)
		if m == null or m.dead or m.aslow <= 0.0:
			p.mana_drain = {}
		else:
			p.mp = minf(p.max_mp(), p.mp + p.max_mp() * p.mana_drain.x * dt)
