// Which piece plays where (MUS1, owner Dec 15 21:09: Lantern Light in town as a placeholder to build from). Tunes are made by
// tools/music/ and saved in audio/ (raise the ?v= when a file changes, or phones keep the old one). How the music should feel: docs/research/music.md.
// Key = the area's key (js/area.js). gap = quiet seconds between plays [least, most]. vol = this piece's own trim.
const MUSIC={
  town1:{file:'audio/town.mp3?v=1',gap:[60,100],vol:1},          // Lantern Light
  graveyard:{file:'audio/graveyard.mp3?v=1',gap:[80,140],vol:1} // The Well
};
const MUSIC_LEVEL=0.15;   // at the Music slider's 70 this sits about 7 dB under a sword hit, level with a soft spell
const MUSIC_BACK=120;     // come back within this many seconds and the piece picks up where it left off
