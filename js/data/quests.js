// The wizard's main quest line for Zone 1 (owner, Nov 29): numbers and text only; the rules live in js/quest.js.
// Each step is a boss quest plus a smaller side task in the same place. Both run at once and either can be turned in
// first through the Wizard's Orb; together they pay QUEST_XP of the XP needed for the step's level (NEED[lvl]), the boss
// QUEST_SPLIT.boss of it and the side task the rest. One knob for the whole line, not hand-tuned per quest.
// Owner (Nov 29): Zone 1 should take a new player about 5-6 hours; 3/4 of a level per step cuts about 30% off the climb.
// PACE3 (owner, Dec 20 grill: "quests right now give too much XP"): 0.75 -> 0.5 of a level a step, so quests are ~19% of the climb
// to Brother Iris (was ~28%), leaving room for the hunter's tasks to bring it to his 20-25%.
const QUEST_XP=0.5;
const QUEST_SPLIT={boss:2/3,side:1/3};
// PLAY2 (owner, Dec 17): the most one part may ever pay, as a share of the level you are on when you turn it in.
const QUEST_CAP={boss:2/3,side:1/3};
// mark: where the map points (side marks show once the boss part is done and the side task is still open, PT3.9) (area id and tile, from the area's map file). kinds: the mob types that count.
const QUESTS=[
  {id:'tunnel',lvl:6,name:'Rats under the crossroads',
    intro:"Rats are pouring out of the big tunnel under the crossroads. Something down there is feeding them. Find it.",
    boss:{kinds:['gnaw'],n:1,text:'Kill Old Gnawbone',mark:{area:'tunnel',x:34,y:29}},
    side:{kinds:['trat','brat'],n:10,text:'Kill 10 tunnel rats',mark:{area:'tunnel',x:11,y:8}},
    done:"You did well. But something stranger is stirring in the graveyard: the dead won't stay down."},
  {id:'crypt',lvl:8,name:'The restless crypt',
    intro:"Skeletons walk in the Sunken Graveyard's crypt. Clear them out and find whoever wears the crown.",
    boss:{kinds:['boss1'],n:1,text:'Kill the Skeleton King',mark:{area:'crypt',x:21,y:7}},
    side:{kinds:['cskel'],n:10,text:'Kill 10 crypt skeletons',mark:{area:'crypt',x:14,y:25}},
    done:"The King is dust, but someone raised him. The trail runs east, through Wolfwood."},
  {id:'wolf',lvl:10,name:'The blighted wood',
    intro:"The beasts of Wolfwood have turned. A great grey wolf leads them. Thin the pack and bring him down.",
    boss:{kinds:['greyfang'],n:1,text:'Kill Greyfang',mark:{area:'wolf',x:28,y:7}},
    side:{kinds:['wolf','boar'],n:10,text:'Kill 10 blight wolves or boars',mark:{area:'wolf',x:30,y:38}},
    done:"Past the wood, a cult has taken the old chapel. They're the ones raising the dead."},
  {id:'chapel',lvl:12,name:'Ash on the altar',
    intro:"Fen cultists hold the Ruined Chapel. Break them, and find Brother Tallow, who births their fire.",
    boss:{kinds:['acolyte'],n:1,text:'Kill Brother Tallow',mark:{area:'chapel',x:13,y:10}},
    side:{kinds:['zealot','ashcaller','chanter'],n:10,text:'Kill 10 fen cultists',mark:{area:'chapel',x:14,y:31}},
    done:"Tallow served Brother Iris. He waits below the chapel. End this."},
  {id:'malrec',lvl:14,name:'Brother Iris',
    intro:"Brother Iris raises the dead from beneath the chapel. Go down and stop him.",
    boss:{kinds:['malrec'],n:1,text:'Kill Brother Iris',mark:{area:'d2',x:16,y:4}},
    side:null,
    done:"Iris is gone... but he wasn't working alone. Something gave him orders. Rest for now. I'll call you."}];
