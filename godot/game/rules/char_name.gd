class_name CharName
extends RefCounted
## A character's name: what may be in one, and made-up ones for those who don't want to think of one (never the rules' dice).

const LONGEST := 14
const FIRST := ["Al", "Bran", "Cor", "Dar", "El", "Fen", "Gar", "Hal", "Is", "Jor", "Kel", "Lor", "Mor", "Ned", "Os", "Per", "Ros", "Syl", "Tam", "Ul", "Ves", "Wil", "Yor", "Zan"]
const LAST := ["ric", "wen", "dan", "la", "mir", "gar", "na", "thas", "vin", "eth", "ora", "win", "dred", "lyn", "mund", "sa"]


## Letters (any language), spaces, ' and -, one space at a time, at most 14, starting with a capital. "" = no name in it.
static func clean(typed: String) -> String:
	var ok := RegEx.create_from_string("[^\\p{L} '\\-]")
	var twice := RegEx.create_from_string(" {2,}")
	var s := twice.sub(ok.sub(typed, "", true), " ", true).strip_edges().left(LONGEST).strip_edges()
	if RegEx.create_from_string("\\p{L}").search(s) == null:
		return ""
	return s.left(1).to_upper() + s.substr(1)


static func made_up() -> String:
	return FIRST[randi() % FIRST.size()] + LAST[randi() % LAST.size()]
