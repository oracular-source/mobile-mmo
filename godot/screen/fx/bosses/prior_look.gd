extends MonkLook
## The Drowned Prior (js/render.js Grasp of the Deep and its hands, js/world.js graspLand, riseDead): ripples closing on three spots
## while he casts, pale hands coming up out of them and holding on to whoever they caught, and his drowned monks climbing out
## of the water. His wail, his sinking and his empty robe: monk_look.gd.

const R := 15.0                      # GRASP.r
const RIPPLE := [Color("#d8f0e8"), Color("#9fd8c0")]
const DEEP := Color("#33505c")
const HAND_S := 1.4
const HAND_UP := 0.35                # seconds until a hand is all the way up
const CLIMB_S := 0.9                 # the drowned monk's rise_wet

var _hands: Array[Dictionary] = []   # {at, t, life, on: holding someone}
var _climbing := {}                  # monster id -> game time it broke the water


func heard(kind: StringName, d: Dictionary) -> void:
	super(kind, d)
	if kind == &"toll_rings" and not d.ring.last:     # world.js tollRing: the bell knocks the hands back down
		_hands.clear()
	if d.get("mob", -1) == m.id and kind == &"grasp_lands":
		for q: Vector2 in d.spots:
			for k in 5:
				var an := k * 1.257 + randf_range(-0.3, 0.3)
				_hand(q + Vector2(cos(an) * R * 0.7, sin(an) * R * 0.42), HAND_S, false)
		for pid: int in d.caught:                     # one pair stays round his legs as long as he is held back
			_hand(state.player(pid).pos(), m.boss.GRASP.slow, true)
	if kind == &"rises" and d.get("by", -1) == m.id:
		_climbing[d.mob] = state.time
		home.specks.burst(Vector2(d.x, d.y - 4.0) + home.world.origin, RIPPLE[1], 12, true)


func _hand(at: Vector2, life: float, on: bool) -> void:
	_hands.append({"at": FxSheet.rv(at + home.world.origin), "t": 0.0, "life": life, "on": on})


func tick(dt: float) -> void:
	super(dt)
	for i in range(_hands.size() - 1, -1, -1):
		_hands[i].t += dt
		if _hands[i].t >= _hands[i].life:
			_hands.remove_at(i)
	for id: int in _climbing.keys():
		var v: ActorView = home.actors.view(id)
		if v == null or state.time - _climbing[id] >= CLIMB_S or v.model.dead:
			if v and v.boss_look == self:
				v.boss_look = null
			_climbing.erase(id)
		elif v.boss_look != self:
			v.boss_look = self                        # body() below draws it while it climbs
			v.update_view(0.0)


## The rules have it wading at you at once, so it comes up out of the water as it comes on.
func body(v: ActorView) -> bool:
	if not _climbing.has(v.model.id) or v.pics == null or not v.pics.moves.has("rise_wet"):
		return super(v)
	v._show_move(v.pics.moves.rise_wet, "e", "e", state.time - _climbing[v.model.id], v.pics.dir("e"))
	v._shadow.visible = false
	return true


func done() -> bool:
	return super() and _hands.is_empty() and _climbing.is_empty()


func leave() -> void:
	for id: int in _climbing:
		var v: ActorView = home.actors.view(id)
		if v and v.boss_look == self:
			v.boss_look = null


func busy(layer: int) -> bool:
	return super(layer) or layer == FxKind.FLOOR and (not _hands.is_empty() or not m.boss.cast.is_empty() and not m.dead)


func draw(on: CanvasItem, layer: int) -> void:
	if layer == FxKind.FLOOR:
		if not m.boss.cast.is_empty() and not m.dead:
			var p: float = m.boss.cast.t / m.boss.cast.dur
			for q: Vector2 in m.boss.cast.spots:
				_spot(on, FxSheet.rv(q + home.world.origin), p)
		for h in _hands:
			var fade := 1.0 if h.on else maxf(0.0, 1.0 - (h.t - 0.9) / 0.5)
			put(on, "hand", int(FxSheet.r(6.0 * minf(1.0, h.t / HAND_UP))), h.at, Color(1, 1, 1, minf(1.0, fade)))
	super(on, layer)


## p: how far along the cast is. Three rings spreading, and the patch under them darkening, then flashing as they come.
func _spot(on: CanvasItem, at: Vector2, p: float) -> void:
	var rings: int = info.pics.ring.size() - 1
	for k in 3:
		var q := fposmod(home.time * 1.4 + k / 3.0, 1.0)
		put(on, "ring", roundi(q * rings), at, FxSheet.see(RIPPLE[k % 2], (1.0 - q) * (0.5 + 0.5 * p)))
	put(on, "patch", 0, at, FxSheet.see(RIPPLE[0] if p > 0.75 and int(home.time * 12.0) % 2 else DEEP, 0.15 + 0.35 * p))
