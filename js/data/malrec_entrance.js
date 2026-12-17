// Brother Malrec's entrance (owner picked take A, Nov 30; on his new body Dec 16): numbers only. Logic: js/malrec_entrance.js.
// rise = [seconds, how far the candles have relit (1 the altar, then pair by pair toward the door), his light's radius],
// played once. near = how close a player must come, in pixels (3.5 tiles; his aggro is 70). glow = his light once he
// stands. warm: warmth = warm x radius. ly = the light's height from his feet. candles = [tile x, tile y, ripple stage].
'use strict';
const MALREC_ENTRANCE={near:56,ly:-20,warm:1.6,glow:24,
  candles:[[15,3,1],[12,3,2],[21,3,2],[9,6,3],[24,6,3],[11,9,3],[22,9,3],[14,11,4],[19,11,4]],
  rise:[[0.16,0,0],[0.12,0,6],[0.55,0,20],[0.3,0,32],[0.3,1,40],[0.24,2,34],[0.24,3,30],[0.26,4,26],[0.36,4,24]].map(r=>({t:r[0],stage:r[1],lamp:r[2]}))};
