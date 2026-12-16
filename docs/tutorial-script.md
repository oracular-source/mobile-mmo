# Wizard tutorial script (TU1)

Desk draft, Dec 14, updated Dec 15 after the owner's test of the opening; lines marked NEW wait on his OK (owner: witty, doesn't take itself too seriously, never breaks the fourth wall). Every line shows in the speaker panel (top, under the health bars, left of the minimap; portrait in a gold frame, gold name, text one size bigger than chat, "Tap to go on"; never pauses) with that speaker's voice blip. Generated from `tools/desk/tutorial_script.py`; edit there.

## 1. The crossroads: you arrive
*When:* A brand-new character appears at the crossroads, next to the wizard. The panel opens on its own.

- **The wizard:** Well, well, well. Looks like we have another one.
- **The wizard:** Where are you from?  _(A short beat: you say nothing. The wizard does all the talking (owner: we just show up).)_
- **The wizard:** Doesn't matter. Nobody ever does.
- **The wizard:** I've lost count how many wandering souls this week. Must be the rift.  _(Owner, Dec 15. "The rift" is a story hook, never explained here.)_

## 1b. Second character on: the skip question
*When:* Only from your second character on. Right after "Must be fate", two buttons in the panel.

- **The wizard:** Are you familiar with how things work around here?  _(Buttons: [I know]  [Show me])_
- **The wizard:** Good. Saves us both a walk.  _(If you pick I know.)_
- **The wizard:** Your Seeing Stone. And a ring, already enchanted. Don't say I never gave you anything.  _(Stone and the +2 ring go straight in. No spare orbs.)_
- **The wizard:** Rats. Crossroads. Good luck.  _(Quest step 1 starts. Tutorial over.)_

## 2. The Seeing Stone
*When:* First character (or "Show me"). Straight on from scene 1.

- **The wizard:** Here. A Seeing Stone. I can talk to you through it, wherever you wander.  _(The stone appears in the top bar with its banner.)_
- **The wizard:** Don't lick it.
- **The wizard:** Come on. I'll show you round town, then I've got a job for you. It involves rats.  _(Owner OK, Dec 15. Tour first, quest at the end. He turns and walks into town at his normal pace. You follow.)_

## 3. The walk into town
*When:* While he walks. These show on their own, one every few seconds; you don't tap them. The game never stops.

- **The wizard:** Keep up. I'm old, not slow.
- **The wizard:** The dead have started getting up again. Very rude of them.
- **The wizard:** Town's the other way. The one with the buildings.  _(Only if you wander well off the road. Comes through the stone.)_

## 4. Marrow and your bags
*When:* First stop (owner, Dec 15 16:35: seeing the bag mark first helps with the gem cutter). He stops beside Marrow. No talking on the walk between stops (owner, 16:44).

- **The wizard:** Marrow. Buys anything. And I do mean anything.
- **Marrow the Peddler:** Rat tails, beetle shells, old bones. Your junk is my treasure. Sell it here.
- **The wizard:** Your bags are on your portrait. When new loot comes in, it'll tell you.  _(The bag mark on your portrait flashes once here so you see where it is.)_
- **Marrow the Peddler:** Come back with full bags! Or don't. I'll be here. I'm always here.

## 5. The gem cutter: put the ring on, then enchant it twice
*When:* He walks you to the gem cutter. Lines marked DO wait until you've done it, and the thing to tap glows until you do (owner, Dec 15: show them how).

- **The wizard:** This is the gem cutter. Can spot a flaw from across the square. Yours, too.  _(Owner picked C, Dec 15.)_
- **Gem cutter:** *The gem cutter eyes you up and down.*  _(Owner, Dec 15. An action, not speech: in the panel with the gem cutter's picture, in italics without the stars, no voice blip. A small beat before the next line.)_
- **Gem cutter:** Bring me an orb, I'll make your gear stronger. That's enchanting. That's the job.  _(NEW: says what this person is for.)_
- **The wizard:** Here. A ring. Nothing fancy. Let's get it on you.  _(NEW. The class ring (+1 to a stat that fits your class) goes in your bags.)_
- **The wizard:** Tap your picture, top left. That opens your bags.  _(NEW. DO: your portrait glows until the bags open.)_
- **The wizard:** Now tap the ring, then Equip.  _(NEW. DO: the ring glows, then the Equip button.)_
- **The wizard:** Suits you. And two orbs. The cutter will show you.  _(2 orbs go in your bags.)_
- **Gem cutter:** Tap the ring you're wearing, then Enchant.  _(NEW. DO: the worn ring glows, then the Enchant button. Right after Equip its card is already open, so skip straight to glowing Enchant. (The old line said to tap the orb, which is not how it works.))_
- **Gem cutter:** Plus one. Feel that? No? Do it again.  _(DO: after enchant 1, the button glows again.)_
- **Gem cutter:** Plus two. Now you're dangerous. To rats.  _(After enchant 2. The bags close.)_
- **Gem cutter:** Those two were on the wizard. After this it's an orb and some coin each time.  _(Owner OK, Dec 15. The two tutorial enchants must cost no copper: a new character has 0 and they cost 20 and 40.)_

## 6. The smith
*When:* Next stop on the tour. He walks there and stops beside them; you follow.

- **The wizard:** This is the smith. Don't touch anything that's glowing.
- **Smith:** Nothing for me to do for you yet. Come back later.  _(Owner, Dec 15: still a stop on the tour, though the smith has no job in the game yet. Swap in the blue and pink line once he does (backlog: the smith takes your blues and pinks).)_

## 7. The stable master
*When:* Next stop. He walks you right up to the stable master (owner: never "over there").

- **The wizard:** This is the stable master. Want a horse someday? Here's who you see.  _(He walks you right up; the stable master stands with the horses in the paddock (owner, Dec 14) and sells the first horse.)_
- **The stable master:** Time saved traveling is worth its weight in gold!  _(The owner's own line, Dec 15: final.)_
- **The stable master:** Save up enough coin and one of these fine steeds could be yours.

## 8. The bank, then off to the rats
*When:* Last stop. The bank pops open for a quick look and you close it (owner, Dec 15 16:35). The quest comes last, once you have met everyone; then he goes back to his spot and the quest marker shows on the map.

- **The wizard:** This is the banker.  _(Short on purpose: the banker introduces himself (owner, Dec 15).)_
- **Banker:** I keep what you can't carry. Best part of the job? People hand me their gold, and some of them never come back.  _(Owner's idea, Dec 15 (reworked from 'never come back for their gold').)_
- **The wizard:** Go on, have a look inside.  _(Ours, Dec 15. The wizard nudges; your next tap pops the bank open by itself (owner, 16:48: no glowing circle round the banker).)_
- **Banker:** Tap a thing to leave it with me, tap again to take it back. The ✕ closes it.  _(Ours, Dec 15. DO: the close button glows until you close it.)_
- **The wizard:** That's everyone. Now, that job. The crossroads is crawling with rats. Sell their junk to Marrow.  _(NEW.)_
- **The wizard:** I'll speak through the stone when I need you. Go on. Everyone starts with rats.  _(Quest step 1 starts (tunnel rats + Old Gnawbone).)_

## 9. Level 10: the stone chimes in
*When:* When you reach level 10 the panel does NOT open on its own (owner: you may be mid-fight). The Seeing Stone glows bigger than usual and keeps pulsing until you tap it; tapping it plays these lines.

- **The wizard:** Feel that? You've grown. There's a choice waiting for you: a new skill.
- **The wizard:** Pick it from your Menu. Change your mind at any campfire. They're on your map.

## Tap lines after the tutorial (one at random per tap)

**The wizard:** "Mind the stone. It bites." (changed) / "Horses? Ask the stable master. I just keep him in business." (changed) / "Another one fell out of the sky this morning. You lot are multiplying." (new) / "Don't stand in the fire. People always stand in the fire." (new) / "That's my tower. Lovely inside, I'm told. I mostly sit out here." (moved out of the tour, Dec 15)

**Gem cutter:** "An orb, a steady hand and a good eye. That's all enchanting is." / "Plus five is as far as any steel will take it. I've tried." / "Hold still, the light's just right." / "Found a gem? Let me see. Don't breathe on it." (new)

**Smith:** "Iron, fire and patience. That's the whole trade." / "Lost a fight? Go find your soul before it gets cold out there." / "Mind the sparks." / "The dog's not for sale. I've been asked." (new)

**Banker:** "Your things are safe with me. Safer than with you, out there." / "Deposits, withdrawals. No questions asked. Well, a few." / "Heads I keep it, tails you lose." / "Every coin counted. Twice, on a slow day." (new)

**Old Wick:** "Shh. You'll scare the fish." / "Twenty years on this creek. Caught a boot once. Good boot."

**The gravedigger:** "Folk keep on about some floating eye. Never seen it. Seen plenty of the dead get up, though." (new) / "Dig 'em down, they climb back up. Job for life." (new)

**The stable master:** "Fine steeds, every one. Not cheap. Worth every coin." (new) / "Mind the back end of that one. She kicks." (new)

**Marrow the Peddler:** "Rat whiskers, beetle shells, old bones... bring them to me, I buy it all." / "They say Old Gnawbone ate a whole cart once. Wheels and all." / "Orbs? I've a few. Not cheap, mind." / "One person's junk is another person's... also junk. But I'll buy it." (new)
