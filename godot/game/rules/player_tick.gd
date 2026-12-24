class_name PlayerTick
extends RefCounted
## A player's own half of the tick (update.js:7-100 for what the Warrior uses): walking a move order, the cast bar and
## clocks, regen out of a fight, buffs running down.

const STUCK_END := 0.5               # update.js:39: a walk that stops getting anywhere ends after half a second


static func tick(s: GameState, p: PlayerModel, dt: float) -> void:
	p.moved = false
	if p.dead:
		return
	if p.stun_t > 0.0:
		p.stun_t = maxf(0.0, p.stun_t - dt)
		p.goal = Vector2.INF
		p.steer = Vector2.ZERO
	var pace := s.tuning.player_speed
	if p.slow_t > 0.0:
		p.slow_t -= dt
		pace *= p.slow_x
	var steering := p.steer != Vector2.ZERO
	if steering:
		s.paths.step_toward(p, p.x + p.steer.x * 32.0, p.y + p.steer.y * 32.0, pace, dt)
		p.face = p.steer
	var walking := p.has_goal() or steering
	if p.has_goal():
		var ox := p.x
		var oy := p.y
		var spd := pace
		if s.paths.path_to(p, p.goal.x, p.goal.y, spd, dt):
			p.goal = Vector2.INF
		else:
			var md := Vector2(p.x - ox, p.y - oy).length()
			p.stuck_t = p.stuck_t + dt if md < spd * dt * 0.2 else 0.0
			if p.stuck_t > STUCK_END:
				p.goal = Vector2.INF
				p.stuck_t = 0.0
				s.events.emit(&"walk_stuck", {"player": p.id})
	Cast.tick(s, p, dt, walking)
	if not walking:
		var t := s.mob(p.target_id)
		if t and not t.dead and t.pos().distance_to(p.pos()) < 40.0 and t.pos() != p.pos():
			p.face = (t.pos() - p.pos()).normalized()
	var fight := Combat.in_combat(s, p)
	if not fight:
		p.ls_used = false                            # Last Stand comes back once the fight is over
		var mx := p.max_hp()
		p.hp = minf(mx, p.hp + mx * (0.12 if p.sit else 0.05) * dt)   # out of a fight: ~5% a second, 12% sitting
		var mm := p.max_mp()
		p.mp = minf(mm, p.mp + mm * (0.12 if p.sit else 0.05) * dt)
	for k: StringName in p.buffs:
		p.buffs[k] = maxf(0.0, p.buffs[k] - dt)
	Progress.soul_tick(s, p)
	Summon.tick(s, p)
	Travel.tick(s, p, dt)
	if not p.casting():
		p.settle_pose(s.time, MonsterBehaviours.POSE_HOLD)
	if p.sit and not p.moved and p.pose == &"idle":
		p.pose = &"sit"
