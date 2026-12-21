extends Node2D
## The first slice's main scene (GODOT2 first slice, step 1): one GameState + HostAuthority on the real crossroads map,
## one Warrior at the area's start, the area's real spawns. Steps the rules on a fixed 1/30 s clock; everything on screen
## only reads the state (world, actors, ring, bars, numbers, HUD) and the input router is the only way in.

const AreaLoader := preload("res://game/world/area_loader.gd")
const AREA := "crossroads"
const MAX_STEPS := 8              # a long frame (tab in the background) catches up at most this many ticks

var state: GameState
var auth: HostAuthority
var me := -1
var _acc := 0.0
var perf := PerfReport.new()
var _z := 2
@onready var world: Node2D = $World
@onready var ring: Node2D = $World/Ring
@onready var bars: Node2D = $World/Bars
@onready var actors: Node = $Actors
@onready var router: Node = $Router
@onready var cam: Camera2D = $Camera
@onready var pops: Control = $Pops/Layer
@onready var hud: Control = $HUD/Page


func _ready() -> void:
	var tuning := RulesTuning.load_default()
	var area = AreaLoader.load_area(AREA)
	for e in area.errors:
		push_error(e)
	state = GameState.new(tuning)
	state.rng.seed_to(int(Time.get_unix_time_from_system()) & 0x7fffffff)
	state.set_map(GameMap.from_area(area, String(tuning.zone_of.get(AREA, "cross"))))
	state.load_spawns()
	for sp in state.spawns:
		state.spawn(sp)
	auth = HostAuthority.new(state)
	var p := Progress.new_player(state, load("res://game/data/generated/classes/warrior.tres"), 1, state.map.start)
	me = p.id
	Combat.arrive_safe(state, p)               # a fresh arrival, as the web game's load does
	world.build(AREA)
	ring.reparent(world.floor_layer)
	bars.reparent(world.overlay)
	actors.setup(state, world)
	ring.state = state
	ring.actors = actors
	ring.me = me
	bars.state = state
	bars.actors = actors
	hud.setup(state, me)
	pops.setup(state, actors, me)
	router.setup(state, auth, me, actors, hud, world.origin)
	perf.state = state
	perf.me = me
	hud.perf = perf
	_layout()
	get_viewport().size_changed.connect(_layout)
	# Shows every fight picture and number size once, nearly invisible, so the first swing doesn't freeze (warmup.gd).
	var w := preload("res://screen/warmup.gd").new()
	pops.add_child(w)
	w.setup(hud.ui)


func _layout() -> void:
	var vs := get_viewport().get_visible_rect().size
	hud.layout(vs)
	pops.ui = hud.ui
	# Whole-step zoom, the web game's: screen px per game px = max(2, ceil(min(w, h) / 210) - 1).
	var z: int = maxi(2, ceili(minf(vs.x, vs.y) / 210.0) - 1)
	cam.zoom = Vector2(z, z)
	_z = z
	ActorView.step = 1.0 / z
	perf.zoom = z


func _process(delta: float) -> void:
	var t0 := Time.get_ticks_usec()
	_acc = minf(_acc + delta, GameState.TICK * MAX_STEPS)
	while _acc >= GameState.TICK:
		router.before_step()
		actors.remember()
		auth.step(GameState.TICK)
		_acc -= GameState.TICK
	var t1 := Time.get_ticks_usec()
	actors.sync(delta, _acc / GameState.TICK)
	var v: ActorView = actors.view(me)
	# The camera sits on his drawn feet (whole screen pixels), so he never shakes against the world around him.
	cam.position = v.feet() if v else cam.position
	# We place the view ourselves instead of letting Camera2D do it: the camera applied its move on its own clock,
	# so on some frames he sat a screen pixel or two off where the world was drawn, and he jittered while walking
	# (his reports Dec 20 16:38 and 17:00: diagonals worst). One whole-screen-pixel offset for everything, every frame.
	var vs := get_viewport().get_visible_rect().size
	get_viewport().canvas_transform = Transform2D(Vector2(_z, 0), Vector2(0, _z), (vs / 2.0 - cam.position * _z).round())
	world.animate(delta, cam.position)
	ring.follow()
	hud.refresh()
	perf.frame((t1 - t0) / 1000.0, (Time.get_ticks_usec() - t1) / 1000.0)
