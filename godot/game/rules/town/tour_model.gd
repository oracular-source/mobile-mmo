class_name TourModel
extends RefCounted
## Where one player's tour stands this session (`PlayerModel.tour`), beside what is saved in `PlayerModel.tut` (step, stop,
## the places he has called from). Forgotten when the game closes: the step then starts from its first line again.

var again: bool = false              # someone else on this phone has had the tour, so he asks first
var him: FolkModel                   # the wizard as last seen: another one means another area, so start from there
var led: bool = false                # he has set off on this walk
var here: int = -1                   # the stop he is standing at
var through: bool = false            # he has walked through the gate into town ahead of you
var walk_t: float = 0.0              # seconds since he set off, and how many of his walking lines are said
var walk_line: int = 0
var far_t: float = 0.0               # seconds you have been far from him
var stone: bool = false              # handed over, shown and done, once each: the stone, the ring, the orbs, the rest
var ring: bool = false
var orbs: bool = false
var bag_mark: bool = false
var bags_shut: bool = false
var bank_shown: bool = false
