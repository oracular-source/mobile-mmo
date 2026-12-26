# Glossary

The one list of our names and words. Every chat uses these; old or other names sit under _Avoid_. A name changes here first, in the same push (skill: `.claude/skills/glossary`). Definitions say what a thing is, never numbers or code (those live in `js/data/` and the board). Placeholders (Town 1, Zone 2, Dungeon 1) stay until the owner names them.

## The game

**Oren's Eye**:
The game's working name, pending a trademark search before it's final.

**Ashfen Hollow**:
**Zone 1**'s working name: a cursed borderland outside **Town 1**, levels 1-15. Also the name of the public showcase.

**Zone 1**:
The first zone, finished end to end (love pass included) before anything else starts. Areas: **Town 1**, the **Crossroads**, the **Rat tunnel**, the **Sunken Graveyard** and its **Crypt**, **Wolfwood**, the **Ruined Chapel** and **Dungeon 1**.
_Avoid_: the starter zone, Ashfen (alone)

**Zone 2**:
The next zone (levels 15-18 or 15-22, not decided), sized by travel time on foot and on the **Horse**. Not started until **Zone 1** is finished.

## Places

**Town 1**:
The hub town where a new character starts; the bank, the blacksmith and the well.
_Avoid_: the city, hub city

**Crossroads**:
The open fields outside **Town 1**'s gate, with a road to each area. Levels 1-3.
_Avoid_: Gate Road (the old sandbox, now DEV only)

**Rat tunnel**:
The damp earth tunnel under the sinkhole east of the **Crossroads**, with **Old Gnawbone** at the bottom.
_Avoid_: the mine, the sinkhole (that's only its entrance)

**Sunken Graveyard**:
The graveyard west of the **Crossroads**, under a broken bell tower.
_Avoid_: the cemetery

**Crypt**:
The open, shared crypt under the back of the **Sunken Graveyard**, where the **Skeleton King** sits. Not instanced.
_Avoid_: Dungeon 1 (a different place), the old prototype dungeon (DEV only, with **Boss 1**)
_Open:_ Art 2's question 23 asks whether "the crypt" in a note meant the graveyard above or this crypt below.

**Wolfwood**:
The pine forest north of the **Crossroads**, darker the deeper you go; **Greyfang** wanders it.
_Avoid_: the forest, the woods

**Ruined Chapel**:
The chapel grounds in the deep wood, with fen cultist camps outside and the way into **Dungeon 1** under the altar.

**Dungeon 1**:
**Zone 1**'s only instanced dungeon, two floors under the **Ruined Chapel**: the **Drowned Prior**, the optional **Bellringer**, then **Brother Iris** in his sanctum. A 10-15 minute run.
_Avoid_: Brother Iris's chapel (fine in talk, not as its name), the crypt

## Bosses and named

**Brother Iris**:
**Dungeon 1**'s last boss, a puppet priest hung by his sleeves on his altar, fighting with circling fires and candles.
_Avoid_: Malrec, Brother Malrec, Boss 1

**Drowned Prior**:
**Dungeon 1**'s mini boss, who locks you in and floods his chamber.
_Avoid_: the Prior (fine in talk)

**Bellringer**:
The optional boss in **Dungeon 1**'s bell foundry; his **Toll** is a ring you break by standing behind cover.

**Skeleton King**:
The named at the **Crypt** throne, summoned with a crown shard.

**Old Gnawbone**:
The giant rat named at the bottom of the **Rat tunnel**, summoned with a severed paw.

**Greyfang**:
**Wolfwood**'s named wolf, who wanders with his pack. He has no den (cut Dec 20: "he lives in the woods"); the **Boar cave** took its spot.

**Named rare**:
A rare, tougher version of an area's mob with its own name and look, always at its spot, back 5 minutes after it dies: Ironshell (Crossroads), the Pale Rat (Rat tunnel), the Weeping Bride (Sunken Graveyard), Old Scar (Wolfwood), Brother Tallow (Ruined Chapel).
_Avoid_: Ashen Acolyte (now Brother Tallow)

**Boss 1**:
The old prototype dungeon's boss, kept only in DEV. Not **Brother Iris**.

**Neros**:
A name the owner saved for later. Not used yet.

## Classes and combat

**Class**:
One of the 14 playable classes: Warrior, Cleric, Druid, Enchanter, Rogue, Necromancer (the six at launch), Paladin, Shadow Knight, Wizard, Magician, Ranger, Monk, Shaman, Bard.

**Main attack**:
The sword button's attack each class always has, separate from its spells.
_Avoid_: auto attack, melee (casters' main attacks can be ranged)

**Main-attack passive**:
The small extra each class's **Main attack** carries (Paladin's guard, Ranger's range bonus), with build-ups shown as three marks.
_Avoid_: passive (alone, too vague)

**Fork**:
A pick between two versions of a skill at levels 10, 12 and 14.
_Avoid_: talent, level 10+ choice (fine in talk)

**Camp**:
A group of mobs that stand together and are pulled together, EverQuest-style.

## World and items

**Horse**:
The first mount, planned for around level 10 (MOUNT1); in DEV now.
_Avoid_: mount (fine for the whole system, MOUNT1)

**Soul**:
What you leave when you die; you walk back to it. No repair costs.
_Avoid_: corpse run, body

**Hidden chest**:
A chest off the main road in each area that rolls gear for your class and refills after a while.

**Love pass**:
The last polish pass on **Zone 1**: many small details that make places feel alive, before more friends play.

**First-visit moment**:
A small thing that happens the first time you reach a spot and stays for good (the graveyard branch, the cat at the well) (FIRST1).

## How we work

**Lane**:
One of the five chats and its work: **Code**, **Art 1**, **Art 2**, **Sound**, **Desk**.
_Avoid_: chat (fine in talk), Build (now Code), Playtest (now Desk)

**Code**:
The lane for bugs, balance, multiplayer, maps, items and mount code.
_Avoid_: Build

**Art 1**:
The lane for player characters, plus the chapel cult's 8 directions and Brother Iris's body.

**Art 2**:
The lane for monsters, bosses (other than Iris's body), mounts and the world.

**Sound**:
The lane for music, ambience and sound effects.

**Desk**:
The lane for the owner's notes, ideas, design talks and what's waiting on him. Never touches game code.
_Avoid_: Playtest, the hub (Desk isn't the hub; the board is)

**Board**:
`docs/board.md`: each lane's list (Now), decisions, known issues, changelog. Where every chat starts.

**Backlog**:
`docs/backlog.md`: every idea lands here first, with value and effort, before anything is built.

**Card**:
One piece of work on the **Board** or **Backlog**, named by a short code (TREE1, BAL2, MOUNT1).
_Avoid_: ticket, issue

**Showcase**:
A lane's page of clips the owner reviews (Code, Art, Sound). The working showcase is the full archive; the public showcase is the short reel for other people.

**Pixel notes**:
A lane's page where the owner marks exact pixels and areas on pictures to fix.

**Pilot**:
One small example of a big change, shown to the owner before it's spread wider.

**Chat light**:
The 🟢/🟡/🔴 line at the end of every reply saying when to start a new chat.

**ENG1**:
The engine plan: finish **Zone 1**, then move the game to Godot.
_Avoid_: the port, the rewrite


## Added Dec 20 (Zone 1 grill)

**Boar cave**:
The enterable cave in **Wolfwood** with boar packs and the **Boar boss** at the back (card BOAR1). It sits where Greyfang's den was; in the files the map is `boar_cave` and its mouth in Wolfwood the object `boar_cave_mouth` (with `boar_cave_path`, its worn path).
_Avoid_: Greyfang's den, `wolf_den` (cut Dec 20)

**Boar boss**:
Placeholder name for the boar cave's boss; summoned with a **Curled Tusk**; shown in the game as "Boar Boss" (`boarboss`). The owner names him later.

**Curled Tusk**:
The **Boar boss**'s summon key (item `curled_tusk`, key rarity): 1 in 15 from every thornback boar in **Wolfwood**, outside and in the **Boar cave**; laid on the straw at the back of the cave.
_Avoid_: tusk (alone): **Boar Tusk** is the junk every boar drops (`tusk`)

**Play stats**:
The anonymous visit counter on the live game (card STATS1): devices, session length, how far they get; never names.

**Wallowed Boots**:
The **Boar boss**'s pink (feet), stats only.

**Pink**:
A named's item: stats and its boss's colours, no trick.

**Purple**:
The tier above **Pink**, dropped by dungeon bosses (1 in 5 at the lowest tier); the only gear with a trick (card PURP1). Colour `#b57bff`.

**Full kit**:
One Zone 1 pink in every gear slot, one per named (card KIT1).

**Crypt bat** (`cbat`, `crypt_bat` in map files)
The small bats asleep under the crypt's walls that drop and bite (live Dec 24, CBATS). The Skeleton King's bats (`kbat`) are his own. Drops a **Torn Bat Wing** (junk).

**Drowned monk** (`drown`)
The dead of Dungeon 1's water: the cistern's six, the pair beside the **Drowned Prior** and the ones he raises (live Dec 24). In the files they are still `corpse` and `skeleton` lines with their own numbers.
_Avoid_: shambling corpse, crypt skeleton (for these)
