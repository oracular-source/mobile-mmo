class_name MonkLook
extends BossLook
## What Dungeon 1's two monks share on screen (js/boss8.js, js/anim.js flipDraw): the whole body surging in on the strike so the
## weapon lands on you, his cast held and let go, leaving at a quarter of his health and, in Brother Iris's finale, dying for
## good. Walking, idling and standing are the ordinary pictures.
## Leaving and dying are played here, not by his ActorView: he is out of GameState.mobs the same tick.

const DIR := "res://assets/monks/"
const NEARER := 6.0

static var tex: Texture2D           # the floor bits' sheet (tools/godot_export_monks.py)
static var info := {}

var pics: SpriteSet
var strike: Dictionary              # where his weapon's tip lands in each view
var _cast := {}                     # the cast on his bar last frame
var _let_go := -9.0                 # game time his cast went off
var _aim := Vector2.ZERO            # to whoever he swings at
var _gone_at := Vector2.INF         # where he left or fell; INF = still here
var _t := 0.0                       # seconds into that
var _move := {}                     # its frames: {f: [Texture2D], s: seconds of each, alpha, hold, fade, shadow, falls}
var _secs := 0.0


func begin() -> void:
	wades = false                   # the water round him is in his own pictures (render.js:1826)
	if tex == null:
		tex = load(DIR + "monks.png")
		info = JSON.parse_string(FileAccess.get_file_as_string(DIR + "monks.json"))
	strike = info.strike[String(m.type)]
	pics = SpriteSet.get_set("res://assets/%s/%s.json" % [m.type, m.type])


static func warm() -> Array[Texture2D]:
	return [load(DIR + "monks.png")] as Array[Texture2D]


func heard(kind: StringName, d: Dictionary) -> void:
	if kind == &"boss_vanished" and d.mob == m.id:
		var mv: Dictionary = pics.moves.vanish
		_leave({"f": mv.views.e, "s": mv.frame_s, "alpha": mv.alpha, "hold": 0.0, "fade": 0.0, "shadow": 0.0, "falls": false})


func _leave(move: Dictionary) -> void:
	_move = move
	_secs = SpriteSet._sum(move.s)
	_t = 0.0
	_gone_at = FxSheet.rv(home.spot(m))


func tick(dt: float) -> void:
	if _gone_at != Vector2.INF:
		_t += dt
		return
	if m.dead and not m.boss.vanished:       # the finale: for good this time
		_leave({"f": pics.dead.e, "s": pics.dead_frame_s, "alpha": pics.dead_alpha, "hold": pics.dead_hold_s, "fade": pics.dead_fade_s,
			"shadow": -pics.dead_shadow_off.x, "falls": true})
	var c: Dictionary = m.boss.cast
	if c.is_empty() and not _cast.is_empty() and _cast.t >= _cast.dur:
		_let_go = state.time
	_cast = c


func done() -> bool:
	return _gone_at == Vector2.INF or _t >= _secs + float(_move.hold) + float(_move.fade)


# ---------- his body (boss8.js b8Frame) ----------

func body(v: ActorView) -> bool:
	if v.model != m:
		return false
	var hide := v.gone or _gone_at != Vector2.INF or m.dead or m.climb > 0.0       # climb: still taking shape in the finale
	v._body.visible = not hide
	v.y_sort_enabled = false
	if hide:
		v._shadow.visible = false
		if v.gone:
			v.modulate.a = 0.0               # nothing of him left there: his view can go
		return true
	var foe := Combat.victim(state, m)
	if m.stun > 0.0 or m.mez > 0.0:
		_show(v, v.pics.dir(v._d).stand[0])
		return true
	var c: Dictionary = pics.casts[String(m.boss.kind)]
	if not m.boss.cast.is_empty():
		if foe:
			v._follow((foe.pos() - m.pos()).angle(), deg_to_rad(6.0))
		var hold: Array = c.hold[v._d]
		_show(v, hold[ActorView._cast_beat(c, hold.size(), m.boss.cast)])
		return true
	var since := state.time - _let_go
	if since < float(c.total):
		_show(v, c.release[v._d][SpriteSet.frame_at(c.release_s, since, false)])
		return true
	var e: Dictionary = v.pics.dir(v._d)
	since = state.time - m.pose_at
	if m.pose == &"swing" and since < pics.swing_total:
		if foe and since < 0.04:
			_aim = foe.pos() - m.pos()
		_strike(v, e.swing, SpriteSet.frame_at(pics.swing_s, since, false), e.wind.size())
		v.y_sort_enabled = true          # over whoever he hits (render.js sortY): only his body sorts as if 6 px nearer
		v._body.position.y += NEARER
		v._body.offset.y -= NEARER
		return true
	if m.state == &"chase" and not m.moved and m.near and m.atk < pics.wind_total:
		if foe:
			_aim = foe.pos() - m.pos()
		_strike(v, e.wind, SpriteSet.frame_at(pics.wind_s, pics.wind_total - m.atk, false), 0)
		return true
	return false


func _show(v: ActorView, pic: Texture2D, nudge := Vector2.ZERO) -> void:
	var e: Dictionary = v.pics.dir(v._d)
	v._show(pic, e.anchor, e.shadow, e.shadow_off + nudge, nudge)


## b8Lunge: he stops a stride away, so on the strike all of him surges in until the weapon's tip is on the near side of whoever
## he swings at, and settles back. Only a quarter as far at someone above him, or he'd cover them.
func _strike(v: ActorView, frames: Array, k: int, before: int) -> void:
	var i := k + before
	var tip: Array = strike.tip[v._d]
	var u := _aim / maxf(1.0, _aim.length()) * float(strike.edge)
	var to := (_aim - u - Vector2(tip[0], tip[1] + float(strike.aim_up))).limit_length(float(strike.px))
	var hit := float(strike.hit)
	var wind := float(strike.wind)
	var n := float(pics.wind_s.size() + pics.swing_s.size())
	var in_by := -0.15 * i / (wind - 1.0) if i < wind else minf(1.0, (i - wind + 1.0) / (hit - wind)) if i <= hit else 1.0 - (i - hit) / (n - hit)
	_show(v, frames[k], FxSheet.rv(to * in_by * (0.25 if _aim.y < 0.0 else 1.0)))


# ---------- leaving and falling (anim.js flipDraw) ----------

## While he falls he is over everyone; what is left of him lies on the floor under you.
func _layer_now() -> int:
	return FxKind.FLOOR if _move.falls and _t >= _secs - float(_move.s[-1]) else FxKind.OVER


func _leaving(layer: int) -> bool:
	return _gone_at != Vector2.INF and layer == _layer_now() and not done()


func busy(layer: int) -> bool:
	return _leaving(layer)


func draw(on: CanvasItem, layer: int) -> void:
	if not _leaving(layer):
		return
	var last := float(_move.s[-1])
	var i := SpriteSet.frame_at(_move.s, _t, false)
	var a := 1.0
	if i == _move.f.size() - 1:
		var e := _t - (_secs - last)
		a = clampf(1.0 - (e - last - float(_move.hold)) / float(_move.fade), 0.0, 1.0) if _move.fade > 0.0 else maxf(0.0, 1.0 - e / last)
	if _move.shadow > 0.0:
		var c := Color(0, 0, 0, 0.5 * a * maxf(0.0, 1.0 - _t / (_secs + _move.hold + _move.fade)))
		var r: float = _move.shadow
		FxSheet.px(on, _gone_at.x - r, _gone_at.y - 1, r * 2 + 1, 2, c)
		FxSheet.px(on, _gone_at.x - r + 1, _gone_at.y + 1, r * 2 - 1, 1, c)
	if not _move.alpha.is_empty():
		a *= float(_move.alpha[i])
	on.draw_texture(_move.f[i], _gone_at - pics.dir("s").anchor, Color(1, 1, 1, a))


## Picture i of a kind on the floor sheet, its spot at `at`.
static func put(on: CanvasItem, kind: String, i: int, at: Vector2, tint := Color.WHITE) -> void:
	var r: Array = info.pics[kind][i]
	on.draw_texture_rect_region(tex, Rect2(at.x + r[4], at.y + r[5], r[2], r[3]), Rect2(r[0], r[1], r[2], r[3]), tint)
