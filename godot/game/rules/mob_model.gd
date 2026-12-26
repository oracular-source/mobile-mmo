class_name MobModel
extends Actor
## One monster in the world. Its type's numbers live in `def` (read-only); everything that changes lives here.

var def: MonsterDef
var type: StringName
var sp: SpawnPoint
var lv: int = 1
var hp: float = 1.0
var maxhp: float = 1.0
var hx: float = 0.0                  # home
var hy: float = 0.0
var state: StringName = &"idle"      # idle, chase, return
var wt: float = 0.0                  # wander wait
var wx: float = 0.0
var wy: float = 0.0
var atk: float = 1.0                 # seconds to its next swing (spawns.js starts it at 1)
var dead: bool = false
var threat: Dictionary = {}          # player id -> threat (combat.js m.threat.p, per player)
var pet_threat: Dictionary = {}      # player id -> threat of that player's pets
var pet_id: int = -1                 # the pet that hit it last: which one it goes for when its owner has two
var pet_hit: bool = false            # a pet has hit it already (the first hit counts extra)
var parked: Dictionary = {}          # player id -> {you, pet}: hate kept aside under Grave Shroud (feign.gd)
var pdmg: float = 0.0                # damage players did (XP needs at least half, combat.js:206)
var odmg: float = 0.0                # damage guards did
var dots: Array[Dictionary] = []     # {id, name, t, next, dmg, by}
var root: float = 0.0
var snare: float = 0.0
var aslow: float = 0.0
var aslow_x: float = 0.0
var root_brk: float = 0.0            # chance a direct hit breaks this root (Rootgrip holds better); 0 = the usual
var chill: int = 0                   # Frost Bolt's stacks, each a bit slower
var chill_t: float = 0.0
var mark: float = 0.0                # Hunter's Mark: your hits on it do this many times more; 0 = none
var weak_x: float = 1.0              # it hits this much softer (Judgment, Rebuke) while weak_t runs
var weak_t: float = 0.0
var deep_slow: float = 0.0           # Deep Slow (fork): Mind Rot ticks this much harder on it
var brawl: bool = false              # Evade with two or more on you: while lost, it swings at the others
var on_death: Dictionary = {}        # Tiger Leap (fork): {t, by, ability}: that ability is ready again if it dies in time
var cast_break: float = -1.0         # its spell was just broken; the next waits this much longer (a caster's behaviour reads it)
var slow_cast: bool = false          # the attack slow on it slows its casting too (Hamstring's doesn't)
var stun: float = 0.0
var mez: float = 0.0
var mez_deep: bool = false           # Deep Sleep: the first hit only stirs it
var fear: float = 0.0
var fear_by: int = -1                # who it runs from
var fear_t: float = 0.0              # seconds to its next change of mind (fear.gd)
var fear_to: Vector2 = Vector2.INF
var cower: bool = false
var discord: float = 0.0             # the Bard's Discord: swings slower
var ruin: int = 0                    # Dirge of Ruin: pulses in a row it stayed near
var casting: Dictionary = {}         # a cast bar (boss and caster behaviours fill it); empty = not casting
var calm: float = 0.0
var speed_own: float = 0.0           # this one runs at its own speed (a boss's called rats); 0 = its type's
var climb: float = 0.0               # still climbing out of a wall hole: can be hit, doesn't act
var waves_done: int = 0              # how many of its calls for adds it has made
var called: bool = false             # the Pale Rat has called its friends
var friend_id: int = -1              # who it runs to
var glanced: Dictionary = {}         # player id -> true: told that hits glance off this one's shell
var bitten: Dictionary = {}          # player id -> true: Greyfang's Tooth has had its bite (tricks.gd)
var crack: float = 0.0
var lost: float = 0.0
var fled: bool = false
var flee_t: float = 0.0
var flee_to: Vector2 = Vector2.INF
var arr_calm: bool = false
var arr_d: float = 0.0
var at_pull: bool = false
var boss: BossScript                # its special fight (bosses/), null for ordinary monsters
var was_held: bool = false           # stunned or asleep last tick (tells the boss script once)
var near: bool = false               # in reach of who it's after this tick, its swing clock running
var lying: float = 0.0               # waiting face down: wakes for anyone this many tiles off (1 = the usual 3.5)
var get_up: float = 0.0              # getting to its feet: can be hit, doesn't act
var rite: Vector2 = Vector2.INF      # the Ring of Ash it chants round while nobody is near
var chant_t: float = 0.0             # under a chanter's song: hits harder
var charge: StringName = &""         # the boar's rush: "", wind, rush
var mem: Dictionary = {}             # its behaviours' own clocks and notes; emptied when it walks home
var no_loot: bool = false            # made in a fight (Tallow's wisps): pays XP only
var gn: int = 1                      # group size it was made for


func is_casting() -> bool:
	return not casting.is_empty()


## Nothing from before still on it (a charm ending).
func clear_effects() -> void:
	dots = []
	root = 0.0
	snare = 0.0
	aslow = 0.0
	stun = 0.0
	mez = 0.0
	fear = 0.0
	chill = 0
	discord = 0.0
	lost = 0.0


func speed() -> float:
	return speed_own if speed_own > 0.0 else def.speed


func reach() -> float:
	return def.reach if def.reach > 0.0 else 11.0


## fx.js pad(m): how much farther than a standard 11 px monster this one stands; melee reaches add it.
func pad() -> float:
	return reach() - 11.0


## fx.js:69: floating things (wisps) skim over the water.
func wading(x: float) -> float:
	return 1.0 if def.params.get("float", 0) else x
