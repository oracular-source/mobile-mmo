class_name BossWords
extends RefCounted
## Everything the game says about a boss fight or a dungeon's rooms: the log line, the word over a head, the big line, the
## shake. A listener with one table; the words are the web game's (js/world.js, boarboss.js, malrec*.js, priorlights.js).
## To add or change one: a line in SAY. An event that says different things picks its line in _which().

const PALE := Color("#9fb8e0")
const WATER := Color("#9fd8c0")
const GOLD := Color("#ffd27a")
const STONE := Color("#f0c890")
const ORANGE := Color("#ffb37a")
const FIRE := Color("#ffb060")
const PURPLE := Color("#c8a0ff")
const BONE := Color("#e8dcc0")
const HURT := Color("#ff8a80")
const GOOD := Color("#7dffa6")
const COIN := Color("#c9a227")
const SOFT := Color("#99aaaa")
const BIG := 30                       # word sizes (pops.gd)
const SMALL := 20
const HEALED := 24

## log: a line in the chat, col: its colour (then: a second one, then_col). pop: [word, colour, size], over: whose head ("mob", "you", or "spot" = the event's x, y).
## title: the panel near the top (banner.gd; the rooms' own titles are in fx/bosses/rooms/room_words.gd). shake: [game px, seconds].
## {Name}/{name} = the monster, the rest are the event's own fields (and what _fill adds).
const SAY := {
	# any boss's cast
	"boss_cast:Bone Throw": {"log": "{Name} raises a bone to throw! Stun or fear him, or get out of range.", "col": PURPLE},
	"boss_cast:Grasp of the Deep": {"log": "The water ripples all round you! Find still water.", "col": WATER},
	"boss_cast:Toll": {"log": "{Name} heaves the clapper overhead! Get back!", "col": GOLD},
	"boss_cast:bolt": {"log": "{Name} begins casting {cast}! Stun or fear it, or get out of range.", "col": FIRE},
	"boss_cast:heal": {"log": "{Name} begins casting {cast} on {who}! Stun or fear it to stop the heal.", "col": GOLD},
	"boss_interrupted": {"log": "{Name}'s spell is interrupted!", "col": PALE, "pop": ["Interrupted!", PALE, SMALL]},
	"boss_healed": {"log": "{By} heals {name} for {amount}.", "col": GOLD, "pop": ["+{amount}", GOLD, HEALED]},
	"spell_hurt:big": {"log": "{Name}'s {spell} hits YOU for {dmg}.", "col": HURT},
	"spell_hurt:Bone Throw": {"log": "{Name} hurls a bone at YOU for {dmg}.", "col": PURPLE},
	# the Skeleton King
	"bone_land:miss": {"log": "The bone falls short. You were out of range.", "col": PALE, "pop": ["MISS", PURPLE, SMALL], "over": "you"},
	"bone_land:dodge": {"log": "You knock the bone aside.", "col": PALE, "pop": ["DODGE", Color("#cfd6e0"), SMALL], "over": "you"},
	"king_grips": {"log": "{Name} grips his own skull...", "col": PURPLE, "pop": ["{Name} grips his skull!", PURPLE, SMALL]},
	"king_head_off": {"log": "{Name} tears off his head, and bats pour out of his neck!", "col": ORANGE},
	# the Boar Boss
	"boar_locked": {"log": "{Name} paws the ground and lowers his tusks. Get out of his path!", "col": ORANGE},
	"boar_phase:open": {"log": "{Name} skids to a stop, winded. Hit him now!", "col": GOOD},
	"boar_charge_hit": {"pop": ["CHARGE!", ORANGE, BIG], "shake": [3, 0.3]},
	"boar_crash": {"log": "{Name} smashes headlong into the rock and staggers, stunned!", "col": GOLD, "pop": ["STUNNED", GOLD, BIG], "shake": [4, 0.35]},
	"boar_charge_broken": {"pop": ["charge broken", Color("#c8b89a"), SMALL]},
	# the Drowned Prior
	"grasp_lands:caught": {"log": "Pale hands rise out of the water and drag at your legs!", "col": WATER, "pop": ["SLOWED", WATER, BIG], "over": "you"},
	"grasp_lands:missed": {"log": "Pale hands rise all round you and close on nothing.", "col": PALE},
	"bat_drops": {"log": "{Name} drops off the wall!", "col": ORANGE},
	"rises:prior": {"log": "The water churns, and one of the drowned dead claws its way up!", "col": WATER},
	"boss_vanished:prior": {"log": "{Name} lets out a drowned wail and sinks into the black water. He is not gone.", "col": WATER, "shake": [2, 0.3]},
	# the Bellringer
	"toll_rings": {"shake": [3, 0.45]},
	"player_stunned": {"log": "The toll rings through your skull! You are stunned ({secs1} s).", "col": GOLD, "pop": ["STUNNED", GOLD, BIG], "over": "you"},
	"toll_meets:slow": {"log": "The toll's shockwave rolls over you and your legs go heavy.", "col": BONE, "pop": ["SLOWED", BONE, BIG], "over": "you"},
	"toll_meets:cover": {"log": "You duck behind the {cover} and the toll breaks on it.", "col": GOOD},
	"toll_meets:slipped": {"log": "You slip past the toll's shockwave.", "col": PALE},
	"toll_meets:far": {"log": "The toll rolls past. You were far enough away.", "col": PALE},
	"boss_vanished:bellringer": {"log": "{Name} howls, swings the clapper wide, and melts into the dark. You haven't seen the last of him.", "col": GOLD, "shake": [2, 0.3]},
	# Brother Iris
	"iris_wakes": {"log": "The threads above Brother Iris draw taut, and haul the empty robe up off the floor.", "col": GOLD},
	"iris_risen": {"log": "Brother Iris hangs before you, his eye burning.", "col": ORANGE},
	"iris_ring": {"log": "Brother Iris draws his fires in, then flings them out across the room. Walk between them!", "col": FIRE, "pop": ["Ring of Fire!", FIRE, BIG]},
	"iris_fires_falter": {"pop": ["his fires falter", Color("#cfc8b2"), SMALL]},
	"iris_opens": {"log": "Cloth tears. A second pair of arms claws its way out of Brother Iris's robe!", "col": Color("#ff8a5a"), "shake": [3, 0.6]},
	"iris_arms_out": {"shake": [3, 0.3]},
	"iris_candle_heal": {"log": "A candle gutters out, and its light runs into Brother Iris. He heals for {amount}.", "col": GOLD, "pop": ["+{amount}", GOLD, HEALED]},
	"iris_wake": {"log": "Brother Iris lifts his empty sleeves, and a candle flares! A wisp of flame drifts toward him. Stop it before it reaches him.", "col": GOLD},
	"wisp_heals": {"log": "A candle wisp melts into {lord}, and he heals for {amount}.", "col": GOLD, "pop": ["+{amount}", GOLD, HEALED], "over": "lord"},
	"bolt_missed:range": {"log": "The ash bolt falls short. You were out of range.", "col": PALE, "pop": ["MISS", FIRE, SMALL], "over": "you"},
	"bolt_missed:wall": {"log": "The ash bolt breaks on the wall.", "col": PALE, "pop": ["MISS", FIRE, SMALL], "over": "you"},
	"bolt_missed:dodged": {"log": "You dodge the ash bolt.", "col": PALE, "pop": ["DODGE", Color("#cfd6e0"), SMALL], "over": "you"},
	# the finale
	"finale_starts": {"log": "Brother Iris falls, and the bell tolls by itself. Out of the dark and the water they come back for him: the Bellringer and the Drowned Prior!", "col": Color("#d8e0ff"), "then_col": WATER,
		"then": "Black water pours in under the door!", "title": "They return", "shake": [3, 0.5]},
	"finale_drains": {"log": "With the Prior gone, the black water swirls away down the drains.", "col": WATER},
	"finale_won:wet": {"log": "The two of them break apart into water and ash, and the monastery falls quiet at last. The black water stays.", "col": GOLD},
	"finale_won:dry": {"log": "The two of them break apart into water and ash, and the monastery falls quiet at last.", "col": GOLD},
	"dungeon_cleared": {"log": "A chest appears where Brother Iris fell.", "col": GOLD, "then_col": GOLD, "then": "The floor behind the altar cracks and grinds apart. Stone steps climb up out of it toward daylight.",
		"pop": ["{area} cleared!", GOLD, BIG], "over": "you", "shake": [2, 2.9]},
	"final_chest_opened": {"log": "You open the chest: {coin} copper.", "col": COIN},
	# the rooms
	"lock_shut": {"log": "A portcullis slams down behind you! Water wells up through the cracks in the floor.", "col": WATER, "then_col": Color("#9fb0c8"), "then": "One by one, the fires gutter out.",
		"pop": ["SLAM", STONE, BIG], "over": "spot"},
	"lock_opened:won": {"log": "With a rattle of chains, the portcullis behind you rises.", "col": STONE, "then_col": STONE, "then": "The fires catch again."},
	"lock_opened:lost": {"log": "The fires catch again.", "col": STONE},
	"flood_full": {"log": "The water stops rising: knee-deep from wall to wall.", "col": WATER},
	"flood_gone:pool": {"log": "The last of the water swirls down through the cracks in the middle of the floor with a long gurgle.", "col": WATER},
	"flood_gone:finale": {"log": "The black water swirls away into the middle of the sanctum and is gone.", "col": WATER},
	"seal_opened:altar": {"log": "You lay a hand on the altar. Behind it, a stone slab grinds aside, and steps lead down into the sound of water.", "col": STONE,
		"pop": ["The slab grinds aside", STONE, SMALL], "over": "spot"},
	"seal_opened:drains": {"log": "The water starts to drain, swirling down into the middle of the floor. At the north wall, steps rise out of the silt.", "col": STONE,
		"pop": ["The way on", STONE, BIG], "over": "spot"},
	"seal_opened:gate": {"log": "With a groan of iron, the gate at the north end of the foundry swings open.", "col": STONE,
		"pop": ["The way on", STONE, BIG], "over": "spot"},
	"bar_opened": {"log": "You lift the heavy bar and the east gate creaks open. A steep path leads down toward the crossroads.", "col": STONE,
		"pop": ["Gate open", STONE, BIG], "over": "spot"},
	"bar_stuck": {"log": "The gate is barred from the other side.", "col": SOFT},
	"chest_opened:big": {"log": "You open a hidden chest: {coin} copper.", "col": COIN},
	"chest_opened:small": {"log": "You pry open a buried lockbox: {coin} copper.", "col": COIN},
	"chest_shut:guard": {"log": "The chest won't open while {by} stands guard over it.", "col": Color("#c8b89a")},
	"chest_shut:undead": {"log": "The lid won't budge. Something here isn't resting yet.", "col": Color("#c8b89a")},
	"chest_shut:emptied": {"log": "You already emptied this chest on this run.", "col": SOFT},
	"chest_shut:empty": {"log": "The chest is empty. It looks like someone refills it now and then (about {mins} min).", "col": SOFT},
	# other casters
	"mob_cast:boss": {"log": "{Name} begins casting {cast}! Stun or fear it, or get out of range.", "col": FIRE},
	"mob_cast:heal": {"log": "{Name} begins casting {cast} on {who}! Stun or fear it to stop the heal.", "col": GOLD},
	"mob_cast_broken": {"log": "{Name}'s spell is interrupted!", "col": PALE, "pop": ["Interrupted!", PALE, SMALL]},
}
const BIG_HIT := 0.2                  # a spell that takes this share of your health is worth a line

var state: GameState
var hud: Control                      # its log and its big line; also who "you" are
var pops: Control
var fx: FxHome


func setup(s: GameState, h: Control, p: Control, effects: FxHome) -> void:
	state = s
	hud = h
	pops = p
	fx = effects
	s.events.listen(_heard)


func _heard(kind: StringName, d: Dictionary) -> void:
	var which := _which(kind, d)
	if not SAY.has(which):
		return
	var say: Dictionary = SAY[which]
	var words := _fill(d)
	if say.has("shake"):
		fx.shake(say.shake[0], say.shake[1])
	if say.has("log"):
		hud.say(String(say.log).format(words), say.col, &"loot" if kind in [&"chest_opened", &"final_chest_opened"] else &"main")
	if say.has("then"):
		hud.say(String(say.then).format(words), say.then_col)
	if say.has("title"):
		hud.banner.show_words(String(say.title).format(words), "", PALE)
	if say.has("pop"):
		var word := String(say.pop[0]).format(words)
		match String(say.get("over", "mob")):
			"spot": pops.at(Vector2(d.x, d.y) + fx.world.origin, word, say.pop[1], say.pop[2])
			"you": pops.over(hud.me, word, say.pop[1], say.pop[2])
			var id: pops.over(d[id], word, say.pop[1], say.pop[2])


## The line for this event, "" = nothing to say. What happens to another player says nothing here.
func _which(kind: StringName, d: Dictionary) -> String:
	if d.get("player", hud.me) != hud.me and kind != &"boss_cast" and kind != &"mob_cast" and kind != &"iris_bolt":
		return ""
	match kind:
		&"boss_cast":
			var own := "boss_cast:%s" % d.name
			return own if SAY.has(own) else "boss_cast:%s" % state.mob(d.mob).boss.cast.get("kind", "")
		&"spell_hurt":
			if d.label == "Bone Throw":
				return "spell_hurt:Bone Throw"
			return "spell_hurt:big" if d.dmg >= state.player(hud.me).max_hp() * BIG_HIT else ""
		&"bone_land", &"toll_meets":
			return "%s:%s" % [kind, d.how]
		&"boar_phase":
			return "boar_phase:%s" % d.phase
		&"grasp_lands":
			return "grasp_lands:caught" if hud.me in d.caught else "grasp_lands:missed"
		&"rises":
			return "rises:prior" if d.has("by") else ""
		&"boss_vanished":
			return "boss_vanished:%s" % d.type
		&"bolt_missed", &"chest_shut":
			return "%s:%s" % [kind, d.why]
		&"finale_won":
			return "finale_won:wet" if state.run.finale and state.run.finale.water else "finale_won:dry"
		&"lock_opened":
			return "lock_opened:won" if d.won else "lock_opened:lost"
		&"flood_gone":
			return "flood_gone:pool" if d.pool else "flood_gone:finale"
		&"seal_opened":
			return "seal_opened:drains" if d.drains else "seal_opened:gate" if d.boss else "seal_opened:altar"
		&"chest_opened":
			return "chest_opened:small" if d.small else "chest_opened:big"
		&"mob_cast":
			return "mob_cast:heal" if d.has("on") else "mob_cast:boss" if d.boss else ""
	return kind


func _fill(d: Dictionary) -> Dictionary:
	var w := d.duplicate()
	var m := state.mob(d.get("mob", -1))
	if m:
		w.name = m.def.display_name
		w.Name = _cap(w.name)
		var c: Dictionary = m.boss.cast if m.boss else m.casting
		w.who = _name(c.get("who", -1))
	w["cast"] = d.get("name", "")
	w.spell = String(d.get("label", "")).to_lower()
	w.secs1 = "%.1f" % float(d.get("secs", 0.0))
	w.clock = "%d:%02d" % [int(d.get("secs", 0)) / 60, int(d.get("secs", 0)) % 60]
	w.area = state.map.display_name
	if d.has("lord"):
		w.lord = _name(d.lord)
	if d.get("by") is int:
		w.By = _cap(_name(d.by))
	return w


func _name(id: int) -> String:
	var m := state.mob(id)
	return m.def.display_name if m else ""


static func _cap(t: String) -> String:
	return t.left(1).to_upper() + t.substr(1)
