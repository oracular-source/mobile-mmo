class_name StaffGlow
extends SpellLook
## The light at the head of a caster's staff (or in his hand): it gathers while the bar fills, sized by the spell's mana cost
## (js/anim.js castHoldGlow, castPulse, castGlowDraw), goes with the bolt or flares as the spell is let go, and thins the dark
## round him. Weapon skills never glow (owner, Nov 28).

const R := [5.0, 7.0, 9.0]
const STRONG := [0.5, 0.65, 0.8]
const LIGHT := [14.0, 20.0, 26.0]
const LET_GO := 0.11               # it holds at full, then fades with his arm
const FADE := 0.09

var _let := {}                     # player id -> the spell he is letting go of: {a, t0, r, bolt, dim, size}
var _now: Array = []               # what shows this frame: {at, p, size, col, pulse, faint, soft}


func new_area() -> void:
	_let.clear()
	_now.clear()


func heard(kind: StringName, d: Dictionary) -> void:
	if kind != &"cast":
		return
	var p := state.player(d.player)
	var a := p.ability(d.ability)
	_let.erase(p.id)
	if a == null or a.melee or a.toggle:
		return
	var q := move(p, a.id)
	if q.get("dull", 0):
		return
	var own := q.has("first")
	if own and not data().moves[String(p.cls.id)][String(a.id)].get("glow", 0):
		return
	if not own and not q.has("faint") and not _held(p, a).has("hold"):
		return
	var g := {"a": a, "t0": state.time, "r": float(q.get("rel", 0.0)) if q.has("rel") else release(p, a), "bolt": is_bolt(a), "dim": false, "size": size(p, a)}
	if a.id == &"consec":              # small and soft until the top step (spellLight)
		var lo := a.grow(a.damage, a.level)
		var k := (a.grow(a.damage, p.lvl) - lo) / maxf(0.01, a.grow(a.damage, int(LEVELS)) - lo)
		var n := 0 if k < 0.4 else 1 if k < 0.85 else 2
		if n < 2:
			g.dim = true
			g.size = n * 0.5
	_let[p.id] = g


func _held(p: PlayerModel, a: AbilityDef) -> Dictionary:
	var hero := HeroSet.of(p.cls.id)
	return hero.act(p, a.id, "w" if armed(p) else "") if hero else {}


## How bright, 0-1, `e` seconds after the button; below 0 = over.
func _fades(g: Dictionary, e: float) -> float:
	if e < g.r:
		return 0.3 + 0.7 * e / g.r
	e -= g.r
	if g.bolt:
		return 1.0 if e < 0.05 else -1.0
	return 1.0 if e < LET_GO else 1.0 - (e - LET_GO) / FADE


func tick(_dt: float) -> void:
	_now.clear()
	for id: int in state.players:
		var p: PlayerModel = state.players[id]
		var v: ActorView = home.actors.view(id)
		if v == null or p.dead or p.sit:
			continue
		var g := {}
		if p.casting():
			var a: AbilityDef = p.cast.a
			_let.erase(id)
			if a.melee or move(p, a.id).get("dull", 0):
				continue
			g = {"a": a, "size": size(p, a), "dim": false, "p": minf(1.0, p.cast.time / a.cast_time), "pulse": 1.0}
			if _held(p, a).get("hold", "") == "heal":
				g.pulse = _pulse(p.cast.time)
		elif _let.has(id):
			g = _let[id]
			g.p = _fades(g, state.time - g.t0)
			g.pulse = 1.0
			if g.p < 0.0:
				_let.erase(id)
				continue
		else:
			continue
		var faint: bool = move(p, g.a.id).get("faint", 0) == 1
		_now.append({"at": v.tip(), "p": g.p, "size": g.size, "col": g.a.color, "pulse": g.pulse, "faint": faint,
			"soft": g.dim or data().soft[String(p.cls.id)].has(v.held("w"))})


## A heal's light swells with the slow shake of the staff.
static func _pulse(e: float) -> float:
	return 0.65 + 0.35 * (0.5 - 0.5 * cos(PI * (maxf(0.0, e - 0.07) - 0.2) / 0.4))


func busy(layer: int) -> bool:
	return layer & (FxKind.GLOW | FxKind.LIT) and not _now.is_empty()


func draw(on: CanvasItem, layer: int) -> void:
	for g: Dictionary in _now:
		var k := sin(PI * minf(1.0, g.p)) if g.faint else 0.0
		if layer == FxKind.GLOW:
			var r := 2 + roundi(2.0 * k) if g.faint else maxi(2, roundi(2.0 + (at_size(R, g.size) - 2.0) * g.p))
			glow(on, g.at, r, g.col, (0.25 + (at_size(STRONG, g.size) - 0.25) * g.p) * g.pulse * (0.55 * k if g.faint else 1.0))
		elif not g.soft and not g.faint:
			FxSheet.px(on, g.at.x, g.at.y, 1, 1, FxSheet.see(WHITE_HOT, minf(1.0, 0.4 + g.p)))
			if g.size >= 2.0 and g.p > 0.5:      # a little cross once it is big
				var c := FxSheet.see(WHITE_HOT, minf(1.0, (g.p - 0.5) * 2.0))
				FxSheet.px(on, g.at.x - 1, g.at.y, 3, 1, c)
				FxSheet.px(on, g.at.x, g.at.y - 1, 1, 3, c)


func lights(on: DarkLights) -> void:
	for g: Dictionary in _now:
		on.add(g.at, 6.0 if g.faint else 6.0 + (at_size(LIGHT, g.size) - 6.0) * g.p, 0, 0)
