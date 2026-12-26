class_name Bird
extends Critter
## Crows, and the crossroads' songbirds (js/crows.js). A scared one crouches, springs off with hard flaps and flies until it
## is really off the screen; later it flies back in and lands on its perch. Nothing pops in or out of view.
## sit > crouch > fly > gone > in > land > sit.

const CROUCH := 0.15
const LAND := 0.62
const WAIT := Vector2(11, 16)
const RETRY := Vector2(6, 10)
enum { SIT, PECK, UP, LEVEL, DOWN, GLIDE, FLARE }
const SHADOW := Color("#050607")

var sheet: FxSheet
var on_ground := false            # else it sits up on something, over everyone
var song := false                 # a songbird: it chirps on its perch now and then
var chirp := some(2, 10)
var spook := 0.0                  # its neighbour left: it goes in a moment
var peck_in := 0.0
var peck := 0.0
var wait := 0.0
var again := false                # it turned away from its perch: it tries again sooner
var lead := false
var aim := Vector2.ZERO
var v := Vector2.ZERO
var wing := 0.0
var glide := false
var u := 0.0
var rem := 99.0
var way := PackedVector2Array([Vector2.ZERO, Vector2.ZERO, Vector2.ZERO])


func setup(d: Dictionary, i: int) -> void:
	on_ground = not d.has("high")
	song = d.has("song")
	sheet = FxSheet.of("bird_%d" % (1 + i % 3 if d.has("song") else 0))
	peck_in = some(1, 4)


func _down() -> bool:
	return doing == &"sit" or doing == &"crouch" or doing == &"land"


func _height() -> float:
	return maxf(0.0, home.y - at.y) * 0.75


func scare(with_neighbour: bool) -> void:
	doing = &"crouch"
	t = 0.0
	spook = 0.0
	again = false
	lead = with_neighbour
	dir = 1 if at.x > life.you.x + 4 else -1 if at.x < life.you.x - 4 else [1, -1][randi() % 2]
	life.sound(["songbird_a", "songbird_b"][randi() % 2] if song else "crow", at)
	var a := some(0.62, 0.85) if with_neighbour else some(0.3, 0.5)
	aim = Vector2(cos(a) * dir, -sin(a))
	if not with_neighbour:
		for c in life.critters:
			if c is Bird and c != self and c.doing == &"sit" and (c as Bird).spook <= 0.0 and c.at.distance_to(at) < 56.0:
				(c as Bird).spook = some(0.22, 0.42)


func _flap(dt: float, hard: bool) -> void:
	wing += dt * (5.4 if hard else 3.6)
	if not hard:
		glide = fmod(wing, 7.0) >= 5.0          # five beats, then a glide two beats long


func tick(dt: float, near: float, from_home: float) -> void:
	match doing:
		&"gone":
			if t < wait:
				return
			if not life.seen(home, 28):
				_perch()
				return
			if from_home < 72.0:
				return
			# In from the side away from you, over your head, on a shallow curve that dips and rises to the perch.
			var s := 1 if home.x > life.you.x + 12 else -1 if home.x < life.you.x - 12 else [1, -1][randi() % 2] as int
			var scr := life.screen
			var x := maxf(scr.end.x + 14, home.x + 70) if s > 0 else minf(scr.position.x - 14, home.x - 70)
			way[0] = Vector2(x, home.y - some(44, 66))
			way[1] = Vector2(home.x + s * some(64, 84), home.y - some(34, 48))
			way[2] = Vector2(home.x + s * 26, home.y + (-2 if on_ground else 3))
			doing = &"in"
			t = 0.0
			u = 0.0
			wing = 0.0
			glide = false
			at = way[0]
			dir = -s
			for c in life.critters:
				if c is Bird and c != self and c.doing == &"gone" and c.home.distance_to(home) < 56.0:
					(c as Bird).wait = maxf((c as Bird).wait, c.t + some(0.7, 1.7))
		&"sit":
			if not life.seen(at, 16):
				return
			peck_in -= dt
			if peck_in <= 0.0:
				peck_in = some(0.8, 3)
				if randf() < 0.5:
					dir = -dir
				else:
					peck = 0.25
			peck = maxf(0.0, peck - dt)
			if song:
				chirp -= dt
				if chirp <= 0.0:
					chirp = some(6, 16)
					life.sound(["songsit_a", "songsit_b"][randi() % 2], at)
			if spook > 0.0:
				spook -= dt
				if spook <= 0.0:
					scare(true)
			elif near < (34.0 if on_ground else 26.0):
				scare(false)
		&"crouch":
			if t >= CROUCH:                      # the spring: legs first, the wings already up
				doing = &"fly"
				t = 0.0
				wing = 0.0
				glide = false
				v = Vector2(aim.x * 46.0, -62.0)
		&"fly":
			var speed := minf(150.0, 88.0 + t * 22.0)
			var k := minf(1.0, dt * 2.6)
			v.x += (aim.x * speed - v.x) * k
			v.y += (aim.y * speed * (0.8 + 0.35 * sin(t * 2.1 + beat)) - v.y) * k
			at += v * dt
			if absf(v.x) > 8.0:
				dir = 1 if v.x > 0.0 else -1
			_flap(dt, t < 0.75 and not again)
			if not life.seen(at, 22) and not (on_ground and _height() < 46.0 and life.seen(at + Vector2(0, _height()), 8)):
				doing = &"gone"
				t = 0.0
				wait = some(RETRY.x, RETRY.y) if again else some(WAIT.x, WAIT.y)
		&"in":
			rem = home.distance_to(at)
			if not life.seen(at, 22) and not life.seen(home, 28):
				_perch()
				return
			if from_home < 50.0 or near < 30.0:      # you are in its way: up and off again
				var s := 1.0 if at.x > life.you.x else -1.0
				var a := some(0.4, 0.65)
				aim = Vector2(cos(a) * s, -sin(a))
				doing = &"fly"
				t = 0.0
				again = true
				glide = false
				return
			var slope := way[0].bezier_derivative(way[1], way[2], home, u)
			u = minf(1.0, u + maxf(24.0, minf(88.0, 12.0 + rem * 1.5)) * dt / maxf(20.0, slope.length()))
			var now := way[0].bezier_interpolate(way[1], way[2], home, u)
			v = (now - at) / maxf(dt, 0.001)
			at = now
			_flap(dt, false)
			if u >= 1.0:
				doing = &"land"
				t = 0.0
				at = home
		&"land":
			if t >= LAND:
				_perch()


func _perch() -> void:
	doing = &"sit"
	t = 0.0
	at = home
	peck_in = some(0.8, 2)
	peck = 0.0


func layers() -> int:
	if on_ground and _down():
		_show(null)
		return FxKind.FLOOR
	hide()
	return 0 if doing == &"gone" else FxKind.OVER | (FxKind.FLOOR if on_ground else 0)


func draw(on: CanvasItem, layer: int) -> void:
	if layer == FxKind.OVER:
		_show(on)
		return
	var up := _height()                          # its shadow stays on the grass, smaller and fainter as it climbs
	var a := 0.4 * (1.0 - up / 46.0)
	if a <= 0.0:
		return
	var w := 6 if up < 22.0 else 3
	var x := FxSheet.r(at.x) - (w >> 1)
	var y := FxSheet.r(at.y + up)
	FxSheet.px(on, x, y - 1, w, 1, FxSheet.see(SHADOW, a))
	if up < 22.0:
		FxSheet.px(on, x + 1, y, w - 2, 1, FxSheet.see(SHADOW, a))


## Which picture, and how far down to set it so its body stays where the sitting bird's is. on = null: among the characters.
func _show(on: CanvasItem) -> void:
	var i := SIT
	var y := 0.0
	var legs := true                             # folded = the sitting picture without its feet row
	match doing:
		&"sit":
			i = PECK if peck > 0.0 else SIT
		&"crouch":
			if t < 0.1:
				legs = false
			else:
				i = UP
				y = 3.0
		&"land":
			if t < 0.1:
				i = FLARE
				y = 1.0
			elif t < 0.2:
				legs = false
			elif t > 0.34 and t < 0.5:
				y = -FxSheet.r(sin((t - 0.34) / 0.16 * PI) * 2.0)     # a small settling hop
		_:
			if doing == &"in" and rem < 24.0:
				i = FLARE if rem > 11.0 or int(t * 9.0) % 2 else UP
				y = 1.0
			elif glide or doing == &"in" and rem < 58.0:
				i = GLIDE
				y = 3.0
			else:
				var b := fmod(wing, 1.0)
				i = UP if b < 0.28 else LEVEL if b < 0.42 or b >= 0.76 else DOWN
				y = 2.0 if i == DOWN else 3.0
	var rows := 0 if legs else sheet.rows(SIT) - 1
	if on == null:
		stand(sheet, i, -y, rows)
	else:
		sheet.put(on, FxSheet.rv(at) + Vector2(0, y), i, dir < 0, Color.WHITE, rows)
