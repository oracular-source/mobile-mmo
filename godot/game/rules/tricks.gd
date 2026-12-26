class_name Tricks
extends RefCounted
## What worn pinks do on top of their stats (js/combat.js pinkTricks, scarHide; js/state.js trickCd). The tricks themselves are data:
## ItemDef.tricks, laid out on PlayerModel.tricks by gear.gd with the item's name. Without a pink on, nothing here changes anything.
##   on: the ability (or abilities) it rides on; the other keys say what it does, a line each in landed().
## Not here, because they belong to one place: rats (kill_payout.gd), stun (bosses/bellringer.gd), wade (player_model.gd).
## Event &"trick" {player, item, what} + mob, pet, amount, mana or x/y: the screen's sparks, numbers and chat lines.

const HOLY_REACH := 40.0
const FROST_REACH := 20.0
const HIDE_AT := 0.25                # Old Scar's Hide Grips: under this share of your health...
const HIDE_SECS := 5.0
const HIDE_WAIT := 60.0              # ...once a minute


## The worn trick that has this key; {} = none.
static func worn(p: PlayerModel, key: String) -> Dictionary:
	for t: Dictionary in p.tricks:
		if t.has(key):
			return t
	return {}


static func _rides(t: Dictionary, a: AbilityDef) -> bool:
	var on: Variant = t.get("on")
	return String(a.id) in on if on is Array else on != null and str(on) == String(a.id)


## An ability's cooldown for this player, a pink's cut taken off.
static func cooldown(p: PlayerModel, a: AbilityDef, lv := -1) -> float:
	var secs := a.cooldown_at(lv if lv > 0 else p.lvl)
	for t: Dictionary in p.tricks:
		if t.has("cd") and _rides(t, a):
			return secs * (1.0 - float(t.cd))
	return secs


## What landed() has to know from before the ability. Empty when you wear no pink.
static func before(s: GameState, p: PlayerModel, a: AbilityDef) -> Dictionary:
	if p.tricks.is_empty():
		return {}
	var pet := Pets.main_summon(p)
	return {"hp": p.hp, "at": p.pos(), "pet_at": pet.pos() if pet else Vector2.INF,
		"near": s.mobs_within(p.pos(), a.radius if a.radius > 0.0 else 20.0)}


## After an ability took hold (not after a miss).
static func landed(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, was: Dictionary) -> void:
	if was.is_empty() or p.dead:
		return
	var tooth := worn(p, "firstHit")                 # Greyfang's Tooth: your first hit on each monster bites a little extra
	if not tooth.is_empty() and a.targeted and t and not t.dead and not t.bitten.has(p.id):
		t.bitten[p.id] = true
		_say(s, p, tooth, &"bite", {"mob": t.id})
		Combat.hit_mob(s, t, float(tooth.firstHit), &"direct", tooth.item, p)
	for tr: Dictionary in p.tricks:
		if _rides(tr, a):
			_one(s, p, a, t, was, tr)


static func _one(s: GameState, p: PlayerModel, a: AbilityDef, t: MobModel, was: Dictionary, tr: Dictionary) -> void:
	var live := t if t and not t.dead else null
	if tr.has("dur") and _longer(p, a, live, float(tr.dur), tr.has("undead")):
		_say(s, p, tr, &"longer", {"mob": live.id} if live else {})
	if tr.has("heal"):
		mend(s, p, tr, float(tr.heal))
	if tr.has("mana"):
		var g := maxi(1, Rules.js_round(p.max_mp() * float(tr.mana)))
		p.mp = minf(p.max_mp(), p.mp + g)
		_say(s, p, tr, &"mana", {"mana": g})
	if tr.has("taunt") and live:
		AbilityKinds.turn_to(s, p, live)
	if tr.has("share"):
		var pet := Pets.main_summon(p)
		var h := Rules.js_round(maxf(0.0, p.hp - float(was.hp)) * float(tr.share))
		if pet and h > 0:
			Pets.heal(s, pet, h, tr.item)
	if tr.has("holy"):
		for m in s.mobs_within(p.pos(), HOLY_REACH):
			if m.def.undead and m.state == &"chase":
				_say(s, p, tr, &"holy", {"mob": m.id})
				Combat.hit_mob(s, m, float(tr.holy), &"holy", tr.item, p)
	if tr.has("petFirst") and Pets.main_summon(p):
		Pets.main_summon(p).first_hit = float(tr.petFirst)
	if tr.has("dot") and live:
		_dot(s, p, a, live, tr.dot, tr)
	if tr.has("healPer"):                            # Cleave: for every one it reached that is in the fight now, or fell to it
		var n := (was.near as Array).filter(func(m: MobModel) -> bool: return m.dead or m.state == &"chase").size()
		if n > 0:
			mend(s, p, tr, float(tr.healPer) * n)
	if tr.has("frost"):                              # Blink: whoever stood round the spot you left
		for m in s.mobs_within(was.at, FROST_REACH):
			m.snare = maxf(m.snare, float(tr.frost) * Rules.dur_x(m.lv - p.lvl))
			s.events.emit(&"snared", {"mob": m.id, "secs": m.snare})
		_say(s, p, tr, &"frost", {"x": was.at.x, "y": was.at.y})
	if tr.has("embers") and was.pet_at != Vector2.INF:
		for m in s.mobs_within(was.pet_at, a.radius if a.radius > 0.0 else 30.0):
			_dot(s, p, a, m, tr.embers, tr)
	if tr.has("trap2"):
		var mine := s.grounds.filter(func(g: Dictionary) -> bool: return g.by == p.id and g.shape == &"trap")
		if not mine.is_empty():
			mine[-1].again = float(tr.trap2)         # it snaps a second time (ground_effects.gd)
	if tr.has("knock") and live and live.def.rank != MonsterDef.Rank.BOSS:
		MoveKinds.knock_back(s, live, float(tr.knock), p.pos())
	if tr.has("refund") and a.params.has("hpCost"):
		mend(s, p, tr, float(a.params.hpCost) * float(tr.refund))


## Adds to whatever clock this ability set. False = it set none.
static func _longer(p: PlayerModel, a: AbilityDef, t: MobModel, secs: float, undead_only: bool) -> bool:
	match a.kind.id:
		&"decoy":
			if p.decoy == null:
				return false
			p.decoy.t += secs
			return true
		&"ground":
			return true                              # lengthened where it is laid (ground_effects.gd lay)
	if t == null or undead_only and not t.def.undead:
		return false
	var on: Array = {&"root": [&"root"], &"stun": [&"stun"], &"mez": [&"mez"], &"slow": [&"aslow"], &"snare": [&"snare", &"aslow"]}.get(a.kind.id, [])
	var did := false
	for k: StringName in on:
		if float(t.get(k)) > 0.0:
			t.set(k, float(t.get(k)) + secs)
			did = true
	return did


## Seconds a pink adds to a circle on the ground: given as it is laid, so its picture lasts as long.
static func ground_longer(p: PlayerModel, a: AbilityDef) -> float:
	for t: Dictionary in p.tricks:
		if t.has("dur") and _rides(t, a):
			return float(t.dur)
	return 0.0


## Gives back a share of your health, with its number and its line.
static func mend(s: GameState, p: PlayerModel, tr: Dictionary, share: float) -> void:
	var h := maxi(1, Rules.js_round(p.max_hp() * share))
	p.hp = minf(p.max_hp(), p.hp + h)
	s.events.emit(&"healed", {"player": p.id, "amount": h, "crit": false, "label": tr.item, "by": p.id, "pink": true})
	_say(s, p, tr, &"mend", {"amount": h})


## spec: [damage a tick at level 0, more per level, ticks].
static func _dot(s: GameState, p: PlayerModel, a: AbilityDef, m: MobModel, spec: Array, tr: Dictionary) -> void:
	DotKinds.put(m, {"id": &"trick", "name": tr.item, "t": float(spec[2]), "next": 1.0,
		"dmg": (float(spec[0]) + float(spec[1]) * p.lvl) * Rules.power(p, a), "by": p.id})
	_say(s, p, tr, &"dot", {"mob": m.id})


## Old Scar's Hide Grips: a hit that takes you under a quarter of your health hardens your hide for a few seconds.
static func harden(s: GameState, p: PlayerModel, dmg: float) -> float:
	var tr := worn(p, "hide")
	if tr.is_empty():
		return dmg
	if p.hide_t <= 0.0:
		if p.hide_wait > 0.0 or p.hp - dmg >= p.max_hp() * HIDE_AT or p.hp - dmg <= 0.0:
			return dmg
		p.hide_t = HIDE_SECS
		p.hide_wait = HIDE_WAIT
		_say(s, p, tr, &"harden")
	return dmg * (1.0 - float(tr.hide))


static func _say(s: GameState, p: PlayerModel, tr: Dictionary, what: StringName, more := {}) -> void:
	var d := {"player": p.id, "item": tr.item, "what": what}
	d.merge(more)
	s.events.emit(&"trick", d)
