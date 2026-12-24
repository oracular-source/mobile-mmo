class_name DecoyModel
extends Actor
## The Enchanter's Phantasm: a see-through copy of you. Monsters near it swing at it and hit nothing.

const PULL := 110.0                  # combat.js victimSolo: monsters this close go for it

var owner_id: int = -1
var t: float = 0.0                   # seconds left
