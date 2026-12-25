class_name KingBat
extends BossScript
## One of the Skeleton King's bats (kbat): it bursts out of his neck, then circles whoever it is after and nips when its
## bite is ready (world.js:425 kingBatOut, batSwoop, batBite). One hit kills it. It leaves with the fight or with him.
##
## For the screen (fields): burst (seconds left of flying out), orb (its angle round you). Events: mob_swing, hurt.

const BURST := 0.35                   # king8.js KH_BURST
const BITE_X := 1.4                   # mobs.js:150 KING_BATS.atkX: its bites come this much slower than a swing

var lord: MobModel                    # the King it belongs to; null = one put down on its own (a test)
var burst := 0.0
var fan := 0.0                        # -1..1: which way it flies out
var orb := 0.0
var orb_speed := 2.4
var orb_r := 11.0


func setup(king: MobModel, i: int, n: int) -> void:
	lord = king
	burst = BURST
	fan = (i - (n - 1) / 2.0) / ((n - 1) / 2.0) if n > 1 else 0.0
	orb = i * 2.4
	orb_speed = (1.0 if i % 2 else -1.0) * (2.4 + 0.3 * (i % 3))
	orb_r = 11.0 + (i * 5) % 7


func owns() -> Array[StringName]:
	return [&"swoop"]


## update.js:133: a bat whose fight is over is gone.
func clock(s: GameState, m: MobModel, _dt: float) -> void:
	if lord and (m.state != &"chase" or lord.dead):
		Bosses.vanish_quietly(s, m)


func think(s: GameState, m: MobModel, v: Actor, d: float, spd: float, dt: float) -> bool:
	if burst > 0.0:
		burst -= dt
		if spd > 0.0:
			s.paths.step_toward(m, m.x + fan * 40.0, m.y + 8.0, spd, dt)
		return true
	orb += orb_speed * dt
	var r := orb_r * (0.75 + 0.25 * cos(orb * 1.3))
	if spd > 0.0:
		var ox := m.x
		s.paths.step_toward(m, v.x + cos(orb) * r * 1.3, v.y + sin(orb) * r * 0.6, spd, dt)
		if absf(m.x - ox) > 0.01:
			m.dir = 1 if m.x > ox else -1
	m.atk -= dt
	if m.atk <= 0.0 and d <= m.reach() + 10.0:
		m.atk = s.tuning.mob_swing * BITE_X * (m.aslow_x if m.aslow > 0.0 and m.aslow_x > 0.0 else 1.0)
		m.set_pose(&"swing", s.time)
		s.events.emit(&"mob_swing", {"mob": m.id, "player": v.id})
		if v is PlayerModel:
			Combat.hurt_player(s, m, v)
	return true
