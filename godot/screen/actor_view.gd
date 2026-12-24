class_name ActorView
extends Node2D
## One player or monster on screen. Reads its model (position, face, dir, pose, pose_at, walk clock, stun) and picks
## the picture; never changes the model. The rules decide facing and the pose beat; this only maps them to a frame.
## No name over the head (owner rule). With no exported pictures it draws a coloured placeholder.

const LOOK_SLOTS: Array[StringName] = [&"weapon", &"offhand", &"chest", &"head", &"legs"]   # the slots that show on a player
const PLACEHOLDER := {&"rat": Color("#7a5a44"), &"beetle": Color("#3f5a3a"), &"ironshell": Color("#6d7076")}

var model: Actor
var pics: SpriteSet
var state: GameState
var origin := Vector2.ZERO
var gone := false                 # the rules removed it (a body): it plays its death out on its own clock, then fades
var hole := {}                    # the wall hole it is climbing out of (world_view.hole_near)
var _d := "se"                    # the 8-way view showing now
var _dead_t := -1.0               # real seconds since it fell (bodies outlive the model by a moment)
var _tuck_at := -INF               # game time he last pulled into his shell
var _phase := 0.0                 # idle loop phase (from the spawn spot, so a camp doesn't breathe in step)
var _shadow := Sprite2D.new()
var _body := Sprite2D.new()
# A player: his body (painted by his palette) and the gear over it (hero_set.gd).
var _hero: HeroSet
var _gear: Node2D                 # draws what his hands hold, over _body
var _worn: Array = [null]         # the item ids his look was last built from
var _hands := {}                  # "w" / "o" -> that item's sheet
var _mode := ""                   # what his hands hold: "", "w", "o", "wo"
var _act := ""                    # the move he's playing (a hero.json clip)
var _act_at := 0.0
var _act_end := false             # the last beats of a cast bar's move
var _punch := 0
var _frame := -1
var _shift := Vector2.ZERO
var _shade := Vector2(0, 5)    # his shadow: x off the feet, half width


func setup(m: Actor, s: GameState, o: Vector2, sprites: SpriteSet) -> void:
	model = m
	state = s
	origin = o
	pics = sprites
	_d = "se" if m.dir >= 0 else "sw"
	for sp in [_shadow, _body]:
		sp.centered = false
		add_child(sp)
	_shadow.modulate = Color(1, 1, 1, 1)
	if m is PlayerModel:
		_hero = HeroSet.of((m as PlayerModel).cls.id)
	if _hero:
		_body.texture = _hero.body
		_body.region_enabled = true
		var paint := ShaderMaterial.new()
		paint.shader = HeroSet.SHADER
		_body.material = paint
		_shadow.visible = false
		_gear = Node2D.new()
		_gear.draw.connect(func() -> void: _hero.draw_gear(_gear, _frame, _hands))
		add_child(_gear)
		s.events.listen(_heard)
	if m is MobModel:
		if pics and pics.moves.has("tuck"):
			s.events.listen(_glanced)
		_phase = fmod(absf((m as MobModel).hx * 0.37 + (m as MobModel).hy * 0.61), 3.0)
	update_view(0.0)


## Picture height in game pixels: where bars and numbers sit, and the tap room.
func height() -> float:
	return float(_hero.height) if _hero else float(pics.height) if pics else 12.0


## The side picture's width in game pixels (the web game's im.w), for the target ring.
func width() -> float:
	return pics.width if pics else 16.0


## Where the model stood before the last rules tick; the screen draws between that and now (rules tick 30 times a
## second, the screen up to 120), so walking is smooth instead of jumping every few frames.
var _prev := Vector2.INF
var alpha := 1.0


func remember() -> void:
	_prev = model.pos()


func smooth_pos() -> Vector2:
	var now := model.pos()
	if _prev == Vector2.INF or _prev.distance_to(now) > 24.0:   # first frame or a jump (respawn): no slide
		return now + origin
	return _prev.lerp(now, alpha) + origin


## Game px per screen px (1 / zoom), set by the slice. Bodies and the camera snap to whole SCREEN pixels, not whole
## game pixels: at zoom 4 the world then scrolls in quarter-pixel steps, so walking (diagonals most of all) glides
## instead of hopping a whole game pixel at a time. Every picture is still drawn crisp, pixel for pixel.
static var step := 1.0


func feet() -> Vector2:
	return (smooth_pos() / step).round() * step


func update_view(delta: float) -> void:
	position = feet()
	if model.pose == &"dead" or gone:
		_dead_t = 0.0 if _dead_t < 0.0 else _dead_t + delta
	else:
		_dead_t = -1.0
		modulate.a = 1.0
	if _hero:
		_show_hero(model as PlayerModel)
		return
	if pics == null:
		queue_redraw()
		if _dead_t >= 0.0:
			modulate.a = clampf(1.0 - _dead_t / 0.6, 0.0, 1.0)
		return
	_pick_dir()
	if model is MobModel:
		_show_mob(model as MobModel)
	else:
		_show_player(model as PlayerModel)


## 8 equal sectors on the rules' facing, staying in a sector until 6 degrees past its edge (no flicker).
func _pick_dir() -> void:
	var f := model.face
	if f.length() < 0.01:
		return
	var a := atan2(f.y, f.x)
	var cur := SpriteSet.ORDER.find(_d)
	var off := absf(wrapf(a - cur * PI / 4.0, -PI, PI))
	if cur < 0 or off > PI / 8.0 + deg_to_rad(6.0):
		_d = SpriteSet.ORDER[posmod(roundi(a / (PI / 4.0)), 8)]


func _show(tex: Texture2D, anchor: Vector2, shadow: Texture2D, shadow_off: Vector2, nudge := Vector2.ZERO) -> void:
	_body.texture = tex
	_body.offset = -anchor
	_body.position = nudge.round()
	_shadow.texture = shadow
	_shadow.position = shadow_off
	_shadow.visible = shadow != null


func _show_player(p: PlayerModel) -> void:
	var e := pics.dir(_d)
	var list: Array = e.walk if p.pose == &"walk" and not e.walk.is_empty() else e.stand
	var i := int(p.walk / pics.walk_frame_s) % list.size() if p.pose == &"walk" else 0
	_show(list[i], e.anchor, e.shadow, e.shadow_off)


# ---------- A player, from hero.json (render.js drawEnt, p8Img, p8Pose, p8Cast; anim.js animPlayer, deathDraw) ----------

func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and state:
		state.events.listeners.erase(_heard)
		state.events.listeners.erase(_glanced)


## A move starts: the rules landed one of his abilities. It plays to its end whatever his pose does meanwhile (a hit on
## him doesn't cut it short, as in the web game).
func _heard(kind: StringName, d: Dictionary) -> void:
	if kind != &"cast" or d.player != model.id:
		return
	var p := model as PlayerModel
	var a := p.ability(d.ability)
	var clip := _clip_of(p, a)
	if clip == "":
		return
	_act = clip
	_act_at = state.time
	_act_end = _hero.clips[clip].has("end")
	if not _act_end and not _hero.clips[clip].has("free"):
		_turn_to(state.mob(p.target_id))


## anim.js animPlayer, skillMove, punchPose: the main attack swings the weapon or throws the next punch; a skill plays its own.
func _clip_of(p: PlayerModel, a: AbilityDef) -> String:
	if a == null:
		return ""
	if a == p.main_attack():
		if _mode.contains("w"):
			return "main"
		_punch = _punch % (2 if _mode == "o" else 3) + 1     # the third is a cross with his off hand: not with a shield on it
		return "p%d" % _punch
	var id := String(a.id)
	if id == "cleave" and a.params.has("threatX"):
		id = "whirl"
	elif id == "cleave" and a.params.has("crack"):
		id = "sunder"
	elif id == "bash" and a.params.has("sweep"):
		id = "sweep"
	return id if _hero.clips.has(id) else ""


func _turn_to(t: MobModel) -> void:
	if t and not t.dead and t.pos() != model.pos():
		_d = SpriteSet.ORDER[posmod(roundi((t.pos() - model.pos()).angle() / (PI / 4.0)), 8)]


func _show_hero(p: PlayerModel) -> void:
	_dress(p)
	var side := 0 if p.dir >= 0 else 1
	if p.dead:
		_act = ""
		var k := _beat(_hero.clips.dead.t, state.time - p.dead_at)
		var x := -2.0 * p.dir if k == 2 else 0.0
		var slide := Vector2.ZERO
		if k > 2:                         # lying: a longer weapon slides him a little (deathImgs centres the turned picture)
			var q: Array = _hero.clips.dead.lie.get("%s|%s" % [_hands.get("w", ""), _hands.get("o", "")], [0, 0])
			slide = Vector2(q[0] * (1 if p.dir >= 0 else -1), q[1])
		_pose(_hero.clips.dead.f[_mode][side][k], Vector2(x, [5, 5, 6, 8, 8][k]), slide)
		return
	if p.sit:
		_act = ""
		_pose(_hero.clips.sit.f[_mode][side], Vector2(0, 5))
		return
	var step := int(p.walk * 6.0) % 4
	step = 1 if step == 1 else 2 if step == 3 else 0
	var leg := step + 1 if p.moved else 0
	var vi := SpriteSet.ORDER.find(_d)
	if p.casting():
		var a: AbilityDef = p.cast.a
		var c: Dictionary = _hero.clips.get(String(a.id), {})
		if c.has("at"):
			_act = ""
			var k := 0
			while k < c.at.size() - 1 and p.cast.time / a.cast_time >= float(c.at[k + 1]):
				k += 1
			_pose(c.f[_mode][vi][k][leg], Vector2(0, 5))
			return
	if _act != "":
		var c: Dictionary = _hero.clips[_act]
		var times: Array = c.end.t if _act_end else c.t
		var k := _beat(times, state.time - _act_at)
		if k < times.size():
			if c.has("turn"):
				vi = (vi + int(c.turn[k])) & 7
			_pose(c.f[_mode][vi][int(c.end.beats[k]) if _act_end else k][leg], Vector2(0, 5))
			return
		_act = ""
	_pick_dir()
	vi = SpriteSet.ORDER.find(_d)
	_pose(_hero.clips.stand.f[_mode][vi][step if p.moved else 0], Vector2(_hero.clips.stand.fo["w" if _mode.contains("w") else ""][vi], 5))


## Which beat of a list of beat lengths is on after t seconds; one past the last when it's over.
static func _beat(times: Array, t: float) -> int:
	var i := 0
	while i < times.size() and t >= float(times[i]):
		t -= float(times[i])
		i += 1
	return i


## His look follows what he wears, the moment it changes.
func _dress(p: PlayerModel) -> void:
	var same := _worn.size() == 5
	for i in 5:
		same = same and _worn[i] == p.worn.get(LOOK_SLOTS[i], {}).get("id", &"")
	if same:
		return
	_worn = LOOK_SLOTS.map(func(s: StringName) -> StringName: return p.worn.get(s, {}).get("id", &""))
	var look: Array = _worn.map(func(id: StringName) -> Dictionary: return _hero.items.get(String(id), {}))
	_hands = {}
	for i in 2:
		if look[i].has("sheet"):
			_hands["wo"[i]] = look[i].sheet
	_mode = "".join(_hands.keys())
	(_body.material as ShaderMaterial).set_shader_parameter("palette",
		_hero.palette(look[2].get("part", ""), look[3].get("part", ""), look[4].get("part", "")))
	_frame = -1


## shade: his shadow (x off the feet, half width).
func _pose(f: float, shade: Vector2, shift := Vector2.ZERO) -> void:
	var frame := int(f)
	if frame == _frame and shift == _shift and shade == _shade:
		return
	_frame = frame
	_shift = shift
	_shade = shade
	_body.region_rect = _hero.body_rect(frame)
	_body.position = _hero.body_at(frame) + shift
	_gear.position = shift
	_gear.queue_redraw()
	queue_redraw()


## js/anim.js emergeDraw. Head-on down through the hole's dark mouth, out onto the floor, then it turns side-on and slides
## to where it really stands. Returns true while it is drawn head-on (by _draw, clipped to the mouth and the floor).
const CLIMB := 0.9
const DOWN := 0.5
const TURN := 0.35


func _climbing(m: MobModel) -> bool:
	if hole.is_empty() or pics.climb.is_empty():
		return false
	var t := state.time - m.pose_at
	if m.climb <= 0.0 or _dead_t >= 0.0:
		hole = {}
		_body.visible = true
		queue_redraw()
		return false
	_body.visible = t >= CLIMB + DOWN
	_shadow.visible = _body.visible
	queue_redraw()
	if not _body.visible:
		return true
	var k := clampf((t - CLIMB - DOWN) / TURN, 0.0, 1.0)
	var foot := Vector2(hole.mouth[0] + hole.mouth[2] / 2.0, hole.floor_y + 7.0)
	position = feet() + ((foot - feet()) * (1.0 - k * k * (3.0 - 2.0 * k))).round()
	return false


func _draw_climb(m: MobModel) -> void:
	var t := state.time - m.pose_at
	if t >= CLIMB + DOWN:
		return
	var tex: Texture2D = pics.climb[int(t / pics.climb_frame_s) % pics.climb.size()]
	var my: float = hole.mouth[1]
	var f: float = hole.floor_y
	var foot := my + 3.0 + (f - my - 3.0) * t / CLIMB if t < CLIMB else f + 7.0 * (t - CLIMB) / DOWN
	var sz := tex.get_size()
	var at := Vector2(roundf(hole.mouth[0] + hole.mouth[2] / 2.0 - sz.x / 2.0), roundf(foot - sz.y))
	for clip: Rect2 in [Rect2(hole.mouth[0], my, hole.mouth[2], f + 1.0 - my), Rect2(hole.mouth[0] - 20.0, f + 1.0, hole.mouth[2] + 40.0, 40.0)]:
		var r := Rect2(at, sz).intersection(clip)
		if r.has_area():
			draw_texture_rect_region(tex, Rect2(r.position - position, r.size), Rect2(r.position - at, r.size))


## Ironshell pulls into his shell as a hit glances off (combat.js:142 castPlay 'tuck'). Another hit while he's in there
## doesn't start it over.
func _glanced(kind: StringName, d: Dictionary) -> void:
	if kind == &"glances" and d.mob == model.id and state.time - _tuck_at >= float(pics.moves.tuck.total_s):
		_tuck_at = state.time


## One of its own moves: from the side it faces, or the view he's turned to where the move has a picture for it.
func _show_move(mv: Dictionary, view: String, side: String, since: float, e: Dictionary) -> void:
	var fr: Array = mv.views.get(view, mv.views[side])
	_show(fr[mini(SpriteSet.frame_at(mv.frame_s, since, false), fr.size() - 1)], mv.anchor, e.shadow, e.shadow_off)


func _show_mob(m: MobModel) -> void:
	if _climbing(m):
		return
	var side := "e" if m.dir >= 0 else "w"
	if _dead_t >= 0.0 and not pics.dead.is_empty():
		var frames: Array = pics.dead[side]
		var i := SpriteSet.frame_at(pics.dead_frame_s, _dead_t, false)
		var total := 0.0
		for x in pics.dead_frame_s:
			total += float(x)
		_show(frames[mini(i, frames.size() - 1)], pics.dir(side).anchor, pics.dead_shadow, pics.dead_shadow_off)
		modulate.a = clampf(1.0 - (_dead_t - total - pics.dead_hold_s) / maxf(0.01, pics.dead_fade_s), 0.0, 1.0)
		return
	var e := pics.dir(_d)
	var held := m.stun > 0.0 or m.mez > 0.0
	# Before the stun and the bite, as in the web (poseFrame asks castFrame first); held, only his side pose.
	if state.time - _tuck_at < float(pics.moves.get("tuck", {}).get("total_s", 0.0)):
		_show_move(pics.moves.tuck, side if held else _d, side, state.time - _tuck_at, e)
		return
	if held and not pics.stun.is_empty():
		_show(pics.stun[side], e.anchor, e.shadow, e.shadow_off)
		return
	var bt: Dictionary = pics.bite_t
	var since := state.time - m.pose_at
	if m.pose == &"swing" and since < float(bt.smear) + float(bt.hit) + float(bt.rec) and e.bite.size() >= 4:
		var k := 1 if since < float(bt.smear) else (2 if since < float(bt.smear) + float(bt.hit) else 3)
		var push: float = [0.0, 0.5, 1.0, 0.35][k] * pics.lunge_px
		var nudge := Vector2(m.face.x, m.face.y * 0.7) * push
		_show(e.bite[k], e.anchor, pics.bite_shadow.get(e.bite_view, e.shadow), e.shadow_off, nudge)
		return
	if pics.moves.has(String(m.pose)):
		_show_move(pics.moves[String(m.pose)], _d, side, since, e)
		return
	if m.state == &"chase" and not m.moved and m.atk < float(bt.wind) and e.bite.size() >= 4:
		_show(e.bite[0], e.anchor, pics.bite_shadow.get(e.bite_view, e.shadow), e.shadow_off)
		return
	if m.pose == &"walk" and not e.walk.is_empty():
		_show(e.walk[int(m.walk / pics.walk_frame_s) % e.walk.size()], e.anchor, e.shadow, e.shadow_off)
		return
	if (_d == "e" or _d == "w") and not pics.idle.is_empty():
		var fr: Array = pics.idle[_d]
		_show(fr[SpriteSet.frame_at(pics.idle_frame_s, state.time + _phase, true)], e.anchor, e.shadow, e.shadow_off)
		return
	_show(e.stand[0], e.anchor, e.shadow, e.shadow_off)


func _draw() -> void:
	if _hero:                         # render.js shadow(x, y, r)
		draw_rect(Rect2(_shade.x - _shade.y, -1, _shade.y * 2 + 1, 2), Color(0, 0, 0, 0.5))
		draw_rect(Rect2(_shade.x - _shade.y + 1, 1, _shade.y * 2 - 1, 1), Color(0, 0, 0, 0.5))
		return
	if pics != null:
		if not hole.is_empty() and model is MobModel:
			_draw_climb(model as MobModel)
		return
	var c: Color = PLACEHOLDER.get((model as MobModel).type if model is MobModel else &"", Color("#c8b48a"))
	draw_rect(Rect2(-5, -1, 11, 2), Color(0, 0, 0, 0.5))
	draw_rect(Rect2(-5, -8, 11, 8), c)
