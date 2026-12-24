class_name Passives
extends RefCounted
## What a class's main attack does on top of its hit (classes.js C.pass, C.combo; combat.js:745-765). Each has a hard cap.
##   open   Warrior  Strike hits harder in Battle Stance            far     Ranger  Shoot hits harder from afar
##   guard  Paladin  two Strikes soften the next hit on you         grace   Cleric  Smites make the next heal quick and cheap
##   pulse  Shaman   Spear Jab ticks every poison once more         combo   Monk    the next skill comes quicker
## Build-ups that others spend (siphon, note) count up here too; what spends them reads and clears PlayerModel.build.

const FADES := 10.0                  # combat.js PASS_FADE: a build-up is lost if you stop using your main attack


## The class's passive, if this ability is the one it belongs to; {} otherwise.
static func _mine(p: PlayerModel, a: AbilityDef) -> Dictionary:
	var pa := p.cls.passive
	return pa if not pa.is_empty() and StringName(pa.get("main", "")) == a.id else {}


## combat.js:759 passMult: how much harder the main attack hits.
static func mult(p: PlayerModel, a: AbilityDef, t: MobModel) -> float:
	var pa := _mine(p, a)
	match pa.get("kind", ""):
		"open":
			return 1.0 if p.buff(&"stance") > 0.0 else float(pa.x)
		"far":
			return 1.0 + float(pa.x) * clampf((p.dist_to(t) - 18.0) / maxf(1.0, a.cast_range - 18.0), 0.0, 1.0)
	return 1.0


## An ability got past its miss roll: build up, tick the poisons, shave a cooldown.
static func landed(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel) -> void:
	var pa := _mine(p, a)
	match pa.get("kind", ""):
		"guard", "grace", "siphon":
			p.build = mini(int(pa.max), p.build + 1)
			p.build_at = s.time
			s.events.emit(&"build_up", {"player": p.id, "kind": pa.kind, "n": p.build, "max": int(pa.max)})
		"note":                                          # Bard: every second Slash readies a stronger pulse (songs.gd)
			p.build = (p.build + 1) % int(pa.max)
			p.build_at = s.time
			p.note_up = p.note_up or p.build == 0
			s.events.emit(&"build_up", {"player": p.id, "kind": pa.kind, "n": int(pa.max) if p.build == 0 else p.build, "max": int(pa.max)})
		"pulse":
			_pulse(s, p, t, pa)
	var combo: Dictionary = p.cls.params.get("combo", {})
	if String(a.id) == combo.get("main", ""):
		for id: String in combo.get("cut", {}):
			if p.cds.get(StringName(id), 0.0) > 0.0:
				p.cds[StringName(id)] = maxf(0.0, p.cds[StringName(id)] - float(combo.cut[id]))


## combat.js:752 passPulse: each of your poisons on it ticks once more at part strength; their own clocks don't move.
static func _pulse(s: GameState, p: PlayerModel, t: MobModel, pa: Dictionary) -> void:
	if t == null or t.dead:
		return
	var mine := t.dots.filter(func(d: Dictionary) -> bool: return d.by == p.id and not d.has("pet") and d.dmg > 0.0)
	for d: Dictionary in mine.slice(0, int(pa.max)):
		if t.dead:
			return
		var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
		Combat.hit_mob(s, t, d.dmg * dot_stack(p, t, d) * float(pa.x) * roll, &"dot", d.name, p, false, true)


## Shaman's dotStack: each DoT ticks harder for every other one of yours on the same monster (Stinging Swarm counts twice).
static func dot_stack(p: PlayerModel, m: MobModel, d: Dictionary) -> float:
	var per := float(p.cls.params.get("dotStack", 0.0))
	if per <= 0.0 or d.has("pet"):
		return 1.0
	var others := -int(d.get("cnt", 1))
	for o in m.dots:
		if o.by == p.id and not o.has("pet"):
			others += int(o.get("cnt", 1))
	return 1.0 + per * others


## combat.js:764 graceTake: a direct heal spends the Cleric's Grace as it starts. {speed of the cast bar, share of the mana}.
static func spend_grace(s: GameState, p: PlayerModel, a: AbilityDef) -> Vector2:
	var pa := p.cls.passive
	if pa.get("kind") != "grace" or a.kind.id != &"heal" or p.build <= 0:
		return Vector2.ONE
	var n := p.build
	p.build = 0
	s.events.emit(&"build_up", {"player": p.id, "kind": pa.kind, "n": 0, "max": int(pa.max)})
	return Vector2(1.0 / maxf(0.2, 1.0 - float(pa.spd) * n), 1.0 - float(pa.mana) * n)


## combat.js:697: after Palm Strike or Flying Kick the Monk's next skill has the short wait. On or off, never stored up;
## the skill that used it can't set it up again.
static func combo_wait(s: GameState, p: PlayerModel, a: AbilityDef, wait: float) -> float:
	var combo: Dictionary = p.cls.params.get("combo", {})
	if combo.is_empty() or a.off_gcd or a.params.has("noGcd"):
		return wait
	if p.quick_until > s.time and String(a.id) != combo.main:
		p.quick_until = 0.0
		return wait * float(combo.gcd) / s.tuning.gcd
	if String(a.id) in combo.by:
		p.quick_until = s.time + float(combo.t)
	return wait


static func tick(s: GameState, p: PlayerModel) -> void:
	if p.build > 0 and s.time - p.build_at > FADES:
		p.build = 0
