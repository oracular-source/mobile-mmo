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
var pdmg: float = 0.0                # damage players did (XP needs at least half, combat.js:206)
var odmg: float = 0.0                # damage guards did
var dots: Array[Dictionary] = []     # {id, name, t, next, dmg, by}
var root: float = 0.0
var snare: float = 0.0
var aslow: float = 0.0
var aslow_x: float = 0.0
var slow_cast: bool = false          # the attack slow on it slows its casting too (Hamstring's doesn't)
var stun: float = 0.0
var mez: float = 0.0
var calm: float = 0.0
var speed_own: float = 0.0           # this one runs at its own speed (a boss's called rats); 0 = its type's
var climb: float = 0.0               # still climbing out of a wall hole: can be hit, doesn't act
var waves_done: int = 0              # how many of its calls for adds it has made
var called: bool = false             # the Pale Rat has called its friends
var friend_id: int = -1              # who it runs to
var glanced: Dictionary = {}         # player id -> true: told that hits glance off this one's shell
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
var gn: int = 1                      # group size it was made for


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
