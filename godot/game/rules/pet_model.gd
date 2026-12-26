class_name PetModel
extends Actor
## One pet: a skeleton, an elemental, a floating sword, or a charmed monster. It lives in its owner's PlayerModel.pets
## (first one = the main pet). Only pets.gd changes it, and every function there is handed the pet it works on.

var owner_id: int = -1
var name: String = "skeleton"
var look: StringName = &"pet"        # which pictures: pet, minion, earth, fire, blade, or the charmed monster's look
var lv: int = 1                      # the level it was called at; it doesn't grow after that, a new one does
var hp: float = 1.0
var maxhp: float = 1.0
var dmg: float = 1.0
var first_hit: float = 1.0           # its next hit lands this many times as hard, once (a Magician's pink)
var ac: float = 0.0
var atk: float = 0.0                 # seconds to its next swing
var rate: float = 1.8                # seconds between swings
var threat_x: float = 3.0            # its hits count this many times for threat: how well it holds a monster
var life: float = 0.0                # seconds left (the floating sword); 0 = stays
var burn: float = 0.0                # a fire elemental's hits leave this much damage a tick
var boom: float = 1.0                # Detonate: its share of the blast, and the stun it leaves
var boom_stun: float = 0.0
var bash: Dictionary = {}            # {cd, dur}: the stone fist it saves for a monster's cast
var bash_t: float = 0.0
var taunt: float = 0.0               # takes back a monster that turned on you, every this many seconds
var taunt_t: float = 0.0
var tap: float = 0.0                 # its hits heal you for this share (Wraith)

var target_id: int = -1
var hold: bool = false               # Back off: picks nothing until you say Attack
var follow: bool = false             # walking back to your side
var ordered_id: int = -1             # you sent it at this one, so it goes even if that wakes it
var sent_id: int = -1                # sent alone, so it doesn't wander off to an extra

var charmed: MobModel = null         # the monster under the charm
var charm_t: float = 0.0
var charm_max: float = 0.0
var thrall: float = 0.0              # when the charm ends it sleeps this long instead of turning on you


func is_charm() -> bool:
	return charmed != null


## A summon Mend, Burnout and Detonate work on: not a borrowed monster.
func is_summon() -> bool:
	return charmed == null
