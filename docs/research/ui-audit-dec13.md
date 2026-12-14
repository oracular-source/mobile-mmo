# UI audit: a new player's first hour, phone held upright

Build v0.409, 13 Dec 2026. Headless Chrome at 390x844 (iPhone 12-14 size), 2x pixels, touch on, fresh save (no localStorage), Druid unless noted. Screenshots in `shots/`. Sizes below are in on-screen points (Apple's minimum tap size is 44x44, Google's 48).

Measured HUD sizes: spell buttons 50x41 (labels 10px), Back/Next 50x30 (10px), Pick next / Auto / Log / Menu 32 tall (12px), Sit 40x33 (9px), bag squares 38x38 (9.5px), chat box text 10.5px, minimap 86x86.

---

## 1. Start screen and class pick
`01-start.png`, `02-classpick-wizard.png`

- **14 classes at once, before anything else.** A 4x4 grid of equal buttons with one-word role tags (Caster, Hybrid, CC, Pet). "CC" and "Hybrid" mean nothing to a newcomer, and there's no "recommended for first time" mark. The design says 6 launch classes; the first screen shows 14.
- **The game is visible but dimmed behind the picker**: the HUD (frame, Pick next, Auto, Log, Menu, minimap, empty spell grid, chat lines "Added to your map: Town 1 gate") already shows through. Busy and slightly confusing for a first impression.
- **Dev talk on the title card:** "Prototype v0.409 · pick a class".
- **Help is pushed elsewhere:** "New here? Menu → Help." is the only onboarding, in small grey text at the bottom, and points to a wall of text (see 6e).
- Good: one big Play button, the portrait and a two-line blurb update as you tap a class.

## 2. HUD in Town 1, level 1
`03-hud-lv1.png`

- **Eight things compete at the top**: your frame, Pick next, Auto, Log, Menu, minimap with label (and the orb button once you've met the wizard). Pick next and Auto are gold-bordered like warnings; a new player doesn't know what they do and they look like the most important buttons on screen.
- **6 of 8 spell slots say "empty"** at level 1. Big grey block of dead buttons at the thumb, and it doesn't tell you anything (e.g. "unlocks at level 4").
- **No "what to do next" anywhere.** The only cue is a chat line: "Town 1. Everyone you need is round the square." No quest tracker, no marker over the wizard, no pointer. Five townsfolk stand around with nothing to say which one matters.
- **Tap targets below the minimum**: Back/Next 30 tall, Log/Menu/Pick next/Auto 32 tall, spell buttons 41 tall, Sit 33 tall with a 9px label.
- **The chat box sits in the bottom-left joystick area** and wraps long lines onto 2-3 rows at 10.5px; it's also where your thumb goes to move, so you cover what you're reading.

## 3. Talking to townsfolk
`04-talk-smith.png`, `05-wizard-first-talk.png`, `08-talk-gemcutter-charscreen.png`

- **Every line is said twice**: as a speech bubble over the head and again in the chat box ("Smith says, 'Mind the sparks.'"). On the wizard's long line both copies are 4 lines tall, so half the screen is the same sentence.
- **No name on the speaker.** The bubble has no "Smith" / "Wizard" label; you only learn who they are from the chat copy. Nothing over their heads says what they do (bank, gems, quests).
- **Inconsistent results from the same tap**: smith = a bubble only; wizard (1st time) = bubble + a "Wizard's Orb: Tap the orb at the top to open it" banner; wizard (2nd) = full-screen panel; gem cutter = bubble + the whole Character screen jumps open. A new player can't predict what a tap will do.
- **The wizard's first talk stacks three messages at once** (banner, bubble, chat) and asks you to find a new round teal button at the top that has no label.

## 4. Wizard's Orb panel (quest + enchanting)
`06-wizard-second-talk.png`, `07-wizard-orb-panel.png`, `07b-wizard-orb-panel-scrolled.png`

This is the screen the owner's sister found overwhelming, and it shows why:
- **Five jobs on one page**: the current quest (two goals with XP), a horse teaser, a "First time?" enchant tip, Orbs and dust with a greyed "Make orb · 40 dust" button, and an Auto-disenchant 4-way switch. Quest, shop teaser and crafting settings are all at the same level of importance.
- **Words a newcomer hasn't met yet**: Enchant Orb, dust, disenchant, "Up to green / Up to blue" (rarity colours never explained), "turn each in here". All on the first visit, before the player has killed a single rat.
- **Italic purple quote text** for the wizard's lines is the hardest text on the page to read (purple on dark grey, italic, small).
- **The quest only lives here.** Once closed, the goals ("Kill 10 tunnel rats 0/10") aren't shown anywhere on the HUD; you must reopen the unlabeled orb to check.
- **It pauses nothing but covers everything**: the panel fills the whole screen above your frame, so the world, the HUD and the character are hidden.

## 5. Character screen: Gear, Bags, Bank, Journal
`12-char-char.png`, `12-char-scrolled.png`, `12-char-bank.png`, `12-char-journal.png`

- **Gear slots are text boxes, not pictures.** Empty slots read "Head", "Neck"; filled slots swap the slot name for a short item name ("Locket", "Gloves"), so you lose which slot it is and there's no icon.
- **Bags are 38x38 text squares at 9.5px**: "Robe", "Robe", "Graves", "Pendant" (spills over the edge). Two different robes look identical apart from border colour; "Graves" is a word cut from "Cowl of Quiet Graves". No icons, no stack art.
- **The first-enchant tip box takes a third of the screen**, on top of the bags, and appears whenever the gem cutter opened the screen.
- **The stat list is all zeros** at level 1 (AC 0, STA 0, STR 0 ...), and STA/WIS/INT are never explained.
- **Bank tab is reachable away from the bank** and shows 24 empty boxes with "visit the banker in Town 1": a dead tab most of the time. Journal is a long list of "Not yet slain" with dotted links; useful later, noise in hour one.

## 6. Item card and gear compare
`13-item-compare.png`, `13b-item-compare-scrolled.png`, `13c-worn-item-card.png`, `13d-gear-compare-vs-worn.png`

- **The item card is a strip at the very bottom of a long page.** On a phone you tap a bag square and nothing visible happens until you scroll down; the "Tap a bag item or a worn slot to see it here" hint is itself below the fold at first.
- **Compare is one line of plus/minus numbers** ("vs Grave-moss Locket: STA -1 · INT -1") with no verdict (better/worse), no side-by-side with the worn item, no picture. Good start, but you have to do the maths.
- **Three buttons, one is risky**: "Break down · 2 dust" sits right next to Equip with the same style, and wraps onto two lines. There's no confirm shown and no undo hint.
- **Loot never asks you anything**: everything goes straight to bags (`17-loot-after-kill.png`), so the first time you learn you got an upgrade is by opening the Character screen and tapping squares. No "Upgrade!" arrow or quick-equip prompt.

## 7. Menu: Spells, Arrange, Skills, Group, Settings, Help
`10-menu-spells.png`, `11-arrange-mode.png`, `10-menu-skills.png`, `10-menu-group.png`, `10-menu-settings.png`, `10-menu-settings-scrolled.png`, `10-menu-help.png`, `21-menu-spells-lv12.png`

- **Five tabs crammed into one row**; "Settings" touches its borders. Group (hosting games, relays, codes) is a front-row tab for a solo newcomer.
- **Spells tab shows the loadout twice**: the spellbook cards, then 8 dashed "Top row left (main) / Row 2 right ..." boxes describing the grid in words. Mostly "Empty" at level 1. The drag-or-tap instructions are a paragraph.
- **Arrange mode** (`11`) gives no visible change except dashed gold borders and "Done" replacing Menu; the instruction is only in the chat box at the bottom.
- **Settings is long and mixed**: Controls, Combat (with paragraph explanations like "Selects the nearest monster already fighting you ... Good for group dungeons."), Sound sliders, Display, a "Testing" section (Teammate jump), Change class, Copy crash report, Developer tools On/Off. Dev and testing options sit beside player options.
- **Help is a wall of bullets** with every control in one scroll ("Pick next selects the next monster fighting you when your target dies (tap again for Pick + hit, which also attacks it; again for off)"). Nothing is taught in the moment.

## 8. In the world: combat and loot
`16-combat-target.png`, `17-loot-after-kill.png`, `17b-loot-later.png`, `20-hud-lv12-fight.png`

- **Name over the enemy head plus the target frame plus the target ring**: fine, but the enemy frame (top right) pushes Log/Menu down and covers the top of the play area; with two frames side by side the top fifth of the screen is UI.
- **Kill feedback is four chat lines** ("You have slain ... You gain experience! You receive 3 copper. You loot: Rat Whisker") that push the previous lines away; no XP number, no loot popup, no "+3c" float. The XP bar under mana is a 4px line, almost invisible.
- **Loot toasts mid-screen** ("Uncommon drop / Barkweave Robe", "Orb drop") appear over the world near the character and linger over later screens (seen still on screen behind the Bank tab and Group tab).
- **At level 12 the grid is full** and labels are cut down to fit 10px: "Starfr", "Thrnskn". Cooldown numbers (9, 19, 21) sit in the corner at the same size as the mana cost would be; no clear sign which is ready.
- **The bottom-left third of the screen is empty** apart from Sit and the chat box, while the right thumb has 10 buttons.

## 9. Skill choice at level 10
`18-lv10-arrival.png`, `19-fork-pick-skills-tab.png`, `19b-fork-pick-scrolled.png`

- **The only sign a choice is waiting is the Menu button turning gold** (`18`). Easy to miss; nothing says "New choice".
- **The choice page also shows the level 12 and 14 choices greyed out** below it, so the one decision you need to make is mixed with two you can't make yet.
- **Each option is a paragraph plus a tiny "details" button** (about 26 tall); there's no picture or short clip of the difference, and no "pick this" button (you tap the card).

## 10. Full map and minimap
`15-full-map.png`, `03-hud-lv1.png`

- **"Old Zone" tab** on the map is a dev leftover a new player shouldn't see.
- **Pin-size button reads "S"** with a tiny icon; meaning unclear. "23% explored" is the most prominent stat; no quest marker shown in Town 1 (the quest panel says "The map marks where to go").
- **The minimap is 86x86 with a label under it**; the town fills a small blob in the middle, so it doesn't help find people in town.
- The map window covers the whole screen; fine for a map.

## 11. Death and soul
`22-death.png`, `23-after-respawn-soul.png`

- **The soul rule is said three times at once**: in the death box ("Your soul stays where you fell ... Touch it to get it back."), again in bold blue in the same box ("You lost your soul. Go back to where you fell to reclaim it."), and again in the chat box.
- **"-4132 XP" with no context** (is that a lot? can I get it back?); the XP bar shows nothing.
- **After respawn, no arrow or marker to the soul**; it's a small blue flame on the ground. (Small bug: the chat says "You return to the Gate Road." on every respawn; the line is fixed text at the end of `respawnPlayer` in `js/combat.js`, and the Gate Road is DEV-only now. Seen while respawning in Wolfwood.)

## 12. Log panel
`14-log-panel.png`

- Opens over the top half of the screen and covers the minimap; tabs All / Fight / Loot are clear. Works, but on a phone it's one more full-width panel over the world.

---

## Not captured / notes
- Spell pad layout, landscape mode and multiplayer screens were skipped (not part of a new player's first hour).
- The real first-time flow differs slightly from these shots: I opened screens with debug calls rather than walking up to each person, and used DEV items/orbs to fill bags. The "Dev strike 1053" number and "Slain by a DEV test" text are from the test tools.
- Scrolled orb panel (`07b`) looks the same as `07` at this point: the whole panel fits.

---

## Top 8 problems, ranked by how much they hurt a new player's first hour

1. **No on-screen "what next".** The quest lives only inside the wizard's orb panel, behind an unlabeled round button; the HUD has no tracker, no marker over the wizard or the tunnel, no arrow. A newcomer finishes the Help text and still doesn't know where to go. (HUD, wizard, map)
2. **The wizard's orb panel dumps five systems at once** (quest, horse, enchant tip, orbs and dust, auto-disenchant by rarity colour) on the first visit, before the player has fought anything. Split it: quest first, crafting later, one thing at a time.
3. **Loot and upgrades are invisible.** Items go silently into bags as text squares ("Robe", "Robe", "Graves"); the item card is a strip at the bottom of a long page you must scroll to; compare is one line of +/- numbers with no better/worse verdict, and Break down sits beside Equip. No "Upgrade!" prompt or quick-equip.
4. **Tap targets and text are too small for a phone.** Spell buttons 41 tall with 10px labels cut to "Starfr"/"Thrnskn", Back/Next 30 tall, Log/Menu/Pick next/Auto 32, Sit 33 with 9px text, bag squares 38 with 9.5px text, chat at 10.5px. All under the 44pt minimum.
5. **The top of the HUD is crowded with things a newcomer can't use yet**: Pick next and Auto (gold, look urgent), Log, Menu, orb, minimap, then the target frame pushing it all down. Hide or teach them as they become useful.
6. **Townsfolk taps behave five different ways** (bubble only, bubble + banner, full panel, Character screen jumping open), every line is shown twice (bubble + chat), speakers aren't named, and nothing marks who does what.
7. **Menus are long, mixed scroll pages**: 5 cramped tabs with Group up front; Settings mixes player options with Testing, crash reports and Developer tools; Help is a wall of text instead of hints shown at the moment they matter; Spells explains the grid twice in words.
8. **Moments that should pop are quiet or repeated**: the level-10 skill choice is just a gold Menu button and then sits among greyed future choices; kills are four chat lines and a 4px XP bar; death repeats the soul rule three times but gives no arrow back to it.
