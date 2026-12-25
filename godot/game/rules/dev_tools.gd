class_name DevTools
extends RefCounted
## The Dev menu's "Bosses" list (Intent.dev("boss:<type>")): puts you a short walk from a boss, ready to fight him. Only the
## host's dev switch lets it through (host_authority.gd). Everything goes through the real rules: levels, bags, travel.

## type -> where: his area, where you stand (map px, out of everyone's sight), and in the dungeon the bosses on the way who
## already count as beaten, so the ways are open.
const BOSSES := {
	&"gnaw": {"name": "Gnawbone", "area": "rat_tunnel", "at": Vector2(504, 408)},
	&"boss1": {"name": "Skeleton King", "area": "crypt", "at": Vector2(344, 214)},
	&"boarboss": {"name": "Boar Boss", "area": "boar_cave", "at": Vector2(152, 168)},
	&"prior": {"name": "Drowned Prior", "area": "dungeon1", "at": Vector2(360, 280)},
	&"bellringer": {"name": "Bellringer", "area": "dungeon1_f2", "at": Vector2(272, 648), "beaten": [&"prior"]},
	&"iris": {"name": "Brother Iris", "area": "dungeon1_f2", "at": Vector2(272, 248), "beaten": [&"prior", &"bellringer"]},
}
const DUNGEON := "dungeon1"           # its first floor: a run always starts there
const OUTSIDE := "chapel"
const GEAR_BEHIND := 1                # his kit dropped off monsters this many levels under the boss


static func boss(s: GameState, p: PlayerModel, type: StringName) -> void:
	var b: Dictionary = BOSSES.get(type, {})
	if b.is_empty() or not AreaStore.has(b.area) or not s.travel.is_empty():
		return
	if s.run.on:                                     # a fresh run each time
		Travel.go(s, p, OUTSIDE)
	if b.area != DUNGEON and b.has("beaten"):
		Travel.go(s, p, DUNGEON)
		_beaten(s, b.beaten, false)
	Travel.go(s, p, b.area)
	_beaten(s, b.get("beaten", []), true)
	Travel.place(s, p, b.at)
	var lv := 1
	for sp in s.spawns:
		if sp.type == type:
			lv = sp.lv.x
	raise(s, p, lv)
	dress(s, p, lv - GEAR_BEHIND)
	p.hp = p.max_hp()
	p.mp = p.max_mp()
	p.cds.clear()


## Those bosses on this floor are dead for this run, and their doors open: now, or whenever you next walk in (AreaRooms).
static func _beaten(s: GameState, types: Array, now: bool) -> void:
	for sp in s.spawns:
		if sp.type in types:
			s.rooms.dead[sp.index] = true
			if sp.mob:
				s.mobs.erase(sp.mob)
				sp.mob = null
	if now:
		s.rooms.entered(s)


static func raise(s: GameState, p: PlayerModel, lv: int) -> void:
	while p.lvl < mini(lv, s.tuning.level_cap):
		p.xp = s.tuning.need(p.lvl)
		Progress.level_ups(s, p, true)
		p.xp = 0


## Green gear of that level in every slot where you wear something worse; what you wore goes in your bags.
static func dress(s: GameState, p: PlayerModel, lv: int) -> void:
	var best := {}
	for id: Variant in s.tuning.pools[String(p.cls.id)].uncommon:
		var d := {"id": StringName(id), "n": 1, "lv": lv}
		if not Gear.can_wear(p, d.id):
			continue
		var slot := Bags.item(d.id).slot
		if not best.has(slot) or Gear.score(p, d) > Gear.score(p, best[slot]):
			best[slot] = d
	for slot: StringName in best:
		var free := p.bags.find({})
		if free >= 0 and Gear.score(p, best[slot]) > Gear.score(p, p.worn.get(slot, {})) + 0.05:
			var same: bool = p.worn.get(slot, {}).get("id") == best[slot].id
			p.bags[free] = best[slot]
			Gear.wear(s, p, free)
			if same:                                 # its own older copy: visiting boss after boss doesn't fill your bags
				p.bags[free] = {}
