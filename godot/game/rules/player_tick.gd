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
	var walking := p.has_goal()
	if walking:
		var ox := p.x
		var oy := p.y
		var spd := s.tuning.player_speed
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
	var fight := Combat.in_combat(s, p)
	if not fight:
		p.ls_used = false                            # Last Stand comes back once the fight is over
		var mx := Rules.max_hp(p.cls, p.lvl)
		p.hp = minf(mx, p.hp + mx * (0.12 if p.sit else 0.05) * dt)   # out of a fight: ~5% a second, 12% sitting
		var mm := Rules.max_mp(p.cls, p.lvl)
		p.mp = minf(mm, p.mp + mm * (0.12 if p.sit else 0.05) * dt)
	for k: StringName in p.buffs:
		p.buffs[k] = maxf(0.0, p.buffs[k] - dt)
	Progress.soul_tick(s, p)
	if not p.casting():
		p.settle_pose(s.time, MonsterBehaviours.POSE_HOLD)
	if p.sit and not p.moved and p.pose == &"idle":
		p.pose = &"sit"
