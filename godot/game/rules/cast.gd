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
const SPARE_WAIT := 0.6              # combat.js: the pause before Double Hop's second hop
const MANA_KEPT := 0.15              # auto-attack stops casting a main attack that costs mana here, so a heal stays affordable
## true = the web game's single clock (every non-off-GCD cast, the main attack too, waits on one 1.5 s GCD). Only for
## comparing with the web sim: it shows how much of any drift comes from the two clocks rather than from the port.
static var shared_clock := false               # combat.js:651: a skill tapped during the wait goes off when it ends, for 2 s


## combat.js:671: the main attack out of Hide opens with Backstab when it's ready.
static func _opener(p: PlayerModel, a: AbilityDef) -> AbilityDef:
	if a == null or not p.hidden() or not is_main(p, a):
		return a
	var b := p.ability(&"backstab")
	return b if b and p.lvl >= b.level and p.cds.get(b.id, 0.0) <= 0.0 else a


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
	if AbilityKinds.of(a.kind.id).is_on(p, a):
		return &""   # a song that plays: a second tap stops it, whatever you wait on
	if p.lying and not p.shroud and a.kind.id != &"feign":
		return &"playing_dead"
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
	if a.mana > 0.0 and p.mp < Rules.mana_cost(s.tuning, p.cls, a, p.lvl):
		return &"no_mana"
	if a.params.has("hpCost") and p.hp <= p.max_hp() * float(a.params.hpCost) + 1.0:
		return &"no_health"
	if p.buff(&"aura") > 0.0 and not a.kind.id in [&"heal", &"hot", &"buff"]:
		return &"in_aura"                              # Divine Aura: nothing hurts you, but you can't attack
	return AbilityKinds.of(a.kind.id).gate(s, p, a)


## combat.js:640 cast(): the gate, then commit. Returns "" when it went off (or started casting).
static func try_cast(s: GameState, p: PlayerModel, a: AbilityDef, source: Source) -> StringName:
	if a and not p.dead:
		Mounts.cast_started(s, p)
	a = _opener(p, a)
	var why := check(s, p, a)
	if why == &"" and a.toggle and p.buff(a.buff) > 0.0:
		p.buffs[a.buff] = 0.0                          # WAR2: back to Battle Stance
		p.cds[a.id] = Tricks.cooldown(p, a)
		s.events.emit(&"buff_off", {"player": p.id, "buff": a.buff})
		return &""
	var kind := AbilityKinds.of(a.kind.id) if a else null
	if why == &"" and kind.is_on(p, a):
		kind.switch_off(s, p, a)
		return &""
	var t: MobModel = null
	if why == &"" and a.targeted:
		t = kind.pick_target(s, p, a)
		if t == null:
			t = s.mob(p.target_id)
		if t == null:
			t = Pets.charmed_mob(p, p.target_id)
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
		else:
			why = kind.target_gate(s, p, a, t)
			var mine := Pets.holder_of(p, t)
			if why == &"" and mine:                    # attacking your own charmed monster lets it go first
				if source == Source.AUTO:
					why = &"own_pet"                   # auto-attack never does that by itself
				else:
					Pets.release_charm(s, p, mine)
					p.target_id = t.id
	var friend := Friends.picked(s, p) if why == &"" and Friends.can_give(a) else null
	if friend:
		why = Friends.gate(s, p, friend)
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
	if friend and friend.pos() != p.pos() and not p.moved:
		p.face = (friend.pos() - p.pos()).normalized()
		p.dir = 1 if friend.x >= p.x else -1
	p.cast_for = friend.id if friend else -1
	p.sit = false
	if p.shroud and a.kind.id != &"feign":
		Feign.stand(s, p)                            # any spell gets you up out of the Grave Shroud
	_start_clocks(s, p, a)
	p.from_hide = p.hidden()                         # doing anything but Hide brings you out of it
	if a.kind.id != &"stealth":
		Combat.unhide(s, p)
	var grace := Passives.spend_grace(s, p, a)
	var cost := Rules.mana_cost(s.tuning, p.cls, a, p.lvl) * grace.y
	if a.cast_time <= 0.0:
		p.mp -= cost
		p.cds[a.id] = Tricks.cooldown(p, a)
		if a.params.has("charges") and p.spare_t <= 0.0:   # Double Hop: a second one waits in store
			p.spare_t = Tricks.cooldown(p, a)
			p.cds[a.id] = SPARE_WAIT
		land(s, p, a, t)
	else:
		p.goal = Vector2.INF                         # a cast bar stops a walk
		p.cast = {"a": a, "target": t.id if t else -1, "time": 0.0, "speed": grace.x, "cost": cost}
		p.pose_ability = a.id
		p.set_pose(&"cast", s.time)
		s.events.emit(&"cast_start", {"player": p.id, "ability": a.id, "secs": a.cast_time / grace.x})
	return &""


## A second tap on the spell that is already waiting takes it back (combat.js cast "unqueued").
static func unqueue(s: GameState, p: PlayerModel, ab_id: StringName) -> bool:
	if p.queued.is_empty() or (p.queued.a as AbilityDef).id != ab_id:
		return false
	p.queued = {}
	s.events.emit(&"unqueued", {"player": p.id, "ability": ab_id})
	return true


## Which waits a cast starts (combat.js:692). Rapid Fire halves Shoot's; a Monk's combo shortens a skill's.
static func _start_clocks(s: GameState, p: PlayerModel, a: AbilityDef) -> void:
	if a.off_gcd:
		return
	var wait := 0.0 if a.params.has("noGcd") else s.tuning.gcd    # Rebuke doesn't cost you a swing
	if a.params.has("shot") and p.buff(&"rapid") > 0.0:
		wait *= s.tuning.rapid_x
	if a.melee:
		wait *= Songs.swing_wait(s, p)               # Chant of Blades
	wait = Passives.combo_wait(s, p, a, wait)
	if shared_clock:
		p.gcd = wait
		p.swing_t = wait
	elif is_main(p, a):
		p.swing_t = wait
	else:
		p.gcd = wait
		if a.cast_time <= 0.0:
			p.swing_t += wait                            # takes the place of the next swing
		elif not a.melee:
			p.swing_t += maxf(wait, a.cast_time)         # a spell's cast bar costs the main attack its whole length, as on one clock


## combat.js:770 applyAbilityCore's shared part: the pose, the miss roll for a targeted single hit, then the kind.
static func land(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel) -> void:
	p.pose_ability = a.id
	p.set_pose(&"swing" if a.melee else &"cast", s.time)
	s.events.emit(&"cast", {"player": p.id, "ability": a.id, "target": t.id if t else -1, "friend": p.cast_for if Friends.can_give(a) else -1})
	var was := Tricks.before(s, p, a)
	var mult := Rules.power(p, a)
	if a.melee and p.buff(&"stance") > 0.0 and p.stance_hit > 0.0:
		mult *= p.stance_hit
	if a.params.has("hpCost"):                       # health is the price (Spirit Offering, Harm Touch)
		var cost := Rules.js_round(p.max_hp() * float(a.params.hpCost))
		p.hp = maxf(1.0, p.hp - cost)
		s.events.emit(&"paid_health", {"player": p.id, "amount": cost, "ability": a.id})
	if a.targeted and t and _can_miss(p, a, t) and s.rng.next() < Rules.resist_at(t.lv - p.lvl):
		s.events.emit(&"miss", {"mob": t.id, "player": p.id, "label": a.display_name})
		Combat.engage(s, t, p)
		return
	Passives.landed(s, p, a, t)
	AbilityKinds.of(a.kind.id).apply(s, p, a, t, mult)
	Tricks.landed(s, p, a, t, was)


## One roll for the whole ability, except: taunts and sure hits never miss, a Backstab they didn't see coming neither, and
## a flurry rolls every hit by itself (HitKinds.lands).
static func _can_miss(p: PlayerModel, a: AbilityDef, t: MobModel) -> bool:
	if a.kind.id == &"taunt" or a.params.has("sure") or int(a.params.get("hits", 1)) > 1:
		return false
	return not (a.kind.id == &"backstab" and (p.from_hide or t.lost > 0.0))


## The player's half of the tick for casting (update.js:41-64): the cast bar, the clocks, a queued tap, auto-attack.
static func tick(s: GameState, p: PlayerModel, dt: float, moving: bool) -> void:
	if p.casting():
		if moving:
			if not (p.cast.a as AbilityDef).melee:
				p.swing_t = minf(p.swing_t, s.tuning.gcd)    # the rest of the cast bar isn't owed
			p.cast = {}
			s.events.emit(&"interrupted", {"player": p.id, "why": "moved"})
		else:
			p.cast.time += dt * p.cast.speed
			var a: AbilityDef = p.cast.a
			var t := s.mob(p.cast.target)
			if t and not t.dead and absf(t.x - p.x) > 3.0:
				p.dir = 1 if t.x > p.x else -1
				p.face = (t.pos() - p.pos()).normalized()
			if p.cast.time >= a.cast_time:
				var cost: float = p.cast.cost
				p.cast = {}
				if a.targeted and (t == null or t.dead):
					s.events.emit(&"cast_failed", {"player": p.id, "ability": a.id, "why": &"target_gone"})
				elif a.targeted and p.dist_to(t) > a.cast_range * 1.2:
					s.events.emit(&"cast_failed", {"player": p.id, "ability": a.id, "why": &"out_of_range"})
				elif p.cast_for >= 0 and _friend_gone(s, p) != &"":       # they walked off: it costs you nothing
					s.events.emit(&"cast_failed", {"player": p.id, "ability": a.id, "why": _friend_gone(s, p)})
				elif p.mp < cost:
					s.events.emit(&"cast_failed", {"player": p.id, "ability": a.id, "why": &"no_mana"})
				else:
					p.mp -= cost
					p.cds[a.id] = Tricks.cooldown(p, a)
					p.from_hide = false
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
	Targeting.tick(s, p)
	_auto_swing(s, p)


## Why the friend this cast is for can't be reached any more; "" = they can.
static func _friend_gone(s: GameState, p: PlayerModel) -> StringName:
	var q := s.player(p.cast_for)
	return &"friend_gone" if q == null or q.dead else Friends.gate(s, p, q)


## Close enough to hit it with the main attack right now? (The target ring brightens on this.)
static func in_reach(p: PlayerModel, t: MobModel) -> bool:
	var a := p.main_attack()
	return a != null and p.dist_to(t) <= a.cast_range + (t.pad() if a.melee else 0.0)


## Auto-attack: the main attack swings whenever its clock comes round and the target is in reach (update.js:58 auto-cast).
static func _auto_swing(s: GameState, p: PlayerModel) -> void:
	if not p.auto_attack or p.casting() or p.sit or p.lying or p.swing_t > 0.0:
		return
	var t := s.mob(p.target_id)
	if t == null or t.dead or t.mez > 0.0 or t.lost > 0.0 or p.hidden():   # not out of Hide, not at a confused one
		return
	if t.id == p.held_id or (t.root > 0.0 and not p.auto_root):   # picked for you: it waits for your tap (targeting.gd)
		return
	var a := p.main_attack()
	if a.mana > 0.0 and p.mp <= p.max_mp() * MANA_KEPT:
		return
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
