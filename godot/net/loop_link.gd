class_name LoopLink
extends NetLink
## Two or more games in one program, for tests. late: news is held back this many take() calls, like a slow line.

static var _open := {}               # code -> the hosting LoopLink

var late := 0
var sent := 0                        # bytes, for measuring
var _news: Array = []                # [take() calls left, news]
var _far := {}                       # who -> [LoopLink, who I am to them]
var _code := ""


func host() -> void:
	_code = "TEST"
	_open[_code] = self
	_tell(["code", _code])


func join(code: String) -> void:
	var h: LoopLink = _open.get(code)
	if h == null:
		_tell(["fail", "No game with code %s." % code])
		return
	var who := h._far.size() + 1
	while h._far.has(who):
		who += 1
	h._far[who] = [self, 0]
	_far[0] = [h, who]
	h._tell(["open", who])
	_tell(["open", 0])


func send(who: int, packet: PackedByteArray) -> void:
	sent += packet.size()
	if _far.has(who):
		(_far[who][0] as LoopLink)._tell(["data", _far[who][1], packet])


func take() -> Array:
	var out := []
	for n: Array in _news:
		n[0] -= 1
	while not _news.is_empty() and _news[0][0] <= 0:
		out.append(_news.pop_front()[1])
	return out


func drop(who: int) -> void:
	if _far.has(who):
		var f: Array = _far[who]
		_far.erase(who)
		(f[0] as LoopLink)._far.erase(f[1])
		(f[0] as LoopLink)._tell(["close", f[1]])


func close() -> void:
	for who: int in _far.keys():
		drop(who)
	_open.erase(_code)


func _tell(n: Array) -> void:
	_news.append([late + 1, n])
