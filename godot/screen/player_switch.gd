class_name PlayerSwitch
extends RefCounted
## Switching class without restarting (GODOT2 "what the player sees" 2). The one place that swaps who "me" is: it saves the
## character you were, takes it out of the game, loads (or makes) the other class's character through the save, and tells
## every listener that holds `me` about the new one. Saves are already one per class, so nothing is lost either way.

const CLASSES := "res://game/data/generated/classes/%s.tres"
const ORDER: Array[StringName] = [&"warrior", &"paladin", &"shadowknight", &"cleric", &"druid", &"shaman", &"necro", &"wizard",
	&"magician", &"enchanter", &"rogue", &"ranger", &"monk", &"bard"]


## New characters get the wizard's tour, except in the test scenes, which want a quiet crossroads (the web: never on ?debug).
static var tours := not Array(OS.get_cmdline_args()).any(func(a: String) -> bool: return a.begins_with("res://screen/tests/"))


static func has_class(id: StringName) -> bool:
	return ResourceLoader.exists(CLASSES % id) and FileAccess.file_exists("res://assets/%s/hero.json" % id)


## The class to start as: the last one played (Settings), else the Warrior.
static func start_class(keeper: SaveKeeper) -> StringName:
	var c := StringName(str(keeper.data.settings.get("class", keeper.data.get("last", ""))))
	return c if c != &"" and has_class(c) else &"warrior"


## Puts `cls`'s character into the game: its save, or a fresh one at the start. Returns its id.
static func load_player(s: GameState, keeper: SaveKeeper, cls_id: StringName) -> int:
	var cls: ClassDef = load(CLASSES % cls_id)
	var saved := keeper.character(cls.id)
	var p: PlayerModel
	if saved.is_empty():
		s.enter_area(SaveSchema.START_AREA)
		p = Progress.new_player(s, cls, 1, s.map.start)
		Combat.arrive_safe(s, p)             # a fresh arrival, as the web game's load does
		if tours:
			Tutorial.start(s, p, _been_through(keeper, cls.id))
	else:
		p = SaveSchema.unpack(s, cls, saved)
		Tutorial.resume(s, p, _been_through(keeper, cls.id))
	keeper.set_setting("class", String(cls.id))
	HeroSet.keep_only([cls.id])               # one class's pictures in memory
	for a in cls.abilities:                   # its pets' pictures ready before the first summon
		if a.kind and a.kind.id == &"pet":
			SpriteSet.get_set("res://assets/%s/%s.json" % [_pet_look(a), _pet_look(a)])
	return p.id


## Has another character on this phone had the wizard's tour (or is from before there was one)? Then he asks first.
static func _been_through(keeper: SaveKeeper, but: StringName) -> bool:
	for c: String in keeper.data.characters:
		var d: Variant = keeper.data.characters[c]
		if c != String(but) and d is Dictionary and str((d.get("tut", {}) as Dictionary).get("s", "")) in ["", "done"]:
			return true
	return false


static func _pet_look(a: AbilityDef) -> String:
	var def: Variant = a.params.get("pet")
	return str(def.get("img", "pet")) if def is Dictionary else "pet"


## Saves you, swaps in the other class and re-wires everything that listens for "me". slice: slice.gd.
static func switch(slice: Node, cls_id: StringName) -> void:
	var s: GameState = slice.state
	var old := s.player(slice.me)
	if old and old.cls.id == cls_id:
		return
	var area := s.map.id
	if old:
		slice.keeper.save_now()
		take_out(s, old)
	var id := load_player(s, slice.keeper, cls_id)
	follow(slice, id)
	if s.map.id != area or old == null:
		slice.show_area()                      # the other character was elsewhere: its area, behind the veil
	else:
		slice.actors.sync(0.0)


## Someone leaves the game: nothing keeps fighting them. Their pets and decoy live on them, so they go too.
static func take_out(s: GameState, p: PlayerModel) -> void:
	s.players.erase(p.id)
	GroundEffects.remove_all(s, p.id)
	for m in s.mobs:
		m.threat.erase(p.id)
		m.pet_threat.erase(p.id)
		if m.state == &"chase" and not Combat.hated(m):
			m.state = &"return"


## Every listener that holds "me" hears who that is now.
static func follow(slice: Node, id: int) -> void:
	var s: GameState = slice.state
	slice.me = id
	slice.keeper.follow(s, id)
	slice.ring.me = id
	slice.friend_ring.me = id
	slice.souls.me = id
	slice.pops.me = id
	slice.perf.me = id
	slice.fx.me = id                       # effects and world life follow you (fx/)
	slice.hud.set_me(id)
	slice.router.me = id
	slice.router.let_go()
	slice.router.send_options()
	slice.sound.set_me(id)
