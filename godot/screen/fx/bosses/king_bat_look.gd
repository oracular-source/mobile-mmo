class_name KingBatLook
extends BossLook
## One of the Skeleton King's bats (js/king8.js k8BatDraw): bursts up out of his neck, flaps over its small shadow, dives on
## the bite, bursts into violet dust when killed. Its eyes show in the dark.

const LIFT := 11.0                # px it flies above the floor (KH_LIFT)
const RISE := 14.0                # it starts this much higher: at his neck
const BURST := 0.35
const SWING := 0.26               # a bite: 3 px at you and back (anim.js mobAnim)
const LUNGE := 3.0
const DUST := [Color("#9a6aff"), Color("#4a3660"), Color("#2a2034"), Color("#d8b8ff")]

var _born := 0.0
var _bit_at := -9.0
var _bite := Vector2.ZERO         # the way it bites
var _skull := Vector2.ZERO        # the middle of its skull, from its feet


func begin() -> void:
	KingPics.ready()
	_born = state.time


func heard(kind: StringName, d: Dictionary) -> void:
	if d.get("mob", -1) != m.id:
		return
	if kind == &"mob_swing":
		var v: Actor = state.player(d.player)
		if v == null:
			v = Combat.victim(state, m)
		_bit_at = state.time
		_bite = (v.pos() - m.pos()).normalized() if v else Vector2.ZERO
	elif kind == &"mob_killed" and not d.has("shared"):   # gone with him or with the fight is mob_gone: no dust
		home.specks.bits(home.spot(m) + Vector2(0, -LIFT - 3), DUST, 9, 22, 4, 0.7)


func body(v: ActorView) -> bool:
	if m.dead or v.gone:
		v.modulate.a = 0.0        # killed: only the dust is left
		return true
	var now := state.time
	var up := maxf(0.0, 1.0 - (now - _born) / BURST) * RISE
	var k := (now - _bit_at) / SWING
	var pic := "bat_dive"
	var slide := Vector2.ZERO
	if k < 1.0:
		var o := k / 0.25 if k < 0.25 else 1.0 - (k - 0.25) / 0.75
		slide = FxSheet.rv(_bite * Vector2(1.0, 0.7) * LUNGE * o)
	else:
		pic = KingPics.flap(now + m.id * 0.13)
	_skull = slide + Vector2(0, -LIFT - 4 - FxSheet.r(up) + (4.0 if k < 1.0 else FxSheet.r(sin(now * 5.0 + m.id))))
	v._show(KingPics.piece(pic), KingPics.anchor(pic), KingPics.piece("bat_shadow") if up < 4.0 else null, Vector2(-3, 0), _skull)
	return true


func busy(layer: int) -> bool:
	return layer == FxKind.LIT and not m.dead and not gone


func draw(on: CanvasItem, _layer: int) -> void:
	KingPics.eyes(on, home._drawn_at(m) + _skull)


static func warm() -> Array[Texture2D]:
	return KingLook.warm()
