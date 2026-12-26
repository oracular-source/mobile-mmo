class_name Bags
extends RefCounted
## What you carry: 16 squares, the pile waiting for a free square, copper on the player. The one place items go in or
## out (loot, later: buying, quests, the bank), so stacking and "bags full" are decided once (combat.js giveItem, drainOver).

const SIZE := 16                     # state.js BAG_SIZE


static func empty() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for i in SIZE:
		out.append({})
	return out


const BANK_SIZE := 24                # state.js BANK_SIZE


static func empty_bank() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for i in BANK_SIZE:
		out.append({})
	return out


static func item(id: StringName) -> ItemDef:
	var path := "res://game/data/generated/items/%s.tres" % id
	return load(path) if ResourceLoader.exists(path) else null


## Puts items in a square (onto a stack if they stack). No room: they wait in `over` and nothing is ever lost.
## Gear keeps the level of what dropped it; junk, keys and orbs have none.
static func give(s: GameState, p: PlayerModel, id: StringName, n: int, lv: int) -> void:
	if Services.breaks_on_pickup(s, p, id, n):
		return
	var it := item(id)
	var entry := {"id": id, "n": n, "lv": lv if it and it.slot != &"" else 0}
	var full := not _place(p, entry, it)
	if full:
		p.over.append(entry)
	s.events.emit(&"loot", {"player": p.id, "id": id, "n": n, "lv": entry.lv, "full": full})
	s.events.emit(&"bags_changed", {"player": p.id})


static func _place(p: PlayerModel, entry: Dictionary, it: ItemDef) -> bool:
	if it and it.stackable:
		for b in p.bags:
			if b.get("id", &"") == entry.id:
				b.n += entry.n
				return true
	for i in p.bags.size():
		if p.bags[i].is_empty():
			p.bags[i] = entry
			return true
	return false


## Waiting items move in when squares free up, first come first served.
static func drain(s: GameState, p: PlayerModel) -> void:
	var moved := false
	while not p.over.is_empty() and _place(p, p.over[0], item(p.over[0].id)):
		p.over.pop_front()
		moved = true
	if moved:
		s.events.emit(&"bags_changed", {"player": p.id})


## How many you carry in your squares; a pile still waiting for room isn't in your hands yet (world.js:308 keyCount).
static func in_squares(p: PlayerModel, id: StringName) -> int:
	var n := 0
	for b in p.bags:
		if b.get("id", &"") == id:
			n += int(b.n)
	return n


## Uses one up (world.js:309 useKey). False if none is in your squares.
static func take_one(s: GameState, p: PlayerModel, id: StringName) -> bool:
	for i in p.bags.size():
		if p.bags[i].get("id", &"") == id:
			p.bags[i].n -= 1
			if p.bags[i].n <= 0:
				p.bags[i] = {}
			s.events.emit(&"bags_changed", {"player": p.id})
			drain(s, p)
			return true
	return false


static func count(p: PlayerModel, id: StringName) -> int:
	var n := 0
	for b in p.bags + p.over:
		if b.get("id", &"") == id:
			n += int(b.n)
	return n
