class_name PlayerModel
extends Actor
## One player character. The class is a field (not a global, review-rules.md A): many players can live in one process,
## and switching class is swapping cls and rebuilding the abilities.

var cls: ClassDef
var char_name := ""                   # what the player called this character, "" = nothing yet (char_name.gd: what may be in it)
var name_asked := false              # it was asked for a name once and has none
var visitor: bool = false            # a friend playing in this game (net/host_session.gd): their save and tour live on their phone
var abilities: Dictionary = {}       # id -> AbilityDef as it is now (forks laid on top; the base record never changes)
var loadout: Array[StringName] = []  # the 8 buttons; slot 0 is the main attack
var fork_pick: Dictionary = {}       # fork level -> "a" / "b"
var lvl: int = 1
var xp: int = 0
var xp_frozen: bool = false          # the sim's fights: XP is counted but never levels you mid-fight (sim.js resetPlayer)
var hp: float = 1.0
var mp: float = 0.0
var dead: bool = false
var dead_at: float = 0.0
var sit: bool = false
var buffs: Dictionary = {}           # buff id -> seconds left
var stance_x: float = 0.0            # Iron Stance's share (fork), 0 = the default
var stance_hit: float = 0.0
var ls_used: bool = false            # Last Stand spent this fight
var cds: Dictionary = {}             # ability id -> seconds left
var gcd: float = 0.0                 # the skills' shared wait (skills only; the main attack has its own clock)
var swing_t: float = 0.0             # seconds to the next main-attack swing
var auto_attack: bool = false
var auto_always: bool = false        # Settings "Auto": what auto_attack goes back to after a death or a trip (targeting.gd)
var auto_root: bool = true           # Settings: Auto also swings at a rooted one
var next_tgt: StringName = &"off"    # Settings "When my target dies": off, pick (select it, wait), hit (and attack)
var prev_id: int = -1                # your target a tick ago, to notice it died
var ally_id: int = -1                # the friend your heals go to (friends.gd), -1 = yourself
var cast_for: int = -1               # ...and who the spell you started last was for
var held_id: int = -1                # picked for you, so Auto waits until you tap it or cast
var tab_seen: Array[int] = []        # the Tab key: who you've been round already, and when you last pressed it
var tab_at: float = -INF
var pose_ability: StringName          # which ability the swing or cast pose belongs to (the screen picks its pictures)
var cast: Dictionary = {}            # a cast bar: {a, target, time}; empty = not casting
var queued: Dictionary = {}          # a tapped skill waiting for the wait to end: {a, until}
var pets: Array[PetModel] = []       # first = the main one; only pets.gd changes them
var pet_haste: float = 0.0           # Burnout's own speed, drain and splash (forks); 0 = the usual speed, none
var pet_drain: float = 0.0
var pet_splash: float = 0.0
var steal_x: float = 0.0             # the Enchanter's passive: speed the pet has stolen, and for how long
var steal_t: float = 0.0
var decoy: DecoyModel = null
var mez_nearest_add: bool = false    # Settings "Mez: nearest add"
var lying: bool = false              # Feign Death or Grave Shroud (feign.gd)
var shroud: bool = false             # ...the Shroud: they turn on your pet and come back after
var feign_t: float = 0.0
var feign_keep: int = -1             # the monster a split keeps
var feign_stun: float = 0.0
var feign_still: float = 0.0
var songs: Array[StringName] = []    # playing now, oldest first (songs.gd)
var song_next: float = 0.0
var note_up: bool = false            # the next pulse is stronger (the Bard's passive)
var tempo: float = 0.0
var target_id: int = -1
var heading: Vector2 = Vector2.ZERO  # the way you last walked or steered: Blink goes there (face turns to your target)
var from_hide: bool = false          # the ability landing right now was used out of Hide
var build: int = 0                   # the class passive's build-up (passives.gd)
var build_at: float = 0.0
var quick_until: float = 0.0         # Monk: your next skill has the short wait until then
var late_hits: Array[Dictionary] = []   # a flurry's punches still on their way (kinds/hits.gd)
var hots: Array[Dictionary] = []     # heals over time on you: {id, name, t, next, heal, holy, holy_all}
var ward_t: float = 0.0              # Warding Renew: the next big hit is blocked
var over_shield: float = 0.0         # Verdant Touch: healing past full, as a shield
var over_shield_t: float = 0.0
var mana_soak: float = 1.0           # Mana Shield: damage soaked per point of mana
var soak: Dictionary = {}            # Bone Shield: {buff, name, n, each}: the next n hits lose up to `each`
var thorns: Dictionary = {}          # buff id -> {name, dmg}: what hits you takes this back (Thornskin, Flame Shield)
var retal: float = 0.0               # Retaliation (fork): the same while in Defensive Stance
var ambush_x: float = 0.0            # Ambush (fork): your next Backstab is a sure crit
var kidney: int = 0                  # Kidney Shot (fork): Backstabs left that work from any side
var kidney_t: float = 0.0
var spare_t: float = 0.0             # Double Hop (fork): seconds until the second hop is back
var wrath: Dictionary = {}           # Divine Wrath (fork): {t, dmg, r}: the aura ends in a blast
var mana_drain: Dictionary = {}      # Mind Drain (fork): {mob, x}: mana back while it is slowed
var goal: Vector2 = Vector2.INF      # where a move order walks to; INF = standing
var steer: Vector2 = Vector2.ZERO    # a held joystick/key direction; ZERO = none
var stuck_t: float = 0.0
var stun_t: float = 0.0
var slow_t: float = 0.0              # slowed by a boss for this long, walking at slow_x of full speed
var slow_x: float = 1.0
var arriving: bool = false
var arrive_t: float = 0.0
var at_exit: int = -1                # the way out you stand on (travel.gd), so it asks once per step onto it
var at_summon: int = -1              # the summon spot you stand at (summon.gd), so it offers once per approach
var exit_guard: int = -1             # the way out you just came by, asleep for a moment
var exit_guard_t: float = 0.0
var exit_tap: int = -1               # a hole you tapped: you step in when you get there
var rim_t: float = 0.0               # seconds pushing at a hole's edge
var souls: Array[Dictionary] = []    # {area, x, y, xp, born}: XP left where you fell (combat.js soulDrop)
var soul_told: bool = false          # the one-time "you lost your soul" tip has been shown
var death: Dictionary = {}           # the last "died" event while you lie there (who, what it cost); empty = alive
var kills: Dictionary = {}           # journal: monster type -> kills
var first_kill: Dictionary = {}      # journal: monster type -> the day of the first one, "2026-12-25"
var copper: int = 0
var bags: Array[Dictionary] = Bags.empty()   # 16 squares: {} or {id, n, lv}; only bags.gd changes them
var worn: Dictionary = {}            # slot -> {id, n, lv, e}; only gear.gd and town/services.gd change it
var stats: Dictionary = {}           # stat -> the sum of what is worn (gear.gd refresh)
var tricks: Array = []               # the tricks of worn pinks that work for this class (tricks.gd)
var hide_t: float = 0.0              # Old Scar's Hide Grips: hardened for this long, and seconds until they can again
var hide_wait: float = 0.0
var over: Array[Dictionary] = []     # items waiting for a free square
var loot_mem: Dictionary = {"first": {}, "dry": {}, "blue_at": {}, "got": {}}   # got: blues and pinks that ever reached you (journal.gd)
# --- town life (rules/town/) ---
var bank: Array[Dictionary] = Bags.empty_bank()   # 24 squares, shared by every character on this phone (save_keeper.gd)
var dust: int = 0                    # orb dust: a counter like copper, never a bag square
var keep: Dictionary = {}            # starred item kinds {id: 1}: never sold, broken down or turned to dust
var pick_up := &"all"                 # what you take off the ground: all, nojunk, nowhite (Settings, Pick up)
var auto_dust: int = 0               # the stone breaks gear as you pick it up: 0 off, 1 white, 2 up to green, 3 up to blue
var stone: Dictionary = {"orb": 0, "gift": 0, "seen": 0, "gem_tip": 0, "ten": 0}   # the Seeing Stone (state.js wiz)
var quest: Dictionary = {"step": 0, "b": 0, "s": 0, "b_in": 0, "s_in": 0, "seen": 0}   # quest.js: kills counted, parts turned in
var tut: Dictionary = {"s": "", "n": 0, "called": {}}   # the wizard's tour: its step ("" = never had one, "done"), which stop
var tour := TourModel.new()          # the tour this session: where he is, what he has handed over (not saved)
var horse: Dictionary = {"own": 0, "coat": "chestnut", "saddle": "violet", "auto": 1}   # auto: climb on by yourself when calm
var riding: bool = false             # on it right now (not saved); only town/mounts.gd changes it, and these four:
var ride_idle: float = 0.0           # calm seconds so far
var ride_hold: bool = false          # you sent it off by hand: it waits for your next fight
var ride_hp: float = -1.0            # your health a tick ago, to notice a hit
var ride_area: String = ""
var talk: Dictionary = {}            # who is talking to you (town/talk.gd)
var chatter: int = 0                 # whose turn it is among a townsperson's usual lines
var folk_goal: StringName            # the townsperson you tapped and are walking up to
var explored: Dictionary = {}        # area id -> one byte a tile, 255 = seen (explored.gd)
var seen_from := Vector2i(-1, -1)    # the tile you last looked around from, and its area (not saved)
var seen_in: String = ""
var window: StringName               # the window you have open: bags, bank, stone, stable, map; empty = none (Intent.window)
var window_pick: StringName          # what is picked in it: a worn slot, or the id of a bag item


## What everyone calls it: its name, or its class.
func called() -> String:
	return char_name if char_name != "" else cls.display_name


func stat(k: StringName) -> float:
	return stats.get(k, 0.0)


func max_hp() -> float:
	return Rules.max_hp(cls, lvl, stat(&"stamina"), Rules.WARD_HP if buff(&"ward") > 0.0 else 1.0)


func hidden() -> bool:
	return buff(&"hide") > 0.0


func hot(id: StringName) -> bool:
	return hots.any(func(o: Dictionary) -> bool: return o.id == id)


## Everything a death takes off you (combat.js:324): buffs, shields, heals over time, build-ups.
func forget_fight() -> void:
	buffs.clear()
	hots.clear()
	late_hits.clear()
	thorns.clear()
	soak = {}
	wrath = {}
	mana_drain = {}
	ls_used = false
	build = 0
	quick_until = 0.0
	ward_t = 0.0
	over_shield = 0.0
	ambush_x = 0.0
	kidney = 0


func max_mp() -> float:
	return Rules.max_mp(cls, lvl, stat(&"wisdom"))


## fx.js:69: the Drowned Prior's Cowl wades faster.
func wading(x: float) -> float:
	for t: Dictionary in tricks:
		if t.has("wade"):
			return x * float(t.wade)
	return x


func has_goal() -> bool:
	return goal != Vector2.INF


func casting() -> bool:
	return not cast.is_empty()


func main_attack() -> AbilityDef:
	return abilities.get(loadout[0]) if not loadout.is_empty() else null


func ability(ab_id: StringName) -> AbilityDef:
	return abilities.get(ab_id)


func buff(b: StringName) -> float:
	return buffs.get(b, 0.0)


## Lays the picked fork sides over the class's base abilities (state.js applyForks, without editing anything in place).
func rebuild_abilities() -> void:
	abilities.clear()
	for a in cls.abilities:
		abilities[a.id] = a
	for f in cls.forks:
		if lvl < f.level or not fork_pick.has(f.level):
			continue
		for o in f.options:
			if o.id == StringName(fork_pick[f.level]) and abilities.has(f.ability_id):
				abilities[f.ability_id] = (abilities[f.ability_id] as AbilityDef).with_overrides(o.overrides)


## state.js syncBar: unlearned spells come off the bar, newly learned ones fill the next empty slot, lowest level first.
func sync_bar() -> void:
	var known := func(ab_id: StringName) -> bool: return abilities.has(ab_id) and lvl >= (abilities[ab_id] as AbilityDef).level
	var out: Array[StringName] = []
	for i in 8:
		out.append(loadout[i] if i < loadout.size() and known.call(loadout[i]) else &"")
	var order: Array[AbilityDef] = []
	for a in cls.abilities:
		if lvl >= a.level:
			order.append(a)
	order.sort_custom(func(p: AbilityDef, q: AbilityDef) -> bool: return p.level < q.level or (p.level == q.level and cls.abilities.find(p) < cls.abilities.find(q)))
	for a in order:
		if not out.has(a.id):
			var e := out.find(&"")
			if e >= 0:
				out[e] = a.id
	loadout = out
