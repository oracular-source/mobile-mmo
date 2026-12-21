class_name Cast
extends RefCounted
## The one way an ability goes off, whoever asks: a tapped button, a key, auto-attack or a bot. One gate (cooldown,
## the waits, resources, the kind's own rule, target, range, sight), then it lands at once or starts a cast bar.
##
## Two clocks, not one (the fix for js/combat.js:698, where every melee skill waited on the swing):
## - swing_t: the main attack (slot 0) swings on its own clock, by itself while auto-attack is on.
## - gcd: skills wait only on each other. An instant skill fires the moment you tap it and takes the place of your next
##   swing (the swing clock moves on one beat), so a skill never waits for a swing to finish and damage per second
##   stays where the web game has it. Off-GCD skills (Shield Bash, the stance) touch neither clock.

enum Source { TAP, AUTO, BOT }

const QUEUE_FOR := 2.0
## true = the web game's single clock (every non-off-GCD cast, the main attack too, waits on one 1.5 s GCD). Only for
## comparing with the web sim: it shows how much of any drift comes from the two clocks rather than from the port.
static var shared_clock := false               # combat.js:651: a skill tapped during the wait goes off when it ends, for 2 s


static func is_main(p: PlayerModel, a: AbilityDef) -> bool:
	return not p.loadout.is_empty() and p.loadout[0] == a.id


## Can it go off right now? "" = yes. Changes nothing (bots and the button glow ask this too).
static func check(s: GameState, p: PlayerModel, a: AbilityDef) -> StringName:
	if a == null:
		return &"empty"
	if p.dead:
		return &"dead"
	if p.stun_t > 0.0:
		return &"stunned"
	if p.lvl < a.level:
		return &"not_learned"
	if p.cds.get(a.id, 0.0) > 0.0:
		return &"cooldown"
	if a.toggle and p.buff(a.buff) > 0.0:
		return &""   # a second tap switches it off
	if p.casting():
		return &"busy"
	if is_main(p, a):
		if p.swing_t > 0.0:
			return &"swing"
	elif not a.off_gcd and p.gcd > 0.0:
		return &"busy"
	if a.mana > 0.0 and p.mp < a.mana:
		return &"no_mana"
	return AbilityKinds.of(a.kind.id).gate(s, p, a)


## combat.js:640 cast(): the gate, then commit. Returns "" when it went off (or started casting).
static func try_cast(s: GameState, p: PlayerModel, a: AbilityDef, source: Source) -> StringName:
	var why := check(s, p, a)
	if why == &"" and a.toggle and p.buff(a.buff) > 0.0:
		p.buffs[a.buff] = 0.0                          # WAR2: back to Battle Stance
		p.cds[a.id] = a.cooldown_at(p.lvl)
		s.events.emit(&"buff_off", {"player": p.id, "buff": a.buff})
		return &""
	var t: MobModel = null
	if why == &"" and a.targeted:
		t = s.mob(p.target_id)
		if t == null or t.dead:
			t = _nearest(s, p, a.cast_range)
			if t == null:
				t = _nearest(s, p, 150.0)
			if t:
				p.target_id = t.id
		if t == null:
			why = &"no_target"
		elif p.dist_to(t) > a.cast_range + (t.pad() if a.melee else 0.0):
			why = &"out_of_range"
		elif not s.map.sight_clear(p.x, p.y, t.x, t.y) and s.map.zone != "arena":
			why = &"no_sight"
	if why != &"":
		if source == Source.TAP:
			if (why == &"busy" or why == &"swing") or (why == &"cooldown" and p.cds.get(a.id, 0.0) < 1.0):
				p.queued = {"a": a, "until": s.time + QUEUE_FOR}
				return &"queued"
			s.events.emit(&"cast_failed", {"player": p.id, "ability": a.id, "why": why})
		return why
	if t and t.x != p.x:
		p.dir = 1 if t.x > p.x else -1
	if t and t.pos() != p.pos() and not p.moved:
		p.face = (t.pos() - p.pos()).normalized()   # standing: turn to what you hit; walking keeps facing the way you go
	p.sit = false
	if shared_clock and not a.off_gcd:
		p.gcd = s.tuning.gcd
		p.swing_t = s.tuning.gcd
	elif is_main(p, a):
		p.swing_t = s.tuning.gcd
	elif not a.off_gcd:
		p.gcd = s.tuning.gcd
		if a.cast_time <= 0.0:
			p.swing_t += s.tuning.gcd               # takes the place of the next swing
	if a.cast_time <= 0.0:
		p.cds[a.id] = a.cooldown_at(p.lvl)
		land(s, p, a, t)
	else:
		p.goal = Vector2.INF                         # a cast bar stops a walk
		p.cast = {"a": a, "target": t.id if t else -1, "time": 0.0}
		p.pose_ability = a.id
		p.set_pose(&"cast", s.time)
		s.events.emit(&"cast_start", {"player": p.id, "ability": a.id, "secs": a.cast_time})
	return &""


## combat.js:770 applyAbilityCore's shared part: the pose, the miss roll for a targeted single hit, then the kind.
static func land(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel) -> void:
	p.pose_ability = a.id
	p.set_pose(&"swing" if a.melee else &"cast", s.time)
	s.events.emit(&"cast", {"player": p.id, "ability": a.id, "target": t.id if t else -1})
	# state.js meleeMult, spellMult: strength for weapon skills, intelligence for spells, both from gear.
	var mult := 1.0 + (p.stat(&"strength") * Rules.MELEE_PER_STR if a.melee else p.stat(&"intelligence") * Rules.SPELL_PER_INT)
	if a.melee and p.buff(&"stance") > 0.0 and p.stance_hit > 0.0:
		mult *= p.stance_hit
	if a.targeted and t and a.kind.id != &"taunt" and not a.params.has("sure") and s.rng.next() < Rules.resist_at(t.lv - p.lvl):
		s.events.emit(&"miss", {"mob": t.id, "player": p.id, "label": a.display_name})
		Combat.engage(s, t, p)
		return
	AbilityKinds.of(a.kind.id).apply(s, p, a, t, mult)


## The player's half of the tick for casting (update.js:41-64): the cast bar, the clocks, a queued tap, auto-attack.
static func tick(s: GameState, p: PlayerModel, dt: float, moving: bool) -> void:
	if p.casting():
		if moving:
			p.cast = {}
			s.events.emit(&"interrupted", {"player": p.id, "why": "moved"})
		else:
			p.cast.time += dt
			var a: AbilityDef = p.cast.a
			var t := s.mob(p.cast.target)
			if t and not t.dead and absf(t.x - p.x) > 3.0:
				p.dir = 1 if t.x > p.x else -1
				p.face = (t.pos() - p.pos()).normalized()
			if p.cast.time >= a.cast_time:
				p.cast = {}
				if a.targeted and (t == null or t.dead):
					s.events.emit(&"cast_failed", {"player": p.id, "ability": a.id, "why": &"target_gone"})
				elif a.targeted and p.dist_to(t) > a.cast_range * 1.2:
					s.events.emit(&"cast_failed", {"player": p.id, "ability": a.id, "why": &"out_of_range"})
				else:
					p.cds[a.id] = a.cooldown_at(p.lvl)
					land(s, p, a, t)
	p.gcd = maxf(0.0, p.gcd - dt)
	p.swing_t = maxf(0.0, p.swing_t - dt)
	for k: StringName in p.cds:
		p.cds[k] = maxf(0.0, p.cds[k] - dt)
	if not p.queued.is_empty():
		if s.time > p.queued.until or p.dead:
			p.queued = {}
		elif not p.casting() and p.gcd <= 0.0:
			var q: AbilityDef = p.queued.a
			p.queued = {}
			try_cast(s, p, q, Source.AUTO)
	_auto_swing(s, p)


## Close enough to hit it with the main attack right now? (The target ring brightens on this.)
static func in_reach(p: PlayerModel, t: MobModel) -> bool:
	var a := p.main_attack()
	return a != null and p.dist_to(t) <= a.cast_range + (t.pad() if a.melee else 0.0)


## Auto-attack: the main attack swings whenever its clock comes round and the target is in reach (update.js:58 auto-cast).
static func _auto_swing(s: GameState, p: PlayerModel) -> void:
	if not p.auto_attack or p.casting() or p.sit or p.swing_t > 0.0:
		return
	var t := s.mob(p.target_id)
	if t == null or t.dead or t.mez > 0.0:
		return
	var a := p.main_attack()
	if in_reach(p, t):
		try_cast(s, p, a, Source.AUTO)


## fx.js nearestMob.
static func _nearest(s: GameState, p: PlayerModel, max_d: float) -> MobModel:
	var best: MobModel = null
	var bd := max_d
	for m in s.mobs:
		if m.dead:
			continue
		var d := m.dist_to(p)
		if d < bd:
			bd = d
			best = m
	return best
