class_name AbilityKindDef
extends Resource
## One record per ability kind (nuke, heal, stun, ...). In the web game a kind's rules, card text, crit rule, look and
## net message are spread over ~65 `a.kind==='...'` branches in combat.js, spellinfo.js, anim.js and net.js; here they sit
## together, so a new kind is one record plus one rules script, not edits in five files.

## When a hit or heal of this kind can crit (spellinfo.js:292 canCrit, combat.js:121 and :851).
enum Crit { NEVER, ALWAYS, IF_DAMAGE, HEAL }

@export var id: StringName
## Plain words for the spell card's first line (what the kind does); the card fills in numbers from AbilityDef.
@export var card_what: String
## Which rows the spell card shows for this kind, in order (keys into AbilityDef's numbers).
@export var card_rows: PackedStringArray
@export var crit: Crit = Crit.NEVER
## Does a cast of this kind need a target (it can also be set per ability; this is the kind's usual answer).
@export var needs_target: bool = false
## The screen layer's registered effect for this kind (layer 4). The ability can override it (look_id on AbilityDef).
@export var look_id: StringName
## Net messages this kind sends (the one MessageKinds table, layer 5). "c" = the cast everyone sees.
@export var net_messages: PackedStringArray
## Where the rules for this kind live today, so the port can find every special case.
@export var js_source: String
