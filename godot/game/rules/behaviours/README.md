# Monster behaviours

One theme a file; each class extends `MonsterBehaviours.Behaviour` and is registered with one line in `../behaviours.gd`
`_build()`, with its flag in `tools/godot_convert_data.py` `BEHAVIOUR_CHAIN`. Keep per-monster clocks in `m.mem`.

## Boss scripts still to write (the next job)
They stand in their spots with their pictures (`assets/<look>/`, moves and casts already exported) and fight as plain
melee. What each needs, from the web game:

- **Skeleton King (`boss1`, crypt; js/world.js bossThink, js/kinghead.js):** Bone Throw (2 s cast, a thrown bone that
  lands with the hit, misses out of range; stun or fear breaks it), at half health he tears his head off and bone bats
  (`kbat`, 1 HP, swoop round you, no XP) pour out of his neck (`KING_BATS`), headless pictures (DIR_IMG.boss1h + held
  skull), the bats fly back when the fight ends; summoned with a Crown Shard at the throne; the "Crypt cleared in m:ss" line.
- **Boar Boss (`boarboss`, boar cave; js/boarboss.js):** his charge every 9 s (trot back, paw, lock the lane with a floor
  streak, run 120 px/s, hit = 65 at 13, a wall = stunned 3 s, open 2 s after a skid); a stun/root spends it (retry 3 s); the
  cave's boars don't respawn while he fights; summoned with a Curled Tusk at the straw bed. Pictures: moves `charge_*`.
- **Drowned Prior (`prior`, Dungeon 1; js/world.js graspThink, riseDead, checkLocks, vanishMob, drainFlood):** Grasp of the
  Deep (three ripple spots, 1.5 s, hands slow and hurt whoever stands on one), his drowned dead climb out of the water
  (two at most), the lock-in (portcullis drops, the room floods in 3 s), at a quarter health he wails and vanishes
  (moves `vanish`, `return`), a chest drops; the flood drains and his seal opens (the seal part is done: `gates.gd`).
- **Bellringer (`bellringer`, Dungeon 1 floor 2; js/world.js tollThink, tollRing, tollShade):** Toll (1.5 s wind-up, a
  ring that stuns close and slows far, blocked by cover: fallen bell, bell mould), vanishes at a quarter like the Prior,
  his bell stays solid when he dies; his seal opens (done in `gates.gd`).
- **Brother Iris (`iris`, js id `malrec`, the sanctum; js/malrec*.js):** the entrance (praying, rising, deacons waiting),
  his fires and orbs, Ring of Fire / Four Fires, Candle Wake (candle wisps `cwisp` drift to him and heal him), the thrown
  Ash Bolt (`far`), the break at half health (four sleeves), death and the finale (Prior and Bellringer back, the room
  floods over 60 s), the run's chest and the stairs out, the run summary. His heal and bolt already run as ordinary casts.
- **Crypt bats (`cbat`, crypt; js/cryptbats.js, new Dec 24):** hang asleep on the walls, drop awake, weave in, bite and
  flit off (`flit`). Now: they wait lying and fight as plain melee, with the King's-bat picture as a stand-in look.

Not ported here (drawn live by code in the web game, listed for later): wind sway on trees and grass (js/wind2), moving
water (js/water2.js ripples, the creek's flow), critters, the Grasp/Toll rings, the lock-in portcullis, drain whirlpool.
