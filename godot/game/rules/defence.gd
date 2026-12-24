class_name Defence
extends RefCounted
## What stands between a monster's hit and your health (combat.js:234 hurtPlayerNow, :60 shieldDmg), in the web game's
## order: does it land at all, how much softer it is, what soaks it, and what the monster gets back.

const BIG_HIT := 0.1                 # Warding Renew blocks hits of a tenth of your health or more


## Deflect (Monk) and the Rogue's dodge: a melee hit that misses outright.
static func avoids(s: GameState, p: PlayerModel, m: MobModel) -> bool:
	var dodge := float(p.cls.params.get("dodge", 0.0))
	if p.buff(&"deflect") > 0.0 or (dodge > 0.0 and s.rng.next() < dodge):
		s.events.emit(&"dodged", {"player": p.id, "mob": m.id})
		return true
	return false


## The share of a hit you take: Barkskin, the Paladin's guard, a weakened monster, Sanctuary.
static func share(s: GameState, p: PlayerModel, m: MobModel) -> float:
	var x := weak_share(m)
	if p.buff(&"bark") > 0.0:
		x *= Rules.BARK_TAKE
	var pa := p.cls.passive
	if pa.get("kind") == "guard" and p.build >= int(pa.max):
		x *= float(pa.x)
		p.build = 0
		s.events.emit(&"guarded", {"player": p.id, "mob": m.id})
	for g in s.grounds:
		if g.sanct > 0.0 and g.by == p.id and p.pos().distance_to(Vector2(g.x, g.y)) <= g.r:
			x *= g.sanct
	return x


## combat.js:1122 weakX: a timed weaken, or a DoT that weakens while it lasts; the strongest counts.
static func weak_share(m: MobModel) -> float:
	var x := m.weak_x if m.weak_t > 0.0 else 1.0
	for d in m.dots:
		if d.get("weak", 0.0) > 0.0:
			x = minf(x, d.weak)
	return x


## Shields, in order: Divine Aura (all of it), Bone Shield, Verdant Touch's shield, Mana Shield. Returns what gets through.
static func absorb(s: GameState, p: PlayerModel, dmg: float) -> float:
	if p.buff(&"aura") > 0.0:
		s.events.emit(&"immune", {"player": p.id})
		return 0.0
	if not p.soak.is_empty() and p.buff(p.soak.buff) > 0.0:
		var took := minf(p.soak.each, dmg)
		dmg -= took
		p.soak.n -= 1
		_soaked(s, p, took, p.soak.buff)
		if p.soak.n <= 0:
			_end_buff(s, p, p.soak.buff)
			p.soak = {}
	if p.over_shield > 0.0 and dmg > 0.0:
		var took := minf(p.over_shield, dmg)
		p.over_shield -= took
		dmg -= took
		_soaked(s, p, took, &"over_shield")
	if p.buff(&"mshield") > 0.0 and p.mp > 0.0 and dmg > 0.0:
		var took := minf(p.mp * p.mana_soak, dmg)
		p.mp -= took / p.mana_soak
		dmg -= took
		_soaked(s, p, took, &"mshield")
		if p.mp < 1.0:
			_end_buff(s, p, &"mshield")
	return dmg


static func _soaked(s: GameState, p: PlayerModel, amount: float, by: StringName) -> void:
	s.events.emit(&"soaked", {"player": p.id, "amount": Rules.js_round(amount), "by": by})


static func _end_buff(s: GameState, p: PlayerModel, buff: StringName) -> void:
	p.buffs[buff] = 0.0
	s.events.emit(&"buff_off", {"player": p.id, "buff": buff})


## Thornskin, Flame Shield, Retaliation: whatever hits you takes some back.
static func strike_back(s: GameState, p: PlayerModel, m: MobModel) -> void:
	for buff: StringName in p.thorns:
		if p.buff(buff) > 0.0 and not m.dead:
			_back(s, p, m, p.thorns[buff].dmg, &"shield", p.thorns[buff].name)
	if p.retal > 0.0 and p.buff(&"stance") > 0.0 and not m.dead:
		_back(s, p, m, p.retal, &"direct", "Retaliation")


static func _back(s: GameState, p: PlayerModel, m: MobModel, dmg: float, kind: StringName, label: String) -> void:
	var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
	Combat.hit_mob(s, m, dmg * roll * (1.0 - m.def.armor), kind, label, p)
