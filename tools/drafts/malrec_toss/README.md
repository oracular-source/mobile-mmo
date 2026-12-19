# Malrec's fire toss: draft takes (Art 2, v0.678, owner Dec 18 00:39)
Whole copies of `js/malrec_fight.js` for review only; the live game keeps round 6 (MALREC8) until he picks.
All three: both fires circle the same way, 2.6 s a lap (owner: "same way is ok").
- `start.js`: the start-of-chat throw (v0.662 to v0.669): fire drawn in under his arm, then a quick loop out through you and back.
- `take_a.js`: hang and dart (like Elden Ring's glintblades: an orbit, a beat, then a clean launch). The fire that comes round to you first slows to a stop at the front of its circle, hangs while his arm points, darts straight at you, carries on a little past and curves back into its circle, then catches up with its twin.
- `take_b.js`: the start-of-chat loop, launched straight from wherever the fire is on its circle (the one nearest you), no parking under his arm.
To build the pick: copy its file over `js/malrec_fight.js` (check nothing else changed in that file since v0.678 first).
Film: `python3 tools/drafts/malrec_toss/film_toss.py` with K="tossR tossD" (copies its output to PRE<scene>.mp4).

- `take_c.js` (v0.683, owner Dec 18 19:32, from his notes on B): circle 1.9 s a lap; the fire heading most towards you is bent out of its circle at its own speed (cubic out to you, first handle = its circle velocity), swings through you as the hit lands, and rejoins its own moving slot with the circle's velocity (`F.dv`, `MFT.divert`). Eye never squints when hit (also live from v0.683).
