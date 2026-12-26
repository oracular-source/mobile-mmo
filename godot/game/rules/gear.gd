class_name Gear
extends RefCounted
## What you wear and what it does for you (state.js stat, ilvMul, forMe; ui.js equipBag). The only file that changes
## PlayerModel.worn (an enchant is written on the worn piece by town/services.gd). Stats are worked out when gear changes and kept on the player, so a fight never adds them up again.

const SLOTS: Array[StringName] = [&"head", &"neck", &"chest", &"legs", &"feet", &"hands", &"weapon", &"offhand", &"ring"]
const STATS: Array[StringName] = [&"armor_class", &"stamina", &"strength", &"dexterity", &"wisdom", &"intelligence"]
const LOW := 0.4                     # items.js ILV: a level 1 drop has 40% of its stats, rising evenly to all of them...
const CAP := 14                      # ...at level 14, the end of Zone 1


static func level_share(lv: int) -> float:
	if lv <= 0:
		return 1.0                       # no level: full stats
	return LOW + (1.0 - LOW) * (clampi(lv, 1, CAP) - 1) / (CAP - 1)


## One item's stats as this drop has them: {armor_class: 2.8, ...}, only the ones it has.
static func item_stats(b: Dictionary) -> Dictionary:
	var it := Bags.item(b.id) if b.has("id") else null
	var out := {}
	if it == null:
		return out
	for k in STATS:
		var v: float = it.get(k)
		if v != 0.0:
			out[k] = v * level_share(int(b.get("lv", 0))) * (1.0 + int(b.get("e", 0)) * float(TownData.shop().enchStep))
	return out


static func can_wear(p: PlayerModel, id: StringName) -> bool:
	var it := Bags.item(id)
	return it != null and it.slot != &"" and it.usable_by.has(String(p.cls.id))


## How good a drop is for this class, enchants counted, for the up and down marks (sim.js gearScore, the numbers the web's arrows use).
static func score(p: PlayerModel, b: Dictionary) -> float:
	if not b.has("id"):
		return 0.0
	var st := item_stats(b)
	var caster := bool(p.cls.params.get("caster", false))
	var n: float = st.get(&"armor_class", 0.0) * 0.5 + st.get(&"stamina", 0.0) + st.get(&"dexterity", 0.0) * 0.8
	n += st.get(&"strength", 0.0) * (0.3 if caster else 1.3) + st.get(&"intelligence", 0.0) * (1.3 if caster else 0.3)
	n += st.get(&"wisdom", 0.0) * (1.0 if caster else 0.5 if p.cls.has_mana else 0.0)
	return n + (2.0 * (1.0 + int(b.get("e", 0)) * float(TownData.shop().enchStep)) if Bags.item(b.id).rarity in [&"named", &"purple"] else 0.0)


## "up", "down", "same", or "" when it can't be worn.
static func compare(p: PlayerModel, b: Dictionary) -> String:
	if not b.has("id") or not can_wear(p, b.id):
		return ""
	var d := score(p, b) - score(p, p.worn.get(Bags.item(b.id).slot, {}))
	return "up" if d > 0.05 else "down" if d < -0.05 else "same"


## Wear what is in a bag square; what was worn goes into that same square, so full bags never stop a swap.
static func wear(s: GameState, p: PlayerModel, square: int, how: StringName = &"wear") -> void:
	if square < 0 or square >= p.bags.size() or p.bags[square].is_empty() or not can_wear(p, p.bags[square].id):
		return
	var b := p.bags[square]
	var slot := Bags.item(b.id).slot
	p.bags[square] = p.worn.get(slot, {})
	p.worn[slot] = b
	changed(s, p, slot, how)


static func unwear(s: GameState, p: PlayerModel, slot: StringName) -> void:
	if not p.worn.has(slot):
		return
	var free := p.bags.find({})
	if free < 0:
		s.events.emit(&"cast_failed", {"player": p.id, "ability": &"", "why": &"bags_full"})
		return
	var was: StringName = p.worn[slot].id
	p.bags[free] = p.worn[slot]
	p.worn.erase(slot)
	changed(s, p, slot, &"unwear", was)


## how: wear, unwear, move or enchant. was: what came off, when nothing took its place.
static func changed(s: GameState, p: PlayerModel, slot: StringName, how: StringName, was: StringName = &"") -> void:
	refresh(p)
	Bags.drain(s, p)
	s.events.emit(&"worn_changed", {"player": p.id, "slot": slot, "id": p.worn.get(slot, {}).get("id", &""), "how": how, "was": was})
	s.events.emit(&"bags_changed", {"player": p.id})


## Adds up everything worn. Health above the new top is let go; health is never given.
static func refresh(p: PlayerModel) -> void:
	p.stats = {}
	p.tricks = []
	for slot: StringName in p.worn:
		var st := item_stats(p.worn[slot])
		for k: StringName in st:
			p.stats[k] = p.stats.get(k, 0.0) + st[k]
		var tr: Dictionary = Bags.item(p.worn[slot].id).tricks
		var mine: Variant = tr.get(String(p.cls.id), tr.get("all"))
		if mine is Dictionary:
			p.tricks.append((mine as Dictionary).merged({"item": Bags.item(p.worn[slot].id).display_name}))
	p.hp = minf(p.hp, p.max_hp())
	p.mp = minf(p.mp, p.max_mp())
