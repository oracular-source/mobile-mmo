# godot/net: playing together (GODOT2 layer 5, MPGODOT1)

Pilot (Dec 25): two phones, the crossroads, walking and fighting. Menu, Group: Host shows a 4-letter code, Join takes it.

**The shape:** the host's phone runs the one real game. A friend's character comes in as their save, lives in the host's `GameState.players`
like the host's own, and their requests go through the same `Authority`. After every second rules tick (15 a second) the host sends what
changed. The guest's phone writes that into its own `GameState` and re-emits the host's events, so screen, sound and HUD don't know the
difference. Only a guest's own walking happens at once on their phone; the host's copy of them walks after that spot by the ordinary rules.

| File | Owns |
| --- | --- |
| `party.gd` | Host, Join, Leave, what the Group page and `slice.gd` talk to; swaps `slice.auth`; brings you home with your save. |
| `host_session.gd` | The host's half: letting guests in, `MAY` (what they may ask), following their steps, sending changes. |
| `guest_authority.gd` | The guest's half: own steps, the host's packets into the state, gliding everyone between packets. |
| `net_codec.gd` | Models to plain data by their own field lists: a new field travels by itself. HOME = never sent, OWN = only to its player. |
| `net_link.gd`, `web_link.gd`, `loop_link.gd` | The line: PeerJS in the browser (the web game's matchmaker and relay), or two games in one program for tests. |

Rules touched: `GameState.held` (ways out shut), `PlayerModel.visitor`, `KillPayout._friend` (everyone here is paid; the event has `shared`,
so looks and sounds of the kill play once), `SaveSchema.unpack_here`, `PlayerTick`'s walk in three steps, `HostAuthority.walk_intent`.

Check: `godot --headless --path godot -s res://game/tests/together_test.gd` (two whole games, a perfect and a slow line, all 14 classes as the guest).
In browsers: two Chrome windows with `window.orenNetOpts` pointing at a local `peer` server.

**Not yet (in this order, if he likes it):** every area with the group travelling (one area's world per `GameState`, see `travel.gd`); healing and
buffs on friends, tapping their row; monsters tougher for a group (`gn`, web js/net.js mobScale, groupDef); 3-8 players (`HostSession.MAX`; the
protocol already goes by id); coming back by itself after a locked phone (web rejoinTick); charmed pets, bosses' own state (`m.boss`),
the wizard and townsfolk for guests; names; trees fading for a friend behind them.
