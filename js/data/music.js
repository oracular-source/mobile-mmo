// Which piece plays where (MUS1). Second pass, still being tested (owner, Dec 16: one family, longer, each closer to its area; Wolfwood,
// the chapel and the rat tunnel have their own). Made by tools/music/zone1.py and saved in audio/ (raise the ?v= when a file changes,
// or phones keep the old one). How the music should feel: docs/research/music.md. gap = quiet seconds between plays [least, most].
const MUSIC_PIECES={
  town:{file:'audio/town.mp3?v=2',gap:[60,100],vol:1},            // Lantern Light
  crossroads:{file:'audio/crossroads.mp3?v=3',gap:[80,140],vol:1}, // Hearth After Dark, weirdness 2 (MUS4, owner Dec 18; weird.py cross game)
  tunnel:{file:'audio/tunnel.mp3?v=2',gap:[80,140],vol:1},        // Under the Road
  graveyard:{file:'audio/graveyard.mp3?v=3',gap:[80,140],vol:1},  // The Well, weirdness 2 (MUS2, owner Dec 17; tools/music/weird.py game)
  crypt:{file:'audio/crypt.mp3?v=1',gap:[80,140],vol:1},          // the same song slightly deeper, a quick test (owner, Dec 17)
  wolfwood:{file:'audio/wolfwood.mp3?v=3',gap:[80,140],vol:1},    // The Hollow Pines, weirdness 2 (MUS3, owner Dec 18; weird.py wolf game)
  chapel:{file:'audio/chapel.mp3?v=2',gap:[80,140],vol:1},        // Lantern in the Fog
  dungeon:{file:'audio/dungeon.mp3?v=2',gap:[80,140],vol:1}       // Old Bells
};
// Area key (js/area.js) → piece. The crypt has the graveyard's song made deeper (Dec 17); Dungeon 1's two floors share one.
const MUSIC={town1:'town',crossroads:'crossroads',rat_tunnel:'tunnel',graveyard:'graveyard',crypt:'crypt',wolfwood:'wolfwood',chapel:'chapel',dungeon1:'dungeon',dungeon1_f2:'dungeon'};
const MUSIC_LEVEL=0.075; // owner, Dec 18 22:17-22:20: "too loud overall", "bring it down quite a bit", hard to hear spells; 6 dB down from 0.15 (about 13 dB under a sword hit at the slider's 70)
const MUSIC_BACK=120;     // come back within this many seconds and the piece picks up where it left off
