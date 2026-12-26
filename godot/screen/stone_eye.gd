class_name StoneEye
extends Node2D
## The Seeing Stone over your head when the wizard has news or you hand something in (js/anim.js questEye, cheerDraw): it
## looks up at the one in the corner and down at you, blinks and goes. Only you see it. A child of the floating numbers'
## layer (pops.gd): above the darkness, whole screen pixels.

const RISE := 4.0

var pops: Control


func setup(layer: Control) -> void:
	pops = layer


func _process(_d: float) -> void:
	var t := SeeingStone.news_t()
	var v: ActorView = pops.actors.view(pops.me) if t < SeeingStone.NEWS_S else null
	visible = v != null and not (t > SeeingStone.NEWS_S - 0.25 and sin(t * 50.0) > 0.0)      # flickers out at the end
	if not visible:
		return
	var view := get_viewport().get_canvas_transform()
	var up := minf(1.0, t / 0.2) * RISE - roundf(sin(t * 4.0))
	position = (view * (v.feet() + Vector2(-7, roundf(-36.0 - up)))).round()
	scale = view.get_scale()
	queue_redraw()


func _draw() -> void:
	var t := SeeingStone.news_t()
	var lid := SeeingStone.blink(t - SeeingStone.NEWS_BLINK) if t >= SeeingStone.NEWS_BLINK else 0
	var from := SeeingStone.cell(0, 13) if lid == 2 else SeeingStone.cell(3 if lid else SeeingStone.gaze(), 12)
	draw_texture_rect_region(SeeingStone.sheet(), Rect2(0, 0, SeeingStone.CELL, SeeingStone.CELL), from)
