class_name GameRng
extends RefCounted
## The web game's seeded dice (js/rng.js rng(), mulberry32), bit for bit, so a seed means the same rolls in both games.
## Every gameplay roll goes through one of these, owned by GameState. Looks code must never draw from it (the web game's
## particle bursts do, js/fx.js burst, which is why seed-for-seed fights there can't match a game without particles).

const MASK := 0xFFFFFFFF
var state: int = 0


func _init(seed_value: int = 20261117) -> void:
	seed_to(seed_value)


## rng.js seedRng(n): n|0.
func seed_to(n: int) -> void:
	state = n & MASK


## Math.imul on two 32-bit values, done in 16-bit halves so 64-bit ints never overflow.
static func _imul(a: int, b: int) -> int:
	var al := a & 0xFFFF
	var ah := (a >> 16) & 0xFFFF
	var bl := b & 0xFFFF
	var bh := (b >> 16) & 0xFFFF
	return (al * bl + (((ah * bl + al * bh) & 0xFFFF) << 16)) & MASK


## A number in [0, 1), rng.js:13-14.
func next() -> float:
	state = (state + 0x6D2B79F5) & MASK
	var s := state
	var t := _imul(s ^ (s >> 15), 1 | s)
	t = ((t + _imul(t ^ (t >> 7), 61 | t)) & MASK) ^ t
	return float((t ^ (t >> 14)) & MASK) / 4294967296.0


## rng.js rr(a, b).
func rr(a: float, b: float) -> float:
	return a + next() * (b - a)


## rng.js pick(a).
func pick(a: Array) -> Variant:
	return a[int(floor(next() * a.size()))]
