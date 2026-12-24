class_name SpawnPoint
extends RefCounted
## One spawn line of an area (or a test spawn): what comes back here and when (spawns.js).

var index: int = 0
var type: StringName
var x: float = 0.0
var y: float = 0.0
var lv: Vector2i = Vector2i(1, 1)
var group: String = ""
var named: bool = false
var no_respawn: bool = false
var no_loot: bool = false            # pays XP but no coin or items (world.js noLoot: the Prior's dead, the finale's two)
var timer: float = 0.0               # seconds until it comes back (game time)
var mob: MobModel = null
