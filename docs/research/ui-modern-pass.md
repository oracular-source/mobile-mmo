# Modern UI pass: how other games do it (Desk research, Dec 13)

What this covers: seven comfort features from newer games, checked against our rules (portrait phone, one thumb, max 8 ability buttons, **the game never pauses**, minimal EverQuest grey panels). Topics 8–10 (settings, placing spells, PC layout) were added at the owner's request. Look direction: modern practices with our own flavour, about WoW's level, never RuneScape-busy. Settled already and not re-researched: the speaker panel (top, under the health bars, left of the minimap, gold-framed face, "Tap to go on", voice blip; board card TU1), the compare line in the bag strip and item level on gear squares (v0.394), the Log button, and "never pause" windows (ui.md breakdown 17).

Words used: **tooltip / item card** = the little box of an item's stats. **Progressive disclosure** = showing a system only when the player first needs it. **Modal** = a window that blocks the game until you close it (we never do this). **Bottom sheet** = a panel that slides up from the bottom and covers only part of the screen.

---

## 1. Gear comparison

**Examples**
- **Diablo Immortal (phone):** a green arrow on items the game thinks beat what you wear. Players praise the speed, but guides warn the arrow only reads a single score: one guide's example had a shield with fewer total stats flagged over a better one, and the arrow nearly got the better shield salvaged. ([HellHades](https://hellhades.com/diablo-immortal-dont-make-this-gearing-mistake/))
- **Diablo IV:** by default it only says whether the new item's power is higher or lower; a hidden "Advanced Tooltip Compare" setting shows the gain or loss on every stat while you hold a button. Players asked for it to be on by default. ([Den of Geek](https://www.denofgeek.com/games/diablo-4-best-hidden-setting-compare-gear), [Blizzard forum](https://us.forums.blizzard.com/en/d4/t/make-item-compare-on-by-default/139252), [Gamepressure](https://www.gamepressure.com/diablo-iv/how-to-compare-items/z4109c7): rising stats in green)
- **World of Warcraft:** switched to always showing the worn item beside the new one. Complaints: it eats screen space, pops up by accident, and players couldn't find how to turn it off. ([Blizzard forum](https://us.forums.blizzard.com/en/wow/t/item-comparison/2208001))
- **OSRS / EverQuest:** no built-in compare; players read the stats or use outside tools ([OSRS gear compare site](https://www.osrsbestinslot.com/gear-compare/)). It works for veterans but newcomers get lost.

**Praise / complaints:** players love a quick "is this better?" signal, and hate it when the signal is wrong or when the full side-by-side covers the screen.

**Fit for us**
- Keep our compare line, and add a **small green ▲ / red ▼ / grey = badge on the bag square** (bottom-right corner, item level already sits top-left). Base it on the same numbers the compare line uses, not a single "power score", so it can't lie the way Diablo Immortal's arrow does.
- Show **only the stats that change**, green for up, red for down ("+3 STR, −1 STA"), never two full cards side by side.
- When a dropped item is an upgrade, the loot line in the chat box gets a ▲ too, so you know without opening bags.

## 2. Item cards on touch

**Examples**
- **OSRS mobile:** tap does the main action; **hold about a second** opens the option list (Use, Drop, Examine, Equip). A "Tap to drop" mode turns the bag red so each tap drops an item. The option list can be reordered, but players call that tool buggy. ([OSRS Guru](https://osrsguru.com/guides/osrs-mobile-controls-guide-2026.html), [OSRS Wiki](https://oldschool.runescape.wiki/w/Old_School_RuneScape_Mobile))
- **RuneScape 3 mobile playtest:** testers rated the small pop-up option menu lowest (3.11/5): "too small", fingers hid the options. Jagex made option rows taller and slots bigger. ([RS news](https://rs.runescape.com/news/13984-rs-mobile-may-2018-playtest-results--whats-next))
- **Diablo IV:** players complain the item card is huge, sits over the items next to it, and repeats things they no longer need (sell value, durability, tutorial hints). Asked for: a short view, hide requirements you already meet. ([Blizzard forum](https://us.forums.blizzard.com/en/d4/t/suggestion-with-picture-item-tooltips-are-big-and-annoying-what-can-be-done-about-it/190622))

**Fit for us**
- **Tap selects and shows the card in the strip under the bags** (what we do now); no hold-to-open menus (holds are slow and the RS3 tests show pop-up menus are hard to hit). Action buttons (Equip, Sell, Disenchant) go as full-size buttons on the strip.
- Card order, shortest first: name in rarity colour · slot and Lv · changed stats · pink trick line. Hide "requirements met" and sell value unless at a vendor.
- The card never floats over the bag grid; it lives in its fixed strip so your thumb never covers it.

## 3. Quest tracking

**Examples**
- **Diablo Immortal (phone):** the quest list sits on the left; **tapping a step auto-walks you there**. Biggest complaint in TechRadar's hands-on: the list grows down over the movement area in hard fights and is awkward to hide. ([TechRadar](https://www.techradar.com/news/ive-played-diablo-immortal-how-blizzards-dark-action-rpg-plays-on-smartphones))
- **World of Warcraft (new quest UI):** complaints are about the tracker **switching quests on its own** (after map opens, zone changes, step completes), completed and open quests looking alike on the map. ([Blizzard forum](https://eu.forums.blizzard.com/en/wow/t/the-new-quest-ui-is-abysmal-and-possibly-buggy/530426))
- **Diablo IV:** players asked for a real tracker (no way to see what's done or left in a zone; drop/gather quests have no marker). Blizzard answered with **auto-pin**: selecting a quest pins it on the map and the minimap draws a line to it, plus an arrow round your character. ([Blizzard forum](https://us.forums.blizzard.com/en/d4/t/please-add-a-quest-tracker/36659), [Dexerto](https://dexerto.com/diablo/diablo-4-navigation-new-features-season-6-2804081))
- **Black Desert Mobile:** auto-questing (your character walks itself between markers) made the reviewer feel he was mostly watching. ([Gamezebo](https://www.gamezebo.com/reviews/black-desert-mobile-review-barren-wasteland/))

**Fit for us**
- **One line, one quest:** the tracker shows the current step only ("Rats in the tunnel 4/10"), tap it to collapse to a tiny pill. Never more than 2 lines; it must not grow into joystick space.
- **Never switch the tracked quest on its own**, except the board rule we already have (an open side task shows while you stand in its area).
- Marker on minimap and map (we have it). **No auto-walk**: it fights the "camps and pulls" feel and Black Desert shows where it ends up. An edge-of-screen arrow when the target is off-screen is a cheap middle ground.

## 4. Loot handling

**Examples**
- **Diablo Immortal:** auto-pickup with three tick boxes (Normal, Magic, Rare); gold always auto. Guides say turn Normal off later because it floods the bag. When the bag is full, drops stay on the ground, and quest rewards go to the **mailbox** instead of being lost. ([Sportskeeda](https://sportskeeda.com/esports/how-automatically-pick-items-diablo-immortal), [Gamepressure](https://www.gamepressure.com/diablo-immortal/full-inventory-where-are-the-items/z5fe4f))
- **OSRS (official, mobile too):** Ground Item Indicators: item name + value over drops, **up to five value tiers with their own colours**, hide anything under a value, hide by name ("Bones"). Plus a loot tracker. ([OSRS Wiki update](https://oldschool.runescape.wiki/w/Update:Ground_Item_Indicators,_Loot_Tracking_%26_More))
- **RuneScape 3 loot beams:** a gold beam over any drop worth more than your chosen amount (default 10,000), four sizes, with a sound. ([RS Wiki](https://runescape.wiki/w/Lootbeams))
- **Loot filters (Path of Exile 2, Last Epoch) and the lack of one (Diablo IV):** D4 and console PoE2 players complain good drops drown in junk. Last Epoch has a built-in filter, but casual players don't know it exists; suggested fix: ship good default filters and a few-question wizard. ([Dexerto](https://dexerto.com/diablo/diablo-4s-lack-of-loot-filter-issue-is-seeping-into-path-of-exile-2-3019238), [Last Epoch forum](https://forum.lastepoch.com/t/suggestions-to-ease-casual-players-around-loot-filters/60879))

**Fit for us**
- **Auto-loot stays**, with one setting (like Diablo Immortal's tick boxes, but one row): "Pick up: All / Skip junk / Skip junk + white". Default All for new players. Skipped items can be turned to coin straight away, as the gold doc already leans ("junk turns to copper on pickup").
- **A short beam or glint only for blue and up** (pink biggest), in rarity colour, with a small sound. No beams on junk/white: if everything shines, nothing does.
- **"Sell all junk" button at Marrow** (one tap, shows the total). Bags full: keep the banner, and add a fallback so nothing important is ever lost (quest items and pinks wait on the corpse or go to a "waiting" slot, like Diablo Immortal's mailbox). No full filter editor: too big for us.

## 5. New-player hints / progressive disclosure

**Examples**
- **WoW Exile's Reach (new player island):** an NPC mentor (Garrick) teaches questing, combat and roles; flavourful NPCs praised. Complaints: on-screen tips that **can't be dismissed or get stuck** for a whole area, too many new HUD pieces at once, too easy so lessons don't stick. ([PCGamesN](https://www.pcgamesn.com/world-of-warcraft/exiles-reach-review), [Blizzard forum](https://eu.forums.blizzard.com/en/wow/t/exiles-reach-ftue-bad-experience-and-suggestions/336064))
- **Last Epoch:** a key system (loot filter) is invisible unless someone tells you. ([Last Epoch forum](https://forum.lastepoch.com/t/suggestions-to-ease-casual-players-around-loot-filters/60879)) Same as our playtest: enchanting and Marrow went unfound (board PT3.10).
- **Mobile MMOs generally:** players call Lineage II: Revolution "a game of interfaces", with menus and alerts over ~70% of a 5" screen. ([TouchArcade](https://toucharcade.com/community/threads/mobile-mmorpgs-interface-problem.314480/)) Red "new" dots lose all meaning when they're always on ("red dot blindness"). ([Braze](https://www.braze.com/resources/articles/beware-red-dot-badging))

**Fit for us**
- **A button appears the moment its system first matters**, with one wizard line through the Seeing Stone (already the TU1 plan): Bags appear with the first drop, Enchant with the first orb, Skills choice at level 10. Before then the button simply isn't there.
- **One gold dot, and only for something you can act on now** (new skill choice, quest turn-in, unread wizard line). It clears the first time you open that thing. No counts, no permanent dots.
- Every hint is **one line in the speaker panel or chat box that times out**; nothing that sticks or needs a close button. A "Hints: On/Off" toggle in Settings.

## 6. NPC dialogue panels

**Examples**
- **OSRS:** the classic: talking head on the left, name in colour on top, text below, blue "Click here to continue". It replaces the chat box, so on mobile it sits at the bottom. ([OSRS Wiki](https://oldschool.runescape.wiki/w/Template:Dialogue_box/doc))
- **RuneScape 3 mobile:** after playtests, dialogue advances by **tapping anywhere in a big continue area**, not a small text link. ([RS news](https://rs.runescape.com/news/13984-rs-mobile-may-2018-playtest-results--whats-next))
- **Animal Crossing–style voices:** each letter plays a short sound as the text types out; pitch around twice normal with small random shifts per character gives the cute babble; spaces and punctuation are silent. ([geolojosh devlog](https://geolojosh.itch.io/goodlands/devlog/314373/how-to-animal-crossing-dialogue-sounds))
- **Undertale:** text types out; one tap shows the whole line, a second tap moves on. Rare special lines can't be skipped for effect. ([Solar Princess blog](https://thesolarprincess.org/blog/en/undertaledialogue.html))

**Fit for us** (placement already decided: TU1)
- **Two-tap rule:** first tap finishes the line, second tap goes on (Undertale). Make the **whole panel** the tap area (RS3), not just the "Tap to go on" words.
- **Voice blip per letter, not per word**, one short sound per NPC at that NPC's pitch, every 2nd or 3rd letter so it doesn't buzz; silent on spaces. Volume follows Sound settings.
- Since the game never pauses: the panel **closes itself if you walk away** (out of talk range) or get hit, and the last line goes to the Log so nothing is lost.

## 7. Menus on phones without pausing

**Examples**
- **OSRS mobile:** inventory, gear, spells, quests live in **side panels** that slide in from the right ("side stones"), most-used tabs grouped together, on the right for right-handed players; chat hides behind a tab with coloured alerts; the minimap is never hidden. The world keeps running. ([OSRS dev blog](https://oldschool.runescape.wiki/w/Update:Dev_Blog:_OSRS_Mobile_TLI), [OSRS Wiki](https://oldschool.runescape.wiki/w/Old_School_RuneScape_Mobile))
- **RuneScape 3 mobile:** slots and buttons enlarged after testers found them too small; full-screen chat replaced by a small chat with alerts; search boxes moved above the keyboard. ([RS news](https://rs.runescape.com/news/13984-rs-mobile-may-2018-playtest-results--whats-next))
- **Albion Online (phone):** a customisable quick slot for nearly any action (autorun, emote, select party member), so players don't dig through menus mid-play. ([MMOs.com](https://mmos.com/news/albion-online-makes-changes-to-the-black-market-adds-custom-quick-slots-on-mobile))
- **Bottom sheets (design guidance):** good for quick tasks where you still need to see what's behind; give a **visible Close button** (not only a swipe), never stack one sheet on another, don't use them for long content. ([Nielsen Norman Group](https://www.nngroup.com/articles/bottom-sheet/), [Material](https://material.io/components/sheets-bottom))

**Fit for us**
- **One half-height sheet at a time** for Bags, Gear, Quests, Wizard: it covers the bottom half (the spell grid's area) and leaves your character, health frames and target visible on top. Opening another replaces it, never stacks.
- **The Wizard's panel shows one tab at a time** (fixes the sister's "too much" note): Quest first; Enchanting tab appears with the first orb; Stable tab with the first horse. Tabs she hasn't unlocked don't exist yet.
- A big **✕ Close** on every sheet, and the sheet **slides away by itself if you take a hit** (the spell grid comes back), so a menu never gets you killed.

## 8. Settings and menu organisation

**Examples**
- **World of Warcraft (Dragonflight):** merged three separate menus (System, Interface, Key Bindings) into **one Settings window** with a few top groups (Gameplay, Accessibility, System), and added a **search bar** that finds any setting or key. ([Wowhead](https://www.wowhead.com/news/new-settings-menu-in-dragonflight-merging-setting-menus-search-bar-added-327782), [Warcraft Tavern](https://warcrafttavern.com/wow/news/dragonflight-accessibility-update)) Its HUD **Edit Mode** saves named layouts. ([Blizzard](https://worldofwarcraft.blizzard.com/en-us/news/23841481))
- **OSRS (mobile and desktop):** a small **quick settings tab** (Controls, Audio, Display: the things people actually change) and an **"All Settings" button** at the bottom that opens the big window, which has categories and a search bar. ([OSRS Wiki](https://oldschool.runescape.wiki/w/Settings)) Its mobile settings also hide side panels by how often they're used, with the most-used ones grouped together. ([OSRS dev blog](https://oldschool.runescape.wiki/w/Update:Dev_Blog:_OSRS_Mobile_TLI))
- **RuneScape 3 mobile / OSRS social tab:** merged Friends, Ignore and Clan into **one button with sub-tabs** to cut menu clutter. ([OSRS dev blog](https://oldschool.runescape.wiki/w/Update:Dev_Blog:_OSRS_Mobile_TLI))
- **Diablo Immortal:** auto-pickup and similar comfort options live in one "General" page with plain tick boxes ([Sportskeeda](https://sportskeeda.com/esports/how-automatically-pick-items-diablo-immortal)); Diablo IV hid its best compare option in a settings page and players only found it through articles ([Den of Geek](https://www.denofgeek.com/games/diablo-4-best-hidden-setting-compare-gear)).

**Praise / complaints:** players like one place for everything and search. Complaints are about good options buried (D4), menus split across several windows (old WoW), and mobile menus covering the game ([TouchArcade](https://www.toucharcade.com/community/threads/mobile-mmorpgs-interface-problem.314480/)).

**Where we are today:** Settings has 5–6 groups and about 20 rows (Controls alone has 7: Layout, Grid size, Pad size, Flick distance, Hand, Movement, Drag stick), plus Testing and Developer tools mixed into the player list. The Menu mixes Spells, Arrange and Settings.

**Fit for us**
- **Two levels, OSRS style:** the Settings tab shows **5–6 everyday rows only** (Sound, Zoom, Hand, Auto, enemy names, Hints). A plain **"More settings"** button at the bottom opens the full list in groups. No search: our list is too short to need it.
- **Good defaults so most people never open it.** Anything nobody has changed in a playtest moves to "More" (Flick distance, Pad size, Drag stick are candidates).
- **Dev and testing rows only with `?dev`**, never in a player's list. **Main Menu: 4 big buttons max** (Spells, Bags & Gear, Map & Quests, Settings); Help and Change class go inside Settings → Game.

## 9. Putting spells on the bar on touch

**Examples**
- **Diablo Immortal:** no dragging at all. Open Skills → **tap a skill → tap Equip → the slots light up → tap a slot**. To replace one, tap the slot that's taken and choose **Switch Slot**. ([GamerTweak](https://gamertweak.com/equip-change-skills-diablo-immortal))
- **Guild Wars 2:** weapon skills are locked to their slots; only the utility slots can be swapped. Some players find it restrictive, others like a layout that never moves by accident. ([GW2 forum](https://en-forum.guildwars2.com/topic/83626-move-skills-from-skill-bar))
- **Accessibility rule (WCAG 2.5.7):** anything done by dragging should also work **without dragging**, e.g. tap an item, then tap where it goes. ([W3C](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements))
- **Nielsen Norman Group on drag-and-drop:** on touch, dragging is error-prone. If you do keep it: make the picked-up thing look lifted, **light up where it can land**, show the swap before you let go, and accept drops a little outside the target. On mobile, prefer menus or tap-tap. ([NN/g](https://www.nngroup.com/articles/drag-drop/)) Every touch needs visible feedback, because there's no physical click. ([Game Developer](https://www.gamedeveloper.com/game-platforms/designing-better-controls-for-the-touchscreen-experience))

**Where we are today:** Arrange mode already supports tap one slot, then tap another, to swap. But nothing on screen says so, so players try to drag, and dragging needs an 8-pixel move before it starts.

**Fit for us**
- **Make tap-then-tap the main way, and say it on screen.** Tap a spell (in the spellbook or on the bar). It lifts and glows, every slot gets a gold outline, and one line reads "Tap a slot to put Rot here". Tap a slot to place it; a spell already there swaps back. Tap the same spell again to cancel.
- **Keep drag as a bonus**, with the NN/g fixes (lifted ghost, the target slot lights up, the swapped spell shown before you let go).
- **Spellbook and bar on one screen** (book as a half sheet, the real bar visible above it), so you place spells on the real buttons. New spells **auto-fill the first empty slot**, with a short "New: Rot → slot 6" line.

## 10. PC layout vs phone

**Examples**
- **Diablo Immortal on PC:** HUD pieces (portrait, minimap, menu buttons, skill icons) **shrunk for PC**, **hotkeys for every main function**, click-to-move plus WASD, rebindable keys. Menus kept their big phone size so both versions match for cross-play. ([Blizzard](https://news.blizzard.com/en-us/article/23797159/making-diablo-immortal-for-pc))
- **OSRS desktop:** three layouts to pick from: fixed small window, resizable "classic" (side panels on the right) and resizable "modern" (panels along the bottom). Mobile has its own layout with side stones and hotkey buttons. ([OSRS Wiki](https://oldschool.runescape.wiki/w/Resizable_mode), [OSRS Wiki mobile](https://oldschool.runescape.wiki/w/Old_School_RuneScape_Mobile))
- **Albion Online:** one shared interface across PC and mobile. The developers say it works as long as the phone isn't too small. PC adds right-click and hotkeys. ([MMOGames interview](https://www.mmogames.com/articles/archives/albion-online-mobile-development-interview)) Reviewers still describe mobile as the version for quick tasks, with real play happening on PC. ([AltChar](https://www.altchar.com/game-news/albion-online-seems-to-be-having-a-hard-time-porting-to-mobile-aKc4B9u7dPDW))
- **WoW (the target look level):** bottom action bars with the key shown on each button, hover tooltips, **Edit Mode** to move any HUD piece and save layouts. ([Blizzard](https://worldofwarcraft.blizzard.com/en-us/news/23841481))

**Praise / complaints:** shared layouts are cheaper to build but feel oversized on a monitor (Diablo Immortal's big menus, Albion). Separate layouts per device (OSRS) are well liked. Moving and resizing windows is loved by veterans but is a lot to build.

**Fit for us** (look target: modern, about WoW's level, our own flavour, never RuneScape-busy)
- **PC gets its own HUD, using the same panels and numbers:** the spell bar becomes **one row of 8 along the bottom centre**, each with its **key label (1–8)** in the corner. Health and target frames sit above the bar, chat goes bottom left, minimap top right. No grid or joystick space.
- **Hover shows the item card** (in a fixed spot by the cursor, not over the bag), and **Shift shows the compare**. Right-click does the main action (equip or use), as on PC games everyone knows.
- **Windows as side panels, not full screen** (bags on the right, quest and wizard panels on the left), still never pausing. **No free moving or resizing for now** (it's a big build): pick one good layout. A "UI size" slider covers big and small screens.

---

## Strongest picks (short list)
1. Green ▲ / red ▼ upgrade badge on bag squares, built from the same numbers as the compare line.
2. Compare shows only changed stats, coloured; no side-by-side double card.
3. Item card in the fixed strip, short-first order, no hold-menus.
4. One-line, collapsible quest tracker that never switches on its own; no auto-walk.
5. Auto-loot with one "skip junk / skip junk + white" setting; beams only for blue and up; "Sell all junk" at Marrow.
6. Buttons appear when their system first matters; one gold dot only for something actionable now.
7. Dialogue: whole panel is the tap area, two-tap rule, blip per 2–3 letters, auto-closes when you walk off or get hit.
8. Menus as one half-height sheet, never stacked, slide away when you're hit.
9. Settings in two levels: 5–6 everyday rows plus a "More settings" button; dev and testing rows only with `?dev`; Menu down to 4 big buttons.
10. Placing spells: tap a spell, then tap a slot (slots light up, one guiding line on screen); drag stays as a bonus; new spells auto-fill an empty slot.
11. PC gets its own HUD: one bottom row of 8 with key labels, hover item cards, Shift to compare, right-click to equip, side panels instead of full-screen windows.
