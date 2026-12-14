// Player changelog shown on the start screen under "What's new" (owner, Dec 13: a tester asked for one).
// Newest first. Plain player words: what changed and where you'd notice it. No dev talk, no file names.
// Full history: the start screen shows the newest 4 days, changelog.html (linked from there) shows every day.
// Never delete old days; add new ones at the top.
const CHANGES=[
  {date:'Dec 13',items:[
    'Loot is never lost to full bags any more: it waits (your bags show how many) and drops in as soon as you free a square.',
    'Groups: hitting a monster that is on a teammate now counts as being in a fight, so no more out-of-fight health and mana regen mid-fight.',
    'Wizard: Fireball casts faster (2 seconds), costs less mana and hits about 60% harder.',
    'Wizard: Pyroblast (level 14 choice) is now the slow, stand-still fire hit that does about double a Fireball. Living Bomb hits harder to match.',
    'Wolves now walk in 8 directions and bite from the front, back or side, depending on where you stand.',
    'World sounds: creeks, campfires, the forge and trees make noise when you get close. Crows, frogs and rabbits react as you pass.',
    'New Ambience volume slider in Settings → Sound.',
    'A dog now naps by the smith\'s forge in town and barks when you walk by.',
    'Drowned Prior: cleaner look, less clutter on his robe and lantern.']},
  {date:'Dec 11',items:[
    'Feign Death is now different per class. Monk keeps the real Feign Death.',
    'Necromancer: Grave Shroud (level 9) replaces Feign Death. You lie down for 8 seconds and the monsters on you turn to your pet.',
    'Shadow Knight: Blood Draw (level 9) replaces Feign Death. It hurts every monster around you and heals you more the more monsters there are.',
    'Bosses and big monsters now breathe and shift while standing still (Old Gnawbone, the rats, Ironshell, the Bellringer, the Drowned Prior, the Skeleton King, the Weeping Bride).',
    'New fire and Shadow spell sounds.']},
  {date:'Dec 10',items:[
    'PC: Tab cycles through every monster you can see, Shift+Tab goes back.',
    'Multiplayer: teammates now see your ground spells (totems, Consecrate, Volley and others), Spike Traps and the Phantasm copy.']},
  {date:'Dec 7',items:[
    'Big skill update. Every class starts with 2 skills and earns new ones at levels 3, 5, 7, 8, 9 and 11. Every class ends with exactly 8.',
    'New skills: Druid Starfire and Thornskin, Necromancer Clinging Darkness and Bone Shield, Warrior Taunt, Wizard Flame Wall.',
    'Removed: Wizard Gate, Enchanter Clarity, Shaman Spirit of the Wolf.',
    'Necromancer gets his first pet at level 3 instead of level 1.',
    'Mana costs reworked by role: damage casters run dry fastest, healers in the middle, Necromancer lasts longest.',
    'Monsters above your level notice you from a bit further away, lower ones from a bit closer.',
    'Wolfwood and the Ruined Chapel have more monsters near your level, and the Chapel gives more XP.',
    'Spell cast sounds are back, each school with its own sound.']},
  {date:'Dec 6',items:[
    'Groups now face tougher monsters instead of more of them. Packs only get an extra monster with 3 or more players.',
    'Monsters can no longer notice you through walls or around corners.',
    'Monsters turn to face you from the front and back, and keep facing the way they run.',
    'A solid yellow ring now sits under your target, and a blue ring under the ally you picked.',
    'New setting "When my target dies": do nothing, pick the next monster, or pick and attack it. Tapping an enemy now only targets it.',
    'Bug fixes: boss helpers in groups, losing your soul on a level jump, Phantasm vs spell casts, pets on mezzed monsters, breaking charm.',
    'Brother Malrec reworked: a hollow robe with a floating staff and lantern, and one big eye in his hood.']},
  {date:'Nov 30',items:[
    'Brother Malrec\'s new fight: he kneels in the dark until you get close. When he falls, the Bellringer and the Drowned Prior come back as demon souls, a floating eye watches, and the whole room floods and slows you. Kill the Prior first and the water drains.',
    'Your first horse: buy it from the wizard for 12,000 gold once you have beaten Malrec.',
    'The Skeleton King rips his own head off, bats pour out of his body, and he keeps fighting headless.',
    'Loot sounds: blue and pink gear rings a bell, plain gear is silent, coins only clink when you buy or sell.',
    'Every Zone 1 monster family now makes sounds when it notices you, attacks and dies.',
    'Spells glow brighter as you level, slowly, until level 50.',
    'Bard\'s damage song is 25% stronger. Rogue\'s Throwing Knife bounces to 2 nearby monsters, Stab\'s second dagger can hit a monster beside you, and Evade with 2+ attackers makes them hit each other.',
    'Old Gnawbone\'s rats are weaker, so casters can win the fight.',
    'Characters now face the way they walk.']},
  {date:'Nov 29',items:[
    'Dying from level 6 on leaves your soul where you fell, holding some of your XP. Walk back and touch it to get it back. Gear repairs are gone.',
    'The Wizard\'s Orb: learn enchanting from the wizard in town, break gear into dust, and make orbs anywhere.',
    'The wizard\'s quest line: 5 steps, each a boss plus a side task, with a marker on the map.',
    'Journal: a collection log of every drop you have found.',
    'The map can be dragged and pinch-zoomed.',
    'Each character comes back where you left off.',
    'Spells you have not learned yet are hidden and go onto your bar by themselves. A spell card shows exact numbers.',
    'Wizard: Freeze interrupts monster spell casts. Rogue: Stab hits twice.',
    'Ranger starts bare-handed: he throws rocks until he finds a bow, and his snare is a thrown bola.',
    'First combat sounds: hits by weapon type, crits and getting hit (Settings → Sound).',
    'PC: mouse wheel zoom, spell keys, Esc / C / M, Z to sit, and a pet control bar with pet hotkeys.',
    'Fixed the black ground in Firefox.']},
  {date:'Nov 28',items:[
    'Multiplayer: up to 8 players, works on the same Wi-Fi, and you see each other\'s attacks and spells. XP from shared kills is split.',
    'Item levels: gear is stronger the higher the monster that dropped it.',
    'Every stat has a job: DEX gives crits (everyone can crit now), WIS gives mana, INT powers spells, heals and pets.',
    'Spells cost more mana as you level, so mana matters at every level.',
    'Off hands show on every class (shields, quivers, the Bard\'s lute) and leg armour shows.',
    'Smoother walks between areas: the ground, trees and light blend at every border. New stone gate for Town 1.',
    'Ironshell has his own glade by a pond.',
    'New setting to hide enemy names over their heads (Settings → Display).']},
];
