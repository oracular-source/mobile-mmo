class_name HoldKinds
extends RefCounted
## Kinds that hold something back: roots, snares, attack slows (combat.js:859-877).


## root: it can't walk, but still swings and casts. Direct hits may break it.
class RootKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, _mult: float) -> void:
		t.root = Rules.secs_on(a, p, t)
		t.root_brk = float(a.params.get("brk", 0.0))
		if a.params.has("interrupt"):                    # Freeze breaks a spell off, like a stun does
			AbilityKinds.break_cast(s, t, 0.0)
		s.events.emit(&"rooted", {"mob": t.id, "secs": t.root})
		Combat.engage(s, t, p)


## snare: slows its walking. Some also hit, slow its swings, bleed or spread.
class SnareKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, mult: float) -> void:
		var in_stance := p.buff(&"stance") > 0.0
		if not a.damage.is_empty():
			HitKinds.strike(s, p, a, t, mult)
			if t.dead:
				return
		t.snare = Rules.secs_on(a, p, t)
		if a.params.has("aslow"):
			t.aslow = t.snare
			var x: float = a.params.get("defSlowX", 0.0) if in_stance else a.params.get("slowX", 0.0)
			t.aslow_x = x if x > 0.0 else s.tuning.aslow_default
			t.slow_cast = not a.params.has("swingOnly")   # Hamstring slows swings only
			t.deep_slow = float(a.params.get("deepSlow", 0.0))
			if a.params.has("drain"):                    # Mind Drain: mana back while it is slowed
				p.mana_drain = {"mob": t.id, "x": float(a.params.drain)}
		Combat.engage(s, t, p)
		if a.params.has("dot"):                          # Hamstring's bleed, Clinging Darkness
			var def_dot := float(a.params.get("defDot", 1.0)) if in_stance else 1.0
			DotKinds.put(t, {"id": a.id, "name": a.display_name, "t": t.snare, "next": s.tuning.dot_tick,
				"dmg": Rules.ab_val(a, &"dot", p.lvl) * mult * def_dot, "by": p.id})
		if a.params.has("thorns"):                       # Thornsnare: ticks only while it walks
			DotKinds.put(t, {"id": &"thorns", "name": "Thornsnare", "t": t.snare, "next": s.tuning.dot_tick,
				"dmg": Rules.extra(a, "thorns", p.lvl) * mult, "by": p.id, "walk": true})
		s.events.emit(&"snared", {"mob": t.id, "secs": t.snare})
		if a.params.has("splash"):                       # Tangle Field
			for m in s.mobs_within(t.pos(), float(a.params.splash), false, t):
				m.snare = Rules.secs_on(a, p, m) * float(a.params.splashX)
				s.events.emit(&"snared", {"mob": m.id, "secs": m.snare})
				Combat.engage(s, m, p)


## slow: it swings slower but still runs at full speed (Drowsy; Drowsy Cloud slows those around it too).
class SlowKind:
	extends AbilityKinds.Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, _mult: float) -> void:
		var hit: Array[MobModel] = [t]
		if a.params.has("splash"):
			hit.append_array(s.mobs_within(t.pos(), float(a.params.splash), false, t))
		for m in hit:
			m.aslow = Rules.secs_on(a, p, m)
			m.aslow_x = float(a.params.get("aslowX", 1.4))
			s.events.emit(&"slowed", {"mob": m.id, "secs": m.aslow})
			Combat.engage(s, m, p)
