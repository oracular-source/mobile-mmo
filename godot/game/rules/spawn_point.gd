class_name SpawnPoint
extends RefCounted
## One spawn line of an area (or a test spawn): what comes back here and when (spawns.js).

var index: int = 0
var type: StringName
var x: float = 0.0
var y: float = 0.0
var lv: Vector2i = Vector2i(1, 1)
var group: String = ""
var map_name: String = ""            # its name on the map ("drowned_prior"), for what hangs on it
var named: bool = false
var lying: float = 0.0               # waits face down (MobModel.lying)
var route: PackedVector2Array = []   # walks this loop
var follow: SpawnPoint = null        # keeps beside this one's monster, at follow_at
var follow_at: Vector2 = Vector2.ZERO
var no_respawn: bool = false
var no_loot: bool = false            # pays XP but no coin or items (world.js noLoot: the Prior's dead, the finale's two)
var timer: float = 0.0               # seconds until it comes back (game time)
var mob: MobModel = null
