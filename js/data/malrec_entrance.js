// Brother Malrec's entrance (owner, Dec 16: kneeling with his back to you, he gets up, opens his arms, then turns round): numbers only. Logic: js/malrec_entrance.js.
// rise = [seconds, how far the candles have relit (1 the altar, then pair by pair toward the door), his light's radius],
// played once. pose = when each part of it starts and ends, in seconds (eye: when it opens, the last thing). near = how close
// a player must come, in pixels (3.5 tiles; his aggro is 70). glow = his light once he stands, pray = while he kneels (just enough to make out his back). warm: warmth = warm x radius.
// ly = the light's height from his feet. candles = [tile x, tile y, ripple stage].
'use strict';
const MALREC_ENTRANCE={near:56,ly:-20,warm:1.6,glow:24,pray:15,
  candles:[[15,3,1],[12,3,2],[21,3,2],[9,6,3],[24,6,3],[12,10,4],[21,10,4]],
  pose:{head:[0.05,0.4],rise:[0.35,1],arms:[0.95,1.45],fire:[1.15,1.5],turn:[1.8,2.4],eye:2.5},
  rise:[[0.6,0,15],[0.5,0,18],[0.15,0,22],[0.24,1,28],[0.22,2,32],[0.22,3,34],[0.57,4,30],[0.2,4,40],[0.5,4,32]].map(r=>({t:r[0],stage:r[1],lamp:r[2]}))};
