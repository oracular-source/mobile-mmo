class_name SpellLook
extends RefCounted
## One family of spell looks (js/anim.js): the light on a staff, bolts, what stays round you, what lies on the ground, what is
## thrown. FxHome keeps one of each for the whole game, passes on the game's events, and asks it to draw into the shared
## layers. Looks only: reads the rules, changes nothing; teammates are drawn the same way as you (always loop state.players).
##
## To add one: a file here extending SpellLook and a line in all(). When a spell's effect must wait for the drawn move
## (staff lands, hand opens), the seconds are in data().moves (tools/godot_export_spells.py), never typed in here.

const DATA := "res://assets/fx/spells.json"
const LEVELS := 16.0               # LEVEL_CAP, for looks that grow with you
const WHITE_HOT := Color("#fffbe8")
const STAMP_MAX := 16

static var _data := {}
static var _stamps: ImageTexture

var home: FxHome
var state: GameState


static func all() -> Array[SpellLook]:
	return [StaffGlow.new(), SpellBolts.new(), SpellSparks.new(), GroundLooks.new(), ThrownLooks.new(), SongLooks.new(), SelfLooks.new()]


# ---------- What a look fills in ----------

func new_area() -> void:
	pass


func heard(_kind: StringName, _d: Dictionary) -> void:
	pass


func tick(_dt: float) -> void:
	pass


## Has something to draw in this layer now (FxKind.FLOOR, OVER, GLOW, LIT). An empty layer costs nothing.
func busy(_layer: int) -> bool:
	return false


func draw(_on: CanvasItem, _layer: int) -> void:
	pass


## Lights it carries this frame: on.add(where, radius, warm, cool); 0, 0 only thins the darkness.
func lights(_on: DarkLights) -> void:
	pass


## Seconds your number for this `hit`, `miss` or `healed` waits for what flies; -1 = not mine.
func number_wait(_kind: StringName, _d: Dictionary) -> float:
	return -1.0


# ---------- Shared by all of them ----------

static func data() -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	return _data


## The numbers on a drawn move (fx, rel, glow, land...), with what differs bare-handed; {} = it has no drawing of its own.
func move(p: PlayerModel, ability: StringName) -> Dictionary:
	var q: Dictionary = data().moves.get(String(p.cls.id), {}).get(String(ability), {})
	if not q.has("bare") or armed(p):
		return q
	var out := q.duplicate()
	out.merge(q.bare, true)
	return out


## Is a weapon showing in his hands?
func armed(p: PlayerModel) -> bool:
	var v: ActorView = home.actors.view(p.id)
	return v != null and v.holds("w")


## js/anim.js glowLv: how big a spell looks, 0 small, 1, 2 big and a little past it: its mana cost, growing with your level.
func size(p: PlayerModel, a: AbilityDef) -> float:
	var t := 2.0 if a.mana >= 20.0 else 1.0 if a.mana >= 10.0 else 0.0
	if a.mana <= 0.0:
		return t
	var r := Rules.mana_cost(state.tuning, p.cls, a, p.lvl) / a.mana
	return minf(2.5, t + 0.4 * log(r) / log(2.0)) if r > 1.0 else t


## Seconds from the button (or the end of the cast bar) until the spell leaves him: his own drawn move's first beat, or the
## raise and hold of a cast (js/anim.js castHoldPose; longer the bigger the spell).
func release(p: PlayerModel, a: AbilityDef) -> float:
	var q := move(p, a.id)
	if q.has("first"):
		return q.first
	if a.cast_time > 0.0:
		return 0.0
	var hero := HeroSet.of(p.cls.id)
	return float(hero.hold.raise) + at_size(hero.hold.hold, size(p, a)) if hero and not hero.hold.is_empty() else 0.08


## js/anim.js tierAt: a size table read at a smooth step; past its end it carries on.
static func at_size(table: Array, g: float) -> float:
	var i := mini(table.size() - 2, int(maxf(0.0, g)))
	return table[i] + (table[i + 1] - table[i]) * (maxf(0.0, g) - i)


## js/anim.js growStep: 0, 1 or 2, from the level a spell is learned to the top.
static func grow_step(p: PlayerModel, ability: StringName) -> int:
	var a := p.ability(ability)
	var lo := a.level if a else 1
	return clampi(int((p.lvl - lo) * 3.0 / maxf(1.0, LEVELS - lo + 1.0)), 0, 2)


## js/anim.js spellBolt's test: a spell that flies from the staff, not a weapon's throw.
static func is_bolt(a: AbilityDef) -> bool:
	return a.beam_color.a > 0.0 and not a.melee and not a.params.has("shot") and not a.params.has("bow")


## Where his feet are drawn, on whole ground pixels.
func feet(a: Actor) -> Vector2:
	return FxSheet.rv(home._drawn_at(a))


## Half way up a monster's picture: where bolts land (js/anim.js boltAim).
func middle(m: Actor) -> Vector2:
	var v: ActorView = home.actors.view(m.id)
	var high := v.side_height() if v else 14.0
	return home._drawn_at(m) + Vector2(0, 1.0 - FxSheet.r(high / 2.0) - (5.0 if v and v.pics and v.pics.floats else 0.0))


## A soft round light of whole-pixel radius r, for the GLOW layer (js/anim.js castGlowStamp). Every size is on one picture.
static func glow(on: CanvasItem, at: Vector2, r: int, c: Color, a: float) -> void:
	r = clampi(r, 2, STAMP_MAX)
	var z := r * 2 + 1
	on.draw_texture_rect_region(stamps(), Rect2(FxSheet.rv(at) - Vector2(r, r), Vector2(z, z)), Rect2(r * r + r - 6, 0, z, z), FxSheet.see(c, a))


static func stamps() -> ImageTexture:
	if _stamps == null:
		var im := Image.create_empty(512, STAMP_MAX * 2 + 1, false, Image.FORMAT_RGBA8)
		for r in range(2, STAMP_MAX + 1):          # side by side with a clear column between: x = the widths before it
			var x0 := r * r + r - 6
			for y in r * 2 + 1:
				for x in r * 2 + 1:
					var v := maxf(0.0, 1.0 - Vector2(x - r, y - r).length() / (r + 0.5))
					im.set_pixel(x0 + x, y, Color(1, 1, 1, v * v))
		_stamps = ImageTexture.create_from_image(im)
	return _stamps


## A square of s pixels round a spot, as the web draws bolts.
static func dot(on: CanvasItem, at: Vector2, s: int, c: Color) -> void:
	FxSheet.px(on, FxSheet.r(at.x) - (s >> 1), FxSheet.r(at.y) - (s >> 1), s, s, c)
