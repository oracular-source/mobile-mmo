class_name CandleWisp
extends BossScript
## A candle wisp (js/world.js:865 wispDrift): it never fights, only drifts to Brother Iris and heals him if it gets there.
## Kill it, or snare or root it. It goes out when he falls. MobModel.state is "drift" its whole life.
## Events: wisp_heals {mob: the wisp, lord, amount}, then mob_gone.

const HEAL := 0.08                   # WAKE.heal: share of his health
const REACH := 12.0

var lord: int = -1                   # Brother Iris's mob id


func clock(s: GameState, m: MobModel, dt: float) -> void:
	var l := s.mob(lord)
	if l == null or l.dead:
		Bosses.vanish_quietly(s, m)
		return
	m.state = &"drift"
	if m.was_held:
		return
	var spd := m.speed() * (s.tuning.snare_keep if m.snare > 0.0 else 1.0)
	if m.root <= 0.0:
		s.paths.path_to(m, l.x, l.y - 4.0, spd, dt)
	if m.dist_to(l) < REACH:
		var n := Rules.js_round(l.maxhp * HEAL)
		l.hp = minf(l.maxhp, l.hp + n)
		s.events.emit(&"wisp_heals", {"mob": m.id, "lord": l.id, "amount": n})
		Bosses.vanish_quietly(s, m)
