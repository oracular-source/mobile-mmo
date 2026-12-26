class_name Journal
extends RefCounted
## The Journal's facts (js/combat.js dropsOf, gotItem, JOURNAL_AREAS): which named, bosses and rares live where, what each can drop
## for you, and which of those you have ever had. Kills are counted by kill_payout.gd. The page is screen/bags/journal_page.gd.
## Event: `journal_found` {player, id}: a blue or pink reached you for the first time.


## [{area, mobs: [[type, "named" | "boss" | "rare"], ...]}, ...] in the order you meet them (town.json).
static func areas() -> Array:
	return TownData.all().journal


## Its pinks, its purple, its own blue, a boss chest's pinks for your class.
static func drops_of(s: GameState, p: PlayerModel, type: StringName) -> Array[StringName]:
	var out: Array[StringName] = []
	var lt := s.monster_def(type).loot
	if lt:
		for id in lt.named_pinks:
			out.append(StringName(id))
		for id in lt.purples:
			out.append(StringName(id))
		if lt.own_item != &"" and not out.has(lt.own_item):
			out.append(lt.own_item)
	if type == &"boss1" or type == &"iris":
		var mine: Dictionary = s.tuning.pools.get(String(p.cls.id), {})
		for id: String in mine.get(String(type), []) + mine.get(String(type) + "_purple", []):
			out.append(StringName(id))
	return out


## Ever had it, or have it now: characters from before the Journal kept count still get what they carry. Not the bank: that is
## shared by all your characters.
static func got(p: PlayerModel, id: StringName) -> bool:
	return p.loot_mem.got.has(id) or Bags.count(p, id) > 0 or p.worn.values().any(func(b: Dictionary) -> bool: return b.id == id)


static func found(s: GameState, p: PlayerModel, id: StringName) -> void:
	var it := Bags.item(id)
	if it and it.rarity in [&"purple", &"named", &"rare"] and not p.loot_mem.got.has(id):
		p.loot_mem.got[id] = 1
		s.events.emit(&"journal_found", {"player": p.id, "id": id})
