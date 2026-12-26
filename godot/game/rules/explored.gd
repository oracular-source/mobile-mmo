class_name Explored
extends RefCounted
## What each player has seen of every area (js/minimap.js mmReveal): PlayerModel.explored[area] = one byte a tile, 255 = seen
## (the map's fog reads it as it is). Walking onto a new tile uncovers a circle around you. Saved with the character.
## Events: `explored` {player, area} when something new was uncovered, `place_found` {player, area, name} for a pin.


## Once per player tick, after they moved: does anything only when they stand on another tile than last time.
static func tick(s: GameState, p: PlayerModel) -> void:
	var at := Vector2i(floori(p.x / GameMap.T), floori(p.y / GameMap.T))
	if at == p.seen_from and s.map.id == p.seen_in:
		return
	p.seen_from = at
	p.seen_in = s.map.id
	var d := Places.of(s.map.id)
	if d.is_empty():
		return
	var w := int(d.w)
	var h := int(d.h)
	var seen := tiles(p, s.map.id)
	var r := int(d.see)
	var hidden: Array = d.pins.filter(func(q: Dictionary) -> bool: return seen[int(q.y) * w + int(q.x)] == 0)
	var any := false
	for y in range(maxi(0, at.y - r), mini(h, at.y + r + 1)):
		for x in range(maxi(0, at.x - r), mini(w, at.x + r + 1)):
			if seen[y * w + x] == 0 and (x - at.x) * (x - at.x) + (y - at.y) * (y - at.y) <= r * r + r:
				seen[y * w + x] = 255
				any = true
	if not any:
		return
	p.explored[s.map.id] = seen
	for q: Dictionary in hidden:
		if seen[int(q.y) * w + int(q.x)]:
			s.events.emit(&"place_found", {"player": p.id, "area": s.map.id, "name": q.name})
	s.events.emit(&"explored", {"player": p.id, "area": s.map.id})


## The area's tiles, all dark the first time. Put it back after changing it.
static func tiles(p: PlayerModel, area: String) -> PackedByteArray:
	if not p.explored.has(area):
		var d := Places.of(area)
		var none := PackedByteArray()
		none.resize(int(d.get("w", 0)) * int(d.get("h", 0)))
		p.explored[area] = none
	return p.explored[area]


static func has_seen(p: PlayerModel, area: String, tx: int, ty: int) -> bool:
	var i := ty * int(Places.of(area).get("w", 0)) + tx
	return p.explored.has(area) and i >= 0 and i < p.explored[area].size() and p.explored[area][i] > 0


## Whole percent of the area seen.
static func percent(p: PlayerModel, area: String) -> int:
	var a: PackedByteArray = p.explored.get(area, PackedByteArray())
	return roundi(100.0 * a.count(255) / a.size()) if a.size() > 0 else 0


# ---------- Saving: one bit a tile, as text ("48x45:..."). A map that has been given another size starts dark again. ----------

static func pack(p: PlayerModel) -> Dictionary:
	var out := {}
	for area: String in p.explored:
		var a: PackedByteArray = p.explored[area]
		if a.count(255) == 0:
			continue
		var bits := PackedByteArray()
		bits.resize(ceili(a.size() / 8.0))
		for i in a.size():
			if a[i]:
				bits[i >> 3] |= 1 << (i & 7)
		out[area] = "%s:%s" % [_size_of(area), Marshalls.raw_to_base64(bits)]
	return out


static func unpack(p: PlayerModel, saved: Dictionary) -> void:
	for area: String in saved:
		var parts := str(saved[area]).split(":")
		if Places.of(area).is_empty() or parts.size() != 2 or parts[0] != _size_of(area):
			continue
		var bits := Marshalls.base64_to_raw(parts[1])
		var a := tiles(p, area)
		if bits.size() != ceili(a.size() / 8.0):
			continue
		for i in a.size():
			if bits[i >> 3] & (1 << (i & 7)):
				a[i] = 255
		p.explored[area] = a


static func _size_of(area: String) -> String:
	var d := Places.of(area)
	return "%dx%d" % [int(d.w), int(d.h)]
