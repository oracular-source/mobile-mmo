class_name LootRoller
extends RefCounted
## What a kill drops (combat.js:542 lootIds), with the same dice in the same order, so a seed drops the same things.
## Gear pools are the class's own (state.js forMe/pool), in the web game's item order (tuning.json pools).


## How often a dungeon boss's purple drops, on top of what else he pays (owner, Dec 26: "1/5 for the lowest tier"). Dungeon 1 as it
## is now is the lowest; harder tiers bring their own number.
const PURPLE := 0.2


static func roll(s: GameState, m: MobModel, p: PlayerModel, zone: String) -> Array[StringName]:
	var lt := m.def.loot
	var got: Array[StringName] = []
	if lt == null:
		return got
	var rng := s.rng
	var pools: Dictionary = s.tuning.pools.get(String(p.cls.id), {})
	var commons: Array = pools.get("common", [])
	var uncommons: Array = pools.get("uncommon", [])
	var rares: Array = pools.get("rare", [])
	# The junk roll always happens (beetles' shell drops anyway), so every later roll stays in step.
	var jr := rng.next()
	if lt.junk_item != &"" and (jr < lt.junk_chance or lt.junk_always):
		got.append(lt.junk_item)
	for id: String in lt.extra_junk:
		if rng.next() < float(lt.extra_junk[id]):
			got.append(StringName(id))
	var cave := lt.cave_multiplier if lt.cave_areas.has(zone) else 1.0
	var boss := m.def.rank == MonsterDef.Rank.NAMED or m.def.rank == MonsterDef.Rank.BOSS or not lt.named_pinks.is_empty() or not lt.purples.is_empty()
	if not boss and not lt.rare_mob and lt.gear_roll:
		var r := rng.next()
		var pc := lt.common_chance + lt.common_per_level * m.lv
		var pu := lt.uncommon_chance * cave
		if r < pc and not commons.is_empty():
			got.append(StringName(rng.pick(commons)))
		elif r >= pc and r < pc + pu and not uncommons.is_empty():
			got.append(StringName(rng.pick(uncommons)))
		if m.lv >= lt.rare_min_level and rng.next() < lt.rare_chance * cave and not rares.is_empty():
			got.append(StringName(rng.pick(rares)))
	if lt.key_drops.has(zone):
		var kd: Array = lt.key_drops[zone]
		if rng.next() < float(kd[1]):
			got.append(StringName(kd[0]))
	if lt.rare_mob:                                  # a rare always pays one item: green, sometimes its own blue
		var blue := rng.next() < lt.rare_blue_chance and _blue_ready(s, p, m.type)
		if blue:
			p.loot_mem.blue_at[m.type] = s.time / 60.0
		if blue and lt.own_item != &"" and not _owned(p, lt.own_item):
			got.append(lt.own_item)
		else:
			got.append(StringName(rng.pick(rares if blue and not rares.is_empty() else uncommons)))
	if not lt.named_pinks.is_empty() or not lt.purples.is_empty():
		got.append(_named_offer(s, p, m.type, lt.named_pinks, uncommons, rares))
	got.append_array(_purple(s, p, lt.purples))
	if m.type == &"boss1":
		got.append(_named_offer(s, p, m.type, pools.get("boss1", []), uncommons, rares))
	if zone != "arena":                              # the arena never rolls orbs (combat.js:559)
		var orb := false
		if boss:
			orb = rng.next() < lt.orb_chance
		elif m.lv >= lt.orb_min_level:
			orb = rng.next() < lt.orb_chance
		if orb:
			got.append(lt.orb_item)
	return got


## combat.js:513 namedOffer for one item: its own pink (bad-luck protection grows the odds), else blue or green.
static func _named_offer(s: GameState, p: PlayerModel, type: StringName, pinks: Array, uncommons: Array, rares: Array) -> StringName:
	var L := s.tuning.loot
	var mem := p.loot_mem
	var dry := int(mem.dry.get(type, 0))
	var chance := float(L.namedPink) + float(L.pinkStep) * dry
	var id := &""
	var pink := false
	for _tries in 6:
		if id != &"":
			break
		var left: Array = []
		for x: String in pinks:
			if not _owned(p, StringName(x)):
				left.append(x)
		if not left.is_empty() and s.rng.next() < chance:
			id = StringName(s.rng.pick(left))
		elif s.rng.next() < float(L.namedBlue) and _blue_ready(s, p, type):
			id = StringName(s.rng.pick(rares if not rares.is_empty() else uncommons))
		else:
			id = StringName(s.rng.pick(uncommons))
	var rar := _rarity(id)
	if rar == &"named":
		pink = true
	elif rar == &"rare":
		mem.blue_at[type] = s.time / 60.0          # combat.js:521 blueTaken (Ironshell's bracers count: they're a blue)
	mem.first[type] = 1
	mem.dry[type] = 0 if pink else dry + 1
	return id


## A purple you don't have yet, now and then; [] = not this time.
static func _purple(s: GameState, p: PlayerModel, all: Array) -> Array[StringName]:
	var out: Array[StringName] = []
	var left := all.filter(func(x: String) -> bool: return not _owned(p, StringName(x)))
	if not left.is_empty() and s.rng.next() < PURPLE:
		out.append(StringName(s.rng.pick(left)))
	return out


## Brother Iris's two items (combat.js:525 malrecChest): his pink while you don't have it, the rest blues; now and then his purple
## on top. They wait in the
## last chest (owner, Dec 25), so opening it is the reward. His first one also lets the stable master sell you a horse.
static func iris_chest(s: GameState, p: PlayerModel) -> Array[StringName]:
	var pools: Dictionary = s.tuning.pools.get(String(p.cls.id), {})
	var rares: Array = pools.get("rare", [])
	var blues: Array = rares if not rares.is_empty() else pools.get("uncommon", [])
	var left: Array = pools.get("iris", []).filter(func(x: String) -> bool: return not _owned(p, StringName(x)))
	var out: Array[StringName] = []
	if not left.is_empty():
		out.append(StringName(s.rng.pick(left)))
	for _tries in 12:
		if out.size() >= 2 or blues.is_empty():
			break
		var id := StringName(s.rng.pick(blues))
		if not out.has(id):
			out.append(id)
	out.append_array(_purple(s, p, pools.get("iris_purple", [])))
	p.loot_mem.first[&"malrec"] = 1
	return out


static func _blue_ready(s: GameState, p: PlayerModel, type: StringName) -> bool:
	var at: float = p.loot_mem.blue_at.get(type, 0.0)
	var now := s.time / 60.0                         # game minutes (combat.js lootNow in the sim)
	return not (at > 0.0) or now - at >= float(s.tuning.loot.blueCD) or now < at


static func _rarity(id: StringName) -> StringName:
	var it: ItemDef = load("res://game/data/generated/items/%s.tres" % id)
	return it.rarity if it else &""


static func _owned(p: PlayerModel, id: StringName) -> bool:
	return Bags.count(p, id) > 0 or p.worn.values().any(func(b: Dictionary) -> bool: return b.id == id)
