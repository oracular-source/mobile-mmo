class_name CryptBatLook
extends BossLook
## A crypt bat (js/cryptbats.js cbHang, cbDraw; pictures tools/godot_export_life_pics.py, rules behaviours/bat_ways.gd). Hanging
## asleep under the wall top it breathes; it drops awake head first and catches itself; it flies the way it goes, faces you
## when close, and dives on the bite. Its eyes show in the dark. Dead: the ordinary pictures.

const SHEET := "cbat/moves"
const HANG := 21.0                 # px his feet are up the wall
const FLY := 15.0                  # his head over the floor
const LOW := 8.0                   # stunned, rooted or asleep
const FLAP := 0.055
const SWING := 0.26
const EYE := Color("#d8b8ff")

static var _pieces := {}
static var _shade: ImageTexture

var _lift := FLY
var _was := Vector2.INF
var _v := Vector2.ZERO
var _view := "s"
var _left := false
var _turned := -9.0
var _bit_at := -9.0
var _bite := Vector2.ZERO
var _hp := -1.0
var _hurt_at := -9.0
var _eyes: Array = []              # where they are now, from his feet
var _time := 0.0


func begin() -> void:
	wades = false
	warm()


func heard(kind: StringName, d: Dictionary) -> void:
	if kind == &"mob_swing" and d.mob == m.id:
		var v := Combat.victim(state, m)
		_bit_at = _time
		_bite = (v.pos() - m.pos()).normalized() if v else Vector2.ZERO


func tick(dt: float) -> void:
	_time += dt


func body(v: ActorView) -> bool:
	_eyes = []
	if m.dead or v.gone:
		v._body.flip_h = false
		return false
	if m.lying > 0.0 or m.get_up > 0.0:
		_hang(v)
		return true
	var dt := minf(0.1, v.get_process_delta_time())
	var now := v.position
	if _was != Vector2.INF and dt > 0.0:
		_v = _v.lerp((now - _was) / dt, minf(1.0, dt * 9.0))
	_was = now
	if m.hp < _hp - m.maxhp * 0.04:
		_hurt_at = _time
	_hp = m.hp
	var out := m.stun > 0.0 or m.mez > 0.0
	var k := (_time - _bit_at) / SWING
	var way := _v
	if k < 1.0:
		way = _bite
	elif m.state == &"chase" and m.mem.get("bat", &"in") != &"in":
		var foe := Combat.victim(state, m)
		way = foe.pos() - m.pos() if foe else _v
	if way.length() > (0.0 if k < 1.0 else 4.0) and (k < 1.0 or _time - _turned >= 0.18):
		var to := "e" if absf(way.x) > absf(way.y) * 1.1 else "n" if way.y < 0.0 else "s"
		if to != _view or (way.x < 0.0) != _left:
			_view = to
			_left = way.x < 0.0
			_turned = _time
	_lift += ((LOW if out or m.root > 0.0 else FLY) - _lift) * minf(1.0, dt * 8.0)
	var pic: String = _view + "_" + KingPics.CYCLE[int((_time + m.id * 0.13) / (FLAP * 2.2 if out else FLAP)) % 6]
	var at := Vector2(0, FxSheet.r(-_lift) + FxSheet.r(sin(_time * 5.0 + m.id)))
	var hurt := _time - _hurt_at
	if k < 1.0:                       # down onto you and up again
		var o := sin(k * PI)
		pic = "n_up" if _view == "n" else _view + "_dive"
		at += Vector2(FxSheet.r(_bite.x * 3.0 * o), FxSheet.r(6.0 * o))
	elif hurt < 0.2:                  # knocked a couple of pixels off its line
		pic = "hurt"
		var from := (m.pos() - state.player(home.me).pos()).normalized()
		at += Vector2(FxSheet.r(from.x * (3.0 if hurt < 0.07 else 2.0 if hurt < 0.14 else 1.0)), 1.0 if hurt < 0.14 else 0.0)
	_put(v, pic, at, _view == "e" and _left, true)
	return true


## Asleep under the wall top, or dropping awake: eyes open, wings part, he lets go, falls and catches himself.
func _hang(v: ActorView) -> void:
	var at := Vector2(0, -HANG)
	var pic := "sleep2" if fmod(_time * 0.42 + m.id * 0.37, 1.0) < 0.45 else "sleep"
	var shade := false
	var e := BatWays.WAKE - m.get_up if m.lying <= 0.0 else -1.0
	if e >= 0.3:
		var p := minf(1.0, (e - 0.3) / (BatWays.WAKE - 0.3))
		pic = "s_dive" if p < 0.45 else "s_down" if p < 0.75 else "s_flat"
		at.y = FxSheet.r(-(12.0 - 7.0 * p / 0.5 if p < 0.5 else 5.0 + (FLY - 5.0) * (p - 0.5) / 0.5))
		shade = true
	elif e >= 0.2:
		pic = "wake2"
		at.y += 1.0
	elif e >= 0.0:
		pic = "wake1"
	_put(v, pic, at, false, shade)


func _put(v: ActorView, pic: String, at: Vector2, flip: bool, shade: bool) -> void:
	var i: int = FxSheet.about(SHEET).names.find(pic)
	var p: Array = _pieces[i]
	v._show(p[0], Vector2.ZERO, _shade if shade else null, Vector2(-3, -1), at + (p[2] if flip else p[1]))
	v._body.flip_h = flip
	for q: Array in FxSheet.about(SHEET).eyes[i]:
		_eyes.append(at + Vector2(-q[0] if flip else q[0], q[1]))


func busy(layer: int) -> bool:
	return layer == FxKind.LIT and not _eyes.is_empty() and not gone and home.view.has_point(home.spot(m))


func draw(on: CanvasItem, _layer: int) -> void:
	var at := home._drawn_at(m)
	for e: Vector2 in _eyes:
		FxSheet.px(on, at.x + e.x, at.y + e.y, 1, 1, EYE)


## Every picture as a texture for the body, with where its top-left goes, and mirrored.
static func warm() -> Array[Texture2D]:
	var d := FxSheet.about(SHEET)
	var tex := FxSheet.from(SHEET, "bat").pic
	if _pieces.is_empty():
		for i in d.names.size():
			var f: Array = d.sheets.bat.frames[i]
			var a := AtlasTexture.new()
			a.atlas = tex
			a.region = Rect2(f[0], f[1], f[2], f[3])
			_pieces[i] = [a, Vector2(f[4], f[5]), Vector2(f[6], f[5])]
		_shade = AreaBits._shadow(3)
	return [tex, _shade]
