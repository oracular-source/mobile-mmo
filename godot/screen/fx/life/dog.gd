class_name FarmDog
extends Critter
## The dog by the forge (js/world.js, Town 1). Asleep it breathes; come close and its head comes up with a huff, it watches you
## and wags; closer still it barks a few times. A few seconds after you leave, the head goes back down.

enum { SLEEP, SLEEP2, RISE1, RISE2, UP, WAG, BARK, BARK2 }

var sheet := FxSheet.of("dog")
var rise := 0.0
var bark := 0.0
var barks := 0
var gap := 0.0
var rest := 0.0
var away := 0.0
var wag := 0.0


func setup(_d: Dictionary, _i: int) -> void:
	doing = &"sleep"


func tick(dt: float, near: float, _from_home: float) -> void:
	bark -= dt
	wag -= dt
	match doing:
		&"sleep":
			if near < 64.0:
				doing = &"rise"
				rise = 0.0
				rest = some(0.6, 1.2)
				away = 0.0
				dir = 1 if life.you.x > at.x else -1
				life.sound("dog_huff", at)
		&"rise":
			rise += dt
			if rise >= 0.3:
				doing = &"up"
		&"settle":
			rise -= dt
			if near < 64.0:
				doing = &"rise"
			elif rise <= 0.0:
				doing = &"sleep"
		_:
			dir = 1 if life.you.x > at.x else -1
			away = away + dt if near > 90.0 else 0.0
			if away > 3.0:
				doing = &"settle"
				rise = 0.3
				barks = 0
			elif barks > 0:
				gap -= dt
				if gap <= 0.0:
					barks -= 1
					bark = 0.16
					gap = 0.38
					life.sound("dog_bark", at)
					if barks == 0:
						rest = some(3, 6)
			else:
				rest -= dt
				if near < 36.0 and rest <= 0.0:
					barks = 1 + randi() % 3
					gap = 0.0
				if wag <= 0.0 and randf() < dt * 0.5:
					wag = some(0.6, 1.4)


func layers() -> int:
	var i := UP
	if doing == &"sleep" or still:
		i = SLEEP2 if int((life.time + beat) / 1.2) % 2 else SLEEP
	elif doing == &"rise" or doing == &"settle":
		i = RISE1 if rise < 0.1 else RISE2 if rise < 0.2 else UP
	elif bark > 0.0:
		i = BARK2 if bark > 0.08 else BARK
	elif wag > 0.0 and int(life.time * 8.0) % 2:
		i = WAG
	stand(sheet, i)
	return 0
