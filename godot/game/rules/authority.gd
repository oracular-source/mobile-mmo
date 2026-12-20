class_name Authority
extends RefCounted
## The seam (GODOT2 layer 3): the one place that accepts players' requests and decides what monsters do. Today the host
## phone runs HostAuthority; a real server can run a ServerAuthority at the same spot later, and a guest phone would
## run one that forwards intents and applies the host's results. Rules code never asks "am I the host?".

var state: GameState


func _init(s: GameState) -> void:
	state = s


## A player's request (touch, keys, a bot, a guest's message), applied at the start of the next step.
func submit(_player_id: int, _intent: Intent) -> void:
	push_error("Authority.submit: use a concrete authority")


## One fixed tick of game time.
func step(_dt: float) -> void:
	push_error("Authority.step: use a concrete authority")
