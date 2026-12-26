class_name ChatWords
extends RefCounted
## What the chat says about everything that happens to you, in the web game's words and colours (its log(...) calls in js/combat.js,
## update.js, world.js, mount.js, ui.js), and the big banners that go with them. A listener. Boss fights and rooms have their own
## table (boss_words.gd), the quest line and the buttons say their
## own (quest_line.gd, bar/).
## To add or change one: an event that always says the same is a line in SAY; the rest is in _heard().
## Kind &"fight" = only in the Chat log window, not at the bottom of the screen.

const SOFT := Color("#99aaaa")
const RED := Color("#ff8a80")
const ALARM := Color("#ffb37a")
const GOLD := Color("#ffd27a")
const COIN := Color("#c9a227")
const GOOD := Color("#7dffa6")
const FROST := Color("#9fd0d0")
const SLEEP := Color("#e0c3ff")
const MAGIC := Color("#c8a0ff")
const POISON := Color("#9be37a")
const PALE := Color("#9fb8e0")
const TAN := Color("#c8b07a")
const BONE := Color("#cfc8b2")
const SOUL := Color("#b0d8ff")
const PINK := Color("#ff9de2")
const GREY := Color("#bdbdbd")
const SHROUD := Color("#8fa384")
const CALL := Color("#b48cff")
const TOWN := Color("#d8c8ff")
const HIT := Color("#e8e2cf")
const PET_HIT := Color("#bdb6a0")

## {Name}/{name} = the monster, {s} = whole seconds, {s1} = with a decimal; the rest are the event's own fields.
const SAY := {
	&"joins": ["{Name} joins the fight!", ALARM],
	&"howls": ["{Name} throws back his head and howls!", ALARM],
	&"shouts": ["{Name} shouts for help!", ALARM],
	&"chants": ["{Name} chants, and its camp fights harder!", SLEEP],
	&"calls_adds": ["{Name} squeals, and rats pour out of the walls!", ALARM],
	&"flees": ["{Name} turns tail and runs, squeaking for help!", ALARM],
	&"grows_wisp": ["{Name} cups a spark between his hands, and it grows...", GOLD],
	&"wisp_born": ["An ash wisp tears free of his hands!", GOLD],
	&"rite_broken": ["The chant round the Ring of Ash breaks off. {Name} turns on you!", Color("#ff8a3c")],
	&"woke": ["{Name} wakes up!", ALARM],
	&"slept": ["{Name} falls asleep ({s}s). Anything that hits it wakes it.", SLEEP],
	&"rooted": ["{Name} is held by roots ({s}s).", TAN],
	&"snared": ["{Name} is slowed ({s}s).", FROST],
	&"feared": ["{Name} flees in terror ({s}s).", MAGIC],
	&"blinded": ["{Name} is blinded ({s}s). Any damage breaks it.", COIN],
	&"marked": ["{Name} is marked. Your hits on it do more.", ALARM],
	&"charmed": ["{Name} is charmed and fights for you ({s}s). When it breaks free, it comes for YOU.", PINK],
	&"last_stand": ["You refuse to fall! Last Stand.", GOLD],
	&"blinked": ["You blink.", Color("#c8e8ff")],
	&"decoy_on": ["A see-through copy of you appears. Nearby enemies attack it instead ({s}s).", MAGIC],
	&"decoy_off": ["Your Phantasm fades.", SOFT],
	&"dodged": ["You dodge {name}'s attack.", SOFT, &"fight"],
	&"warded": ["Your ward blocks {name}'s hit.", Color("#fff3c4"), &"fight"],
	&"place_found": ["Added to your map: {name}.", Color("#9fd8c0")],
	&"soul_back": ["You take back your soul. {xp} experience returns.", SOUL],
	&"exit_closed": ["That way isn't in the Godot build yet.", SOFT],
}
const FRIEND := Color("#9fd8ff")
const FRIENDLY: Array[StringName] = [&"healed", &"hot_on", &"buff_on"]   # what one player can do for another; "by" = who
## Why a tap did nothing. {A} = the ability.
const REFUSED := {
	&"friend_far": ["Your friend is out of range. Move closer.", RED],
	&"friend_hidden": ["You can't see your friend from here.", RED],
	&"friend_gone": ["Your friend can't be reached any more.", RED],
	&"out_of_range": ["Out of range. Move closer.", RED],
	&"no_target": ["No enemy nearby.", SOFT],
	&"no_sight": ["You can't see your target from here.", RED],
	&"cooldown": ["{A} is ready in {wait}s.", SOFT, &"fight"],
	&"not_learned": ["{A} unlocks at level {at}.", SOFT],
	&"stunned": ["You are stunned!", GOLD],
	&"bags_full": ["Your bags are full.", RED],
	&"no_mana": ["Not enough mana for {A}.", RED],
	&"no_health": ["Not enough health for {A}.", RED],
	&"in_aura": ["You can't attack inside Divine Aura.", SOFT],
	&"playing_dead": ["You are playing dead. Move to get up.", SOFT],
	&"target_gone": ["Your target is gone.", SOFT],
	&"no_pet": ["You need a pet out for {A}.", SOFT],
	&"no_song": ["Play a song first.", SOFT],
	&"nothing_near": ["No enemies close enough to {A}.", SOFT],
	&"needs_two": ["{A} needs two or more enemies next to you.", SOFT],
	&"needs_target_near": ["{A} needs your target next to you.", SOFT],
	&"no_way": ["There's no way through to your target.", RED],
	&"not_behind": ["Get behind it to Backstab, or open from Hide.", RED],
	&"hidden": ["You are already hidden.", SOFT],
	&"in_fight": ["You can't hide while something is fighting you. Try Evade first.", SOFT],
	&"no_fight": ["Nothing is fighting you.", SOFT],
	&"immune": ["That won't work on this one.", RED],
	&"too_strong": ["Charm only works on ordinary mobs your level or lower.", RED],
	&"already_charmed": ["It is already charmed.", SOFT],
}
## js/world.js:292, "from>to".
const WAY_IN := {
	"wolfwood>crypt": "You duck into the old tunnel. It slopes down into cold blue light.",
	"graveyard>crypt": "You descend the stairs into the crypt. Cold air and old bone, and somewhere below, candles still burning.",
	"crypt>wolfwood": "You climb out of the tunnel into a hillside of mossy boulders. Firs all around.",
	"crypt>graveyard": "You climb back up into the Sunken Graveyard.",
	"rat_tunnel>crossroads": "You climb out of the dark into the open air.",
	"boar_cave>wolfwood": "You climb out of the boar cave into the dusk under the firs.",
}
const BIG_HIT := 0.2                      # a hit for this share of your health shows at the bottom too

var state: GameState
var hud: Control
var _said := {}                           # what people said that the chat already had
var _mine := -1                           # the monster you just hit or cast at: it doesn't "notice" you
var _mine_at := -1.0
var _held: Array[Callable] = []            # drops of a kill are given out before it is told: they wait for "You have slain"
var _by_name := {}                        # ability name -> AbilityDef, of the class being played


func setup(s: GameState, h: Control) -> void:
	state = s
	hud = h
	s.events.listen(_heard)


func set_me() -> void:
	_said.clear()
	_by_name.clear()


func _say(text: String, color: Color, kind := &"main") -> void:
	hud.say(text, color, kind)


static func _cap(t: String) -> String:
	return t.left(1).to_upper() + t.substr(1)


func _mob(id: int) -> String:
	var m := state.mob(id)
	if m == null:
		var p := state.player(hud.me)
		m = Pets.charmed_mob(p, id) if p else null
	return m.def.display_name if m else "it"


func _pet(p: PlayerModel, id: int) -> String:
	var q := Pets.by_id(p, id)
	return q.name if q else "pet"


## An ability by the name the hit carries.
func _ability(p: PlayerModel, label: String) -> AbilityDef:
	if not _by_name.has(label):
		var got: AbilityDef = null
		for a: AbilityDef in p.abilities.values():
			if a.display_name == label:
				got = a
		_by_name[label] = got
	return _by_name[label]


func _heard(kind: StringName, d: Dictionary) -> void:
	if d.get("player", hud.me) != hud.me and kind != &"summoned":
		if kind in FRIENDLY and d.get("by", -1) == hud.me:
			_for_friend(kind, d)
		return
	if kind in FRIENDLY and d.get("by", hud.me) != hud.me:
		_from_friend(kind, d)
		return
	var p := state.player(hud.me)
	if p == null:
		return
	match kind:
		&"hit", &"miss", &"hurt", &"healed", &"pet_healed", &"spell_hurt", &"taunted", &"brawl":
			_fight(kind, d, p)
		&"cast":
			_note(d.target)
		&"trick":                                  # a pink you wear
			if d.what == &"mend":
				_say("Your %s mends you for %d." % [d.item, d.amount], PINK, &"fight")
			elif d.what == &"harden":
				_say("Your %s hardens: you take less damage for a moment." % d.item, PINK, &"fight")
		&"notice":
			if d.mob != _mine or state.time != _mine_at:
				_say("%s notices %s!" % [_cap(_mob(d.mob)), "you" if d.pet < 0 else "your " + _pet(p, d.pet)], ALARM)
		&"stunned":
			if d.has("pet"):
				_say("Your %s slams %s with a stone fist!" % [_pet(p, d.pet), _mob(d.mob)], BONE)
			else:
				_say("%s is stunned (%.1fs)." % [_cap(_mob(d.mob)), d.secs], PALE)
		&"slowed":
			if d.has("mob") and not d.has("player"):
				_say("%s grows drowsy: it attacks slower for %ds." % [_cap(_mob(d.mob)), roundi(d.secs)], FROST)
		&"dot_on":
			var a := p.ability(d.dot)
			_say("%s is afflicted by %s (%ds)." % [_cap(_mob(d.mob)), a.display_name if a else "poison", roundi(d.secs)], POISON)
		&"glances":
			if d.first:
				_say("Your hit glances off %s's shell. Damage over time gets through." % _mob(d.mob), Color("#c8b89a"))
		&"rises":
			if not d.has("by"):                      # the Prior's dead: boss_words.gd
				_rises(d)
		&"mob_healed":
			_say("%s heals %s for %d." % [_cap(_mob(d.by)), "itself" if d.by == d.mob else _mob(d.mob), d.amount], POISON)
		&"mob_bolt":
			if d.missed != &"":
				_say(("The %s falls short. You were out of range." if d.missed == &"range" else "The %s breaks on the wall.") % String(d.name).to_lower(), PALE)
		&"buff_on", &"buff_off", &"hot_on", &"song_on", &"song_off", &"feign_on", &"feign_off", &"interrupted", &"paid_health":
			_yours(kind, d, p)
		&"pet_summoned", &"pet_died", &"pet_gone", &"charm_broke", &"detonated":
			_pets(kind, d, p)
		&"cast_failed":
			_refused(d, p)
		&"friend_picked":
			if d.friend < 0:
				_say("Your heals go to you again.", FRIEND)
			else:
				_say("Your heals go to %s. Tap them again to heal yourself." % _who(d.friend), FRIEND)
		&"friend_refused":
			_say({&"away": "They are not in this area.", &"down": "%s is down." % _cap(_who(d.friend))}.get(d.why, "You have no heal to give a friend yet."), SOFT)
		&"mob_killed":
			_say("You have slain %s!" % state.monster_def(d.type).display_name, GOLD)
			if int(d.xp) > 0:
				_say("You gain experience!", COIN)
			if int(d.coin) > 0:
				_say("You receive %d copper." % d.coin, COIN, &"loot")
			_let_go()
		&"level_up":
			_level(d, p)
		&"died":
			_say("You have been slain by %s!" % d.by_name if d.by_name != "" else "You have died.", UiTheme.DEATH)
			if int(d.soul_xp) > 0:
				_say("Your soul stays where you fell, holding %d experience. Walk back and touch it to get it back." % d.soul_xp, SOUL)
				if int(d.souls) > 1:
					_say("You have %d souls waiting. Each one keeps its own experience." % d.souls, SOUL)
		&"respawned":
			_say({"crossroads": "You wake on the road by Town 1.", "rat_tunnel": "You wake under the sinkhole.", "graveyard": "You wake by the graveyard gate.",
				"crypt": "You wake at the foot of the crypt stairs."}.get(state.map.id, "You wake in the %s." % state.map.display_name), SOFT)
		&"area_changed":
			if d.chased:
				_say("You slip away. What was chasing you loses your trail.", SOFT)
			_say(WAY_IN.get("%s>%s" % [d.from, d.area], state.map.enter_text), state.map.text_color)
		&"talk_line":                                # every line once, however often they say it
			var line: String = d.text if d.act else "%s says, \"%s\"" % [d.name, d.text]
			if not _said.has(line):
				_said[line] = true
				_say(line, TOWN)
		&"loot":
			_hold(_loot.bind(d, p))
		&"left_behind":
			_hold(_say.bind("You leave the %s." % UiTheme.item_name(d.id), Color("#8d8a83"), &"loot"))
		&"dusted":
			_hold(_town.bind(kind, d))
		&"summoned":                                 # everyone here sees him come; whoever laid the key reads that first
			if d.player == hud.me:
				_say(SummonPanel.act_line(d), Color("#e8c060"))
			_say("%s appears!" % state.monster_def(d.type).display_name, RED)
		&"summon_spot":
			_say(SummonPanel.spot_line(state, d), Color("#c8b89a"))
		&"summon_refused":
			if d.why == &"up":
				_say("%s is already here." % state.monster_def(d.type).display_name, SOFT)
		&"service", &"service_refused", &"worn_changed":
			_town(kind, d)
		&"mounted", &"dismounted", &"mount_refused", &"horse_refused", &"horse_changed":
			_horse(kind, d, p)
		_:
			if SAY.has(kind):
				_table(SAY[kind], d)


# ---------- Friends (friends.gd) ----------

## Their name, or "the Cleric" while they have none.
func _who(pid: int) -> String:
	var q := state.player(pid)
	return "your friend" if q == null else q.char_name if q.char_name != "" else "the " + q.cls.display_name


## A slow heal, a song or holy ground trickles in: that only floats.
func _whole_heal(pid: int, label: String) -> bool:
	var q := state.player(pid)
	return q != null and q.abilities.values().any(func(a: AbilityDef) -> bool: return a.display_name == label and a.kind.id == &"heal")


func _for_friend(kind: StringName, d: Dictionary) -> void:
	var who := _who(d.player)
	match kind:
		&"healed":
			if _whole_heal(hud.me, d.label):
				_say("%s%s heals %s for %d." % [d.label, " crits and" if d.crit else "", who, d.amount], GOOD, &"fight")
		&"hot_on", &"buff_on":
			_say("%s is on %s%s." % [d.name, who, "" if d.secs >= 9999.0 else " (%ds)" % roundi(d.secs)], GOOD if kind == &"hot_on" else TAN)


func _from_friend(kind: StringName, d: Dictionary) -> void:
	var who := _who(d.by)
	match kind:
		&"healed":
			if _whole_heal(d.by, d.label):
				_say("%s's %s heals you for %d." % [_cap(who), d.label, d.amount], GOOD, &"fight")
		&"hot_on", &"buff_on":
			_say("%s's %s is on you%s." % [_cap(who), d.name, "" if d.secs >= 9999.0 else " (%ds)" % roundi(d.secs)], GOOD if kind == &"hot_on" else TAN)


func _table(row: Array, d: Dictionary) -> void:
	var w := d.duplicate()
	if d.has("mob"):
		w.name = _mob(d.mob)
		w.Name = _cap(w.name)
	w.s = roundi(float(d.get("secs", 0.0)))
	_say(String(row[0]).format(w), row[1], row[2] if row.size() > 2 else &"main")


# ---------- The fight's own lines: one short text each, only for the Chat log ----------

func _note(mob: int) -> void:
	_mine = mob
	_mine_at = state.time


func _fight(kind: StringName, d: Dictionary, p: PlayerModel) -> void:
	match kind:
		&"hit":
			_note(d.mob)
			var who := _pet(p, d.pet) if d.pet >= 0 and d.kind == &"direct" else String(d.label)
			if d.crit:
				_say("Your %s CRITS %s for %d!" % [who, _mob(d.mob), d.dmg], GOLD, &"fight")
			else:
				_say("Your %s hits %s for %d." % [who, _mob(d.mob), d.dmg], PET_HIT if d.pet >= 0 else HIT, &"fight")
		&"miss":
			_note(d.mob)
			var a := _ability(p, d.label)
			if a and not a.melee:
				_say("%s resists your %s!" % [_cap(_mob(d.mob)), d.label], MAGIC)
			else:
				_say("You miss %s with %s." % [_mob(d.mob), d.label], SOFT, &"fight")
		&"hurt":
			var big: bool = d.dmg >= p.max_hp() * BIG_HIT
			var what := String(d.get("what", ""))
			var name := _cap(_mob(d.mob))
			if d.has("spell"):
				_say("%s's %s hits YOU for %d." % [name, String(d.spell).to_lower(), d.dmg], RED, &"main" if big else &"fight")
			elif what != "":
				_say("%s's %s slams into YOU for %d!" % [name, what, d.dmg], RED)
			else:
				_say("%s hits YOU for %d." % [name, d.dmg], RED, &"main" if big else &"fight")
		&"spell_hurt":                               # a boss's; the big ones are in boss_words.gd
			if d.dmg < p.max_hp() * BIG_HIT and d.label != "Bone Throw":
				_say("%s's %s hits YOU for %d." % [_cap(_mob(d.mob)), String(d.label).to_lower(), d.dmg], RED, &"fight")
		&"healed":                                   # your heals; what trickles in (songs, taps, renews) only floats
			var a := _ability(p, d.get("label", ""))
			if a and a.kind.id == &"heal":
				_say("%s%s heals you for %d." % [d.label, " crits and" if d.crit else "", d.amount], GOOD, &"fight")
		&"pet_healed":
			var a := _ability(p, d.label)
			if a and a.kind.id == &"petheal":
				_say("%s heals your %s for %d." % [d.label, _pet(p, d.pet), d.amount], GOOD, &"fight")
		&"taunted":
			if d.has("pet"):
				_say("Your %s taunts %s." % [_pet(p, d.pet), _mob(d.mob)], BONE, &"fight")
			else:
				_say("%s turns its attention to YOU." % _cap(_mob(d.mob)), ALARM)
		&"brawl":
			_say("%s hits %s for %d." % [_cap(_mob(d.by)), _mob(d.mob), d.dmg], Color("#b8c4d4"), &"fight")


func _rises(d: Dictionary) -> void:
	var m := state.mob(d.mob)
	if m == null:
		return
	var n := m.def.display_name
	if m.def.death == &"bones":
		_say("The bones rattle and fly together: %s pulls itself back up!" % n, Color("#9fd8c0"))
	elif d.get("how") == &"rise_wet":
		_say("The water churns, and %s claws its way up out of it!" % n, Color("#9fd8c0"))
	else:
		_say(_cap(n) + (" climbs out of the open grave!" if d.get("how") == &"rise_grave" else " claws its way up out of the floor!"), Color("#9fd8c0"))


# ---------- You: buffs, songs, playing dead ----------

func _yours(kind: StringName, d: Dictionary, p: PlayerModel) -> void:
	match kind:
		&"buff_on":
			if d.buff == &"hide":
				_say("You melt into the shadows. Mobs won't notice you; attacking or getting hit ends it.", GREY)
				return
			for a: AbilityDef in p.abilities.values():
				if a.buff == d.buff:
					var secs := "" if d.secs >= 9999.0 else " (%ds)" % roundi(d.secs)
					if d.has("pet"):
						_say("Your %s surges with %s%s." % [_pet(p, d.pet), a.display_name, secs], a.color)
					else:
						_say("You take %s." % a.display_name if a.toggle else "%s is on you%s." % [a.display_name, secs], TAN)
					return
		&"buff_off":
			if d.buff == &"stance":
				_say("You drop into Battle Stance.", TAN)
			elif d.buff == &"mshield":
				_say("Your Mana Shield collapses.", ALARM)
			elif d.buff == p.soak.get("buff"):
				_say("Your %s shatters." % p.soak.name, ALARM)
		&"hot_on":
			var a := p.ability(d.hot)
			if a:
				_say("%s is on you (%ds)." % [a.display_name, roundi(d.secs)], GOOD)
		&"song_on", &"song_off":
			var a := p.ability(d.ability)
			if a:
				_say("You %s playing %s." % ["start" if kind == &"song_on" else "stop", a.display_name], a.color if kind == &"song_on" else SOFT)
		&"feign_on":
			if d.shroud:
				_say("You sink into a Grave Shroud. Your foes turn on your %s." % (p.pets[0].name if not p.pets.is_empty() else "pet"), SHROUD)
			elif d.keep >= 0:
				_say("You drop to the ground. Everything but %s loses interest and walks home." % _mob(d.keep), GREY)
			else:
				_say("You fall to the ground, feigning death.%s" % (" Your foes lose interest in you." if d.fooled > 0 else ""), GREY)
		&"feign_off":
			if not p.dead:
				_say("You get back up.", SOFT)
		&"interrupted":
			_say("Your spell is interrupted.%s" % (" Stand still to cast." if d.get("why") == "moved" else ""), ALARM)
		&"paid_health":
			var a := p.ability(d.ability)
			_say("%s costs you %d health." % [a.display_name if a else "It", d.amount], Color("#c87a80"))


func _pets(kind: StringName, d: Dictionary, p: PlayerModel) -> void:
	match kind:
		&"pet_summoned":
			_say(d.say if d.say != "" else "A sword lifts into the air and floats beside you." if d.look == &"blade"
				else "A %s claws its way out of the ground to serve you." % d.name, CALL)
		&"pet_died":
			_say("Your %s is destroyed." % d.name, ALARM)
		&"pet_gone":
			match d.why:
				&"replaced":
					_say("Your %s returns to where it came from." % d.name, SOFT)
				&"faded":
					_say("Your %s falls to the ground." % d.name, SOFT)
				&"exploded":
					pass
				_:
					_say("Your %s is gone." % d.name, SOFT)
		&"detonated":
			_say("Your pet explodes!", Color("#ff9a4a"))
		&"charm_broke":
			var n := _cap(_mob(d.mob))
			if d.asleep:
				_say("%s slips out of your charm and falls asleep." % n, SLEEP)
			elif d.angry:
				_say("%s breaks free of your charm and turns on YOU!" % n, UiTheme.DEATH)
			else:
				_say("You let your charm on %s go." % _mob(d.mob), PINK)


func _refused(d: Dictionary, p: PlayerModel) -> void:
	if not REFUSED.has(d.why):
		return
	var a := p.ability(d.ability)
	var row: Array = REFUSED[d.why]
	var w := {"A": a.display_name if a else "That", "at": a.level if a else 1, "wait": ceili(p.cds.get(d.ability, 0.0))}
	_say(String(row[0]).format(w), row[1], row[2] if row.size() > 2 else &"main")


func _level(d: Dictionary, p: PlayerModel) -> void:
	_by_name.clear()                                 # a skill choice may have renamed one
	_say("You have reached level %d!" % d.lv, GOLD)
	for id: StringName in d.learned:
		var a := p.ability(id)
		if a:
			_say("You have learned %s! %s" % [a.display_name, "It is on your spell bar." if p.loadout.has(id) else "Your bar is full: it waits in Menu, Spells."], GOOD)
	for f in p.cls.forks:
		if f.level == d.lv:
			_say("A new skill choice is waiting: open the Menu.", GOLD)


# ---------- Things ----------

func _hold(line: Callable) -> void:
	if _held.is_empty():
		_let_go.call_deferred()              # no kill followed: said at the end of this frame
	_held.append(line)


func _let_go() -> void:
	var lines := _held
	_held = []
	for l in lines:
		l.call()


func _loot(d: Dictionary, p: PlayerModel) -> void:
	var it := UiTheme.item(d.id)
	var rar: StringName = it.rarity if it else &"common"
	if d.full:
		_say("Your bags are full. The %s waits for a free square (%d waiting)." % [UiTheme.item_name(d.id), p.over.size()], RED)
	else:
		_say("You loot: %s%s" % [UiTheme.item_name(d.id), "" if rar == &"junk" else " (%s)" % rar], UiTheme.rarity_color(rar), &"loot")


## The words are TownWords' (the windows show some of them too).
func _town(kind: StringName, d: Dictionary) -> void:
	var orb := UiTheme.rarity_color(&"orb")
	var col := SOFT
	var sort := &"main"
	match kind:
		&"service":
			match d.act:
				&"sell", &"sell_junk", &"buy_orb":
					col = COIN
					sort = &"loot"
				&"break_down", &"smelt", &"smelt_all":
					col = orb
					sort = &"loot"
				&"enchant", &"move_enchant", &"auto_dust":
					col = orb
				&"star", &"unstar":
					col = GOLD
		&"service_refused":
			col = SOFT if d.why in [&"not_gear", &"safe", &"nothing", &"far"] else RED
		&"dusted":
			col = orb
			sort = &"loot"
		&"worn_changed":
			var it := UiTheme.item(d.id) if d.get("how") == &"wear" else null
			col = UiTheme.rarity_color(it.rarity) if it else SOFT
	_say(TownWords.line(kind, d), col, sort)
	var b := TownWords.banner(kind, d)
	if not b.is_empty():
		hud.banner.show_words(b[0], b[1], b[2])


func _horse(kind: StringName, d: Dictionary, p: PlayerModel) -> void:
	var col := SOFT
	if kind == &"mounted":
		col = Color("#d8c08a")
	elif kind == &"dismounted" and d.why == &"hit":
		col = ALARM
	elif kind == &"horse_refused":
		col = RED
	elif kind == &"horse_changed":
		col = COIN
	_say(StableWindow.words(kind, d, p), col, &"fight" if kind == &"dismounted" and d.why == &"hit" else &"main")
	var b := StableWindow.banner(kind, d)
	if not b.is_empty():
		hud.banner.show_words(b[0], b[1], b[2])
