class_name BossLooks
extends RefCounted
## Which boss (monster type) has which look. One line each; paths, so only what is met gets loaded.

const LOOKS := {
	&"boss1": "res://screen/fx/bosses/king_look.gd",
	&"kbat": "res://screen/fx/bosses/king_bat_look.gd",
	&"boarboss": "res://screen/fx/bosses/boar_look.gd",
	&"prior": "res://screen/fx/bosses/prior_look.gd",
	&"bellringer": "res://screen/fx/bosses/bellringer_look.gd",
	&"iris": "res://screen/fx/bosses/iris_look.gd",
}
const PLAIN := {                   # monsters that aren't bosses but draw themselves
	&"cbat": "res://screen/fx/bosses/crypt_bat_look.gd",
}
const AREAS := {                   # what one area shows whether its boss stands there or not
	"dungeon1_f2": "res://screen/fx/bosses/sanctum_look.gd",
}
const ROOMS := "res://screen/fx/bosses/rooms_look.gd"      # every area's chests and gates; a dungeon's water, fires and stairs


static func make(path: String, home: FxHome, m: MobModel) -> BossLook:
	if path == "":
		return null
	var l: BossLook = (load(path) as GDScript).new()
	l.home = home
	l.state = home.state
	l.m = m
	l.begin()
	return l
