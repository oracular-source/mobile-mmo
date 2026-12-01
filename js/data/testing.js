// Testing-only switches (owner, Nov 30): features for testers that come out before release. Numbers only.
// Teammate jump (board card J1): when another player in the game dies and wakes at the safe spot, the others get a button
// to jump to them there. One way only: the one who died never gets a jump back. on:false takes it out of the game
// (no line, no buttons, no Settings row); to remove it for good, delete this file's line in index.html and the
// "Teammate jump" section of js/net.js.
const TEST_JUMP={
  on:true,      // the whole feature (testers only for now; becomes group-only once real groups exist)
  window:120,   // seconds the offer stays up after they wake
  near:48,      // px: already this close to where they woke, so no offer
  land:14       // px: you land this far beside them, not on top of them
};
