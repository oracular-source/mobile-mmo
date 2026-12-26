class_name SoundBoard
extends Node
## The game's sound: a listener on GameState.events, like the HUD. It reads the state and never changes it; the rules don't
## know it exists. Which event makes which sound, and when, follows the web game (js/audio.js sfxHit, sfxMob, sfxHurt, sfxLoot).
##
##   var sound := SoundBoard.new();  add_child(sound)
##   sound.setup(state, me, actors.view)          # view.call(actor_id) -> ActorView or null
##   sound.listener_at(state.player(me).pos())    # once a frame
##   sound.set_level("Music", 0.5)                # a slider: Master, Music, You, Monsters, Ambience, Talk
##
## Silent on purpose, as in the web game: death, respawn, souls, sitting, healing, taunt, stance, misses, footsteps, taps.

const LOOT := {&"purple": ["chime_pink", 7], &"named": ["chime_pink", 6], &"rare": ["chime_blue", 5], &"orb": ["loot_orb", 4], &"key": ["loot_key", 3]}
const BLUNT: Array[StringName] = [&"staff", &"scepter", &"crook", &"mace"]
const SMEAR := 0.05                  # a bite lands this long after its swing starts, if its pictures don't say

var state: GameState
var me := -1
var view: Callable
var voices := SoundVoices.new()
var music := SoundMusic.new()
var ambience := SoundAmbience.new()
var bosses := SoundBosses.new()      # the boss fights' own sounds and music
var talk := SoundTalk.new()          # the townsfolk's mumble
var web := WebAudio.new()
var _levels := {}
var _weapon := "blade"
var _cast: StringName                # the ability behind your next hits
var _later: Array[Later] = []
var _loot_at := -9.0
var _loot_rank := -1


## Something to play in a moment: a bite when its picture lands, loot after the death cry.
class Later:
	extends RefCounted
	var at := -1.0
	var kind: StringName
	var id := ""
	var mob := -1
	var type: StringName
	var x := 0.0
	var y := 0.0
	var pitch := 1.0


func setup(s: GameState, player_id: int, view_of: Callable) -> void:
	state = s
	me = player_id
	view = view_of
	web.setup()                      # first: it must see the first audio bus being made
	add_child(voices)
	voices.setup()
	web.poke()
	add_child(music)
	music.setup(voices.board)
	ambience.setup(s, voices)
	bosses.setup(self)
	talk.setup(voices)
	for bus: String in voices.board.levels:
		_levels[bus] = float(voices.board.levels[bus])
	for i in 16:
		_later.append(Later.new())
	voices.want(["hit_blade", "crit_blade", "hit_fist", "crit_fist", "hurt", "nope", "level_up", "splash_in"])
	_weapon = _weapon_kind()
	s.events.listen(_on_event)
	if s.map:
		_enter(s.map.id)


## Another character is you now (class switch): your hits sound like its weapon.
func set_me(id: int) -> void:
	me = id
	_weapon = _weapon_kind()


func listener_at(map_pos: Vector2) -> void:
	voices.ear = map_pos


## A volume slider, 0 to 1. Each starts where the web game's does (Master, You, Monsters 0.7; Music, Ambience 0.8), and that
## is the mix the sounds were recorded at: 1 is a bit louder, 0 silent.
func set_level(bus: String, v: float) -> void:
	_levels[bus] = clampf(v, 0.0, 1.0)
	var i := AudioServer.get_bus_index(bus)
	AudioServer.set_bus_volume_linear(i, _levels[bus] / float(voices.board.levels[bus]))
	AudioServer.set_bus_mute(i, _levels[bus] <= 0.0)


func level(bus: String) -> float:
	return _levels.get(bus, 0.0)


func _process(delta: float) -> void:
	voices.awake = state != null and web.awake
	if not voices.awake:
		return
	bosses.tick()
	talk.tick()
	music.fight(bosses.song())
	music.tick(delta)
	for l in _later:
		if l.at >= 0.0 and voices.now >= l.at:
			l.at = -1.0
			if l.kind == &"bite":
				_bite(l)
			elif l.kind == &"place":
				voices.at(l.id, l.x, l.y, 1.0, l.pitch)
			else:
				voices.at_you(l.id)
	var vp := get_viewport()
	ambience.tick(me, vp.get_visible_rect().size / maxf(0.01, vp.canvas_transform.x.x))


func _enter(area: String) -> void:
	voices.map = state.map
	var a: Dictionary = voices.board.areas.get(area, {})
	var ids: Array = []
	for type: String in a.get("mobs", []):
		for w: String in ["notice", "attack", "die"]:
			if voices.board.voices.get(type, {}).has(w):
				ids.append(voices.board.voices[type][w].s)
		if type == "gnaw":
			ids.append("gnaw_squeal")
	for s: Dictionary in a.get("spots", []):
		ids.append(s.s)
	ids.append_array(a.get("heard", []))
	if a.has("steps"):
		ids.append(a.steps.s)
	for n in state.folk:
		for e: Dictionary in voices.board.folk.get(String(n.kind), {}).get("at", []):
			ids.append(e.s)
	ids.append_array(["chime_blue", "chime_pink", "loot_orb", "loot_key", "loot_dust"])
	if state.folk.size() > 0:
		ids.append("coins")
	ids.append_array(SoundBosses.READY.get(area, []))
	voices.want(ids)
	ambience.enter(area)
	bosses.enter()
	talk.enter(state)
	music.enter(area, bosses.songs_of(a.get("mobs", [])))
	for l in _later:
		l.at = -1.0


func _on_event(kind: StringName, d: Dictionary) -> void:
	if kind == &"area_changed":
		if d.player == me:
			_enter(d.area)
		return
	if kind == &"worn_changed":
		_weapon = _weapon_kind()
		return
	if not web.awake:                # nobody can hear it yet
		return
	bosses.heard(kind, d)
	if d.get("player", -1) == me:
		talk.heard(kind, d)
	match kind:
		&"cast":
			if d.player == me:
				_cast = d.ability
		&"hit":
			if d.player == me and d.kind == &"direct":
				voices.at_you(("crit_" if d.crit else "hit_") + ("fist" if _cast == &"throw" else _weapon))
		&"hurt":
			if d.player == me and d.dmg > 0:
				_bite_later(d.mob)
		&"notice":
			if d.player == me:
				_say(state.mob(d.mob), "notice")
		&"mob_killed":
			if not SoundBosses.no_cry(d.type) and not d.has("shared"):   # shared: a friend's pay for the same kill
				_say(state.mob(d.mob), "die")
			if d.player == me:
				_loot(d)
		&"calls_adds":
			var m := state.mob(d.mob)
			if m and m.type == &"gnaw":
				voices.at("gnaw_squeal", m.x, m.y)
		&"chest_opened", &"final_chest_opened":
			if d.player == me:
				_chime(d.items, 0.0, kind == &"final_chest_opened")
		&"service":
			if d.player == me:
				_service(d)
		&"service_refused":
			if d.player == me and d.why == &"bags_full":
				voices.at_you("nope")
		&"loot":
			if d.player == me and d.full:
				voices.at_you("nope")
		&"cast_failed":
			if d.player == me and d.why in [&"cooldown", &"mana", &"no_mana", &"bags_full"]:
				voices.at_you("nope")
		&"orb_given", &"stone_calls":        # the wizard's orb in your hands, the stone calling at level 10
			if d.player == me:
				voices.at_you("loot_orb")
		&"tut_gift":
			if d.player == me and d.what in [&"stone", &"ring", &"orbs"]:
				_chime([&"orb1"], 0.0)
		&"level_up":
			if d.player == me:
				voices.at_you("level_up")


## A monster's voice; types without one stay silent.
func _say(m: MobModel, what: String) -> void:
	if m:
		_voice(m.type, what, m.x, m.y)


func _voice(type: StringName, what: String, x: float, y: float) -> bool:
	var v: Dictionary = voices.board.voices.get(String(type), {})
	if not v.has(what):
		return false
	voices.at(v[what].s, x, y, v[what].get("v", 1.0), v[what].get("p", 1.0))
	return true


## The hit on you is heard when its bite picture lands, a beat after the swing starts.
func _bite_later(mob: int) -> void:
	var m := state.mob(mob)
	var v: Node = view.call(mob) if view.is_valid() else null
	var pics: Variant = v.get("pics") if v else null
	var wait: float = pics.bite_t.get("smear", SMEAR) if pics else SMEAR
	_book(wait, &"bite", "", m)


## Its own attack sound with the shared thud under it, quieter; the plain thud if it has none.
func _bite(l: Later) -> void:
	var m := state.mob(l.mob)
	if m:
		l.x = m.x
		l.y = m.y
	var own := _voice(l.type, "attack", l.x, l.y)
	voices.at_you("hurt", float(voices.board.hurt_under) if own else 1.0)


## Shops: coins change hands, an orb is made, the smith strikes (his anvil once it is recorded) and the dust falls.
func _service(d: Dictionary) -> void:
	match d.act:
		&"sell", &"sell_junk", &"buy_orb":
			if d.copper > 0:
				voices.at_you("coins")
		&"make_orb":
			voices.at_you("loot_orb")
		&"smelt", &"smelt_all":
			if voices.board.sounds.has("amb_tw_anvil"):
				voices.at_you("amb_tw_anvil")
			voices.at_you("loot_dust")


## Only drops that matter chime, best one only, once the death cry is over; soon after one, only a better drop does.
func _loot(d: Dictionary) -> void:
	var t: Dictionary = voices.board.loot
	var wait: float = t.wait
	var v: Dictionary = voices.board.voices.get(String(d.type), {})
	if v.has("die") and not SoundBosses.no_cry(d.type):
		wait = maxf(wait, voices.ring_of(v.die.s) / float(v.die.get("p", 1.0)) + float(t.beat))
	_chime(d.get("items", []), maxf(wait, bosses.loot_after(d)))


## What the stone breaks as you pick it up is heard as dust (kept: a reward it never breaks).
func _chime(items: Array, wait: float, kept := false) -> void:
	var p := state.player(me)
	var best := ""
	var rank := 0
	for id: StringName in items:
		var it := Bags.item(id)
		var l: Array = LOOT.get(it.rarity, []) if it else []
		if it and p and not kept and Services.auto_breaks(p, id):
			l = ["loot_dust", {&"rare": 5, &"uncommon": 2}.get(it.rarity, 1)]
		if not l.is_empty() and l[1] > rank:
			best = l[0]
			rank = l[1]
	var t: Dictionary = voices.board.loot
	if best == "" or (voices.now - _loot_at < float(t.cd) and rank <= _loot_rank):
		return
	_loot_at = voices.now
	_loot_rank = rank
	_book(wait, &"loot", best, null)


## A sound somewhere on the map in a moment (sound_bosses.gd).
func later(wait: float, id: String, at: Vector2, pitch := 1.0) -> void:
	var l := _book(wait, &"place", id, null)
	if l:
		l.x = at.x
		l.y = at.y
		l.pitch = pitch


func _book(wait: float, kind: StringName, id: String, m: MobModel) -> Later:
	for l in _later:
		if l.at < 0.0:
			l.at = voices.now + wait
			l.kind = kind
			l.id = id
			if m:
				l.mob = m.id
				l.type = m.type
				l.x = m.x
				l.y = m.y
			return l
	return null


## What you hit with (js/audio.js sfxWeaponKind): bare hands punch, staffs and maces thud, the rest cut.
func _weapon_kind() -> String:
	var p := state.player(me)
	var w: Dictionary = p.worn.get(&"weapon", {}) if p else {}
	var it := Bags.item(w.id) if w.has("id") else null
	if it == null:
		return "fist"
	return "blunt" if it.weapon_type in BLUNT else "blade"
