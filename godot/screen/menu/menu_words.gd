class_name MenuWords
extends RefCounted
## What the log and the banner say about levels and skill choices (js/combat.js levelUps, js/ui.js forkbox). hud.gd asks.


static func lines(s: GameState, kind: StringName, d: Dictionary, p: PlayerModel) -> Array[String]:
	if p == null:
		return []
	match kind:
		&"level_up":
			var out: Array[String] = ["You have reached level %d!" % d.lv]
			for id: StringName in d.learned:
				var a := p.cls.ability(id)
				out.append("You have learned %s! %s %s" % [a.display_name, SpellInfo.new(s, p, a, p.lvl).what,
					"It is on your spell bar." if p.loadout.has(id) else "Your bar is full: it waits in Menu > Spells."])
			if _new_choice(p, d.lv):
				out.append("A new skill choice is waiting: open the Menu.")
			return out
		&"fork_picked":
			return ["You %s %s (%s)." % ["learn" if d.first else "swap to", d.name, p.cls.ability(d.ability).display_name]]
		&"fork_refused":
			return ["Swap your choice at any campfire." if d.why == &"no_fire" else "That choice unlocks at level %d." % d.level]
	return []


## [title, line, colour], empty = no banner.
static func banner(kind: StringName, d: Dictionary, p: PlayerModel) -> Array:
	if p == null:
		return []
	if kind == &"level_up":
		var bits: Array[String] = []
		if not d.learned.is_empty():
			bits.append("New: " + ", ".join(d.learned.map(func(id: StringName) -> String: return p.cls.ability(id).display_name)))
		if _new_choice(p, d.lv):
			bits.append("Skill choice: open Menu")
		return ["Level %d" % d.lv, " · ".join(bits), UiTheme.FRESH]
	if kind == &"fork_picked" and d.first:
		return [d.name, p.cls.ability(d.ability).display_name + " changes", UiTheme.FRESH]
	return []


static func _new_choice(p: PlayerModel, lv: int) -> bool:
	var due := Loadout.fork_due(p)
	return due != null and due.level == lv
