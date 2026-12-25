class_name Wading
extends RefCounted
## Standing in the creek (js/render.js drawOne, wading): the water covers your feet and shins, deeper as you go in, with a
## lapping waterline, a ring spreading from your legs and a splash as you step in. Drawn just in front of whoever wades.
## Every pixel asks how deep the drawn water is there (WorldLife.wet), so ring and water stop at the bank.

const SPLASH := 0.4

var home: FxHome
var _bits := {}                   # actor id -> SortBit
var _since := {}                  # actor id -> when it stepped in


func new_area() -> void:
	for b: SortBit in _bits.values():
		b.queue_free()
	_bits.clear()
	_since.clear()


func show(a: Actor, v: ActorView) -> void:
	var deep := home.life.wade(v.position)
	if deep <= 0.0 or v.model is MobModel and (a as MobModel).dead or v.model is PlayerModel and (a as PlayerModel).dead:
		if _since.has(a.id):
			_since.erase(a.id)
			_bits[a.id].visible = false
		return
	if not _since.has(a.id):
		_since[a.id] = home.time
		if not _bits.has(a.id):
			var b := SortBit.new()
			b.picture = _draw.bind(a, v)
			home.world.sorted.add_child(b)
			_bits[a.id] = b
	_bits[a.id].place(v.position, v.position.y + 0.05, int(home.time * 30.0))


## No water drawn round it for now.
func dry(id: int) -> void:
	if _since.erase(id):
		_bits[id].visible = false


func gone(id: int) -> void:
	if _bits.has(id):
		_bits[id].queue_free()
		_bits.erase(id)
		_since.erase(id)


func _draw(on: SortBit, a: Actor, v: ActorView) -> void:
	if not is_instance_valid(v):
		return
	var t := home.time
	var life := home.life
	var at := FxSheet.rv(v.position)
	var deep := life.wade(v.position)
	var water: Color = life.flood[0] if life.is_flood(at) else life.water[0]
	var edge: Color = life.flood[1] if life.is_flood(at) else life.water[1]
	var w := 13 if a is PlayerModel else clampi(int(FxSheet.r(v.width() * 0.8)), 11, 26)
	var ph := int(t * 5.0 + at.x) % 4
	var hh := 2 + int(FxSheet.r(3.0 * deep))
	var x0 := -(w >> 1)
	for i in w:
		var k := _here(life, at, x0 + i + 0.5, 1.0)
		if k <= 0.0:
			continue
		var c := FxSheet.see(water, 0.82 * k)
		FxSheet.px(on, x0 + i, 2 - hh, 1, hh - 1, c)
		if i > 0 and i < w - 1:
			FxSheet.px(on, x0 + i, 1, 1, 1, c)
		if i >= ph % 2 and i < ph % 2 + w - 1:
			FxSheet.px(on, x0 + i, 2 - hh, 1, 1, FxSheet.see(edge, k))
	for gx: int in [x0 - 2 - ph, x0 + w + ph]:
		var k := _here(life, at, gx + 1.0, -1.0)
		if k > 0.0:
			FxSheet.px(on, gx, -1, 2, 1, FxSheet.see(life.glint, 0.5 * k))
	var rt := fposmod(t * 0.9 + at.x * 0.013, 1.0)
	var rr := w / 2.0 + 1.0 + rt * 7.0
	for i in 20:
		var an := i / 20.0 * 6.283
		var x := FxSheet.r(cos(an) * rr)
		var y := FxSheet.r(sin(an) * rr * 0.35)
		var k := _here(life, at, x + 0.5, y + 0.5)
		if k > 0.0:
			FxSheet.px(on, x, y, 1, 1, FxSheet.see(life.glint, 0.45 * (1.0 - rt) * k))
	var st: float = t - _since.get(a.id, -9.0)
	if st < SPLASH:
		for i in 6:
			var y := -8.0 * st * (1 + i % 2) + 22.0 * st * st
			FxSheet.px(on, FxSheet.r((i - 2.5) * 3.2 * (1.0 + st * 3.0)), FxSheet.r(-2.0 + y), 1, 1 + i % 2, FxSheet.see(life.glint, 1.0 - st / SPLASH))


static func _here(life: WorldLife, at: Vector2, x: float, y: float) -> float:
	var p := at + Vector2(x, y)
	if life.is_flood(p):
		return 1.0
	return minf(1.0, life.wet(p) / 0.08)
