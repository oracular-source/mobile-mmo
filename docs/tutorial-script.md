# Wizard tutorial script (TU1)

Desk draft, Dec 14 (owner: witty, doesn't take itself too seriously, never breaks the fourth wall). Every line shows in the speaker panel (top, under the health bars, left of the minimap; portrait in a gold frame, gold name, text one size bigger than chat, "Tap to go on"; never pauses) with that speaker's voice blip. Generated from `tools/desk/tutorial_script.py`; edit there.

## 1. The crossroads: you arrive
*When:* A brand-new character appears at the crossroads, next to the wizard. The panel opens on its own.

- **The wizard:** Well, well, well. Looks like we have another one.
- **The wizard:** Where are you from?  _(A short beat: you say nothing. The wizard does all the talking (owner: we just show up).)_
- **The wizard:** Doesn't matter. Nobody ever does.
- **The wizard:** Can't count how many wandering souls this week. Must be the rift.  _("The rift" is a story hook, never explained here.)_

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
- **The wizard:** I know a way to make coin off rats. Follow me, I'll show you. Town's this way.  _(He turns and walks into town at his normal pace. You follow.)_

## 3. The walk into town
*When:* While he walks. These show on their own, one every few seconds; you don't tap them. The game never stops.

- **The wizard:** Keep up. I'm old, not slow.
- **The wizard:** The dead have started getting up again. Very rude of them.
- **The wizard:** Town's the other way. The one with the buildings.  _(Only if you wander well off the road. Comes through the stone.)_

## 4. The gem cutter: ring and two orbs
*When:* He stops at the gem cutter. Each line waits for a tap; the enchant lines wait for you to do it.

- **The wizard:** This is the gem cutter. Best eye in town. Only eye in town, some days.
- **The wizard:** A gift. A ring, nothing fancy. Put it on: tap it in your bags.  _(Class ring (+1 to a stat that fits your class) goes in your bags. Waits until you wear it; your bags glow so you find them.)_
- **The wizard:** Suits you. And two orbs. The cutter will show you.  _(2 orbs go in your bags.)_
- **Gem cutter:** Tap the ring you're wearing, then the orb. That's it. That's the whole secret.  _(Waits for the first enchant.)_
- **Gem cutter:** Plus one. Feel that? No? Do it again.  _(After enchant 1.)_
- **Gem cutter:** Plus two. Now you're dangerous. To rats.  _(After enchant 2.)_
- **Gem cutter:** Find any gems out there, bring them to me. I pay well for pretty rocks.

## 5. The smith
*When:* Next stop on the tour.

- **The wizard:** The smith. Don't touch anything that's glowing.
- **Smith:** Nothing for you yet. Come back when you've found something blue. Or pink, if you're lucky.  _(Teaches the rarity tiers. Needs the smith to do something with blue/pink gear (idea on the backlog: he buys or breaks down blues and pinks for more); until then he says "come back when your gear's worth looking at".)_

## 6. The bank
*When:* Next stop.

- **The wizard:** The banker. Keeps your things safe.
- **Banker:** Most folk who die out there never come back for their gold. Lucky me.  _(A little dark on purpose (owner).)_

## 7. Marrow and your bags
*When:* Next stop.

- **The wizard:** Marrow. Buys anything. And I do mean anything.
- **Marrow the Peddler:** Rat tails, beetle shells, old bones. Your junk is my treasure. Sell it here.
- **The wizard:** Your bags are on your portrait. When new loot comes in, it'll tell you.  _(The bag mark on your portrait flashes once here so you see where it is.)_
- **Marrow the Peddler:** Come back with full bags! Or don't. I'll be here. I'm always here.

## 8. The wizard's tower and the stable master, then off to the rats
*When:* Last stop. After the final line he goes back to his spot; the quest marker shows on the map.

- **The wizard:** That's my tower. Lovely inside, I'm told. I mostly sit out here.  _(A wink at buildings you can't enter (owner: no interiors).)_
- **The wizard:** And that's the stable master. Want a horse someday? That's who you see.  _(New NPC (owner, Dec 14 19:05): stands with the horses out in the paddock, not inside the stable. He sells the first horse now, not the wizard.)_
- **The stable master:** Save up enough coin and one of these fine steeds could be yours.
- **The wizard:** Now, rats. The crossroads is crawling with them. Their junk goes to Marrow.
- **The wizard:** I'll speak through the stone when I need you. Go on. Everyone starts with rats.  _(Quest step 1 starts (tunnel rats + Old Gnawbone).)_

## 9. Level 10: the stone chimes in
*When:* When you reach level 10 the panel does NOT open on its own (owner: you may be mid-fight). The Seeing Stone glows bigger than usual and keeps pulsing until you tap it; tapping it plays these lines.

- **The wizard:** Feel that? You've grown. There's a choice waiting for you: a new skill.
- **The wizard:** Pick it from your Menu. Change your mind at any campfire. They're on your map.

## Tap lines after the tutorial (one at random per tap)

**The wizard:** "Mind the stone. It bites." (changed) / "Horses? Ask the stable master. I just keep him in business." (changed) / "Another one fell out of the sky this morning. You lot are multiplying." (new) / "Don't stand in the fire. People always stand in the fire." (new)

**Gem cutter:** "An orb, a steady hand and a good eye. That's all enchanting is." / "Plus five is as far as any steel will take it. I've tried." / "Hold still, the light's just right." / "Found a gem? Let me see. Don't breathe on it." (new)

**Smith:** "Iron, fire and patience. That's the whole trade." / "Lost a fight? Go find your soul before it gets cold out there." / "Mind the sparks." / "The dog's not for sale. I've been asked." (new)

**Banker:** "Your things are safe with me. Safer than with you, out there." / "Deposits, withdrawals. No questions asked. Well, a few." / "Heads I keep it, tails you lose." / "Every coin counted. Twice, on a slow day." (new)

**Old Wick:** "Shh. You'll scare the fish." / "Twenty years on this creek. Caught a boot once. Good boot."

**The gravedigger:** "Folk keep on about some floating eye. Never seen it. Seen plenty of the dead get up, though." (new) / "Dig 'em down, they climb back up. Job for life." (new)

**The stable master:** "Fine steeds, every one. Not cheap. Worth every coin." (new) / "Mind the back end of that one. She kicks." (new)

**Marrow the Peddler:** "Rat whiskers, beetle shells, old bones... bring them to me, I buy it all." / "They say Old Gnawbone ate a whole cart once. Wheels and all." / "Orbs? I've a few. Not cheap, mind." / "One person's junk is another person's... also junk. But I'll buy it." (new)
