class_name ViewZoom
extends RefCounted
## How close the view is (js/render.js zoomSteps, zoomPinch, zoomTo). The world follows your fingers while you pinch and
## then settles on a whole step, where every game pixel is the same number of screen pixels and stays crisp.

const NEAR_W := 150.0                # render.js ZOOM_MIN / ZOOM_MAX: game px across the short side
const FAR_W := 210.0
const LONG_MAX := 684.0              # VIEW_LONG: never see past the edge woods
const GLIDE_S := 0.22
const STAY := 0.2                    # a pinch smaller than this goes back where it was

signal settled(step: int)            # 0 = the normal zoom; else the whole step he chose (the save keeps it)

var now := 2.0                       # screen px per game px, right now
var _view := Vector2(720, 1280)
var _want := 0                       # the chosen step, 0 = normal
var _from := 0.0                     # a glide: from, to, seconds left
var _to := 0.0
var _left := 0.0
var _d0 := 0.0
var _z0 := 0.0
var _s0 := 0.0


func normal() -> int:
	return maxi(2, ceili(minf(_view.x, _view.y) / FAR_W) - 1)


func farthest() -> int:
	return mini(normal(), maxi(maxi(2, normal() - 1), ceili(maxf(_view.x, _view.y) / LONG_MAX)))


func closest() -> int:
	return maxi(normal(), floori(minf(_view.x, _view.y) / NEAR_W)) + 1


func setup(view: Vector2, chosen: int) -> void:
	_view = view
	_want = chosen
	_left = 0.0
	now = float(clampi(chosen, farthest(), closest()) if chosen > 0 else normal())


func chosen() -> int:
	return _want


## The whole step it stands on, or is gliding to (Settings, Zoom).
func want() -> int:
	return clampi(_want, farthest(), closest()) if _want > 0 else normal()


func pinch_start(gap: float) -> void:
	_d0 = maxf(1.0, gap)
	_z0 = now
	_s0 = _to if _left > 0.0 else roundf(now)
	_left = 0.0


func pinch_move(gap: float) -> void:
	var z := _z0 * maxf(1.0, gap) / _d0
	now = clampf(z, farthest(), closest())
	if not is_equal_approx(now, z):          # at the end stop: turning round answers right away
		_d0 = maxf(1.0, gap)
		_z0 = now


func pinch_end() -> void:
	if absf(now - _s0) < STAY:
		go(int(_s0))
	else:
		go(ceili(now - STAY) if now > _s0 else floori(now + STAY))


func nudge(by: int) -> void:
	go((int(_to) if _left > 0.0 else roundi(now)) + by)


## Glides to a whole step and keeps it.
func go(step: int) -> void:
	step = clampi(step, farthest(), closest())
	_want = 0 if step == normal() else step
	_from = now
	_to = float(step)
	_left = GLIDE_S
	settled.emit(_want)


## Once a frame. True while the zoom is moving.
func tick(delta: float) -> bool:
	if _left <= 0.0:
		return false
	_left = maxf(0.0, _left - delta)
	var e := 1.0 - pow(_left / GLIDE_S, 3.0)
	now = _to if _left == 0.0 else _from * pow(_to / _from, e)
	return true
