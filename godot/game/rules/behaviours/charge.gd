class_name BoarCharge
extends MonsterBehaviours.Behaviour
## js/world.js boarCharge, the thornback boar: a little way off you it stops and lowers its head (you see it coming), then
## rushes you at three times its speed and hits the moment it arrives. A root or stun in the wind-up wastes it.

const FIRST := 1.5
const NEAR := 34.0
const FAR := 120.0
const WIND := 0.7
const EVERY := 8.0
const SPEED_X := 3.2
const GIVE_UP := 1.5                 # rushing this long without arriving: a tree in the way


func think(s: GameState, m: MobModel, v: Actor, d: float, spd: float, dt: float, _b: BehaviourDef) -> bool:
	m.mem.charge = maxf(0.0, float(m.mem.get("charge", FIRST)) - dt)
	if m.charge == &"rush":
		m.mem.rush_t += dt
		if spd <= 0.0 or m.mem.rush_t > GIVE_UP:
			m.charge = &""
			return false
		s.paths.step_toward(m, v.x, v.y, m.def.speed * SPEED_X, dt)
		if m.dist_to(v) <= m.reach():
			m.charge = &""
			m.atk = 0.0
			s.events.emit(&"charge_hits", {"mob": m.id})
		return true
	if m.charge == &"wind":
		m.mem.wind_t -= dt
		MobSpells.look_at(m, v)
		if m.mem.wind_t <= 0.0:
			m.charge = &"rush"
			m.mem.rush_t = 0.0
		return true
	if m.mem.charge <= 0.0 and d >= NEAR and d <= FAR and spd > 0.0:
		m.charge = &"wind"
		m.mem.wind_t = WIND
		m.mem.charge = EVERY
		MobSpells.look_at(m, v)
		s.events.emit(&"charge_winds", {"mob": m.id})
		return true
	return false
