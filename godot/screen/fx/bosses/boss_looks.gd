class_name BossLooks
extends RefCounted
## Which boss (monster type) has which look. One line each; paths, so only what is met gets loaded.

const LOOKS := {
}
const ROOMS := ""                  # a dungeon area's doors, water, chests and stairs


static func make(path: String, home: FxHome, m: MobModel) -> BossLook:
	if path == "":
		return null
	var l: BossLook = (load(path) as GDScript).new()
	l.home = home
	l.state = home.state
	l.m = m
	l.begin()
	return l
