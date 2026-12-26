class_name Ahead
extends Node
## The area over the border you are nearing, made ready a small piece a frame, so crossing needs no black screen (BORDER2; the web's
## NEW1). Its pictures, everything standing in it, its small life, who lives past ITS borders. Done, it waits with slice.gd's kept
## areas; from then on crossing is the same as walking straight back. Not done in time (a fast horse, a slow phone): the black veil,
## as before. Memory stays at two areas: starting on this one lets go of the one you came from.

const T := 16.0
const NEAR := 22.0 * T               # this near the line it starts: ~5 s on foot, ~3 s on a horse
const FAR := 30.0 * T                # this far again it is dropped
const CLOSER := 6.0 * T              # another border must be this much nearer to take over
const BUDGET_US := 2500              # a frame's share; always at least one piece

var area := ""                       # being made now, "" = nothing
var view: WorldView
var steps_run := 0                   # of the last one, for tests
var worst_us := 0                    # its slowest frame here

var _slice: Node
var _life: WorldLife
var _steps: Array[Callable] = []
var _show := Shown.new()


## Each new picture once, a nearly invisible dot, so the phone has it ready before it is needed (as warmup.gd does behind the veil).
class Shown:
	extends Control
	var pics: Array[Texture2D] = []

	func _process(_d: float) -> void:
		visible = not pics.is_empty()
		if visible:
			queue_redraw()

	func _draw() -> void:
		var t: Texture2D = pics.pop_back() if not pics.is_empty() else null
		if t:
			draw_texture_rect(t, Rect2(0, 300, 4, 4), false)


func setup(slice: Node) -> void:
	_slice = slice
	_show.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_show.modulate.a = 0.02
	slice.pops.add_child(_show)


## Once a frame, while the game runs.
func tick() -> void:
	var s: GameState = _slice.state
	var p := s.player(_slice.me)
	if p == null:
		return
	_choose(s, p)
	if area == "":
		return
	var t0 := Time.get_ticks_usec()
	while true:
		(_steps.pop_front() as Callable).call()
		steps_run += 1
		if _steps.is_empty():
			worst_us = maxi(worst_us, Time.get_ticks_usec() - t0)
			_done()
			return
		if Time.get_ticks_usec() - t0 > BUDGET_US:
			break
	worst_us = maxi(worst_us, Time.get_ticks_usec() - t0)


## The area being made, finished on the spot (the screen is black). null if it's another one, which is let go.
func take(id: String) -> WorldView:
	if area != id:
		drop()
		return null
	while view and not _steps.is_empty():
		(_steps.pop_front() as Callable).call()
	var v := view
	_slice.fx.keep(id, _life)
	_forget()
	return v


func drop() -> void:
	if view:
		view.free()
	_forget()


func _forget() -> void:
	area = ""
	view = null
	_life = null
	_steps.clear()


func _choose(s: GameState, p: PlayerModel) -> void:
	var best := ""
	var near := INF
	var mine := INF
	for j: Dictionary in s.map.joins:
		if not AreaStore.has(j.map):
			continue
		var d := NextDoor.how_far(s.map, j, p.pos())
		if d < near:
			near = d
			best = j.map
		if j.map == area:
			mine = minf(mine, d)
	if area != "" and (mine > FAR or best != area and near < mine - CLOSER):
		drop()
	if area == "" and near < NEAR and not _slice.has_ready(best):
		_begin(s, best)


func _begin(s: GameState, id: String) -> void:
	area = id
	steps_run = 0
	worst_us = 0
	_slice.let_go_kept()
	view = WorldView.new()
	view.begin(id)
	_steps = [_view_step, _dress, _life_begin]
	s.ready_area(id)                       # its rules are there already: you see its monsters over the line
	for q: String in s.neighbours_of(id):   # and who will stand past its own borders
		_steps.append(func() -> void: s.ready_area(q))
		_steps.append(func() -> void:
			for look: String in _slice.actors.looks_of(s.map_of(q)):
				_steps.append(func() -> void: _sheet(look)))


func _view_step() -> void:
	var had := view.made()
	var more := view.step()
	if view.made() > had:
		_show.pics.append(view.newest())
	if more:
		_steps.push_front(_view_step)


func _dress() -> void:
	_slice.dress(view)


func _life_begin() -> void:
	var m: GameMap = _slice.state.map_of(area)
	if m == null:
		return
	_life = _slice.fx.new_life()
	_life.begin(view, m, _slice.fx.sparks)
	_steps.push_front(_life_step)


func _life_step() -> void:
	if _life.step():
		_steps.push_front(_life_step)


func _sheet(look: String) -> void:
	var set := SpriteSet.get_set(look)
	if set and set.sheet:
		_show.pics.append(set.sheet)


func _done() -> void:
	_slice.fx.keep(area, _life)
	_slice.keep_ready(view)
	_forget()


func _exit_tree() -> void:
	drop()
