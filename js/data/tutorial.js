// The wizard's tutorial (TU1): every line, word for word from docs/tutorial-script.md, and the way he walks. Numbers and text
// only; the steps are in js/tutorial.js.
'use strict';
const TUT={
  hi:["Well, well, well. Looks like we have another one.","Where are you from?","Doesn't matter. Nobody ever does.","I've lost count how many wandering souls this week. Must be the rift."],
  // From your second character on.
  ask:"Are you familiar with how things work around here?",askBtn:['I know','Show me'],
  skip:["Good. Saves us both a walk.","Your Seeing Stone. And a ring, already enchanted. Don't say I never gave you anything.","Rats. Crossroads. Good luck."],
  stone:["Here. A Seeing Stone. I can talk to you through it, wherever you wander.","Don't lick it.","Come on. I'll show you round town, then I've got a job for you. It involves rats."],
  // On the walk: these show on their own. at = seconds after he sets off.
  walk:[{at:2,text:"Keep up. I'm old, not slow."},{at:6.3,text:"The dead have started getting up again. Very rude of them."}],
  walkRead:4, // seconds each stays up
  lost:"Town's the other way. The one with the buildings.",lostTown:"I'm over here. Pointy hat. Hard to miss.", // through the stone, when you've wandered off
  nag:"This way.", // tapped while he walks
  // The tour (owner, Dec 15): he walks you right up to each of them, they talk, then on to the next; the quest comes last.
  // The owner's order: Marrow first (his bags mark makes sense of selling, and of finding the ring next), gem cutter, smith, stable, bank.
  //   way   his steps there from the stop before, in tiles: straight lines, so they bend round the forge, the benches and the fire
  //   teach the ring and the two free enchants happen here; bank: the bank pops open here for a quick look
  //   lines who (nobody named = the wizard), text, and: give = handed over as the line shows; do = waits until you've done it, and
  //         the thing to tap glows (tutDone and tutTarget in js/tutorial.js); bag = your portrait glows and shows its bag mark;
  //         act = something they do, not say: in italics, no voice
  tour:[
    {goal:'Meet Marrow',way:[[20.6,2.4],[20.6,6.6],[18.4,7.5],[15.6,8.5],[14.2,8.7]],lines:[
      {text:"Marrow. Buys anything. And I do mean anything."},
      {who:'marrow',text:"Rat tails, beetle shells, old bones. Your junk is my treasure. Sell it here."},
      {text:"Your bags are on your portrait. When new loot comes in, it'll tell you.",bag:1},
      {who:'marrow',text:"Come back with full bags! Or don't. I'll be here. I'm always here."}]},
    {goal:'See the gem cutter',teach:1,way:[[16.2,8.8],[16.4,11.4],[15.1,11.9]],lines:[
      {text:"This is the gem cutter. Can spot a flaw from across the square. Yours, too."},
      {who:'gems',text:"The gem cutter eyes you up and down.",act:1},
      {who:'gems',text:"Bring me an orb, I'll make your gear stronger. That's enchanting. That's the job."},
      {text:"Here. A ring. Nothing fancy. Let's get it on you.",give:'ring'},
      {text:"Tap your picture, top left. That opens your bags.",do:'bags'},
      {text:"Now tap the ring, then Equip.",do:'equip'},
      {text:"Suits you. And two orbs. The cutter will show you.",give:'orbs'},
      {who:'gems',text:"Tap the ring you're wearing, then Enchant.",open:"Now tap Enchant.",do:'ench1'}, // open: when the ring's card is already up, as it is right after Equip
      {who:'gems',text:"Plus one. Feel that? No? Do it again.",do:'ench2'},
      {who:'gems',text:"Plus two. Now you're dangerous. To rats.",give:'close'},
      {who:'gems',text:"Those two were on the wizard. After this it's an orb and some coin each time."}]},
    {goal:'Meet the smith',way:[[17.3,12],[17.4,15.1],[15.9,15.9]],lines:[
      {text:"This is the smith. Don't touch anything that's glowing."},
      {who:'smith',text:"Nothing for me to do for you yet. Come back later."}]},
    {goal:'Meet the stable master',way:[[17.4,15.1],[17.4,12.2],[21.6,12.4],[22.2,10.2],[25.3,10.7]],lines:[
      {text:"This is the stable master. Want a horse someday? Here's who you see."},
      {who:'stable',text:"Time saved traveling is worth its weight in gold!"},
      {who:'stable',text:"Save up enough coin and one of these fine steeds could be yours."}]},
    {goal:'Meet the banker',bank:1,way:[[23.6,8.8],[22.2,7.2]],lines:[
      {text:"This is the banker."},
      {who:'bank',text:"I keep what you can't carry. Best part of the job? People hand me their gold, and some of them never come back."},
      {text:"Go on, have a look inside."},
      {who:'bank',text:"Tap a thing to leave it with me, tap again to take it back. The ✕ closes it.",give:'bank',do:'shut'},
      {text:"That's everyone. Now, that job. The crossroads is crawling with rats. Sell their junk to Marrow."},
      {text:"I'll speak through the stone when I need you. Go on. Everyone starts with rats."}]}],
  home:[[21.4,7.6],[18.4,7.4],[17.6,6.4]], // back to his orb afterwards
  // Level 10, through the stone, once you tap it.
  ten:["Feel that? You've grown. There's a choice waiting for you: a new skill.","Pick it from your Menu. Change your mind at any campfire. They're on your map."],
  // Where it starts (tiles): you by the crossroads campfire, him beside you; then down the road to Town 1's gate.
  you:[21.6,27.1],him:[23.1,27],
  // The two maps join one for one (ED1): the last spot of `cross` and the first of the tour are the same place, two steps inside the gate.
  cross:[[23.1,27],[25.4,29.3],[25.8,32],[25.8,41],[25.6,44.4]],
  alone:[[25.6,48.6],[22.6,48.4]], // "I know": through the gate and on to his orb by himself, in the crossroads' tiles
  wait:64,go:40,    // game pixels: he stops when you fall this far behind, and sets off again once you're this close
  far:190,farT:2.5, // this far from him for this many seconds counts as lost
  ring:{int:['wizard','necro','enchanter','magician','druid','cleric','shaman']}, // these get INT, everyone else STR
};
