class_name SaveKeeper
extends RefCounted
## The saving listener (layer 5): hears the rules' events and writes the save. The rules never know it's there, and a sim
## simply doesn't make one. Things worth keeping are written about a second after they happen (so a burst of loot is one
## write), and where you stand every 10 seconds.

const SOON := 1.0
const EVERY := 10.0
const KEEP := [&"mob_killed", &"loot", &"bags_changed", &"worn_changed", &"level_up", &"died", &"respawned", &"soul_back", &"area_changed", &"bar_opened", &"souls_moved", &"chest_opened",
	&"town_changed", &"quest_changed", &"tut_changed", &"horse_changed", &"fork_picked"]

var file: SaveFile
var data: Dictionary
var state: GameState
var me := -1
var hold := false                    # the start screen is open and nobody plays yet: nothing is written
var _wait := EVERY


func _init(f: SaveFile) -> void:
	file = f
	data = f.read()


## The saved character of a class, or {} for a new one.
func character(cls: StringName) -> Dictionary:
	var c: Variant = data.characters.get(String(cls))
	return c if c is Dictionary else {}


func follow(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	s.gates = data.gates if data.get("gates") is Dictionary else {}   # shared: a gate unbarred is in the next write
	data.gates = s.gates
	s.player(player_id).bank = SaveSchema.unpack_bank(data.get("bank"))
	if not s.events.listeners.has(_on_event):   # a class switch follows the new character on the same game
		s.events.listen(_on_event)


func _on_event(kind: StringName, d: Dictionary) -> void:
	if kind in KEEP and d.get("player", -1) == me:
		_wait = minf(_wait, SOON)


func tick(delta: float) -> void:
	_wait -= delta
	if _wait <= 0.0:
		save_now()


func set_setting(k: String, v: Variant) -> void:
	data.settings[k] = v
	_wait = minf(_wait, SOON)


## Also called when the game is put away (phone locked, tab hidden).
func save_now() -> void:
	_wait = EVERY
	var p := state.player(me) if state else null
	if p == null or hold:
		return
	data.version = SaveSchema.VERSION
	data.build = BuildStamp.ID
	data.last = String(p.cls.id)
	data.bank = SaveSchema.pack_bank(p.bank)
	data.characters[String(p.cls.id)] = SaveSchema.pack(state, p)
	if not file.write(data):
		push_warning("the save could not be written")


## Start this character over.
func forget(cls: StringName) -> void:
	data.characters.erase(String(cls))
	file.write(data)
	if state and state.player(me) and state.player(me).cls.id == cls:
		state = null                             # nothing more is saved from the character that was just let go
