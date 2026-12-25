class_name RoomWords
extends RefCounted
## The titles of the moments that change a room, word for word the web game's (banner). banner.gd asks. Log lines, words over
## a spot and shakes are in boss_words.gd.

const WAY := Color("#f0c890")
const WATER := Color("#9fd8c0")
const GOLD := Color("#ffd27a")


## [title, line under it, colour], or [].
static func banner(s: GameState, kind: StringName, d: Dictionary) -> Array:
	match kind:
		&"lock_shut":
			return ["The door slams shut", "The water is rising", WATER]
		&"seal_opened":
			if d.boss:
				return ["The flood drains", "Steps lead down at the north wall", WATER] if d.drains else ["The gate opens", "The way north is clear", WAY]
		&"dungeon_cleared":
			return [s.map.display_name + " cleared", "in " + clock(d.secs), GOLD]
	return []


static func clock(secs: int) -> String:
	return "%d:%02d" % [secs / 60, secs % 60]
