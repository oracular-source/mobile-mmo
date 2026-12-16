// Which piece plays where (MUS1). All placeholders to build from (owner, Dec 15 21:24: "throw placeholders in for music"). Tunes are
// made by tools/music/ and saved in audio/ (raise the ?v= when a file changes, or phones keep the old one). How the music should
// feel: docs/research/music.md. gap = quiet seconds between plays [least, most]. vol = this piece's own trim.
const MUSIC_PIECES={
  lantern:{file:'audio/town.mp3?v=1',gap:[60,100],vol:1},     // B Lantern Light
  hearth:{file:'audio/crossroads.mp3?v=1',gap:[80,140],vol:1}, // D Hearth After Dark
  well:{file:'audio/graveyard.mp3?v=1',gap:[80,140],vol:1},   // F The Well
  fog:{file:'audio/chapel.mp3?v=1',gap:[80,140],vol:1},       // E Lantern in the Fog (the town's tune gone wrong)
  bells:{file:'audio/dungeon.mp3?v=1',gap:[80,140],vol:1}     // C Old Bells
};
// Area key (js/area.js) → piece. Neighbours that belong together share one, so it carries on as you walk through.
const MUSIC={town1:'lantern',crossroads:'hearth',rat_tunnel:'hearth',graveyard:'well',crypt:'well',wolfwood:'fog',chapel:'fog',dungeon1:'bells',dungeon1_f2:'bells'};
const MUSIC_LEVEL=0.15;   // at the Music slider's 70 this sits about 7 dB under a sword hit, level with a soft spell
const MUSIC_BACK=120;     // come back within this many seconds and the piece picks up where it left off
