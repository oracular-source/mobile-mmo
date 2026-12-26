class_name BarButton
extends RefCounted
## One thing under your thumbs: what it is, where it stands, and how it looked when it was last drawn (action_bar.gd compares, so
## nothing is drawn again until something about it changes).

enum { QUEUED = 1, NO_MANA = 2, COOLING = 4, PLAYING = 8, COMBO = 16, FRESH = 32, FLASH = 64, LIT = 128, LOCKED = 256, PICKED = 512, DIM = 1024 }

var what: StringName                 # slot, back, next, sit, pet_attack, pet_back, pet_all, pet, pet_break, sword, menu, mount
var n := 0                           # which slot, or the pet's id
var box: Rect2                       # page px
var round_one := false               # the spell pad's
var look := 0                        # the flags above
var secs := 0                        # seconds written in front
var shade := 0                       # page px the cooldown shade is high
var cost := 0
var ab: AbilityDef
var flash_until := 0                 # ms


static func make(kind: StringName, at: Rect2, number := 0, circle := false) -> BarButton:
	var b := BarButton.new()
	b.what = kind
	b.box = at
	b.n = number
	b.round_one = circle
	return b


func has(p: Vector2) -> bool:
	return p.distance_to(box.get_center()) <= box.size.x / 2.0 if round_one else box.has_point(p)
