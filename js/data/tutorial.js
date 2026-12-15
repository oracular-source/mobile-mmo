// The wizard's tutorial (TU1): his lines, word for word from docs/tutorial-script.md (owner approved, Dec 14), and the way he
// walks. Numbers and text only; the steps are in js/tutorial.js. Built so far: scenes 1 to 3 (the opening). 4 to 9 come next.
'use strict';
const TUT={
  hi:["Well, well, well. Looks like we have another one.","Where are you from?","Doesn't matter. Nobody ever does.","Can't count how many wandering souls this week. Must be the rift."],
  // From your second character on.
  ask:"Are you familiar with how things work around here?",askBtn:['I know','Show me'],
  skip:["Good. Saves us both a walk.","Your Seeing Stone. And a ring, already enchanted. Don't say I never gave you anything.","Rats. Crossroads. Good luck."],
  stone:["Here. A Seeing Stone. I can talk to you through it, wherever you wander.","Don't lick it.","I know a way to make coin off rats. Follow me, I'll show you. Town's this way."],
  // On the walk: these show on their own. at = seconds after he sets off.
  walk:[{at:2,text:"Keep up. I'm old, not slow."},{at:7.5,text:"The dead have started getting up again. Very rude of them."}],
  walkRead:4, // seconds each stays up
  lost:"Town's the other way. The one with the buildings.", // through the stone, when you've wandered off
  gems:["This is the gem cutter. Best eye in town. Only eye in town, some days."],
  // Where it starts (tiles): you by the crossroads campfire, him beside you.
  you:[21.6,27.1],him:[23.1,27],
  // His way, in tiles: down the road and through the gate, then up the street and across the square to the gem cutter. The two maps
  // join one for one (ED1): the last spot of `cross` and the first of `town` are the same place, two steps inside the gate.
  cross:[[23.1,27],[25.4,29.3],[25.8,32],[25.8,41],[25.6,44.4]],
  town:[[20.6,2.4],[20.6,6.6],[17.4,8.6],[16.3,11.6],[15.1,11.9]],
  home:[[16.3,11.6],[17.4,8.6],[17.6,6.4]], // back to his orb afterwards
  alone:[[25.6,48.6],[22.6,48.4]], // "I know": through the gate and on to his orb by himself, in the crossroads' tiles
  wait:64,go:40,    // game pixels: he stops when you fall this far behind, and sets off again once you're this close
  far:190,farT:2.5, // this far from him for this many seconds counts as lost
  ring:{str:['warrior','paladin','shadowknight','monk','rogue','ranger','bard'],int:['wizard','necro','enchanter','magician','druid','cleric','shaman']},
};
