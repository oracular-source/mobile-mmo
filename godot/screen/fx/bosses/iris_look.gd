class_name IrisLook
extends BossLook
## Brother Iris himself (js/malrec_fight.js malrecFrame, malDrawLit; js/malrec_entrance.js malrecEntDraw): which picture of the
## puppet shows, where his eye looks, the two fires round him, the shot of his plain swing and his Ash Bolts. He always faces
## you and is never mirrored. His candles, their light and the finale are the room's (sanctum_look.gd).
## His death is his ordinary picture set's (assets/iris/iris.json). The web has no wince of his own to show.

const SWING := Iris.SWING                    # wind-up, strike, hit, recover
const OPENED := Iris.OPEN.arms + 0.32        # the lower sleeves are out: four from here on
const FIRE := Color("#ff8a3c")
const GOLD := Color("#ffd070")
const CLOTH: Array[Color] = [Color("#2a1d22"), Color("#43303a"), FIRE, GOLD]

var iris: Iris
var view: ActorView
var now := 0.0                               # game time, between two rules ticks too
var _eye := Sprite2D.new()
var _aim := Vector2.ZERO                     # who he swings at, map px
var _side := ""                              # L or R: the sleeve he tips at them; "" = not swinging
var _seen := -1.0
var _fires: Array[Vector2] = [Vector2.ZERO, Vector2.ZERO]        # from his feet, this tick
var _fires_was: Array[Vector2] = [Vector2.ZERO, Vector2.ZERO]    # and the one before
var _lashed := false
var _fell := false


func begin() -> void:
	IrisSheet.load_all()
	iris = m.boss as Iris
	_eye.centered = false


func leave() -> void:
	IrisSheet.covers_nothing()
	if is_instance_valid(_eye):
		_eye.queue_free()


func heard(kind: StringName, d: Dictionary) -> void:
	if kind == &"iris_arms_out" and d.mob == m.id:
		var at := home.spot(m)
		for i in 2:
			home.specks.burst(at + _fire(i), GOLD, 8)
		for i in 14:
			var way := 1.0 if i % 2 else -1.0
			home.specks.add(at.x + way * randf_range(9, 14), at.y - randf_range(12, 20), way * randf_range(12, 38), -randf_range(8, 34), randf_range(0.4, 0.9), CLOTH[i % 4])


func tick(_dt: float) -> void:
	view = home.actors.view(m.id)
	var a: float = view.alpha if view else 1.0
	now = state.time + (a - 1.0) * GameState.TICK
	if _seen != state.time:
		_seen = state.time
		for i in 2:
			_fires_was[i] = _fires[i]
			_fires[i] = iris.fire_at[i] - m.pos() - Vector2(0, iris.fire_h[i])
	if m.dead:
		if not _fell:                                # his fires go out with him
			_fell = true
			for i in 2:
				home.specks.burst(home.spot(m) + _fires[i], FIRE, 10, true)
		return
	_fell = false
	var hit := _swing_t() >= SWING[1] and _swing_t() < SWING[1] + SWING[2]
	if hit and not _lashed:
		home.specks.burst(_aim + home.world.origin + Vector2(0, -8), Color("#ffd27a"), 6)
	_lashed = hit


## Where fire i is drawn, from his feet: gliding between two ticks, on whole pixels.
func _fire(i: int) -> Vector2:
	return FxSheet.rv(_fires_was[i].lerp(_fires[i], view.alpha if view else 1.0))


## Seconds since his swing's strike began, INF when he isn't swinging.
func _swing_t() -> float:
	var t := now - m.pose_at
	return t if m.pose == &"swing" and t < SWING[1] + SWING[2] + SWING[3] else INF


# ---------- His body ----------

func body(v: ActorView) -> bool:
	view = v
	if m.dead or v.gone:                             # his body may outlive this look
		if is_instance_valid(_eye):
			_eye.visible = false
		IrisSheet.covers_nothing()
		return false
	if _eye.get_parent() == null:
		v.add_child(_eye)
	now = state.time + (v.alpha - 1.0) * GameState.TICK
	var foe := Combat.victim(state, m)
	if foe == null:
		foe = state.player(home.me)
	var name := "idle2"
	var i := 0
	var look := 0
	if iris.entrance != &"":
		name = String(iris.entrance)
		var ms: Array = IrisSheet.info.ms[name]
		i = _entrance_frame(ms, name == "pray")
		look = _look_at(foe)
	else:
		look = _look_at(foe) if m.state == &"chase" else int(FxSheet.r(sin(now * 0.7) * 1.3))
		var q := _pose(foe)
		name = q[0]
		i = q[1]
	var r: int = int(IrisSheet.info.shadow[name][i]) if iris.entrance != &"" else int(IrisSheet.info.shadow.stand)
	v._show(IrisSheet.part(name, i), -IrisSheet.off(name, i), IrisSheet.part("shadow%d" % r, 0), IrisSheet.off("shadow%d" % r, 0))
	IrisSheet.covers_with(name, i, v.position)
	_show_eye(name, i, look)
	return true


## js/anim.js flipDraw: only his last picture, the pile, lies on the floor; before that he stands before the altar.
func falling(v: ActorView) -> bool:
	return v._dead_t < SpriteSet._sum(v.pics.dead_frame_s) - v.pics.dead_frame_s[-1]


func _look_at(foe: Actor) -> int:
	return clampi(int(FxSheet.r((foe.x - m.x) / 13.0)), -2, 2) if foe else 0


func _entrance_frame(ms: Array, loops: bool) -> int:
	var t: float = maxf(0.0, iris.entrance_t + (view.alpha - 1.0) * GameState.TICK) * 1000.0
	var all := 0.0
	for x: float in ms:
		all += x
	if loops:
		t = fmod(t, all)
	for i in ms.size():
		t -= ms[i]
		if t < 0.0:
			return i
	return ms.size() - 1


## Which picture, in the web's order: breaking open, held, a spell, his swing, the Ring of Fire, his hover.
func _pose(foe: Actor) -> Array:
	var u := iris.open_t
	var four := "4" if u >= OPENED else "2"
	var idle := [("idle" + four), int(now / 0.11) % 12]
	var since := _swing_t()
	var winding := iris.wind > 0.0 and iris.move.is_empty() and iris.cast.is_empty()
	if winding or since < INF:
		if foe:
			_aim = foe.pos()
		if _side == "" or not (_side in ["L", "R"]):
			_side = "L" if _aim.x < m.x else "R"
	elif iris.cast.is_empty():
		_side = ""
	if u >= 0.0 and u < OPENED:
		if u < 0.27:
			return ["strain", int(u / 0.09)]
		if u < Iris.OPEN.arms:
			return ["strain", 1 + int((u - 0.27) / 0.09) % 2]
		return ["rip", mini(3, int((u - Iris.OPEN.arms) / 0.08))]
	if m.stun > 0.0 or m.mez > 0.0:
		return [idle[0], 0]
	if not iris.cast.is_empty():
		var to: Actor = state.player(iris.cast.foe) if iris.cast.has("foe") else foe
		if to:
			_side = "L" if to.x < m.x else "R"
		return ["cast" + four + (_side if _side != "" else "R"), mini(5, int(6.0 * iris.cast.t / iris.cast.dur))]
	if since < INF:
		var k := 6 + int(4.0 * since / SWING[1]) if since < SWING[1] else 10 + int(2.0 * (since - SWING[1]) / (SWING[2] + SWING[3]))
		return ["cast" + four + _side, clampi(k, 6, 11)]
	if winding:
		return ["cast" + four + _side, mini(5, int(6.0 * iris.wind))]
	if not iris.move.is_empty() and iris.spread >= 0.25:       # threads taut, his cuffs swaying with the ring
		var lift := 1 if iris.spread < 0.75 else 2
		var sway := 1.5 * lift / 2.0 * cos(iris.angle)
		var lean := int(signf(sway) * FxSheet.r(absf(sway)))
		for j in IrisSheet.info.spin.size():
			var s: Array = IrisSheet.info.spin[j]
			if int(s[0]) == lift and int(s[2]) == lean:
				return ["spin" + four, j]
	return idle


## His eye floats in the empty hood; in the rise it is already painted in, looking 1, so only other ways are laid over it.
func _show_eye(name: String, i: int, look: int) -> void:
	var pic := "eye"
	var k := look + 2
	var at := Vector2.ZERO
	if iris.entrance != &"":
		pic = "rise_eye%d" % look
		k = i
	elif IrisSheet.info.off.has(name):
		at = Vector2(IrisSheet.info.off[name][i][0], IrisSheet.info.off[name][i][1])
	var tex := IrisSheet.part(pic, k) if iris.entrance == &"" or name == "rise" and look != 1 else null
	_eye.visible = tex != null
	if tex:
		_eye.texture = tex
		_eye.position = IrisSheet.off(pic, k) + at


# ---------- Fires and shots ----------

func _shows_fires() -> bool:
	return view != null and not m.dead and iris.fires_lit > 0.05


func busy(layer: int) -> bool:
	if view == null or m.dead or not home.view.grow(100.0).has_point(view.position):
		return false
	return layer == FxKind.LIT and (_shows_fires() or not iris.bolts.is_empty()) or layer == FxKind.FLOOR and iris.fires_lit > 0.5


func draw(on: CanvasItem, layer: int) -> void:
	if layer == FxKind.FLOOR:
		for i in 2:
			IrisSheet.shadow(on, view.position + _fire(i) + Vector2(0, FxSheet.r(iris.fire_h[i])), 3)
		return
	if layer != FxKind.LIT:
		return
	if _shows_fires():
		var size := int(FxSheet.r(3.0 + 4.0 * iris.fires_lit)) if iris.entrance != &"" and iris.fires_lit < 0.999 else 7
		var orb := "orb%d" % size
		var order := [0, 1] if _fires[0].y <= _fires[1].y else [1, 0]
		for i: int in order:                         # the back half of the ring passes behind him
			var k := (int(now * 9.0) + i * 21) % IrisSheet.count(orb)
			if _fires[i].y + iris.fire_h[i] < 2.0 and absf(_fires[i].x) < 48.0:
				IrisSheet.put_behind(on, orb, k, view.position + _fire(i))
			else:
				IrisSheet.put(on, orb, k, view.position + _fire(i))
	for b: Dictionary in iris.bolts:
		var back := Vector2.from_angle(b.angle) * Iris.BOLT_SPEED * GameState.TICK * (1.0 - view.alpha) if b.t > 0.0 else Vector2.ZERO
		_shot(on, Vector2(b.x, b.y) - back + home.world.origin, b.angle)
	var s := _swing_shot()
	if s != Vector2.INF:
		_shot(on, s, (_aim + Vector2(0, -8) - m.pos() - _cuff()).angle())
	if _lashed:
		for a in 8:
			var at := FxSheet.rv(_aim + home.world.origin + Vector2(9.0 * cos(a * 0.785), -8.0 + 7.0 * sin(a * 0.785)))
			IrisSheet.dot(on, at.x, at.y, 1, 1, GOLD)


func _cuff() -> Vector2:
	return Vector2(-Iris.CUFF.x if _side == "L" else Iris.CUFF.x, Iris.CUFF.y)


## js malShotAt: it leaves the tipped sleeve as the strike begins and speeds up, landing on the hit.
func _swing_shot() -> Vector2:
	var since := _swing_t()
	if since >= SWING[1] or _side == "":
		return Vector2.INF
	return (m.pos() + _cuff()).lerp(_aim + Vector2(0, -8), pow(maxf(0.0, since) / SWING[1], 1.4)) + home.world.origin


func _shot(on: CanvasItem, at: Vector2, angle: float) -> void:
	IrisSheet.put(on, "shot", posmod(int(FxSheet.r(angle / (PI / 8.0))), 16) * 6 + int(now * 14.0) % 6, FxSheet.rv(at))


func lights(on: DarkLights) -> void:
	if view == null or m.dead:
		return
	var beat := SanctumLook.beat(now)
	if iris.fires_lit > 0.3:
		for i in 2:
			on.add(view.position + _fire(i) + Vector2(0, iris.fire_h[i] * 0.4), FxSheet.r(30.0 * iris.fires_lit * beat), 26, 0)
	var s := _swing_shot()
	if s != Vector2.INF:
		on.add(s, FxSheet.r(22.0 * beat), 20, 0)


static func warm() -> Array[Texture2D]:
	IrisSheet.load_all()
	return [IrisSheet.tex]
