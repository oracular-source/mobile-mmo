extends Node2D
## The first slice's main scene (GODOT2): one GameState + HostAuthority, your character (any class: player_switch.gd), and
## whichever area you are in.
## Steps the rules on a fixed 1/30 s clock; everything on screen only reads the state (world, actors, ring, souls, numbers,
## HUD), the input router is the only way in, and the save keeper listens. When the rules move him to another area, this
## swaps the area's pictures behind a black veil.

const NEW_AT := SaveSchema.START_AREA
const MAX_STEPS := 8              # a long frame (tab in the background) catches up at most this many ticks
const KEEP_AREAS := 2             # areas whose pictures stay ready, so walking straight back is instant
const VEIL_FRAMES := 6            # frames spent black after a swap while the phone readies the new pictures (warmup.gd)
const VEIL_OUT_S := 0.3

var state: GameState
var auth: Authority               # HostAuthority; in a friend's game GuestAuthority (net/party.gd swaps it)
var party := Party.new()          # playing together
var keeper: SaveKeeper
var settings: GameSettings
var work := SettingsWork.new()     # makes them do their thing
var zoom := ViewZoom.new()
var me := -1
var world: WorldView              # the area on screen
var _acc := 0.0
var perf := PerfReport.new()
var ahead := Ahead.new()           # gets the next area ready while you walk
var _areas: Array[WorldView] = [] # built areas, the one on screen last
var _swap := false                # the rules changed area: build its pictures next frame
var _no_cut := false               # ...and it needs no black: straight over a joined border
var _black := 0                   # frames left fully black
var _veil := ColorRect.new()
var souls := SoulView.new()
var sound := SoundBoard.new()
var words := BossWords.new()       # what a boss fight says
var cast_bars := CastBars.new()   # the spell over a caster's head
var fx := FxHome.new()            # effects and small life (fx/)
@onready var holder: Node2D = $World
@onready var ring: Node2D = $World/Ring
var friend_ring: Node2D = preload("res://screen/ring.gd").new()   # under the friend your heals go to
@onready var bars: Node2D = $World/Bars
@onready var actors: Node = $Actors
@onready var router: Node = $Router
@onready var cam: Camera2D = $Camera
@onready var pops: Control = $Pops/Layer
@onready var hud: Control = $HUD/Page


func _ready() -> void:
	state = GameState.new(RulesTuning.load_default())
	state.rng.seed_to(int(Time.get_unix_time_from_system()) & 0x7fffffff)
	var rules := HostAuthority.new(state)
	rules.dev = true                           # the Dev button, until friends play
	auth = rules
	if keeper == null:                         # a test may hand in its own save file first
		keeper = SaveKeeper.new(SaveFile.new())
	me = PlayerSwitch.load_player(state, keeper, PlayerSwitch.start_class(keeper))
	keeper.follow(state, me)
	_add_veil()
	actors.setup(state, null)
	ring.state = state
	ring.actors = actors
	ring.me = me
	friend_ring.state = state
	friend_ring.actors = actors
	friend_ring.me = me
	friend_ring.friend = true
	friend_ring.visible = false
	holder.add_child(friend_ring)
	bars.state = state
	bars.actors = actors
	souls.setup(state, actors, me)
	holder.add_child(souls)
	settings = GameSettings.new(keeper)
	hud.settings = settings
	hud.menu.party = party
	hud.frames.party = party
	hud.setup(state, me)
	hud.scale_changed.connect(func() -> void: _layout.call_deferred())
	hud.start_over.connect(_start_over)
	hud._characters = _characters
	hud.class_picked.connect(_play_as)
	hud.delete_character.connect(_delete_character)
	add_child(fx)
	fx.setup(state, actors, me)                # before the numbers: they ask it how long a hit is on its way
	pops.setup(state, actors, me)
	router.setup(state, auth, me, actors, hud, zoom)
	pops.wait_for = fx.number_wait
	words.setup(state, hud, pops, fx)
	pops.add_child(cast_bars)
	cast_bars.setup(state, actors, hud)
	var eye := StoneEye.new()                  # the Seeing Stone over your head when it has news
	pops.add_child(eye)
	eye.setup(pops)
	add_child(sound)
	sound.setup(state, me, actors.view)
	fx.noise = sound.ambience.critter          # what the small life does is heard, and the bell you hear is the one that swings
	sound.ambience.bell = func(wait: float, gap: float, strokes: int) -> void: fx.life.toll(wait, gap, strokes)
	perf.state = state
	perf.me = me
	hud.perf = perf
	zoom.setup(get_viewport().get_visible_rect().size, int(keeper.data.settings.get("zoom", 0)))
	zoom.settled.connect(func(step: int) -> void: keeper.set_setting("zoom", step))
	add_child(work)
	work.setup(self)
	add_child(party)
	party.setup(self)
	add_child(ahead)
	ahead.setup(self)
	_layout()
	get_viewport().size_changed.connect(_layout)
	state.events.listen(func(kind: StringName, d: Dictionary) -> void:
		if kind == &"area_changed" and d.player == me:
			_swap = true
			# Over a joined border into an area whose pictures are still ready: the ground is one piece, so no black in between.
			_no_cut = d.joined and has_ready(d.area))
	show_area()
	hud.warm()
	if PlayerSwitch.tours:                     # not in the test scenes: they start in the game
		keeper.hold = true                     # nobody plays yet, so nothing is saved
		hud.open_start(true)


func _add_veil() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 8                            # over the world and its numbers, under the HUD
	_veil.color = Color(0.0196, 0.0196, 0.0275)
	_veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	_veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_veil)
	add_child(layer)


## Puts the area the state is in on screen: built once, kept while it's one of the last few.
func show_area() -> void:
	_swap = false
	NextDoor.open(state)                       # who stands over a joined border: made while the screen is black
	actors.ready_next_door()
	for n: Node2D in [ring, friend_ring, bars, souls]:
		n.reparent(holder, false)              # they live inside an area's layers; take them out before it goes
	if world:
		holder.remove_child(world)
	world = null
	for v in _areas:
		if v.area_id == state.map.id:
			world = v
	if world:
		_areas.erase(world)
		ahead.drop()
	else:
		world = ahead.take(state.map.id)         # half made: finished here, behind the black
	if world == null:
		world = WorldView.new()
		world.build(state.map.id)
		dress(world)
	_areas.append(world)
	while _areas.size() > KEEP_AREAS:
		(_areas.pop_front() as WorldView).queue_free()
	if world.get_parent() == null:
		holder.add_child(world)
	actors.clear(world)
	pops.clear()
	router.let_go()
	ring.reparent(world.floor_layer, false)
	friend_ring.reparent(world.floor_layer, false)
	bars.reparent(world.overlay, false)
	souls.reparent(world.overlay, false)
	souls.new_area(world.origin)
	# This area's pixels count from another corner: look at the right spot before anyone asks what is in view, or whoever is over
	# the line blinks out for a frame.
	cam.position = state.player(me).pos() + world.origin
	_place_view(Vector2.ZERO)
	actors.sync(0.0)
	fx.new_area(world)
	if world.wind:
		world.wind.start(state)
	sound.ambience.breeze_from(world.wind, world.origin)
	# Shows every fight picture and number size once, nearly invisible, so the first swing doesn't freeze (warmup.gd).
	# (Not on a walk over a border without black: it would show. What is new there, ahead.gd has shown.)
	if not _no_cut:
		var w := preload("res://screen/warmup.gd").new()
		pops.add_child(w)
		w.setup(hud.ui, fx)
		for id in state.neighbours_of(state.map.id):   # and the maps two borders away: they are your neighbours after the next crossing
			for far in state.neighbours_of(id):
				state.ready_area(far)
	_black = 0 if _no_cut else VEIL_FRAMES
	_veil.color.a = 0.0 if _no_cut else 1.0
	_veil.visible = not _no_cut
	_no_cut = false


## What stands in an area besides its pictures: gates, rings of fire, bolts, cast bars, townsfolk.
func dress(w: WorldView) -> void:
	var bits := AreaBits.new()
	w.add_child(bits)
	bits.setup(w, state, actors)
	StoneStand.add_to(w)


## Is this area ready to be walked into without a black screen?
func has_ready(id: String) -> bool:
	return _areas.any(func(v: WorldView) -> bool: return v.area_id == id)


## Lets go of every area but the one on screen.
func let_go_kept() -> void:
	for v in _areas:
		if v != world:
			v.free()
	_areas.assign([world])


func keep_ready(v: WorldView) -> void:
	_areas.push_front(v)


func _place_view(off: Vector2) -> void:
	var z := zoom.now
	var vs := get_viewport().get_visible_rect().size
	get_viewport().canvas_transform = Transform2D(Vector2(z, 0), Vector2(0, z), (vs / 2.0 - (cam.position + off) * z).round())


func _layout() -> void:
	var vs := get_viewport().get_visible_rect().size
	hud.layout(vs)
	pops.ui = hud.ui
	zoom.setup(vs, zoom.chosen())


func _process(delta: float) -> void:
	if _swap:
		if not _no_cut and (_veil.color.a < 1.0 or not _veil.visible):   # one black frame first, so the cut shows before the work
			_veil.color.a = 1.0
			_veil.visible = true
			return
		show_area()
		_acc = 0.0
	if _black > 0:
		_black -= 1
	elif _veil.visible:
		_veil.color.a -= minf(delta, 0.05) / VEIL_OUT_S
		_veil.visible = _veil.color.a > 0.0
	var t0 := Time.get_ticks_usec()
	_acc = minf(_acc + delta, GameState.TICK * MAX_STEPS) if _black == 0 and not hud.start.visible else 0.0   # the start screen holds the world still
	while _acc >= GameState.TICK and not _swap:
		router.before_step()
		actors.remember()
		party.step(GameState.TICK)
		_acc -= GameState.TICK
	if _swap:                                  # he left on this tick: the old picture stays until the veil
		return
	keeper.tick(delta)
	var t1 := Time.get_ticks_usec()
	actors.sync(delta, _acc / GameState.TICK)
	zoom.tick(delta)
	var z := zoom.now
	ActorView.step = 1.0 / z
	perf.zoom = roundi(z)
	var v: ActorView = actors.view(me)
	# The camera sits on his drawn feet (whole screen pixels), so he never shakes against the world around him.
	cam.position = v.feet() if v else cam.position
	# We place the view ourselves instead of letting Camera2D do it: the camera applied its move on its own clock,
	# so on some frames he sat a screen pixel or two off where the world was drawn, and he jittered while walking
	# (his reports Dec 20 16:38 and 17:00: diagonals worst). One whole-screen-pixel offset for everything, every frame.
	_place_view(fx.shaken(delta))
	var foe := state.mob(state.player(me).target_id)
	world.animate(delta, cam.position, foe.pos() + world.origin if foe and not foe.dead else Vector2.INF)
	if world.wind:
		world.wind.tick(delta)
	fx.tick(delta)
	sound.listener_at(state.player(me).pos())
	ring.follow()
	friend_ring.follow()
	hud.refresh()
	if _black == 0 and not hud.start.visible:
		ahead.tick()
	perf.frame((t1 - t0) / 1000.0, (Time.get_ticks_usec() - t1) / 1000.0)


## Play, on the start screen: as who you are, or as another class.
## words: the name just given to it, "" = none given (and it won't be asked again).
func _play_as(id: StringName, words: String) -> void:
	if id != state.player(me).cls.id:
		party.leave("You left the group to change class.")
	PlayerSwitch.switch(self, id)              # (does nothing if that's who you are)
	keeper.hold = false
	var p := state.player(me)
	if words != "":
		p.char_name = words
	p.name_asked = true
	HeroSet.keep_only(state.players.values().map(func(q: PlayerModel) -> StringName: return q.cls.id))   # the others left the fire
	keeper.save_now()


## Everyone you have made, for the start screen: class -> {level, name, asked, area, worn}.
func _characters() -> Dictionary:
	var out := {}
	for c: String in keeper.data.characters:
		var d: Variant = keeper.data.characters[c]
		if d is Dictionary and PlayerSwitch.has_class(StringName(c)):
			out[StringName(c)] = _card(d)
	var p := state.player(me)
	if p and not keeper.hold:                  # who you are this moment, not at the last save
		out[p.cls.id] = _card(SaveSchema.pack(state, p))
	return out


func _card(d: Dictionary) -> Dictionary:
	return {"level": int(d.get("level", 1)), "name": CharName.clean(str(d.get("name", ""))), "asked": bool(d.get("name_asked", false)),
		"area": str(Places.of(str(d.get("area", ""))).get("name", "")), "worn": d.get("worn") if d.get("worn") is Dictionary else {}}


## The start screen's Delete: that class starts over at level 1 the next time it is played.
func _delete_character(id: StringName) -> void:
	party.leave()
	keeper.forget(id)
	if state.player(me).cls.id == id:
		get_tree().reload_current_scene()
	else:
		hud.start.set_characters(_characters())


func _start_over() -> void:
	party.leave()
	keeper.forget(state.player(me).cls.id)
	get_tree().reload_current_scene()


func _notification(what: int) -> void:
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_WINDOW_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_CLOSE_REQUEST]:
		if keeper and keeper.state:
			keeper.save_now()                  # the phone was locked or the tab put away


func _exit_tree() -> void:
	for v in _areas:                           # areas kept ready aren't in the tree, so they're let go by hand
		if v != world:
			v.free()
