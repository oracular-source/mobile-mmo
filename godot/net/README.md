# godot/net: playing together (GODOT2 layer 5, MPGODOT1)

Two phones (Dec 26), any area, together or apart. Menu, Group: Host shows a 4-letter code, Join takes it.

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

**Areas:** `rules/worlds.gd` keeps one `GameState` per area somebody is in; `Travel.apply` asks it when `GameState.worlds` is set. The host's screen holds on to
one GameState (`main`), so when the host leaves friends behind, the area's contents move out (`take_all`), not the host. `HostSession.Room` = what the friends in one area
have been told; a newcomer sets `full` and everything is said once more. `NetCodec.place` carries doors, water, chests, the run and the finale; a monster's `boss` script
travels field by field. Everyone in Dungeon 1 is on one floor. Ids come from one shared count.

Rules touched: `PlayerModel.visitor`, `KillPayout._friend` (everyone in the area is paid; the event has `shared`, so looks and sounds of the kill play once),
`SaveSchema.unpack_here`, `PlayerTick`'s walk in three steps, `HostAuthority.walk_intent`, `DungeonRun.settle / close / rehear`, `rules/group_size.gd`.

**For each other** (`rules/friends.gd`): `PlayerModel.ally_id` = who your heals go to; `cast_for` = who the spell you started is for. `healed`, `hot_on` and `buff_on` carry `by`.

Checks: `godot --headless --path godot -s res://game/tests/together_test.gd` (rules and wire: a perfect and a slow line, all 14 classes, splitting up, the dungeon);
`godot --headless --path godot res://screen/tests/together_screen.tscn` (two whole games on screen: every area, six bosses; 3 min; `-- --out DIR` under xvfb for pictures).
In browsers: two Chrome windows with `window.orenNetOpts` pointing at a local `peer` server.

**Not yet:** the list is on the board card MPGODOT1.
