class_name RoomWayOut
extends RoomPart
## How a dungeon ends (js/render.js drawOutStairs, stairsLight, drawStairsShaft, run.chest): his chest where he fell, and behind the
## altar the floor cracks and steps grind up one at a time until daylight pours down them. The panel that asks: screen/run_panel.gd.

const DUST: Array[Color] = [Color("#5c5866"), Color("#7a7368")]
const CHEST := ["chest_shut2", "chest_full", "chest_open"]
const SHAFT := Color("#f0ecd8")
const MOTE := Color("#fff8e0")

var run: DungeonRun
var _on := Node2D.new()
var _look := -1
var _step := 0                       # the next step to come up


func begin() -> void:
	RoomSheet.load_it()
	run = state.run
	_on.position = origin
	_on.draw.connect(_draw_all)
	keep(_on, home.world.floor_layer, 0)
	if not run.stairs.is_empty() and _here():
		_step = RoomSheet.info.steps.size() if run.stairs_up(state) else 0


func _here() -> bool:
	return not run.chest.is_empty() and run.chest.area == state.map.id


func heard(kind: StringName, d: Dictionary) -> void:
	if kind == &"final_chest_opened" and d.player == home.me:
		var at := Vector2(d.x, d.y) + origin
		home.specks.burst(at + Vector2(0, -4), FxHome.GOLD, 16, true)
		home.pillar(d.items, at)


func tick(_dt: float) -> void:
	if not _here():
		return
	# The chest: shut, the gold showing for a moment, then open; the oak one, like every other (chests.gd).
	var look := 0
	if run.chest.opened.has(home.me):
		look = 1 if state.time - run.chest.opened[home.me] < RoomChests.GOLD_S else 2
	if not run.stairs.is_empty():
		var t: float = state.time - run.stairs.t0
		look += 3 * mini(floori(t * RoomSheet.info.stairs_fps), RoomSheet.frames("stairs") - 1)
		var steps: Array = RoomSheet.info.steps
		while _step < steps.size() and t > steps[_step]:                     # each step comes up with a thump of dust
			for j in 10:
				home.specks.add(run.stairs.tx * GameMap.T + origin.x + randf_range(4, 28), _foot() - _step * 5 - 2,
					randf_range(-14, 14), randf_range(-16, -4), randf_range(0.4, 0.8), DUST[j % 2])
			_step += 1
			if _step == steps.size():
				home.shake(2.0, 0.3)
	if look != _look:
		_look = look
		_on.queue_redraw()


## Ground px of the bottom of the stairs.
func _foot() -> float:
	return (run.stairs.ty + 1) * GameMap.T + 6 + origin.y


func _draw_all() -> void:
	if not _here():
		return
	if not run.stairs.is_empty():
		RoomSheet.put(_on, "stairs", Vector2(run.stairs.tx, run.stairs.ty) * GameMap.T, _look / 3)
	RoomSheet.put(_on, CHEST[_look % 3], FxSheet.rv(Vector2(run.chest.x, run.chest.y)))


## How much daylight comes down the steps, 0-1.
func _day() -> float:
	if not _here() or run.stairs.is_empty():
		return 0.0
	return clampf((state.time - run.stairs.t0 - RoomSheet.info.form + 0.6) / 0.8, 0.0, 1.0)


func lights(on: DarkLights) -> void:
	var d := _day()
	if d > 0.0:
		on.add(Vector2(run.stairs.x, run.stairs.y - 4) + origin, roundf(30.0 + 34.0 * d), 0.0, roundf(70.0 * d))


func busy(layer: int) -> bool:
	return layer == FxKind.LIT and _day() > 0.0


## A soft slanted shaft from the arch down the steps, motes drifting in it.
func draw(on: CanvasItem, _layer: int) -> void:
	var d := _day()
	var x: float = run.stairs.tx * GameMap.T + 16 + origin.x
	var y := _foot()
	for r in 30:
		var w := 10 + roundi(r * 0.6)
		FxSheet.px(on, x - FxSheet.r(w / 2.0), y - 34 + r, w, 1, FxSheet.see(SHAFT, d * 0.16 * (1.0 - r / 34.0)))
	for i in 6:
		var q := fposmod(home.time * 0.18 + i / 6.0, 1.0)
		FxSheet.px(on, FxSheet.r(x - 6 + (i * 5) % 12 + sin(home.time + i) * 2.0), FxSheet.r(y - 30 + q * 28.0), 1, 1, FxSheet.see(MOTE, d * 0.7 * sin(q * 3.14)))
