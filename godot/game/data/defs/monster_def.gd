class_name MonsterDef
extends Resource
## A monster type (mobs.js TYPES). Health and damage grow per level from these; the spawn line on the map picks the level.

enum Rank { NORMAL, NAMED, RARE, BOSS }

@export var id: StringName
@export var js_id: StringName
@export var display_name: String
@export var look_id: StringName        ## sprite set (img)
@export var levels: Vector2i           ## the type's own level range (a map spawn line can set its own)
@export var hp: float
@export var hp_per_level: float
@export var damage: float
@export var damage_per_level: float
@export var speed: float               ## px per second
@export var aggro: float               ## notice range, px
@export var armor: float = 0.0         ## share of each hit taken off
@export var reach: float               ## px off you where it stops to swing
@export var lunge: float = 0.0         ## px its attack frames slide in
@export var attack_time: float = 2.0   ## seconds between swings (combat.js MOBX.atk)
@export var rank: Rank = Rank.NORMAL
@export var undead: bool = false
@export var gives_xp: bool = true      ## false for boss parts (bats, candle wisps)
@export var death: StringName          ## death look: flip, bones, puff
@export var zone_name: String          ## journal area
@export var params: Dictionary = {}    ## look-side and rare fields (shadow, glow, deathHead, ...)
@export var behaviours: Array[BehaviourDef] = []
@export var loot: LootTable
