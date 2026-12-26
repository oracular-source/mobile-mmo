class_name HealKinds
extends RefCounted
## Heals: at once, over time, and health traded for mana (combat.js:851-858, :935; update.js:71). They land on you, or on the
## friend you picked (friends.gd); the holy light of a Cleric's heal always burns round the Cleric.

const HOLY_REACH := 40.0             # combat.js XR.holy
const SHIELD_SECS := 8.0


## heal: it can crit. full: Lay on Hands, all of it.
class HealKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, mult: float) -> void:
		var to := Friends.receiver(s, p)
		if a.params.has("full"):
			Combat.heal(s, to, ceili(to.max_hp() - to.hp), a.display_name, false, p.id)
			return
		var crit := s.rng.next() < Rules.crit_chance(p)
		var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
		var h := Rules.js_round(Rules.ab_val(a, &"heal", p.lvl) * roll * mult * (s.tuning.crit_x if crit else 1.0))
		var over := to.hp + h - to.max_hp()
		if a.params.has("overShield") and over > 0.0:    # Verdant Touch: what's left over shields you
			to.over_shield = over
			to.over_shield_t = SHIELD_SECS
			s.events.emit(&"shielded", {"player": to.id, "amount": Rules.js_round(over), "secs": SHIELD_SECS})
		Combat.heal(s, to, h, a.display_name, crit, p.id)
		if a.params.has("holy"):
			HealKinds.holy_pulse(s, p, maxf(Rules.ab_val(a, &"heal", p.lvl) * mult, h) * float(a.params.holy), a.display_name)


## hot: heals a little every 2 s.
class HotKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, mult: float) -> void:
		var secs := Rules.at(a, a.duration, p.lvl)
		var to := Friends.receiver(s, p)
		var mine := to == p                              # on a friend it only heals (js/net.js "ho")
		HealKinds.put_hot(to, {"id": a.id, "by": p.id, "name": a.display_name, "t": secs, "next": s.tuning.hot_tick,
			"heal": Rules.ab_val(a, &"heal", p.lvl) * mult, "holy": float(a.params.get("holy", 0.0)) if mine else 0.0,
			"holy_all": float(a.params.get("holyAll", 0.0)) if mine else 0.0})
		if a.params.has("ward"):                         # Warding Renew: blocks the next big hit while it lasts
			to.ward_t = secs
		s.events.emit(&"hot_on", {"player": to.id, "hot": a.id, "secs": secs, "by": p.id, "name": a.display_name})


## canni: Spirit Offering. The health was already paid (Cast.land, hpCost); this is the mana.
class HealthForManaKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, _mult: float) -> void:
		var g := Rules.js_round(p.max_hp() * float(a.params.hpCost) * float(a.params.get("ratio", 1.2)))
		p.mp = minf(p.max_mp(), p.mp + g)
		s.events.emit(&"mana_back", {"player": p.id, "amount": g, "label": a.display_name})


static func put_hot(p: PlayerModel, hot: Dictionary) -> void:
	p.hots = p.hots.filter(func(o: Dictionary) -> bool: return o.id != hot.id or o.get("by") != hot.get("by"))
	p.hots.append(hot)


static func tick_hots(s: GameState, p: PlayerModel, dt: float) -> void:
	for o: Dictionary in p.hots.duplicate():
		o.t -= dt
		o.next -= dt
		if o.next <= 0.0:
			o.next += s.tuning.hot_tick
			Combat.heal(s, p, Rules.js_round(o.heal * s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)), o.name, false, o.get("by", p.id))
			if o.holy > 0.0:
				holy_pulse(s, p, o.heal * o.holy, o.name, o.holy_all)
		if o.t <= 0.0:
			p.hots.erase(o)


## combat.js:1033 holyPulse: a Cleric's heal burns every undead fighting near them. living: the share others take (Radiant Renew).
static func holy_pulse(s: GameState, p: PlayerModel, amount: float, label: String, living := 0.0) -> void:
	var near := s.mobs_within(p.pos(), HOLY_REACH).filter(func(m: MobModel) -> bool:
		return m.state == &"chase" and (m.def.undead or living > 0.0))
	if near.is_empty():
		return
	s.events.emit(&"holy_pulse", {"player": p.id, "r": HOLY_REACH})
	for m: MobModel in near:
		var roll := s.rng.rr(s.tuning.roll_soft.x, s.tuning.roll_soft.y)
		Combat.hit_mob(s, m, amount * (1.0 if m.def.undead else living) * roll * (1.0 - m.def.armor), &"holy", label, p)
