class_name AbilityKinds
extends RefCounted
## What each ability kind does, keyed by its AbilityKindDef id: one class per kind, in kinds/ (one file per family; buff
## and taunt are here). In the web game the same rules sit in ~65 `a.kind==='...'` branches across combat.js,
## spellinfo.js, anim.js and net.js.
##
## To add a kind: write a class in kinds/ (gate() and target_gate() if it has its own "can I cast this?" rules, apply()
## for what it does), add one line to _build(), and give it its AbilityKindDef record in the converter (KINDS). Cast
## calls them; nothing else needs to know the kind.


## The base: no extra gate, does nothing.
class Kind:
	extends RefCounted

	## "" = fine; otherwise the reason it can't be cast (shown to the player by a listener).
	func gate(_s: GameState, _p: PlayerModel, _a: AbilityDef) -> StringName:
		return &""

	## The same, once the target is known (Backstab: get behind it).
	func target_gate(_s: GameState, _p: PlayerModel, _a: AbilityDef, _t: MobModel) -> StringName:
		return &""

	## A target of its own choosing instead of yours (your target doesn't change), or null.
	func pick_target(_s: GameState, _p: PlayerModel, _a: AbilityDef) -> MobModel:
		return null

	## Something you leave on: is it on, so that a second tap stops it, free and at once?
	func is_on(_p: PlayerModel, _a: AbilityDef) -> bool:
		return false

	func switch_off(_s: GameState, _p: PlayerModel, _a: AbilityDef) -> void:
		pass

	## Lands the ability. t: the target (null for self and area kinds). mult: the caster's power (STR/INT, stance).
	func apply(_s: GameState, _p: PlayerModel, _a: AbilityDef, _t: MobModel, _mult: float) -> void:
		pass


## What several kinds do to a monster, in one place each.

static func stun(s: GameState, m: MobModel, secs: float) -> void:
	m.stun = secs
	m.mez = 0.0
	s.events.emit(&"stunned", {"mob": m.id, "secs": secs})


## Frost Bolt's chill: each stack slows it a bit more; they all fade together a while after the last.
static func chill(s: GameState, m: MobModel) -> void:
	m.chill = mini(s.tuning.chill_max, m.chill + 1)
	m.chill_t = s.tuning.chill_secs
	s.events.emit(&"chilled", {"mob": m.id, "n": m.chill})


## combat.js:1121 weaken: it hits softer for a while; a stronger one takes over, a weaker one never does.
static func weaken(s: GameState, m: MobModel, x: float, secs: float) -> void:
	if m.weak_t <= 0.0 or m.weak_x >= x:
		m.weak_x = x
		m.weak_t = secs
	else:
		m.weak_t = maxf(m.weak_t, secs)
	s.events.emit(&"weakened", {"mob": m.id, "secs": m.weak_t})


## It turns to you: your threat goes above everyone else's, your own pets' too.
static func turn_to(s: GameState, p: PlayerModel, m: MobModel) -> void:
	var top := 0.0
	for pid: int in m.threat:
		if pid != p.id:
			top = maxf(top, m.threat[pid])
	for pid: int in m.pet_threat:
		top = maxf(top, m.pet_threat[pid])
	m.threat[p.id] = maxf(m.threat.get(p.id, 0.0), top + 40.0)
	Combat.engage(s, m, p)
	s.events.emit(&"taunted", {"mob": m.id, "player": p.id})


## A monster's own spell breaks off, and its next one waits `push` seconds longer.
static func break_cast(s: GameState, m: MobModel, push: float) -> void:
	m.cast_break = push
	s.events.emit(&"cast_broken", {"mob": m.id})


## Bosses shrug off half of some holds.
static func boss_half(m: MobModel) -> float:
	return 0.5 if m.def.rank == MonsterDef.Rank.BOSS else 1.0


static func nearest_first(list: Array, at: Vector2) -> Array:
	list.sort_custom(func(m: MobModel, o: MobModel) -> bool: return m.pos().distance_to(at) < o.pos().distance_to(at))
	return list


## buff (combat.js:884): a lasting effect on you. A toggle (Defensive Stance) is switched off by Cast's gate.
class BuffKind:
	extends Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, _t: MobModel, mult: float) -> void:
		var secs := Rules.at(a, a.duration, p.lvl)
		var q := a.params
		var to := Friends.receiver(s, p) if Friends.can_give(a) else p
		if to != p:                                      # Thornskin on a friend
			to.buffs[a.buff] = maxf(to.buff(a.buff), secs)
			to.thorns[a.buff] = {"name": a.display_name, "dmg": Rules.extra(a, "val", p.lvl) * mult}
			s.events.emit(&"buff_on", {"player": to.id, "buff": a.buff, "secs": to.buffs[a.buff], "by": p.id, "name": a.display_name})
			return
		if a.buff in Friends.FOR_ALL:
			for f in Friends.near(s, p):
				f.buffs[a.buff] = maxf(f.buff(a.buff), secs)
				s.events.emit(&"buff_on", {"player": f.id, "buff": a.buff, "secs": f.buffs[a.buff], "by": p.id, "name": a.display_name})
		p.buffs[a.buff] = secs
		if a.buff == &"stance":
			p.stance_x = float(q.get("stanceX", 0.0))
			p.stance_hit = float(q.get("stanceHit", 0.0))
			p.retal = Rules.extra(a, "retal", p.lvl) * (1.0 + p.stat(&"strength") * Rules.MELEE_PER_STR)
		if q.has("soak"):                                # Mana Shield: damage per point of mana
			p.mana_soak = float(q.soak)
		if q.has("soakHits"):                            # Bone Shield: the next few hits
			p.soak = {"buff": a.buff, "name": a.display_name, "n": int(q.soakHits), "each": Rules.extra(a, "soakEach", p.lvl) * mult}
		if q.has("val"):                                 # Thornskin, Flame Shield: what hits you takes this back
			p.thorns[a.buff] = {"name": a.display_name, "dmg": Rules.extra(a, "val", p.lvl) * mult}
		if q.has("shelter"):                             # Divine Shelter: heals while you can't be hurt
			HealKinds.put_hot(p, {"id": &"shelter", "name": "Divine Shelter", "t": secs, "next": 1.0,
				"heal": Rules.extra(a, "shelter", p.lvl) * mult, "holy": 0.0, "holy_all": 0.0})
		if q.has("wrath"):                               # Divine Wrath: ends in a blast (player_tick.gd)
			p.wrath = {"t": secs, "dmg": Rules.extra(a, "wrath", p.lvl) * mult, "r": float(q.wrathR)}
		s.events.emit(&"buff_on", {"player": p.id, "buff": a.buff, "secs": p.buffs[a.buff]})


## taunt (combat.js:925): the target turns to you: your threat goes above everyone else's. Challenge takes everything
## fighting near you; Rebuke's one also hits softer.
class TauntKind:
	extends Kind

	func apply(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, _mult: float) -> void:
		var hit: Array[MobModel] = [t]
		if a.params.has("aoe"):
			for m in s.mobs_within(p.pos(), float(a.params.aoe), false, t):
				if m.state == &"chase":
					hit.append(m)
		for m in hit:
			AbilityKinds.turn_to(s, p, m)
			if a.params.has("weak"):
				AbilityKinds.weaken(s, m, float(a.params.weak), float(a.params.get("weakT", 0.0)))


static var _kinds: Dictionary = {}


## The registry: kind id -> its rules.
static func _build() -> void:
	_kinds = {
		&"nuke": HitKinds.HitKind.new(false),
		&"stun": HitKinds.HitKind.new(true),
		&"backstab": HitKinds.BackstabKind.new(),
		&"mark": HitKinds.MarkKind.new(),
		&"cleave": AreaKinds.CleaveKind.new(),
		&"dot": DotKinds.DotKind.new(),
		&"root": HoldKinds.RootKind.new(),
		&"snare": HoldKinds.SnareKind.new(),
		&"slow": HoldKinds.SlowKind.new(),
		&"heal": HealKinds.HealKind.new(),
		&"hot": HealKinds.HotKind.new(),
		&"canni": HealKinds.HealthForManaKind.new(),
		&"ground": GroundKinds.GroundKind.new(),
		&"trap": GroundKinds.TrapKind.new(),
		&"blink": MoveKinds.BlinkKind.new(),
		&"stealth": MoveKinds.StealthKind.new(),
		&"evade": MoveKinds.EvadeKind.new(),
		&"buff": BuffKind.new(),
		&"taunt": TauntKind.new(),
		&"pet": PetKinds.PetKind.new(),
		&"petheal": PetKinds.PetHealKind.new(),
		&"petbuff": PetKinds.PetBuffKind.new(),
		&"detonate": PetKinds.DetonateKind.new(),
		&"mez": MindKinds.MezKind.new(),
		&"charm": MindKinds.CharmKind.new(),
		&"fear": MindKinds.FearKind.new(),
		&"decoy": MindKinds.DecoyKind.new(),
		&"feign": MindKinds.FeignKind.new(),
		&"lifetap": MindKinds.LifetapKind.new(),
		&"song": SongKinds.SongKind.new(),
		&"crescendo": SongKinds.CrescendoKind.new(),
	}


## Are this kind's rules written yet?
static func has(kind_id: StringName) -> bool:
	if _kinds.is_empty():
		_build()
	return _kinds.has(kind_id)


static func of(kind_id: StringName) -> Kind:
	if _kinds.is_empty():
		_build()
	if not _kinds.has(kind_id):
		push_warning("ability kind %s has no rules in ability_kinds.gd yet: it does nothing" % kind_id)
		_kinds[kind_id] = Kind.new()                 # said once; the button still plays its move
	return _kinds[kind_id]
