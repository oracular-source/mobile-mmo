// Ironshell hides the way he's facing (Art 2, Dec 23; ?hide8=1 while it's a draft): his pull-in drawn from the front, the back and
// the diagonals (js/data/ironhide.js) goes in as his 'tuck' move per view, which dirCast (js/render.js) already knows how to play.
// Side-on keeps today's side pose. When and how long he hides doesn't change: castPlay and the side pose's times decide that.
'use strict';
const HIDE8=/[?&]hide8=1/.test(location.search);
if(HIDE8&&DIR_IMG.ironshell){const I=DIR_IMG.ironshell,pal=Object.assign({},I.pal,IRON_HIDE.pal);I.c=I.c||{};
  Object.keys(IRON_HIDE.f).forEach(d=>{const im=IRON_HIDE.f[d].map(r=>mk(r,pal));I.c[d]={tuck:{h:[],r:IRON_HIDE.seq.map(q=>({im:im[q[0]],ox:q[1],by:0}))}}});
  I.c.sw=I.c.se;I.c.nw=I.c.ne} // facing left: the right-facing view mirrored, like his walk
