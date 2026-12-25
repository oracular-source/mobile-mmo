extends BossLook
## The Boar Boss's charge (js/boarboss.js bcFrame, bcFloor, bcClock; his tusk gore and his death are ordinary pictures in his
## own sheet, js/boar2.js). Every pose is a picture; only the streak along his locked lane is drawn live. The words and the
## shakes that go with it: boss_words.gd.

const DUST := [Color("#8a7f70"), Color("#6e6458")]
const STREAK := Color("#c8b89a")
const STREAK_FROM := 10.0             # px ahead of his feet, a dash every 3 px, fainter toward the end
const STREAK_STEP := 3.0
const CRASH_S := 0.16                 # the picture of the hit itself, before the dazed sway

var b: BoarBoss


func begin() -> void:
	b = m.boss as BoarBoss


func heard(kind: StringName, d: Dictionary) -> void:
	if d.get("mob", -1) != m.id:
		return
	var at := home.spot(m)
	match kind:
		&"boar_locked":
			home.specks.burst(at + Vector2(-d.lane.x * 8.0, -2), DUST[0], 10, true)
		&"boar_crash":
			home.specks.burst(at + b.lane * BoarBoss.front(b.lane) + Vector2(0, -6), DUST[0], 16, true)
		&"boar_charge_hit":
			var p := state.player(d.player)
			if p:
				home.specks.burst(home.spot(p) + Vector2(0, -4), STREAK, 12)


## The dust trail while he runs, and what his hooves throw ahead as he skids.
func tick(dt: float) -> void:
	if gone or m.dead:
		return
	var often := minf(1.0, dt * 60.0)                  # the web game's chances are per 1/60 s
	var at := home._drawn_at(m)
	if b.phase == &"run" and randf() < 0.8 * often:
		home.specks.add(at.x - b.lane.x * 14.0 + randf_range(-8, 8), at.y - 1.0 - b.lane.y * 6.0 + randf_range(-2, 2),
			-b.lane.x * 10.0 + randf_range(-4, 4), randf_range(-12, -6), randf_range(0.5, 0.8), DUST[randi() % 2])
	elif b.phase == &"skid" and b.t < 0.3 and randf() < 0.6 * often:
		home.specks.add(at.x + b.lane.x * 10.0 + randf_range(-7, 7), at.y - 1.0, b.lane.x * 14.0, -8.0, 0.5, DUST[0])


func body(v: ActorView) -> bool:
	if m.dead or gone:
		return false
	if b.phase == &"back":                             # he keeps his eyes on you as he trots off
		var foe := Bosses.foe(state, m, null)
		if foe:
			v._follow((foe.pos() - m.pos()).angle(), deg_to_rad(6.0))
	elif b.locked and b.phase != &"":
		v._d = SpriteSet.ORDER[posmod(roundi(b.lane.angle() / (PI / 4.0)), 8)]
	if b.phase == &"stun" and b.t < CRASH_S:
		return _pose(v, "charge_crash", 0.0)
	if b.phase == &"stun":
		return _pose(v, "charge_stun", b.t - CRASH_S)
	if m.stun > 0.0:                                   # stunned by a player: the same dazed sway
		return _pose(v, "charge_stun", state.time)
	match b.phase:
		&"open": return _pose(v, "charge_open", b.t)
		&"run": return _pose(v, "charge_run", b.t)
		&"wind": return _pose(v, "charge_wind", b.t)
		&"skid": return _pose(v, "charge_skid", b.t, false)
		&"back":                                       # the trot played backwards
			var e := v.pics.dir(v._d)
			v._show(e.walk[3 - SpriteSet.frame_at(v.pics.walk_frames_s, b.t, true) % 4], e.anchor, e.shadow, e.shadow_off)
			return true
	return false


func _pose(v: ActorView, move: String, t: float, loop := true) -> bool:
	var mv: Dictionary = v.pics.moves[move]
	var e := v.pics.dir(v._d)
	v._show(mv.views[v._d][SpriteSet.frame_at(mv.frame_s, t, loop)], e.anchor, e.shadow, e.shadow_off)
	return true


func busy(layer: int) -> bool:
	return layer == FxKind.FLOOR and b.phase == &"wind" and b.locked and not m.dead and not gone


## The faint streak along his locked lane, on the floor under everyone: where not to stand.
func draw(on: CanvasItem, _layer: int) -> void:
	var at := home._drawn_at(m)
	var k := minf(1.0, (b.t - BoarBoss.FOLLOW) / 0.15)
	var s := STREAK_FROM
	while s < b.lane_len:
		var q := FxSheet.rv(at + b.lane * s)
		FxSheet.px(on, q.x, q.y, 2, 1, FxSheet.see(STREAK, 0.22 * k * (1.0 - s / b.lane_len * 0.7)))
		s += STREAK_STEP
