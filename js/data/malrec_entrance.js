// Brother Iris's entrance (take A "hauled up", owner Dec 19): numbers only. Logic: js/malrec_entrance.js; his pictures and frame
// times (and so how long the rise takes and when each ripple stage of candles catches): js/data/malrec_ent.js.
// near = how close a player must come, in pixels (3.5 tiles; his aggro is 70). candles = [tile x, tile y, ripple stage].
// pose.arms = when his cuffs go up for the orbs' paths (seconds into the rise); pose.fire (when the orbs drop out of his top
// cuffs) is set from the pictures (the first frame marked fire). He carries no light of his own (owner, Dec 19): only his fire
// orbs and the candles light the room.
'use strict';
const MALREC_ENTRANCE={near:56,
  candles:[[15,3,1],[12,3,2],[21,3,2],[9,6,3],[24,6,3],[12,10,4],[21,10,4]],
  pose:{arms:[0.3,0.75],fire:[1.32,1.62]},
  rise:[]};
