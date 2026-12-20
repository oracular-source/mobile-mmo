// The crows (CR1 pilot, owner Dec 14): how they leave, where they go and how they come back. Looks only.
'use strict';
// Nothing pops in or out of view. A spooked crow crouches, springs off with hard flaps and flies until it's really off the
// screen (camX, camY, VW, VH: the true view, so any zoom, phone on its side or a PC window). Later it flies in from off the
// screen and lands on its perch; with you too near it veers off and tries again. A perch nobody can see just gets its crow back.
// States: sit > crouch > fly > gone > in > land > sit. Away from the screen a crow is only a timer. Math.random only, never rng().
// c.x, c.y = its feet; hx, hy = the perch. c.ground = it sits on the ground (it gets a shadow), otherwise up on something.
const CROW_T={crouch:0.15,wait:[11,16],retry:[6,10],near:50,calm:72,cruise:88,beat:3.6,hard:5.4,land:0.62};
const crowSeen=(x,y,m)=>x>camX-m&&x<camX+VW+m&&y>camY-m&&y<camY+VH+m; // m: game pixels past the screen's edge that still count
const crowUp=c=>Math.max(0,c.hy-c.y)*0.75; // how high above its shadow a ground crow is (46 = too high for one)
function crowSpook(A,c,led){c.st='crouch';c.t=0;c.spook=0;c.dir=c.x>player.x+4?1:c.x<player.x-4?-1:Math.random()<0.5?1:-1;c.again=0;ambCrit(c.look>0?(Math.random()<0.5?'songbird_a':'songbird_b'):'crow',c); // songbirds: one of the two chirps (CHIRP1)
  // where it heads: away from you and up, each on its own line; one that follows its neighbour climbs steeper
  const a=led?vr(0.62,0.85):vr(0.3,0.5);c.ax=Math.cos(a)*c.dir;c.ay=-Math.sin(a);c.lead=led?1:0;
  if(!led)A.crit.forEach(o=>{if(o!==c&&o.kind==='crow'&&o.st==='sit'&&!(o.spook>0)&&Math.hypot(o.x-c.x,o.y-c.y)<56)o.spook=vr(0.22,0.42)})} // its neighbour goes a beat later
function crowFlap(c,dt,hard){c.fp+=dt*(hard?CROW_T.hard:CROW_T.beat);if(hard)return;const b=c.fp%7;c.glide=b>=5} // five beats, then a glide two beats long
function crowTick(A,c,dt,d,home){ // d, home: how far you are from it and from its perch
  if(c.st==='gone'){if(c.t<c.wait)return;
    if(!crowSeen(c.hx,c.hy,28)){c.st='sit';c.x=c.hx;c.y=c.hy;c.t=0;return} // nobody can see the perch: it's simply back
    if(home<CROW_T.calm)return;
    // in from the side of the screen away from you, over your head height, on a shallow curve that dips and rises to the perch
    const s=c.hx>player.x+12?1:c.hx<player.x-12?-1:Math.random()<0.5?1:-1,ex=s>0?Math.max(camX+VW+14,c.hx+70):Math.min(camX-14,c.hx-70);
    c.p=[ex,c.hy-vr(44,66),c.hx+s*vr(64,84),c.hy-vr(34,48),c.hx+s*26,c.hy+(c.ground?-2:3)];
    c.st='in';c.t=0;c.u=0;c.fp=0;c.glide=0;c.x=ex;c.y=c.p[1];c.dir=-s;
    A.crit.forEach(q=>{if(q!==c&&q.kind==='crow'&&q.st==='gone'&&Math.hypot(q.hx-c.hx,q.hy-c.hy)<56)q.wait=Math.max(q.wait,q.t+vr(0.7,1.7))});return} // its neighbour follows a beat later
  if(c.st==='sit'){if(!crowSeen(c.x,c.y,16))return;
    c.pk-=dt;if(c.pk<=0){c.pk=vr(0.8,3);if(Math.random()<0.5)c.dir*=-1;else c.peck=0.25}if(c.peck>0)c.peck-=dt;
    if(c.look>0){if(c.ch==null)c.ch=vr(2,10);c.ch-=dt;if(c.ch<=0){c.ch=vr(6,16);ambCrit(Math.random()<0.5?'songsit_a':'songsit_b',c)}} // a perched songbird chirps now and then, A or B at random (owner, Dec 20)
    if(c.spook>0){c.spook-=dt;if(c.spook<=0)crowSpook(A,c,1)}else if(d<(c.ground?34:26))crowSpook(A,c,0);return}
  if(c.st==='crouch'){if(c.t>=CROW_T.crouch){c.st='fly';c.t=0;c.fp=0;c.glide=0;c.vx=c.ax*46;c.vy=-62}return} // the spring: legs first, the wings already up
  if(c.st==='fly'){const v=Math.min(150,CROW_T.cruise+c.t*22),k=Math.min(1,dt*2.6); // it keeps speeding up, so you can't keep it on screen by running after it, even on a horse
    c.vx+=(c.ax*v-c.vx)*k;c.vy+=(c.ay*v*(0.8+0.35*Math.sin(c.t*2.1+c.ph))-c.vy)*k;c.x+=c.vx*dt;c.y+=c.vy*dt;if(Math.abs(c.vx)>8)c.dir=c.vx>0?1:-1;
    crowFlap(c,dt,c.t<0.75&&!c.again);
    if(!crowSeen(c.x,c.y,22)&&!(c.ground&&crowUp(c)<46&&crowSeen(c.x,c.y+crowUp(c),8))){ // it and its shadow are both out of view
      c.st='gone';c.t=0;c.wait=c.again?vr(CROW_T.retry[0],CROW_T.retry[1]):vr(CROW_T.wait[0],CROW_T.wait[1])}return}
  if(c.st==='in'){const p=c.p,u=c.u,w=1-u,rem=Math.hypot(c.hx-c.x,c.hy-c.y);
    if(!crowSeen(c.x,c.y,22)&&!crowSeen(c.hx,c.hy,28)){c.st='sit';c.x=c.hx;c.y=c.hy;c.t=0;return} // you've gone elsewhere
    if(home<CROW_T.near||d<30){ // you're in its way: it swings up and off again, away from you, and tries later
      const s=c.x>player.x?1:-1,a=vr(0.4,0.65);c.ax=Math.cos(a)*s;c.ay=-Math.sin(a);c.st='fly';c.t=0;c.again=1;c.glide=0;return}
    const q=(a,b,e,h)=>3*w*w*(b-a)+6*w*u*(e-b)+3*u*u*(h-e),dx=q(p[0],p[2],p[4],c.hx),dy=q(p[1],p[3],p[5],c.hy),v=Math.max(24,Math.min(CROW_T.cruise,12+rem*1.5));
    c.u=Math.min(1,u+v*dt/Math.max(20,Math.hypot(dx,dy)));const U=c.u,W=1-U,B=(a,b,e,h)=>W*W*W*a+3*W*W*U*b+3*W*U*U*e+U*U*U*h;
    const nx=B(p[0],p[2],p[4],c.hx),ny=B(p[1],p[3],p[5],c.hy);c.vx=(nx-c.x)/dt;c.vy=(ny-c.y)/dt;c.x=nx;c.y=ny;c.rem=rem;crowFlap(c,dt,false);
    if(c.u>=1){c.st='land';c.t=0;c.x=c.hx;c.y=c.hy}return}
  if(c.st==='land'&&c.t>=CROW_T.land){c.st='sit';c.t=0;c.pk=vr(0.8,2);c.peck=0}}
// Pictures (bottom-middle on x,y, facing right): wings up, level, down, the glide, and the landing flare (wings thrown up and
// back, tail fanned down, feet out in front). One body in one place in all of them; only the wings move. The near
// wing is a pale blue-grey sheen (v in CRIT_PAL), the far one darker, so a black bird still shows over dark woods at night. CROW itself is in js/world.js.
const CROW_UP=['..kk...kk..','..kvk.khk..','...kvvkhk..','...kvvkhk..','....kvvkkk.','kkkkbvvbbky','.kkbbbbbk..','....kkkk...','...........','...........','...........'],
CROW_LEVEL=['...........','...........','...........','...........','.....kkkkk.','kkkkbbbbbky','.kvvvvvbk..','..kvvvkk...','...kk......','...........','...........'],
CROW_DOWN=['...........','...........','...........','...........','.....kkkk..','kkkkbbbbbky','.kkbvvvbk..','...kvvvkk..','...kvvkhk..','..kvvk.kk..','..kkk......'],
CROW_GLIDE=['...........','.......kkk.','......khk..','.....khhk..','.....khkkk.','kkkkbbbbbky','.kkvvvbbk..','..kvvvkk...','.kvvkk.....','.kkk.......','...........'],
CROW_FLARE=['...........','.kk.....kk.','kvvk...khk.','.kvvk.khk..','.kvvvkkkk..','..kvvkbbky.','...kvbbkk..','..kbbbky...','.kbkk.y.y..','kkk...y....','...........'];
// BIRD1 (owner, Dec 19 01:31): small colourful songbirds in the crossroads instead of crows, behind ?birds for now. Same
// behaviour and timing as a crow (every line above is shared); only the pictures differ (c.look: 0 crow, 1-3 a songbird).
// Drawn as pictures: 7 x 6 sitting (crow 7 x 5) and 9 x 11 in the air (crow 11 x 11), body on the crow's rows so every offset
// below holds. What makes it a songbird, not a crow (pixel bird sprites, technique only): a round body and a round head
// with an eye, no neck, a 1 px beak (a crow's head runs into a long one), a short tail cocked up, and a coloured breast
// under the head with a pale belly. Template keys: B back and head, W near wing, H far wing, Q breast, P belly, z beak;
// each look swaps them for its own CRIT_PAL keys. Black outline as always, so they still read at night.
const SONG_ON=!(typeof location!=='undefined'&&/[?&]birds=0\b/.test(location.search)) /* live since BIRD1 (owner, Dec 19 16:04: "all 3 of them look great"); ?birds=0 = crows */,SONG_AREAS=new Set(['crossroads']);
const SONG_T={sit:['...kkk.','k.kBkBz','kkBBQQk','kHWWQQk','.kkPPk.','..k.k..'],peck:['.......','...kkk.','k.kBBkk','kkHBQkz','kHWWQQk','.kkkkk.'],
  up:['.........','.kk..kk..','.kWk.kHk.','..kWkkHk.','..kWWkkkk','kkkBWWBkz','.kHBQQQk.','..kkPPk..','...k.k...','.........','.........'],
  level:['.........','.........','.........','.........','....kkkk.','kkkBBBkBz','.kWWWWQk.','..kWWWkk.','...kkkk..','.........','.........'],
  down:['.........','.........','.........','.........','....kkkk.','kkkBBBkBz','.kHWWWQk.','..kWWWQk.','..kWWkkk.','..kWk....','..kk.....'],
  glide:['.........','......kk.','.....kHk.','....kHHk.','....kHkkk','kkkBBBkBz','.kWWWBQk.','..kWWWkk.','.kWWkk...','.kkk.....','.........'],
  flare:['.........','.kk....kk','kWWk..kHk','.kWWkkHk.','.kWWWkkkk','..kWWBkBz','..kWBQQk.','..kBQPk..','.kBkk.y.y','kkk...y..','.........']};
// The looks: a russet-breasted robin, a muted yellow finch, a soft blue-grey one with a buff breast (colours in art/palette.md).
const SONG_PAL=[{B:'a',W:'A',H:'f',Q:'F',P:'i',z:'I'},{B:'j',W:'J',H:'l',Q:'N',P:'p',z:'P'},{B:'q',W:'Q',H:'T',Q:'U',P:'V',z:'W'}];
Object.assign(CRIT_PAL,{a:'#7a6450',A:'#9a8268',f:'#4e4034',F:'#d06a38',i:'#d8cbb4',I:'#4a3a30', j:'#8a8a44',J:'#b0a450',l:'#4e4e2c',N:'#e0bc3c',p:'#e4d8a0',P:'#c8a880',
  q:'#7090b8',Q:'#a4b8d0',T:'#3b4a6b',U:'#c8a07a',V:'#dcdad2',W:'#2a2a34'});
const SONG_LOOKS=SONG_PAL.map(m=>{const o={};for(const k in SONG_T)o[k]=SONG_T[k].map(r=>r.replace(/[BWHQPz]/g,ch=>m[ch]));return o});
const CROW_LOOK={sit:CROW,peck:CROW_PECK,up:CROW_UP,level:CROW_LEVEL,down:CROW_DOWN,glide:CROW_GLIDE,flare:CROW_FLARE};
const crowLook=c=>c.look?SONG_LOOKS[c.look-1]:CROW_LOOK;
// Which picture, and how far down to set it so its body sits where the sitting crow's does.
function crowFrame(c){const L=crowLook(c),fold=critCut(L.sit,L.sit.length-1); // legs folded: the sitting picture without its feet row
  if(c.st==='crouch')return c.t<0.1?[fold,0]:[L.up,3]; // legs fold, then push, the wings already up
  if(c.st==='land')return c.t<0.1?[L.flare,1]:c.t<0.2?[fold,0]:[L.sit,c.t>0.34&&c.t<0.5?-Math.round(Math.sin((c.t-0.34)/0.16*Math.PI)*2):0]; // down, knees bent, up, a small settling hop
  if(c.st==='in'&&c.rem<24)return[c.rem>11||Math.floor(c.t*9)%2?L.flare:L.up,1]; // braking: wings thrown back, beating against the air
  if(c.glide||(c.st==='in'&&c.rem<58))return[L.glide,3];
  const b=c.fp%1;return b<0.28?[L.up,3]:b<0.42?[L.level,3]:b<0.76?[L.down,2]:[L.level,3]} // the body lifts a pixel on the down beat
function drawCrow(c){if(c.st==='sit'){const L=crowLook(c);critGrid(c.peck>0?L.peck:L.sit,c.x,c.y,c.dir);return}const F=crowFrame(c);critGrid(F[0],c.x,c.y+F[1],c.dir)}
const crowDown=c=>c.st==='sit'||c.st==='crouch'||c.st==='land'; // standing on something: ground crows then sort with the characters
// A ground crow's shadow: under its feet, then left behind on the grass, smaller and fainter as it climbs.
function crowShadow(c){if(!c.ground)return;const up=crowUp(c),a=0.4*(1-up/46);if(a<=0)return;const w=up<6?6:up<22?5:3;
  lx.globalAlpha=a;lx.fillStyle='#050607';lx.fillRect(Math.round(c.x)-(w>>1),Math.round(c.y+up)-1,w,1);if(up<22)lx.fillRect(Math.round(c.x)-(w>>1)+1,Math.round(c.y+up),w-2,1);lx.globalAlpha=1}
