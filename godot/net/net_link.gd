class_name NetLink
extends RefCounted
## The line between phones, and nothing about the game: packets out, news in. `WebLink` = the browser's phone-to-phone line;
## `LoopLink` = two games in one program (tests). A real server's line can be a third.
## News from take(): ["code", code]  ["open", who]  ["data", who, PackedByteArray]  ["close", who]  ["step", words]  ["fail", words]

func host() -> void:
	pass


func join(_code: String) -> void:
	pass


func send(_who: int, _packet: PackedByteArray) -> void:
	pass


func take() -> Array:
	return []


func drop(_who: int) -> void:
	pass


func close() -> void:
	pass
