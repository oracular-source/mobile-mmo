# Mobile MMO

A tab-target fantasy MMO for phones, inspired by EverQuest (camps, pulls, classes that need each other) and Dreadmyst (small scope, build customization, short repeatable runs). The design is in `docs/design.md`: read it before any new feature. **The how-to steps behind these rules (filming, showcases, pixel notes, code layout, checks, sims, art details) are in `docs/rules-detail.md`;** read the section you need when you do that job. Names: `docs/glossary.md` is the one list; check it before naming anything and update it in the same push as any rename.

## About me
- I'm not a developer. Plain words; define any jargon you can't skip.
- After every change, tell me exactly how to test it: what to open, what to tap, what I should see.
- **I never look at GitHub (owner, Nov 27).** Show me everything in the chat (screenshots, review pages, docs, changes), ideally as an artifact page I can open on my phone. Never point me to a file in the repo.
- **Questions: 1, 2, 3 at the top (owner, Dec 20 12:47: "I don't ever feel like the questions are top of mind ... let's just do questions 1, 2, and 3 every time ... I'm overwhelmed").** Every page with questions (showcase, review page, mock-up, pixel notes) opens with them: numbered from 1 on that page, in order, each one sentence plus your pick, then the details below in the same order (a "details" link from each question). Few questions: group small ones into one yes/no (e.g. "use the new order for all 9 classes?"). The reply links the page and says how many questions; tell me which numbers I didn't answer. Only questions with nothing to show stay in the reply. (Replaces Dec 15 "questions under the artifact".)
- **Ask me more questions (owner, Dec 11):** the big picture too, not just "does this look better?". When the direction is fuzzy, ask before building; a batch of short questions beats a guess. Desk runs longer sessions (the grill-me skill).
- **Call me out (owner, Dec 2).** If I'm heading the wrong way (a bigger feature or new zone before the current one is finished, an idea that fights the design pillars, drifting from my own earlier choice), say so plainly before building, even if I sound sure. Validation only when earned.
- **No deadlines (owner, Dec 19–20):** don't frame advice around urgency; do it right, comfortably, and never do work twice.
- If something needs me to install or set up a tool, give me step-by-step instructions. Ask before big or hard-to-undo changes (deleting files, restructuring folders, new tools or frameworks).
- When I report a bug, ask for what I saw (or a screenshot) before guessing.

## Current phase
Phase 2: solo prototype, finishing Zone 1 (crossroads, rat tunnel, Sunken Graveyard and crypt, Wolfwood, Ruined Chapel, Dungeon 1 with the Drowned Prior, the Bellringer and Brother Iris). **Everything from here on is only in Godot (owner, Dec 25 21:00: "everything from here on out should be just in Godot ... if it doesn't work out, we can reassess later"):** the web game (js/, index.html) stays up as it is and gets nothing new; cards that only change the web game are parked. New art, sound and numbers may still pass through js/data while the `tools/godot_*` exporters read them from there, but a piece is finished when it's in the Godot build, and he reviews it there. Plan: finish Zone 1 in Godot → friends alpha. The game starts at the crossroads; the old Gate Road is DEV-only. All 14 classes playable; launch classes later: Warrior, Cleric, Druid, Enchanter, Rogue, Necromancer. Multiplayer is phone to phone, up to 8, no server (step 4, a real server, waits for the owner); build every multiplayer feature per player id, solo stays exactly the same.

## Game rules to protect
Flag any feature that breaks one.
1. Every activity has a natural stopping point within about 20 minutes. Sessions can run from 15 minutes to a few hours.
2. Everything is soloable; groups are rewarded, never required.
3. Classes are defined by role and utility, not bigger numbers.
4. Phone-first: one thumb to target, no more than 8 ability buttons on screen.
5. Small and finished beats big and rough.

Monetization: free to play, with paid extra bank and inventory space. Never sell power, XP boosts, or loot boxes.

## The chats
**Seven chats: Code, Art 1, Art 2, Sound, Godot 1, Godot 2, Desk** (start phrase "Connect to GitHub. <name> chat."). Start by reading `docs/status.md`, then your list in the board's Now (`docs/board.md`), top to bottom, defects first, and the Project doc `claude/desk-handoff.md` (put any notes there on the board, then clear them).
| Chat | Covers |
| --- | --- |
| Code | bugs, balance, multiplayer, maps, items, mounts code, optimization; game rules, data numbers, `net.js`, the sim |
| Art 1 | player characters (bodies, poses, attacks, casts, gear looks). **Takes Art 2's overflow when its own list runs dry** (owner, Dec 20: near the end of Zone 1 it has: Dungeon 1's bosses and the chapel cult today) |
| Art 2 | the world and creatures: monsters, mounts, buildings, props, ground, trees, critters |
| Sound | sound effects, music, ambience, Settings → Sound |
| Godot 1 | **the lead Godot chat (owner, Dec 24 02:31)**: the Godot move (ENG1): the port plan (`docs/specs/GODOT2.md`), the tools that carry art, maps and data over, the Godot build. **Owns engine and port decisions (owner, Dec 20 14:18: "I want you to take as much control as the desk lane ... you're gonna have the most context with Godot"):** Desk leaves those calls to it |
| Godot 2 | separate Godot pieces Godot 1 isn't on (owner, Dec 24 02:31): the bosses and dungeon fights, then quests, NPCs and the wizard tutorial, then the Grave-iron UI and the start screen (MENU1). Claims its piece on the board before building and checks Godot 1's notes (board card GODOTLANES) for shared files; **Godot 1 has the final say on any overlap** |
| Desk | my notes, ideas, design talks, what's waiting on me; watches every lane's queue and calls out backups; **never touches game code**; engine and port calls go to Godot |
- Code, Art and Sound only build. When a talk there runs long, say "This is getting long, I'm moving it to Desk. Pick it up there with 'Connect to GitHub. Desk chat.'", add a Desk card, keep building.
- **One feature, one chat:** a card needing code and art is done end to end by one chat (helper for the other half), one push.
- **A note for another lane goes on that lane's card in my words (Dec 20 retro).** If I tell you something another chat owns, write it on that chat's card word for word, so I never have to repeat it.
- Chats don't talk to each other; the board is the go-between. Ideas go to `docs/backlog.md` first (with value and effort) unless I say build it now. Finished cards and old changelog go to `docs/archive.md` (read it only for history).
- ★ marks cards that block Zone 1; they go first.

## How we work
- One feature per session; big builds are fine. Finish it, test it, stop. Keep code simple and readable; short comments say *why*.
- **Helper agents, always (owner, Nov 29):** split each job into as many helpers as make sense, without asking, and say how many you used. Helpers that change code work in their own worktree; the main chat merges and pushes and keeps the plan, the board and the reply. If you can't start helpers, ask me first.
- **Backed-up lane (3+ open cards):** run 2–3 cards that touch different files at once, push them as one batch, show the drafts on one review page.
- **Pilot first (owner, Dec 14):** any big or wide change starts as one small example I confirm before helpers branch it out. Never spend long compute on work I haven't seen.
- **Push only with `bash tools/push.sh`:** it fetches main, puts your work on top, blocks leftover merge lines, runs the quick checks, confirms it landed. If it says STOP, fix what it names. Only tell me another chat pushed if its change affects your work.
- **Docs go in the same push as the work (Dec 20 retro):** no separate status-only or board-only pushes unless nothing else is shipping.
- **Definition of done:** headless check with no errors (`python3 tools/check.py`) → board Now, changelog (last 15) and known issues updated → `docs/status.md` updated → pushed → test steps in the reply → clips on your showcase.
- **Status stays short:** each chat edits only its own row (Last / Next / Waiting on owner, one line each) and keeps Last shipped at 15 lines (older ones to `docs/archive.md`).
- **When a decision changes a number or a name, search every doc for the old one and fix each copy in the same push (Dec 20 retro;** the 5–6 h climb outlived PACE2 by three days).
- GitHub is the source of truth for docs; the Project copies follow it.
- **Project copy:** every push, upload `docs/status.md` to the claude.ai Project. At least every 3 pushes, and on any rule or big-decision change, upload the other copied docs that changed: `docs/board.md`, `docs/design.md`, `CLAUDE.md` (as `claude/CLAUDE.md`), `docs/rules-detail.md`, `docs/monsters.md`, `docs/map-format.md`, `docs/credits.md`, `docs/glossary.md` (`project_write` with `local_path`). A chat without GitHub reads the Project's status first.
- **Player changelog:** any push that changes what a player sees, hears or plays adds a line under today's date in `js/data/changes.js` (plain player words, no dev talk or versions). Drafts and showcase-only work don't go in.
- **Math first when it fits:** for balance and item questions, light math and a few options first; sim only what math can't settle. **Keep sims short:** smallest check that answers it; when something is obviously broken, note it in Known issues and move on. Every balance pass tests the level 10+ choices a little.
- **Skills** (`.claude/skills/`, list in its README): grill-me, glossary, to-spec, handoff, wait-what, to-questionnaire, retro, code-review (Code, before pushing), diagnosing-bugs (measure before fixing). If a skill and this file disagree, this file wins. The Godot set waits for ENG1.
- Chat light: end every reply with 🟢 keep going (more cards in the same chat are fine), 🟡 finish this card then start a new chat (getting heavy), or 🔴 start a new chat now (compacted, or a new lane's work would start here). Before 🟡 or 🔴, make sure the board's Now is current (handoff skill).

## Clips and reviews
- **Every clip goes in `docs/media/clips/` and on your chat's own showcase** (steps in `docs/rules-detail.md`). Send me that showcase's link.
- **Reviews are animated:** each state its own looping clip, never still sprite sheets. **GIF for anything I review pixel by pixel (owner, Dec 19), true to the game's pixels: whole-number enlarging, nearest-pixel, full colour. Never brighten (owner, Dec 18):** true game light. No enemy names over heads (film with `?film`).
- **Review in bulk:** draft several pieces at once on one page so I give all my notes in one go.
- **Pixel notes:** each lane has its own page (`docs/rules-detail.md`); check it at the start and when I say "I marked it"; talk a note through with me before changing art from it.

## Art and audio
- Only original assets or CC0 / public domain; log every asset in `docs/credits.md`.
- Style: dark 2D pixel art, 3/4 top-down (Dreadmyst meets Diablo 2 and Vampire Survivors). Characters **15x18**, drawn pixel by pixel at size, never drawn big and shrunk. Palette `art/palette.md`. Crisp nearest-neighbor scaling.
- **Every look decision is saved:** in the same push, write it and a short "how it's drawn" recipe into `docs/area-rules.md`, and say in the reply what was saved. New areas follow `docs/area-rules.md` (brief, style takes, mock-up, my notes, build); recommend 3–5 small details with every area brief.
- **References first, everything must read:** search "pixel <thing>" and "video game <thing>" plus real photos before drawing; if someone couldn't name it untold, redraw it.
- **Ask me for a reference first on looks I have a feel for (Dec 20 retro):** ground, roads, stone, mood pieces. "Got a picture of what you mean?" before take 1 (the road took 4 takes and landed once I showed one).
- **Look before directions (Dec 20 retro):** a new or changed look is approved from one view first; only then the model sheet, then the 8 directions (the Prior's first 8-direction set was thrown away when his look changed).
- **Model sheet first** for anything drawn in several directions: one measured sheet off the approved view, every direction built from it, checked as a turntable.
- **Stuck after 2–3 passes?** Research similar pixel art for technique only (symmetry, positioning, turning), keep our designs, never copy.
- **Once a look reads, ship it (owner, Dec 13):** everything can't be perfect; love passes can come later.
- **Pictures, not code, where there's a choice (owner, Dec 19):** pixel pictures carry over to Godot, code-drawn art doesn't. Code only for what truly reacts live, and say so on the card; approved code-drawn art gets baked into picture sheets (BAKE1).
- **Natural placement, no mistakes:** nothing overlaps what it shouldn't; every object has a footprint and sits where it really would.
- `docs/items.md` holds the gear ideas (creative side only, no numbers); read it before item or gear-look work.
