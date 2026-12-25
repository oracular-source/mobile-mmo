class_name KingLook
extends BossLook
## The Skeleton King (js/king8.js, KING2; the throw: js/anim.js boneLaunch, boneEnd): tears out a rib and throws it, and the
## gap stays until he heals; at half health tears off his head, holds it up and fights on; falls apart when he dies.
## His ordinary pictures are assets/boss1/boss1.png; everything else is king_moves.png (king_pics.gd).

const RIP := SkeletonKing.RIP
const OUT := SkeletonKing.OUT
const RIP_SHOW := 0.74            # K8_SHOW: the rip's last pictures play on while he may already act
const LIE := 4.0                  # K8_LIE: how long his bones, cape and crown lie there
const BATS_HOME := 0.45           # KH_BACK: a bat's flight back into his neck
const LUNGE_MAX := 17.0           # boss8.js B8_LUNGE, B8_EDGE
const EDGE := 6.0
const VIOLET := Color("#b48cff")
const GRAVE := Color("#6a4a9a")
const BONE := [Color("#ece4cc"), Color("#c8bfa6"), Color("#8c8272")]
const RIB := [Color("#c8bfa6"), Color("#ece4cc"), Color("#ece4cc"), Color("#c8bfa6"), Color("#c8bfa6"), Color("#8c8272")]
const INK := Color("#0b0a0f")

var king: SkeletonKing
var ribs := 0                     # torn out so far (0-3)
var _torn := false                # this throw's rib is out
var _hurl_at := -9.0
var _hurl_h := ""                 # "h" = thrown headless
var _swing_at := -9.0
var _aim := Vector2.INF           # who he swings at, map px
var _d := "s"
var _gap: Sprite2D                # the ribs that are gone, over his picture
var _light: Node2D                # grave-light round the rib: added to what is under it, so it has a node of its own
var _bone := {}                   # the rib in flight
var _bits: Array[Dictionary] = [] # ribs and splinters on their way down
var _fall := {}                   # his death


func begin() -> void:
	KingPics.ready()
	king = m.boss as SkeletonKing
	_light = Node2D.new()
	_light.visible = false
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_light.material = add
	_light.draw.connect(_draw_light)
	home.world.add_child(_light)
	home.world.move_child(_light, home._layers[2].get_index())       # over the dark, under the rib in flight


static func warm() -> Array[Texture2D]:
	KingPics.ready()
	return [KingPics.tex]


func leave() -> void:
	if is_instance_valid(_gap):   # his view may have gone first, and it with him
		_gap.queue_free()
	if is_instance_valid(_light):
		_light.queue_free()


func done() -> bool:
	return _fall.is_empty() and _bone.is_empty() and _bits.is_empty()


func busy(layer: int) -> bool:
	match layer:
		FxKind.LIT:
			return not _bone.is_empty() or not m.dead and king.head_on \
				or not _fall.is_empty() and _fall.t < _fall.on0
		FxKind.OVER:
			return not _bits.is_empty() or not _fall.is_empty()
	return not _fall.is_empty()


# ---------- What happened ----------

func heard(kind: StringName, d: Dictionary) -> void:
	if d.get("mob", -1) != m.id:
		return
	match kind:
		&"boss_cast":
			_torn = false
			_hurl_at = -9.0
		&"mob_swing":
			_swing_at = state.time
		&"bone_launch":
			_launch(d)
		&"bone_land":
			if not _bone.is_empty():
				_bone["out"] = d.how
			var p := state.player(d.player)
			if p and d.how != &"miss":
				home.specks.burst(home.spot(p) + Vector2(0, -8), Color("#e8e0c8"), 8)
		&"king_whole":
			ribs = 0
		&"king_bats_home":
			_die(d.back)


func _off() -> bool:
	return king.head_on and king.head_t >= OUT


func _hand() -> Vector2:
	return KingPics.spot("hhand" if _off() else "hand", _d)


## anim.js boneLaunch: from his raised hand to whoever it's for, or short of them if they are out of range.
func _launch(d: Dictionary) -> void:
	_hurl_at = state.time
	_hurl_h = "h" if _off() else ""
	var p := state.player(d.player)
	var to := p.pos() + Vector2(0, -8) if p else m.pos()
	if d.far and p:
		to = m.pos() + (p.pos() - m.pos()).normalized() * SkeletonKing.RANGE
	_bone = {"from": home._drawn_at(m) + _hand(), "to": to + home.world.origin, "who": null if d.far else p, "t": 0.0, "life": d.secs, "spin": m.dir}


# ---------- Every frame ----------

func tick(dt: float) -> void:
	if not m.dead and m.state == &"idle" and m.hp >= m.maxhp and king.cast.is_empty():
		ribs = 0                  # home and healed: whole again
	if not m.dead:
		_glow_bits(dt)
	if not _bone.is_empty():
		_fly(dt)
	var i := 0
	while i < _bits.size():
		var f := _bits[i]
		f.t += dt
		if f.t >= f.life:
			_bits.remove_at(i)
			continue
		if f.at.y < f.floor:
			f.ang += f.va * dt
		f.v.y += 160.0 * dt
		f.at += f.v * dt
		if f.at.y > f.floor:
			f.at.y = f.floor
			f.v *= Vector2(0.5, -0.35)
		i += 1
	if not _fall.is_empty():
		_falling(dt)
	_light.visible = not _bone.is_empty() or not m.dead and _holding()
	if _light.visible:
		_light.queue_redraw()


func _draw_light() -> void:
	if not _bone.is_empty():
		_glow(_light, _bone_at(_bone.t), 8.0, 0.22)
	elif _holding():
		var p := clampf(king.cast.t / king.cast.dur, 0.0, 1.0)
		_glow(_light, home._drawn_at(m) + _hand(), 4.0 + p * 4.0, 0.1 + p * 0.14)


## Grave-light gathering into the rib in his hand, and rising off his open neck.
func _glow_bits(dt: float) -> void:
	var often := dt * 60.0
	if _holding():
		var p := clampf(king.cast.t / king.cast.dur, 0.0, 1.0)
		if randf() < (0.3 + p * 0.5) * often:
			var out := Vector2.from_angle(randf() * TAU) * randf_range(8, 14)
			var at := home._drawn_at(m) + _hand() + out
			home.specks.add(at.x, at.y, -out.x * 2.5, -out.y * 2.5, 0.35, VIOLET)
	if king.head_on and king.head_t >= RIP:
		_neck_smoke(home._drawn_at(m) + _neck(), often)


func _neck_smoke(at: Vector2, often: float) -> void:
	if randf() < 0.25 * often:
		home.specks.add(at.x + randf_range(-1, 1), at.y - 1, randf_range(-3, 3), -12, 0.45, Color("#9a6aff") if randf() < 0.5 else Color("#5a3f8a"))


func _neck() -> Vector2:
	return KingPics.spot("neck", "s" if king.head_t < OUT else _d)


## The rib is out and up in his hand.
func _holding() -> bool:
	return _torn and not king.cast.is_empty() and not king.cast.thrown and king.cast.t >= KingPics.ends.cast[1]


# ---------- His body (king8.js k8Frame) ----------

func body(v: ActorView) -> bool:
	if m.dead or v.gone:
		v.modulate.a = 0.0        # his death is drawn in the layers
		return true
	if not is_instance_valid(_gap):
		_gap = Sprite2D.new()
		_gap.centered = false
		v.add_child(_gap)
	_turn(v)
	var now := state.time
	var h := "h" if _off() else ""
	var wait: float = KingPics.ends.slam[int(KingPics.info.wind) - 1]
	var swing := now - _swing_at
	var swinging: bool = swing < KingPics.ends.slam[-1] - wait
	var winding: bool = m.near and m.atk > 0.0 and m.atk < wait and king.cast.is_empty()
	if king.head_on and (king.head_t < OUT or king.head_t < RIP + RIP_SHOW and not m.moved and not swinging and not winding and king.cast.is_empty()):
		_d = "s"
		v._d = "s"
		_pose(v, "headoff_%d" % _head_at(king.head_t))
	elif m.stun > 0.0 or m.mez > 0.0:
		_hurl_at = -9.0
		_move(v, "hidle" if h else "stand", 0)
	elif _throwing(v, h, now):
		pass
	elif swinging:
		_slam(v, h, KingPics.at("slam", wait + swing))
	elif winding:
		_slam(v, h, mini(int(KingPics.info.wind) - 1, KingPics.at("slam", wait - m.atk)))
	elif m.moved:
		_move(v, h + "walk", KingPics.loop(h + "walk", now))
	else:
		_move(v, h + "idle", KingPics.loop(h + "idle", now))
	return true


## Faces whoever he throws or swings at, the way he walks, or whoever he is after (boss8.js b8View).
func _turn(v: ActorView) -> void:
	var to := Vector2.ZERO
	var who: Actor = null
	if not king.cast.is_empty():
		who = state.player(king.cast.who)
	elif m.state == &"chase":
		who = Combat.victim(state, m)
	if who:
		_aim = who.pos()
	if m.moved and king.cast.is_empty():
		to = m.face
	elif who:
		to = who.pos() - m.pos()
	v._d = _d
	if to.length() > 0.01:
		v._follow(to.angle(), deg_to_rad(6.0))
	_d = v._d


## Gripping it, shuddering until the rip, off, up high, down (k8HeadAt).
static func _head_at(e: float) -> int:
	if e < 0.22:
		return 1
	if e < RIP:
		return 2 if int(e * 9.0) % 2 else 3
	return 4 if e < RIP + 0.14 else 5 if e < RIP + 0.4 else 6


## The Bone Throw: in at his ribs, crack, held up shaking (harder as the throw comes), thrown, and the follow-through.
func _throwing(v: ActorView, h: String, now: float) -> bool:
	var e: PackedFloat32Array = KingPics.ends.cast
	var c := king.cast
	if not c.is_empty():
		if not _torn and c.t >= e[0]:
			_torn = true
			ribs = mini(3, ribs + 1)
			home.specks.bits(home.spot(m) + Vector2(0, -16), [BONE[0], BONE[1], VIOLET], 5, 14, 5, 0.4)
		var go: float = c.dur - SkeletonKing.FLIGHT
		if not c.thrown:
			var i := 0 if c.t < e[0] else 1
			if c.t >= e[1]:
				i = 2 + int((c.t - e[1]) / (0.07 if go - c.t < 0.5 else 0.22)) % 2
			_move(v, h + "cast", i)
			return true
	var t := now - _hurl_at
	if t < e[5] - e[3] and _hurl_h == h:
		_move(v, h + "cast", 4 if t < e[4] - e[3] else 5)
		return true
	return false


## A swing, with the lurch that puts his sword on whoever it is for (boss8.js b8Lunge). Drawn only: he never moves.
func _slam(v: ActorView, h: String, i: int) -> void:
	var by := Vector2.ZERO
	if _aim != Vector2.INF:
		var a := _aim - m.pos()
		by = a - a.normalized() * EDGE - KingPics.spot("htip" if h else "tip", _d) - Vector2(0, float(KingPics.info.aimUp))
		by = by.limit_length(LUNGE_MAX) * _lurch(i) * (0.25 if a.y < 0.0 else 1.0)
	_move(v, h + "slam", i, FxSheet.rv(by))


static func _lurch(i: int) -> float:
	var wind := int(KingPics.info.wind)
	var hit := int(KingPics.info.hit)
	if i < wind:
		return -0.15 * i / maxf(1.0, wind - 1.0)
	if i <= hit:
		return minf(1.0, (i - wind + 1.0) / maxf(1.0, hit - wind))
	return maxf(0.0, 1.0 - float(i - hit) / (KingPics.ends.slam.size() - hit))


func _move(v: ActorView, mv: String, i: int, by := Vector2.ZERO) -> void:
	_pose(v, "%s_%s_%d" % [_d, mv, i], by, mv, i)


## Shows one picture, and the ribs that are gone from it.
func _pose(v: ActorView, n: String, by := Vector2.ZERO, mv := "", i := 0) -> void:
	var gone_ribs: Variant = KingPics.info.ribs[n][ribs - 1] if ribs > 0 and KingPics.info.ribs.has(n) else null
	if gone_ribs is Dictionary:
		n = gone_ribs.full
	var dark := KingPics.piece("shadow")
	if KingPics.info.rects.has(n):
		v._show(KingPics.piece(n), KingPics.anchor(n), dark, Vector2(-9, -1) + by, by)
	else:                         # whole, head on: the ordinary sheet
		var e := v.pics.dir(_d)
		var wind: int = e.wind.size()
		var tex: Texture2D = (e.wind[i] if i < wind else e.swing[i - wind]) if mv == "slam" else e[mv][i]
		v._show(tex, e.anchor, dark, Vector2(-9, -1) + by, by)
	_gap.visible = gone_ribs is String
	if _gap.visible:
		_gap.texture = KingPics.piece(gone_ribs)
		_gap.position = by - KingPics.anchor(gone_ribs)


# ---------- The rib in the air ----------

func _bone_at(t: float) -> Vector2:
	var p := minf(1.0, t / _bone.life)
	return _bone.from.lerp(_bone.to, p) - Vector2(0, sin(PI * p) * 14.0)


func _fly(dt: float) -> void:
	_bone.t += dt
	if _bone.who:
		_bone.to = home._drawn_at(_bone.who) + Vector2(0, -8)
	var at := _bone_at(_bone.t)
	if randf() < 0.8 * dt * 60.0:
		home.specks.add(at.x + randf_range(-1, 1), at.y + randf_range(-1, 1), randf_range(-4, 4), randf_range(-6, 2),
			randf_range(0.25, 0.5), Color("#9a7cc8") if randf() < 0.35 else BONE[2])
	if _bone.t >= _bone.life and (_bone.has("out") or _bone.t >= _bone.life + 0.1):
		_land(at)


## It cracks apart on you, glances off, or clatters to the ground and lies there a moment.
func _land(at: Vector2) -> void:
	match _bone.get("out", &"miss"):
		&"hit":
			home.specks.bits(at, [BONE[1], BONE[2], BONE[2], Color("#5a4486")], 12, 34, 10)
			for k in 3:
				_bits.append({"at": at, "v": Vector2(randf_range(-40, 40), -randf_range(25, 50)), "floor": _bone.to.y + 8.0 + randf_range(-2, 3),
					"ang": randf() * TAU, "va": randf_range(-14, 14), "n": 3 if k else 5, "t": 0.0, "life": randf_range(0.9, 1.4)})
		&"dodge":
			_bits.append({"at": at, "v": Vector2(50.0 if at.x > _bone.from.x else -50.0, -60), "floor": at.y + 10.0, "ang": 0.0, "va": 18.0, "n": 6, "t": 0.0, "life": 1.2})
			home.specks.bits(at, [BONE[2]], 5, 18, 4)
		_:
			_bits.append({"at": at, "v": Vector2(_bone.spin * 14.0, -30), "floor": at.y + 6.0, "ang": 0.0, "va": 12.0, "n": 6, "t": 0.0, "life": 1.3})
			home.specks.bits(at + Vector2(0, 6), [Color("#6e6458"), Color("#8a7f70")], 6, 14, 4)
	_bone = {}


## The rib at any angle, on whole pixels, a black line round it (k8Rib).
static func _rib(on: CanvasItem, at: Vector2, ang: float, a := 1.0, n := 6) -> void:
	var c := cos(ang)
	var s := sin(ang)
	var ink := FxSheet.see(INK, a)
	for lap in 2:
		for i in n:
			var u := i - (n - 1) / 2.0
			var b := 0.09 * (u * u - 6.0)      # a slight bow
			var q := FxSheet.rv(at + Vector2(c * u - s * b, s * u + c * b))
			if lap:
				KingPics.px(on, q.x, q.y, 1, 1, FxSheet.see(RIB[i], a))
			else:
				KingPics.px(on, q.x - 1, q.y, 3, 1, ink)
				KingPics.px(on, q.x, q.y - 1, 1, 3, ink)


## A soft round light, twice as strong in the middle (anim.js boneGlow).
static func _glow(on: CanvasItem, at: Vector2, r: float, a: float) -> void:
	at = FxSheet.rv(at)
	_disc(on, at, r, FxSheet.see(GRAVE, a))
	_disc(on, at, r * 0.5, FxSheet.see(GRAVE, a * 1.4))


static func _disc(on: CanvasItem, at: Vector2, r: float, c: Color) -> void:
	for y in range(-ceili(r), ceili(r)):
		var half := roundf(sqrt(maxf(0.0, r * r - (y + 0.5) * (y + 0.5))))
		if half > 0.0:
			KingPics.px(on, at.x - half, at.y + y, half * 2.0, 1, c)


# ---------- His death (king8.js k8DeathStart, k8DeathTick, k8DeathDraw) ----------
# His living bats fly home into his neck first, then he staggers, his knees go, bones and cape drop, the skull lands and
# crumbles, and last the crown falls. Killed before his head came off: the same with his head on.

func _die(back: Array) -> void:
	var n := "death" if _off() else "death_on"
	var e: PackedFloat32Array = KingPics.ends[n]
	var o := home.world.origin
	var on0: float = BATS_HOME + (back.size() - 1) * SkeletonKing.STAGGER + 0.1 if not back.is_empty() else 0.0
	var wall := state.map.blocked(m.x - 34, m.y + 5) or state.map.blocked(m.x - 24, m.y + 5)
	_fall = {"n": n, "head_on": king.head_on, "ribs": ribs, "at": home._drawn_at(m), "back": back.map(func(b: Vector2) -> Vector2: return b + o),
		"on0": on0, "sword0": e[1], "skid": 16.0 if wall else 0.0, "t": 0.0, "life": on0 + e[-1] - 1.5 + LIE, "bats_in": 0, "said": 0}


func _falling(dt: float) -> void:
	var f := _fall
	f.t += dt
	var neck: Vector2 = f.at + KingPics.spot("neck", "s")
	if f.head_on and f.t < f.on0:
		_neck_smoke(neck, dt * 60.0)
	while f.bats_in < f.back.size() and f.t >= BATS_HOME + f.bats_in * SkeletonKing.STAGGER:
		f.bats_in += 1
		home.specks.bits(neck, [Color("#9a6aff"), Color("#2a2034"), VIOLET], 4, 10, 2, 0.5)
	var e: PackedFloat32Array = KingPics.ends[f.n]
	var t: float = f.t - f.on0
	# Dust as each thing comes down, in this order: he falls, the sword hits, the skull goes to dust in three, the crown.
	var beats := [e[2], f.sword0 + KingPics.ends.dsword[int(KingPics.info.swordHit) - 1], e[6], e[7], e[8], e[9]]
	for i in beats.size():
		if t < beats[i] or f.said & (1 << i):
			continue
		f.said |= 1 << i
		match i:
			0:
				home.specks.bits(f.at + Vector2(0, -8), BONE, 8, 24, 10, 0.7)
				home.specks.bits(f.at, [Color("#5e5662"), BONE[2], Color("#3d2a63")], 8, 18, 4, 0.9)
			1:
				home.specks.bits(f.at + Vector2(-26 + f.skid, 6), [Color("#9298ac"), Color("#d4d8e2")], 4, 14, 5, 0.5)
			5:
				home.specks.bits(f.at + Vector2(18, 0), [Color("#e4cc74"), BONE[2]], 3, 10, 4, 0.4)
			_:
				home.specks.bits(f.at + Vector2(18, -2), [BONE[0], BONE[1], BONE[2], Color("#4e4658")], 5, 11, 4, 0.6)
	if f.t >= f.life:
		_fall = {}


## Each bat's way home: fn(where its skull is, which one).
func _homing(fn: Callable) -> void:
	var neck: Vector2 = _fall.at + KingPics.spot("neck", "s")
	for i: int in _fall.back.size():
		var u := clampf((_fall.t - i * SkeletonKing.STAGGER) / BATS_HOME, 0.0, 1.0)
		if u < 1.0:
			var from: Vector2 = _fall.back[i] + Vector2(0, -KingBatLook.LIFT - 4)
			var side := 6.0 if i % 2 else -6.0
			fn.call(FxSheet.rv(from.lerp(neck, u * u) + Vector2(sin(u * PI) * side, -sin(u * PI) * 8.0)), i)


## Standing or falling he is over everyone; once the cape is down he lies with the floor, under everyone's feet. The sword
## topples on its own clock, over the heap.
func _draw_fall(on: CanvasItem, floor_layer: bool) -> void:
	var f := _fall
	var t: float = f.t - f.on0
	var a := clampf((f.life - f.t) / 0.5, 0.0, 1.0)
	var i := KingPics.at(f.n, t) if t > 0.0 else 0
	if (i >= 4) == floor_layer:
		if i < 3:
			KingPics.put(on, "shadow", f.at, a)
		var n := "%s_%d" % [f.n, i]
		var gap: Variant = KingPics.info.ribs[n][f.ribs - 1] if f.ribs > 0 and KingPics.info.ribs.has(n) else null
		KingPics.put(on, gap.full if gap is Dictionary else n, f.at, a)
		if gap is String:
			KingPics.put(on, gap, f.at, a)
	var u: float = t - f.sword0
	if u >= 0.0:
		var j := KingPics.at("dsword", u)
		if (j >= int(KingPics.info.swordHit)) == floor_layer:
			KingPics.put(on, "dsword_%d" % j, f.at + Vector2(roundf(f.skid * clampf((j - 2) / 3.0, 0.0, 1.0)), 0), a)
	if t < 0.0 and not floor_layer:
		_homing(func(at: Vector2, b: int) -> void: KingPics.put(on, KingPics.flap(state.time, b), at))


# ---------- The layers ----------

func draw(on: CanvasItem, layer: int) -> void:
	match layer:
		FxKind.FLOOR:
			_draw_fall(on, true)
		FxKind.OVER:
			if not _fall.is_empty():
				_draw_fall(on, false)
			for f in _bits:
				_rib(on, f.at, f.ang, clampf((f.life - f.t) / 0.3, 0.0, 1.0), f.n)
		FxKind.LIT:
			_draw_lit(on)


func _draw_lit(on: CanvasItem) -> void:
	if not _fall.is_empty() and _fall.t < _fall.on0:
		if _fall.head_on:
			_neck_glow(on, _fall.at + KingPics.spot("neck", "s"), _fall.t)
		_homing(func(at: Vector2, _b: int) -> void: KingPics.eyes(on, at))
	if not m.dead:
		var at := home._drawn_at(m)
		if king.head_on:
			var e := king.head_t
			if e < RIP:           # light leaks between his ribs before the rip
				var p := e / RIP
				KingPics.px(on, at.x - 5, at.y - 21, 11, 9, FxSheet.see(Color("#9a6aff"), (0.06 + 0.2 * p) * (0.7 + 0.3 * sin(e * 18.0))))
			else:
				_neck_glow(on, at + _neck(), e)
	if not _bone.is_empty():
		var b := _bone
		var under := FxSheet.rv(b.from.lerp(b.to, minf(1.0, b.t / b.life)))
		KingPics.px(on, under.x - 3, under.y + 9, 7, 2, Color(0, 0, 0, 0.35))
		for k: int in [2, 1]:     # a fading blur behind it as it spins
			var q: float = b.t - k * 0.022
			_rib(on, _bone_at(q), q * 22.0 * b.spin, 0.15 * (3 - k))
		_rib(on, _bone_at(b.t), b.t * 22.0 * b.spin)


static func _neck_glow(on: CanvasItem, at: Vector2, e: float) -> void:
	KingPics.px(on, at.x - 1, at.y - 1, 3, 3, FxSheet.see(VIOLET, 0.22 + 0.12 * sin(e * 9.0)))
