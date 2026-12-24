class_name PerfReport
extends RefCounted
## The copyable FPS report (like the web game's): every frame is filed under what he was doing (fight, walking, calm),
## each second becomes one sample (fps, slowest frame, draws, objects, our own work, where he stood). The HUD's
## "Copy FPS report" button turns the last 2 minutes into plain text on the clipboard so he can paste it into a chat.
## Reads the game; never changes it.

const KEEP_S := 120                   # seconds of samples kept
const AWAY_MS := 3000.0               # a gap this long is the tab put away, not a slow frame: start the second again

var state: GameState
var me := -1
var zoom := 1
var _samples: Array = []              # one Dictionary per second
var _cur := {}
var _sec_start := 0
var _last_us := 0


## Once a frame, after the game stepped. rules_ms / screen_ms: our own work this frame.
func frame(rules_ms: float, screen_ms: float) -> void:
	var now := Time.get_ticks_usec()
	var dt_ms := (now - _last_us) / 1000.0 if _last_us > 0 else 0.0
	_last_us = now
	if dt_ms > AWAY_MS:
		_cur = {}
		return
	var p := state.player(me)
	if p == null:
		return
	var what := "dead" if p.dead else ("fight" if Combat.in_combat(state, p) else ("walking" if p.moved else "calm"))
	if _cur.is_empty():
		_sec_start = now
		_cur = {"frames": 0, "ms": [], "worst": 0.0, "rules": 0.0, "screen": 0.0, "kinds": {}, "draws": 0, "objs": 0}
	if dt_ms > 0.0:
		_cur.frames += 1
		_cur.ms.append(dt_ms)
		_cur.worst = maxf(_cur.worst, dt_ms)
	_cur.rules += rules_ms
	_cur.screen += screen_ms
	_cur.kinds[what] = _cur.kinds.get(what, 0) + 1
	_cur.draws = maxi(_cur.draws, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
	_cur.objs = maxi(_cur.objs, int(Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)))
	if now - _sec_start >= 1000000:
		var n := maxi(1, _cur.frames)
		var best := ""
		for k: String in _cur.kinds:
			if best == "" or _cur.kinds[k] > _cur.kinds[best]:
				best = k
		var near := 0
		for m in state.mobs:
			if not m.dead and m.pos().distance_to(p.pos()) < 120.0:
				near += 1
		_samples.append({"t": state.time, "fps": _cur.frames * 1000000.0 / (now - _sec_start), "worst": _cur.worst,
			"rules": _cur.rules / n, "screen": _cur.screen / n, "what": best, "draws": _cur.draws, "objs": _cur.objs,
			"x": roundi(p.x), "y": roundi(p.y), "mobs": near, "ms": _cur.ms})
		while _samples.size() > KEEP_S:
			_samples.pop_front()
		_cur = {}


func text() -> String:
	var L: PackedStringArray = []
	var vs := DisplayServer.window_get_size()
	L.append("Godot FPS report, build %s, %d s recorded" % [BuildStamp.ID, _samples.size()])
	L.append("Device: %s %s | %s %s | screen %dx%d | zoom %d" % [OS.get_name(), OS.get_model_name(),
		RenderingServer.get_video_adapter_vendor(), RenderingServer.get_video_adapter_name(), vs.x, vs.y, zoom])
	L.append("")
	L.append("By situation: fps avg / low 5% | slowest frame | draws | objects | our work (rules + screen ms a frame)")
	for what in ["fight", "walking", "calm", "dead"]:
		var ms: Array = []
		var worst := 0.0
		var draws := 0
		var objs := 0
		var work := 0.0
		var secs := 0
		for s in _samples:
			if s.what != what:
				continue
			secs += 1
			ms.append_array(s.ms)
			worst = maxf(worst, s.worst)
			draws = maxi(draws, s.draws)
			objs = maxi(objs, s.objs)
			work += s.rules + s.screen
		if ms.is_empty():
			continue
		ms.sort()
		var total := 0.0
		for v: float in ms:
			total += v
		var p95: float = ms[mini(ms.size() - 1, int(ms.size() * 0.95))]
		L.append("%-8s %3d s: %d / %d fps | %d ms | %d | %d | %.2f ms" % [what, secs, roundi(1000.0 * ms.size() / total),
			roundi(1000.0 / p95), roundi(worst), draws, objs, work / secs])
	L.append("")
	L.append("Each second (newest last): what, fps, slowest ms, draws, objects, monsters within 120 px, spot x,y")
	for s in _samples.slice(maxi(0, _samples.size() - 40)):
		L.append("%s %d %d %d %d m%d @%d,%d" % [s.what, roundi(s.fps), roundi(s.worst), s.draws, s.objs, s.mobs, s.x, s.y])
	return "\n".join(L)
