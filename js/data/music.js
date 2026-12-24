// Which piece plays where (MUS1). Second pass, still being tested (owner, Dec 16: one family, longer, each closer to its area; Wolfwood,
// the chapel and the rat tunnel have their own). Made by tools/music/zone1.py and saved in audio/ (raise the ?v= when a file changes,
// or phones keep the old one). How the music should feel: docs/research/music.md. gap = quiet seconds between plays [least, most].
const MUSIC_PIECES={
  town:{file:'audio/town.mp3?v=3',gap:[60,100],vol:1},            // Lantern dusk, the Toy Box town song, 4:48 (MUS7, owner Dec 19 16:25: "sounds a lot better"; tools/music/townsong.py game)
  crossroads:{file:'audio/crossroads.mp3?v=4',gap:[80,140],vol:1}, // Dusk Walk, the Toy Box crossroads song, 4:48 (MUS6, owner Dec 19: "sounds really good"; tools/music/cross.py game)
  tunnel:{file:'audio/tunnel.mp3?v=3',gap:[80,140],vol:1},        // Deep lantern, the Toy Box tunnel song, 4:37 (MUS8, owner Dec 19 23:18: "sounds good"; tools/music/tunnelsong.py game)
  graveyard:{file:'audio/graveyard.mp3?v=4',gap:[80,140],vol:1},  // the full Toy Box song, 4:48 (MUS5, owner Dec 19: "our first real win"; tools/music/full.py game)
  crypt:{file:'audio/crypt.mp3?v=3',gap:[80,140],vol:1},          // Wingbeat, the crypt's own band (bone marimba, tomb drum, gut bass, hollow pipes) under the music box, eerie, 96 bpm, 4:18 (MUS12, owner Dec 20 01:55: "build the song from this"; tools/music/cryptsong.py game)
  wolfwood:{file:'audio/wolfwood.mp3?v=4',gap:[80,140],vol:1},    // The hollow, the first song with no waltz: four beats, half-time, 4:41 (MUS9, owner Dec 19 22:55: "we can ship it"; tools/music/wolfsong.py game)
  chapel:{file:'audio/chapel.mp3?v=3',gap:[80,140],vol:1},        // Ash hymn, the chapel's own band (ash reed, candle bowl, felt harp, hollow voice) under the music box, 88 bpm, 4:41 (MUS10, owner Dec 20 00:16: "sounds great"; tools/music/chapelsong.py game)
  king:{file:'audio/boss-king.mp3?v=1',loop:true,vol:1},           // the Skeleton King's fight loop, Wings at 126 bpm, 1:24 (MUS13, owner Dec 20 02:12: "definitely C, but ... slow it down a little"; tools/music/boss3.py c2, made game-level below)
  iris:{file:'audio/boss-iris.mp3?v=1',loop:true,vol:1},          // Brother Iris, part 1: Hollow Mass (monk chant stabs, heartbeat, a lullaby going wrong), G minor 96, 1:10 loop (MUS14, owner Dec 20 12:41: "for sure Hollow Mass"; tools/music/boss_iris.py c, part 1)
  iris2:{file:'audio/boss-iris2.mp3?v=1',loop:true,vol:1,from:'iris'}, // part 2, from his second arms (half health) through the finale: the chant warps, full drums, the heart on every beat ("loving how eerie part 2 is"); same bars, so it picks up where part 1 was
  boarcave:{file:'audio/boarcave.mp3?v=1',loop:true,vol:1},        // the boar cave: Den, C# minor 84, a 46 s loop on the cave's own band (hide drum, hooves, grumble bass, log knocks), the new Iron comb music box on the tune (owner, Dec 20 14:44: "a 30, 45 second little tune that repeats"; Dec 24 "go hard ... just make it"; tools/music/boarcave.py, take a, LEAD box2a). Loops with no gap.
  dungeon:{file:'audio/dungeon.mp3?v=3',gap:[80,140],vol:1}       // Drowned nave, the dungeon's own band (sunken keys, low bow, clay pot, rusty tap) under the music box, ominous, 84 bpm, 4:55 (MUS11, owner Dec 20 01:23: "sounds great"; tools/music/dungeonsong.py game)
};
// Area key (js/area.js) → piece. Every area has its own song (the crypt since Dec 20); Dungeon 1's two floors share one.
const MUSIC={town1:'town',crossroads:'crossroads',rat_tunnel:'tunnel',graveyard:'graveyard',crypt:'crypt',wolfwood:'wolfwood',chapel:'chapel',dungeon1:'dungeon',dungeon1_f2:'dungeon',boar_cave:'boarcave'};
// Bosses with their own fight music (owner, Dec 20 02:12: the Skeleton King and Brother Iris; everything else keeps the area song).
// While one of them is fighting you (or anyone on your phone's map), its loop plays instead of the area song; when the fight ends
// the area song comes back. Brother Iris (malrec) has two parts: part 1, then part 2 once his second arms come out at half health,
// kept through the flood finale until it's won or lost (MUS14).
const BOSS_MUSIC={boss1:'king',malrec:'iris'};
// The sound mix (SNDMIX1, owner Dec 20 14:51-14:52): he set his sliders to how the game should sound (master 70, music 100, your
// sounds 15, monsters 45, ambience 100, town voices 70) and wants new players to start on exactly that, with room both ways:
// "maybe it starts at 80 instead of 70". So each slider's default (def) now gives his level (mix): loudness = mix * slider / def.
// Other players start level with monsters until he tries it with friends.
const SOUND_MIX={allVol:{def:70,mix:1},musVol:{def:80,mix:1},sfxVol:{def:70,mix:0.15},mobVol:{def:70,mix:0.45},othVol:{def:70,mix:0.45},ambVol:{def:80,mix:1},talkVol:{def:70,mix:0.7}};
function mixVol(k){const M=SOUND_MIX[k],s=typeof settings!=='undefined'?settings:null;return M.mix*(s&&typeof s[k]==='number'?s[k]:M.def)/M.def}
const MUSIC_LEVEL=0.075; // owner, Dec 18 22:17-22:20: "too loud overall", "bring it down quite a bit", hard to hear spells; 6 dB down from 0.15 (about 13 dB under a sword hit at the slider's 70)
const MUSIC_BACK=120;     // come back within this many seconds and the piece picks up where it left off
