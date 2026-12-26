class_name LootTable
extends Resource
## What one monster type drops, as the steps of combat.js lootIds in the same order (so seeded runs roll the same).
## Gear pools are rules, not lists: the payout picks from every ItemDef of that rarity the player's class can use
## (usable_by), leaving out own-items, starters and retired ones (state.js pool).

@export var monster_id: StringName
@export var coin_per_level: float = 3.0    ## copper = (level + 0..3) x this
@export var junk_item: StringName
@export var junk_chance: float = 0.0
@export var junk_always: bool = false      ## beetles: the shell always drops (the roll still happens)
@export var extra_junk: Dictionary = {}    ## item id -> chance (corpses' Grave Rag)
@export var gear_roll: bool = false        ## normal mobs: the white/green/blue roll
@export var common_chance: float = 0.0
@export var common_per_level: float = 0.0
@export var uncommon_chance: float = 0.0
@export var rare_chance: float = 0.0
@export var rare_min_level: int = 0
@export var cave_areas: PackedStringArray  ## areas where green and blue odds are x cave_multiplier
@export var cave_multiplier: float = 1.0
@export var key_drops: Dictionary = {}     ## area id -> [item id, chance]
@export var rare_mob: bool = false         ## a rare always pays one item: green, or blue (its own first) this often
@export var rare_blue_chance: float = 0.0
@export var own_item: StringName           ## rare's own blue (items.js src)
@export var named_pinks: PackedStringArray ## its own pinks (combat.js NAMED_PINKS)
@export var purples: PackedStringArray    ## a dungeon boss's purple (loot.gd PURPLE), on top of the pink
@export var pink_chance: float = 0.0
@export var pink_step: float = 0.0         ## + this per kill without one
@export var named_blue_chance: float = 0.0
@export var blue_cooldown_min: float = 0.0
@export var orb_chance: float = 0.0
@export var orb_min_level: int = 0
@export var orb_item: StringName = &"orb1"
