class_name ActorView
extends Node2D
## One player, pet or monster on screen. Reads its model (position, face, dir, pose, pose_at, walk clock, stun) and picks
## the picture; never changes the model. The rules decide facing and the pose beat; this only maps them to a frame.
## No name over the head (owner rule). With no exported pictures it draws a coloured placeholder.

const LOOK_SLOTS: Array[StringName] = [&"weapon", &"offhand", &"chest", &"head", &"legs"]   # the slots that show on a player
const SADDLE := 12.0               # how much higher his head is on a horse
const CALM_AFTER := 4.0            # seconds after his last blow a Bard takes his lute in hand again
const SHEATH := 0.1               # ...with one quick beat as the rapier goes away or comes out
const NEARER := 6.0                # px nearer a swinging monster is sorted, so it is drawn over whoever it hits (render.js sortY)
const PLACEHOLDER := {&"rat": Color("#7a5a44"), &"beetle": Color("#3f5a3a"), &"ironshell": Color("#6d7076")}

var model: Actor
var pics: SpriteSet
var state: GameState
var origin := Vector2.ZERO
var gone := false                 # the rules removed it (a body): it plays its death out on its own clock, then fades
var boss_look: BossLook           # a boss's own pictures (fx/bosses/): asked first, may leave it to the ordinary ones
var hole := {}                    # the wall hole it is climbing out of (world_view.hole_near)
var _d := "se"                    # the 8-way view showing now
var _dead_t := -1.0               # real seconds since it fell (bodies outlive the model by a moment)
var _tuck_at := -INF               # game time he last pulled into his shell
var _phase := 0.0                 # idle loop phase (from the spawn spot, so a camp doesn't breathe in step)
var _swings := 0                  # how many swings it has shown
var _swung_at := -1.0
var _near_now := false            # sorted nearer right now
var _shadow := Sprite2D.new()
var _body := Sprite2D.new()
# A player: his body (painted by his palette) and the gear over it (hero_set.gd).
var _hero: HeroSet
var _gear: Node2D                 # draws what his hands hold, over _body
var _worn: Array = [null]         # the item ids his look was last built from
var _hands := {}                  # "w" / "o" -> that item's sheet
var _mode := ""                   # what his hands hold: "", "w", "o", "wo"; a Bard's lute held while calm: "l", "wl"
var _fight_mode := ""             # the same, in a fight
var _act := ""                    # the move he's playing (a hero.json clip)
var _act_at := 0.0
var _act_end := false             # the last beats of a cast bar's move
var _act_hold := {}               # it is a cast hold: {t: seconds of each part, f: its frames}
var _act_from := Vector2.ZERO     # where he stood as it began (leaps are drawn from there)
var _turns := 0                   # how many main attacks: punches take turns
var _lie := {}                    # Feign Death / Grave Shroud: the act he lies down with
var _fought := -99.0              # his last weapon move
var _plays := -99.0               # a song's own move runs until then: the lute stays in his hands
var _swap_at := -99.0             # when his lute changed place
var _frame := -1
var _shift := Vector2.ZERO
var _tip_clip := ""               # the move his staff's place is read from now, and its view and frame
var _tip_at := Vector2i.ZERO
var _shade := Vector2(0, 5)    # his shadow: x off the feet, half width
# On his horse: other pictures of him (HeroSet.rider), the horse under him, and its neck and the reins in front.
var _set: HeroSet                 # the pictures showing: _hero, or his rider's
var _under: Node2D
var _over: Node2D
var _horse := []                  # what those two show: [coat, view, picture]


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
		_set = _hero
		_gear.draw.connect(func() -> void: _set.draw_gear(_gear, _frame, _sheets()))
		if (m as PlayerModel).horse.own:          # ready before he first climbs on
			HeroSet.rider((m as PlayerModel).cls.id)
			HorsePics.ready_up()
		add_child(_gear)
		s.events.listen(_heard)
	if m is MobModel:
		if pics and pics.moves.has("tuck"):
			s.events.listen(_glanced)
		_phase = fmod(absf((m as MobModel).hx * 0.37 + (m as MobModel).hy * 0.61), 3.0)
	update_view(0.0)


## Picture height in game pixels: where bars and numbers sit, and the tap room.
func height() -> float:
	return float(_hero.height) + (SADDLE if riding() else 0.0) if _hero else float(pics.height) if pics else 12.0


## The side picture's width in game pixels (the web game's im.w), for the target ring.
func width() -> float:
	return pics.width if pics else 16.0


## What the effects ask (fx/): which move he is in and which beat of it (0 = the wind-up, or none), the view he is drawn in,
## what his hands hold, and how tall his side picture is.
var act: String:
	get: return _act
var act_beat := 0
var act_view := 0


## A body goes to the floor, a boss's only once it is down (BossLook.falling).
func lies() -> bool:
	return boss_look == null or not boss_look.falling(self)


func view_dir() -> String:
	return _d


## Where the head of his staff is this frame (his hand when he holds none), ground px: spells light up and leave from there
## (render.js castTip, boltTip). Read off the drawings (assets/fx/spells.json `tips`).
func tip() -> Vector2:
	var by: Dictionary = SpellLook.data().tips.get(String((model as PlayerModel).cls.id), {}).get(_tip_clip.get_slice("@", 0), {}) if _hero else {}   # its smaller sizes (bark@0) hold the staff the same
	if by.is_empty():
		return FxSheet.rv(position) + Vector2(6.0 * model.dir, -10.0 if not riding() else -16.0)
	var q: Array = by.get(_hands.get("w", ""), by[""])[_tip_at.x]
	return FxSheet.rv(position + _shift) + Vector2(q[mini(_tip_at.y, q.size() - 1)][0], q[mini(_tip_at.y, q.size() - 1)][1])


## Seconds from the start of his move to each of its blows: most have one, after the wind-up; Stab, Flurry and the kicks have
## their own (assets/fx/spells.json `hits`, js/anim.js poseHits).
func lands_at() -> Array:
	var hits: Array = SpellLook.data().hits.get(String((model as PlayerModel).cls.id), {}).get(_act, [])
	if not hits.is_empty():
		return hits
	var c := _clip(_act) if _hero and _hero.clips.has(_act) else {}
	return [float(c.t[0]) if c.get("t") is Array else 0.0]


## The wind-up of an ability's move, asked for as it is cast (he may not have heard of it himself yet).
func first_beat(ability: StringName) -> float:
	var clip: String = _hero.act(model as PlayerModel, ability, _fight_mode).get("clip", "") if _hero else ""
	return float(_clip(clip).t[0]) if _hero and _hero.clips.has(clip) else 0.0


func held(hand: String) -> String:
	return _hands.get(hand, "")


func holds(hand: String) -> bool:
	return _hands.has(hand)


func side_height() -> float:
	return float(_hero.height) if _hero else pics.side_height if pics else 14.0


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
		_nearer(false)
		_show_mob(model as MobModel)
		_nearer(_swinging(model as MobModel))
	elif model is PetModel:
		_show_pet(model as PetModel)
	else:
		_show_player(model as PlayerModel)


## Is it in the middle of its swing? Old Scar's rend lasts longer than his ordinary bite.
func _swinging(m: MobModel) -> bool:
	if m.pose != &"swing" or _dead_t >= 0.0:
		return false
	var secs := pics.swing_total
	if pics.moves.has("rend") and _swings % 3 == 0 and _swung_at == m.pose_at:
		secs = pics.moves.rend.total
	return state.time - m.pose_at < secs


## Only its body sorts nearer: the picture stays exactly where it was.
func _nearer(on: bool) -> void:
	if on == _near_now:
		return
	_near_now = on
	y_sort_enabled = on
	_body.position.y += NEARER if on else -NEARER
	_body.offset.y += -NEARER if on else NEARER
	for c in get_children():                  # what a boss's look laid over him (an eye, missing ribs) stays over him
		if c is Sprite2D and c != _body and c != _shadow:
			var up: float = _body.position.y + 0.01 - c.position.y if on else c.offset.y
			c.position.y += up
			c.offset.y -= up


## 8 equal sectors on the rules' facing, staying in a sector until 6 degrees past its edge (no flicker).
func _pick_dir() -> void:
	var f := model.face
	if f.length() >= 0.01:
		_follow(atan2(f.y, f.x), deg_to_rad(6.0))


## Turns to angle `a`, but only once it is `slack` past the line between two directions.
func _follow(a: float, slack: float) -> void:
	var cur := SpriteSet.ORDER.find(_d)
	var off := absf(wrapf(a - cur * PI / 4.0, -PI, PI))
	if cur < 0 or off > PI / 8.0 + slack:
		_d = SpriteSet.ORDER[posmod(roundi(a / (PI / 4.0)), 8)]


func _show(tex: Texture2D, anchor: Vector2, shadow: Texture2D, shadow_off: Vector2, nudge := Vector2.ZERO) -> void:
	_body.texture = tex
	_body.modulate.a = 1.0
	_body.offset = -anchor
	_body.position = nudge.round()
	_shadow.texture = shadow
	_shadow.position = shadow_off
	_shadow.visible = shadow != null


func _show_player(p: PlayerModel) -> void:
	var e := pics.dir(_d)
	var list: Array = e.walk if p.pose == &"walk" and not e.walk.is_empty() else e.stand
	var i := SpriteSet.frame_at(pics.walk_frames_s, p.walk, true) % list.size() if p.pose == &"walk" else 0
	_show(list[i], e.anchor, e.shadow, e.shadow_off)


# ---------- A player, from hero.json (render.js drawEnt, p8Img, p8Pose, p8Cast; anim.js animPlayer, deathDraw) ----------

func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and state:
		state.events.listeners.erase(_heard)
		state.events.listeners.erase(_glanced)


## A move starts: the rules landed one of his abilities. It plays to its end whatever his pose does meanwhile (a hit on
## him doesn't cut it short, as in the web game). Which move: hero_set.gd act(), all data, no class has code of its own.
func _heard(kind: StringName, d: Dictionary) -> void:
	if kind != &"cast" or d.player != model.id:
		return
	var p := model as PlayerModel
	var a := p.ability(d.ability)
	var e := _hero.act(p, a.id, _fight_mode) if a else {}
	var clip: String = e.get("clip", "")
	if e.has("cycle"):
		clip = e.cycle[_turns % e.cycle.size()]
		_turns += 1
	if e.has("grow"):                         # a spell whose light grows with his level: its smaller sizes are clips too
		var small := "%s@%d" % [clip, e.grow.filter(func(l: float) -> bool: return p.lvl >= l).size()]
		clip = small if _has(small, _fight_mode) else clip    # Burnout differs only bare-handed
	if not _hero.clips.has(clip):
		return
	var c := _clip(clip)
	_act = clip
	_act_at = state.time
	_act_from = model.pos()
	_act_end = c.has("end")
	_act_hold = _release(p, a, e.hold) if e.has("hold") else {}
	_lie = e if e.has("lie") else {}
	if a.melee:
		_fought = state.time
		_plays = -99.0
	elif not c.f.has(_fight_mode):            # only drawn with the lute in his hands
		_plays = state.time + (_sum(c.t) if c.t is Array else 0.0)
	if e.get("face") == "pet" and not p.pets.is_empty():
		_turn_at(p.pets[0].pos())
	elif not _act_end and not c.has("free") and (_act_hold.is_empty() or (e.hold == "aim" and a.targeted)):
		var t := state.mob(int(d.target)) if int(d.target) >= 0 else state.mob(p.target_id)
		if t and not t.dead:
			_turn_at(t.pos())


func _turn_at(at: Vector2) -> void:
	if at != model.pos():
		_d = SpriteSet.ORDER[posmod(roundi((at - model.pos()).angle() / (PI / 4.0)), 8)]


# ---------- Cast holds (js/anim.js castHoldPose, castHoldFrame, glowLv): the staff goes up, holds by kind of spell, lets go ----------

## The end of a cast: after a bar only the letting go; an instant spell first raises and holds a moment, longer the more
## mana it takes. f: -1 = the hold itself.
func _release(p: PlayerModel, a: AbilityDef, kind: String) -> Dictionary:
	var h := _hero.hold
	var up: float = h.frames.sumRaise if kind == "summon" else 0.0
	var go: float = h.frames.sumUp if kind == "summon" else h.frames.up
	if kind == "aim":
		go = h.frames.aim[0] if a.cast_time <= 0.0 else 5.0
	if a.cast_time > 0.0:
		return {"t": [h.rel, h.follow], "f": [go, up], "kind": kind}
	var size := 2.0 if a.mana >= h.big[1] else 1.0 if a.mana >= h.big[0] else 0.0
	if a.mana > 0.0:                          # costs grow half as fast as the mana bar does
		var bar := Rules.max_mp(p.cls, p.lvl) / maxf(1.0, Rules.max_mp(p.cls, 1))
		size = minf(h.grow.max, size + h.grow.k * log(maxf(1.0, (1.0 + bar) / 2.0)) / log(2.0))
	var i := mini(1, int(size))
	return {"t": [h.raise, lerpf(h.hold[i], h.hold[i + 1], size - i), h.rel, h.follow], "f": [up, -1.0, go, up], "kind": kind}


## Which frame of the hold shows, `at` seconds into a cast of `secs`.
func _hold_frame(at: float, secs: float, kind: String) -> int:
	var h := _hero.hold
	var f: Dictionary = h.frames
	if at < h.raise:
		return int(f.sumRaise) if kind == "summon" else 0
	var t: float = at - h.raise
	match kind:
		"buff":
			return int(f.up)
		"summon":
			return int(f.wave[int(t / h.wave) % 2])
		"heal":
			return int(f.high[int(t / h.def) % 2])
	var left: float = maxf(0.0, secs - h.raise)   # aimed: shakes at the start and the end, steady in between
	var burst := minf(h.burst, left * h.burstQ)
	return int(f.aim[int(t / h.fast) % 2 if t < burst or t > left - burst else 0])


func _show_hero(p: PlayerModel) -> void:
	act_beat = 0
	_tip_clip = ""
	_dress(p)
	_hide(p)
	_carry(p)
	var side := 0 if p.dir >= 0 else 1
	if p.dead:
		_act = ""
		_lie = {}
		var k := _beat(_hero.clips.dead.t, state.time - p.dead_at)
		var x := -2.0 * p.dir if k == 2 else 0.0
		var slide := Vector2.ZERO
		if k > 2:                         # lying: a longer weapon slides him a little (deathImgs centres the turned picture)
			var q: Array = _hero.clips.dead.lie.get("%s|%s" % [_hands.get("w", ""), "l" if _mode.contains("l") else _hands.get("o", "")], [0, 0])
			slide = Vector2(q[0] * (1 if p.dir >= 0 else -1), q[1])
		_wear(_hero)
		_pose(_side_frames(&"dead")[side][k], Vector2(x, [5, 5, 6, 8, 8][k]), slide)
		return
	if p.riding and HeroSet.rider(p.cls.id):
		_show_rider(p, HeroSet.rider(p.cls.id))
		return
	_wear(_hero)
	if p.sit:
		_act = ""
		_pose(_side_frames(&"sit")[side], Vector2(0, 5))
		return
	var step := int(p.walk * 6.0) % 4
	step = 1 if step == 1 else 2 if step == 3 else 0
	var leg := step + 1 if p.moved else 0
	var vi := SpriteSet.ORDER.find(_d)
	if state.time - _swap_at < SHEATH and _has("sheath", _fight_mode):
		_pose(_hero.clips.sheath.f[_fight_mode][vi][0][leg], Vector2(0, 5))
		return
	if p.casting():
		var a: AbilityDef = p.cast.a
		var e := _hero.act(p, a.id, _fight_mode)
		var clip: String = e.get("clip", "")
		if _has(clip, _mode):
			_act = ""
			var c := _clip(clip)
			var k := 0
			if e.has("hold"):
				k = _hold_frame(p.cast.time, a.cast_time, e.hold)
				var t := state.mob(p.cast.target) if e.hold == "aim" and a.targeted else null
				if t and not t.dead:              # his staff follows it for the whole cast
					_follow((t.pos() - p.pos()).angle(), 0.12)
					vi = SpriteSet.ORDER.find(_d)
			else:
				while k < c.at.size() - 1 and p.cast.time / a.cast_time >= float(c.at[k + 1]):
					k += 1
			_tip_clip = clip
			_tip_at = Vector2i(vi, k)
			_pose(c.f[_mode][vi][k][leg], Vector2(0, 5))
			return
	if not p.lying and not _lie.is_empty():      # up from Feign Death
		if _lie.has("rise"):
			_act = _lie.rise
			_act_at = state.time
			_act_hold = {}
			if _act == "ps" and state.mob(p.target_id):
				_turn_at(state.mob(p.target_id).pos())
				vi = SpriteSet.ORDER.find(_d)
		_lie = {}
	if _act != "" and _has(_act, _mode):
		var c := _clip(_act)
		var times: Array = _act_hold.t if not _act_hold.is_empty() else c.end.t if _act_end else c.t
		var since := state.time - _act_at
		var k := _beat(times, since)
		if k < times.size():
			var shift := _leap(c, k, since, vi)
			var f := k
			if not _act_hold.is_empty():
				f = int(_act_hold.f[k])
				if f < 0:
					f = int(_hero.hold.frames.aim[0]) if _act_hold.kind == "aim" else _hold_frame(since, 0.0, _act_hold.kind)
			elif _act_end:
				f = int(c.end.beats[k])
			if c.has("turn"):
				vi = (vi + int(c.turn[k])) & 7
			act_beat = k
			act_view = vi
			_tip_clip = _act
			_tip_at = Vector2i(vi, f)
			if c.has("step"):                 # he backs away from where he faces
				shift.x -= float(c.step[k]) * p.dir
			_pose(c.f[_mode][vi][f][leg], Vector2(shift.x, 5), shift)
			return
		if p.lying:
			_act_at = minf(_act_at, state.time - 100.0)
	if p.lying and not _lie.is_empty():
		var c: Dictionary = _hero.clips[_lie.lie]
		if c.has("t"):                            # the Shroud: he stays in its last beat
			_pose(c.f[_mode][vi][c.t.size() - 1][0], Vector2(0, 5))
		else:                                     # flat on his back, breathing (not at all in Still Water)
			_pose(c.f[_mode][vi][0 if _lie.has("still") else int(state.time * 2.0) % 2], Vector2(0, 5))
		return
	_act = ""
	_pick_dir()
	vi = SpriteSet.ORDER.find(_d)
	_pose(_hero.clips.stand.f[_mode][vi][step if p.moved else 0], Vector2(_hero.clips.stand.fo["l" if _mode.contains("l") else "w" if _mode.contains("w") else ""][vi], 5))


## A hidden Rogue is see-through (render.js hideFade): he fades as the move's shimmer passes, his shadow stays.
const HIDDEN := 0.4

func _hide(p: PlayerModel) -> void:
	var a := 1.0
	if p.buff(&"hide") > 0.0 and not p.dead:
		a = maxf(HIDDEN, 1.0 - 0.6 * maxf(0.0, state.time - _act_at - 0.14) / 0.3) if _act == "hide" else HIDDEN
	if _body.modulate.a != a:
		_body.modulate.a = a
		_gear.modulate.a = a


func riding() -> bool:
	return _set != null and _set != _hero


## On his horse (js/render.js drawMounted): the horse trots under him while he moves and he rides the bounce. In a fight he is
## seen from the side, the way he faces.
func _show_rider(p: PlayerModel, r: HeroSet) -> void:
	_act = ""
	_lie = {}
	_wear(r)
	if Combat.in_combat(state, p):
		_d = "e" if p.dir >= 0 else "w"
	else:
		_pick_dir()
	var i := HorsePics.trot(state.time, p.moved)
	var now := [p.horse.coat, _d, i]
	if now != _horse:
		_horse = now
		_under.queue_redraw()
		_over.queue_redraw()
	_pose(r.clips.ride.f[_mode][SpriteSet.ORDER.find(_d)], Vector2(0, HorsePics.shade(_d)), Vector2(0, HorsePics.bob(i)))


## Puts on the pictures to show: his own, or his rider's with the horse round him.
func _wear(s: HeroSet) -> void:
	if s == _set:
		return
	_set = s
	if _under == null:
		_under = Node2D.new()
		_over = Node2D.new()
		_under.draw.connect(func() -> void: HorsePics.draw_under(_under, _horse[0], _horse[1], _horse[2]))
		_over.draw.connect(func() -> void: HorsePics.draw_over(_over, _horse[0], _horse[1], _horse[2], _set.hands))
		add_child(_under)
		move_child(_under, 0)
		add_child(_over)
	_under.visible = riding()
	_over.visible = riding()
	_horse = []
	_body.texture = s.body
	_paint()


## The sheet names of what his hands hold, in the pictures showing.
func _sheets() -> Dictionary:
	if not riding():
		return _hands
	var out := {}
	for i in 2:
		if _hands.has("wo"[i]):
			out["wo"[i]] = _set.items[String(_worn[i])].sheet
	return out


## Sitting and falling: some classes have them per weapon (a longer one keeps more of him when the bottom rows are cut).
func _side_frames(clip: StringName) -> Array:
	var c: Dictionary = _hero.clips[clip]
	return c.get("fw", {}).get(_mode, {}).get(_hands.get("w", ""), c.f[_mode])


## A clip as drawn for what his hands hold now: a few moves differ bare-handed (clips[c].m[mode]).
func _clip(name: String) -> Dictionary:
	var c: Dictionary = _hero.clips[name]
	if not c.has("m") or not c.m.has(_mode):
		return c
	var out := c.duplicate()
	for k: String in c.m[_mode]:
		if c.m[_mode][k] == null:
			out.erase(k)
		else:
			out[k] = c.m[_mode][k]
	return out


func _has(clip: String, mode: String) -> bool:
	return _hero.clips.has(clip) and _hero.clips[clip].f.has(mode)


static func _sum(times: Array) -> float:
	return times.reduce(func(a: float, b: float) -> float: return a + b, 0.0)


## The rules move him the moment he leaps, so the picture catches up from where he jumped (js/anim.js leapOff). Moves this
## node (his shadow comes along) and returns how far above it he is; kicks stop a few pixels short of the enemy.
func _leap(c: Dictionary, k: int, since: float, vi: int) -> Vector2:
	var back := origin + _act_from - smooth_pos()
	if c.has("hop"):
		var f := maxf(0.0, 1.0 - since / float(c.hop))
		position += (back * f).round()
		return Vector2(0, -roundf(sin(PI * f) * 6.0))
	if c.has("tr") and k < c.tr.size():
		position += (back * float(c.tr[k])).round()
	if c.has("so") and k < c.so.f.size():
		position += (Vector2(c.so.d[vi][0], c.so.d[vi][1]) * float(c.so.f[k])).round()
	return Vector2.ZERO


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
	var look := _looks()
	_hands = {}
	for i in 2:
		if look[i].has("sheet"):
			_hands["wo"[i]] = look[i].sheet
	_fight_mode = "".join(_hands.keys())
	_mode = _fight_mode
	_paint()


func _looks() -> Array:
	return _worn.map(func(id: StringName) -> Dictionary: return _set.items.get(String(id), {}))


## His colours for what he wears, in the pictures showing.
func _paint() -> void:
	var look := _looks()
	(_body.material as ShaderMaterial).set_shader_parameter("palette",
		_set.palette(look[2].get("part", ""), look[3].get("part", ""), look[4].get("part", ""), look[1].get("lute", "")))
	_frame = -1


## A Bard holds his lute while calm and slings it on his back to fight (render.js offKey). Every other class: always _fight_mode.
func _carry(_p: PlayerModel) -> void:
	var calm := _fight_mode.replace("o", "l")
	if calm == _fight_mode or not _hero.clips.stand.f.has(calm):
		return
	var m := calm if state.time - _fought >= CALM_AFTER or state.time < _plays else _fight_mode
	if m != _mode:
		_mode = m
		_swap_at = state.time


## shade: his shadow (x off the feet, half width).
func _pose(f: float, shade: Vector2, shift := Vector2.ZERO) -> void:
	var frame := int(f)
	if frame == _frame and shift == _shift and shade == _shade:
		return
	_frame = frame
	_shift = shift
	_shade = shade
	_body.region_rect = _set.body_rect(frame)
	_body.position = _set.body_at(frame) + shift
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
	if kind == &"glances" and d.mob == model.id and state.time - _tuck_at >= float(pics.moves.tuck.total):
		_tuck_at = state.time


## One of its own moves: from the side it faces, or the view he's turned to where the move has a picture for it.
func _show_move(mv: Dictionary, view: String, side: String, since: float, e: Dictionary) -> void:
	var fr: Array = pics.seen(mv.views, view, side)
	_show(fr[mini(SpriteSet.frame_at(mv.frame_s, since, false), fr.size() - 1)], e.anchor, e.shadow, e.shadow_off)


## A pet: what a class called up has one side picture, left and right; a charmed monster keeps its own views. Its hit is a
## short slide at its target and back (js/anim.js petOff). When it is gone it is simply gone.
const LUNGE := {"px": 4.0, "s": 0.26, "out": 0.25}


func _show_pet(q: PetModel) -> void:
	if gone:
		modulate.a = 0.0
		return
	if not pics.dirs.has(_d) or pics.dirs.size() == 2:
		_d = "e" if q.dir >= 0 else "w"
	var e := pics.dir(_d)
	var move: Dictionary = pics.pet_lunge if not pics.pet_lunge.is_empty() else LUNGE
	var nudge := Vector2.ZERO
	var k: float = (state.time - q.pose_at) / float(move.s)
	if q.pose == &"swing" and k < 1.0:
		nudge = q.face * Vector2(1.0, 0.7) * float(move.px) * (k / float(move.out) if k < move.out else 1.0 - (k - float(move.out)) / (1.0 - float(move.out)))
	var tex: Texture2D = e.stand[0]
	if q.moved and not e.walk.is_empty():
		tex = e.walk[SpriteSet.frame_at(pics.walk_frames_s, q.walk, true) % e.walk.size()]
	elif not e.idle.is_empty() and not pics.idle_frame_s.is_empty():     # a charmed monster idles in its own pictures
		tex = e.idle[SpriteSet.frame_at(pics.idle_frame_s, state.time, true) % e.idle.size()]
	_show(tex, e.anchor, e.shadow, e.shadow_off, nudge)


func _show_mob(m: MobModel) -> void:
	if boss_look and boss_look.body(self):
		return
	if _climbing(m):
		return
	var side := "e" if m.dir >= 0 else "w"
	if _dead_t >= 0.0 and not pics.dead.is_empty():
		_show_dead(side)
		return
	var e := pics.dir(_d)
	if m.lying > 0.0:                 # waiting: a heap of bones, or nothing to see at all (under the water, in its grave)
		_show(pics.lying.get(side), e.anchor, null, Vector2.ZERO)
		return
	var bob := roundi(sin(state.time * 3.0 + m.hx) * 1.5) if pics.floats else 0      # a wisp hovers over its shadow
	var held := m.stun > 0.0 or m.mez > 0.0
	# Before the stun and the bite, as in the web (poseFrame asks castFrame first); held, only his side pose.
	if state.time - _tuck_at < float(pics.moves.get("tuck", {}).get("total", 0.0)):
		_show_move(pics.moves.tuck, side if held else _d, side, state.time - _tuck_at, e)
		return
	if m.stun > 0.0 or m.mez > 0.0:
		_show(pics.stun.get(side, e.stand[0]), e.anchor, e.shadow, e.shadow_off, Vector2(0, bob))
		return
	var since := state.time - m.pose_at
	if m.pose == &"swing" and _show_swing(m, e, since, bob):
		return
	if pics.casts.has(String(m.casting.get("kind", ""))):
		var c: Dictionary = pics.casts[String(m.casting.kind)]
		var hold: Array = pics.seen(c.hold, _d, side)
		if not hold.is_empty():
			_show(hold[_cast_beat(c, hold.size(), m.casting)], e.anchor, e.shadow, e.shadow_off, Vector2(0, bob))
			return
	if pics.casts.has(String(m.pose)):          # the spell just went off
		var c: Dictionary = pics.casts[String(m.pose)]
		var rel: Array = pics.seen(c.release, _d, side)
		if since < float(c.total) and not rel.is_empty():
			_show(rel[mini(SpriteSet.frame_at(c.release_s, since, false), rel.size() - 1)], e.anchor, e.shadow, e.shadow_off, Vector2(0, bob))
			return
	if pics.moves.has(String(m.pose)):
		var mv: Dictionary = pics.moves[String(m.pose)]
		if since < float(mv.total):
			var fr: Array = pics.seen(mv.views, _d, side)
			_show(fr[mini(SpriteSet.frame_at(mv.frame_s, since, false), fr.size() - 1)], e.anchor, e.shadow, e.shadow_off, Vector2(0, bob))
			return
	if m.charge == &"wind":                     # the boar lowers its head before the rush
		_show(e.wind[-1], e.anchor, e.bite_shadow, e.bite_shadow_off)
		return
	if m.state == &"chase" and not m.moved and m.near and m.atk < pics.wind_total and not e.wind.is_empty():
		var w := SpriteSet.frame_at(pics.wind_s, pics.wind_total - m.atk, false)
		_show(e.wind[mini(w, e.wind.size() - 1)], e.anchor, e.bite_shadow, e.bite_shadow_off, Vector2(0, bob))
		return
	if m.pose == &"walk" and not e.walk.is_empty():
		_show(e.walk[SpriteSet.frame_at(pics.walk_frames_s, m.walk, true) % e.walk.size()], e.anchor, e.shadow, e.shadow_off, Vector2(0, bob))
		return
	if not e.idle.is_empty():
		_show(e.idle[SpriteSet.frame_at(pics.idle_frame_s, state.time + _phase, true) % e.idle.size()], e.anchor, e.shadow, e.shadow_off, Vector2(0, bob))
		return
	_show(e.stand[0], e.anchor, e.shadow, e.shadow_off, Vector2(0, bob))


func _show_dead(side: String) -> void:
	if pics.moves.has("sink") and state.map.slow_at(model.x, model.y):     # a drowned monk goes back under where he stood
		var mv: Dictionary = pics.moves.sink
		_show_move(mv, _d, side, _dead_t, pics.dir(side))
		_shadow.visible = false
		modulate.a = 1.0 if _dead_t < float(mv.total) else 0.0
		return
	var frames: Array = pics.dead[side]
	var i := mini(SpriteSet.frame_at(pics.dead_frame_s, _dead_t, false), frames.size() - 1)
	_show(frames[i], pics.dir(side).anchor, pics.dead_shadow, pics.dead_shadow_off)
	if i < pics.dead_alpha.size():
		_body.modulate.a = pics.dead_alpha[i]
	if not pics.dead_stay:
		modulate.a = clampf(1.0 - (_dead_t - SpriteSet._sum(pics.dead_frame_s) - pics.dead_hold_s) / maxf(0.01, pics.dead_fade_s), 0.0, 1.0)


## The hit and what follows it. False once the swing is over.
func _show_swing(m: MobModel, e: Dictionary, since: float, bob: int) -> bool:
	if m.pose_at != _swung_at:
		_swung_at = m.pose_at
		_swings += 1
	var aim := Vector2(m.face.x, m.face.y * 0.7) * pics.lunge_px
	if pics.moves.has("rend") and _swings % 3 == 0:      # Old Scar: every third bite he clamps on and shakes (js/anim.js animSwing)
		var r: Dictionary = pics.moves.rend
		if since < float(r.total):
			var fr: Array = r.views[e.bite_view]
			_show(fr[SpriteSet.frame_at(r.frame_s, since, false)], e.anchor, e.bite_shadow, e.bite_shadow_off, aim)
			return true
	if since >= pics.swing_total or e.swing.is_empty():
		return false
	var k := mini(SpriteSet.frame_at(pics.swing_s, since, false), e.swing.size() - 1)
	_show(e.swing[k], e.anchor, e.bite_shadow, e.bite_shadow_off, aim * float(pics.lunge[k]) + Vector2(0, bob))
	return true


## Which of a cast's holding pictures: spread over the bar, or for the big bosses a loop with the last beats kept for the end.
static func _cast_beat(c: Dictionary, n: int, casting: Dictionary) -> int:
	if c.loop.is_empty():
		return mini(int(casting.t / casting.dur * n), n - 1)
	var beats: Array = c.hold_s
	var left: float = casting.dur - casting.t
	if not c.up.is_empty():
		var rise: Array = beats.slice(int(c.up[0]), int(c.up[1]))
		if left < SpriteSet._sum(rise):
			return int(c.up[0]) + SpriteSet.frame_at(rise, SpriteSet._sum(rise) - left, false)
	return int(c.loop[0]) + SpriteSet.frame_at(beats.slice(int(c.loop[0]), int(c.loop[1])), casting.t, true)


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
