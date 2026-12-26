class_name ItemDef
extends Resource
## An item (items.js ITEMS). Stats are full (item level = cap); the drop's level scales them (items.js ILV).

@export var id: StringName
@export var js_id: StringName
@export var display_name: String
@export var rarity: StringName         ## junk, common, uncommon, rare, named (pink), purple, key, orb
@export var slot: StringName           ## empty for junk, keys, orbs
@export var value: int = 0             ## sell price, copper
@export var stackable: bool = false
@export var armor_class: int = 0
@export var stamina: int = 0
@export var strength: int = 0
@export var dexterity: int = 0
@export var wisdom: int = 0
@export var intelligence: int = 0
@export var gear_group: StringName     ## cls: a class or a group (caster, knight)
@export var weapon_type: StringName    ## wt
@export var lean: StringName           ## necklaces: caster or melee
@export var look_tier: int = 0
@export var picture: StringName        ## icon override (pic)
@export var from_monster: StringName   ## src: a rare's own item, only from that monster
@export var starter: bool = false      ## given, never drops
@export var retired: bool = false      ## kept for owners, never drops again
@export var description: String
@export var usable_by: PackedStringArray  ## classes that get it as personal loot (state.js forMe), worked out by the converter
@export var tricks: Dictionary = {}    ## a purple's trick (items.js TRICKS): class id (or "all") -> JS fields
