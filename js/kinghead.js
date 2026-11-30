// The Skeleton King's head-off, bats-out move: DRAFT look behind ?kinghead (Art card S, Nov 29), pictures from js/data/king_fx.js.
'use strict';
// Looks only. Nothing here changes a timer, a number or a position the rules use, and it never calls rng(): the fight,
// the sim and his half-health skeleton call stay exactly as they are. With ?kinghead (or ?kinghead=1) the King plays the
// move when he drops under half health and puts his head back on at the end; ?kinghead=2 keeps him carrying it.
// The Code chat wires the real mechanics later (bats as mobs, timing, counts); the film tool calls kingHeadStart itself.
// Beats (KING_FX.king.t): the tell (he lets go of his sword, grips his skull, light leaks between his ribs, he shudders),
// the rip (skull lifted, up overhead, down into his left hand), bats pour out of the open neck, swoop round you for a
// few seconds and swarm back in one by one, then ending 1 (head back on, eye-fire flashes) or ending 2 (carries it on).
const KINGHEAD=(q=>q?(+q[2]||1):0)(/[?&]kinghead(=(\d))?/.exec(location.search));
let KH_IMG=null;
function khImgs(){if(KH_IMG)return KH_IMG;const K=KING_FX.king,B=KING_FX.bat;KH_IMG={k:{},bat:{},eyes:{}};
  Object.keys(K.f).forEach(n=>{const f=K.f[n];KH_IMG.k[n]={im:mk(f.rows,K.pal),ax:f.ax,by:f.by}});
  Object.keys(B.eyes).forEach(e=>{const p=Object.assign({},B.pal,{e:B.eyes[e]});KH_IMG.bat[e]={};Object.keys(B.f).forEach(n=>{KH_IMG.bat[e][n]=mk(B.f[n],p)})});
  Object.keys(B.f).forEach(n=>{const L=[];B.f[n].forEach((r,y)=>{for(let x=0;x<r.length;x++)if(r[x]==='e')L.push([x,y])});KH_IMG.eyes[n]=L}); // where its eyes are, to glow them over the dark
  return KH_IMG}
const KH_LIFT=11,KH_BAT_N=8; // bats fly this many pixels above the floor (their shadow stays on it); how many pour out (draft)
function khT(){const K=KING_FX.king.t,rip=K.tell[0]+K.tell[1],out=rip+K.rip[0]+K.rip[1]+K.rip[2];return{rip:rip,born:rip+K.rip[0]+0.03,out:out,ret:out+K.out}}
// Start the move on a King (the film tool, or the ?kinghead flag at half health). end: 1 head back on, 2 carries it.
function kingHeadStart(m,end,n){n=n||KH_BAT_N;const bats=[];
  for(let i=0;i<n;i++)bats.push({i:i,a:(i-(n-1)/2)/((n-1)/2||1),r:fr(12,22),w:(i%2?1:-1)*fr(2.6,3.6),ph:fr(0,6.3),w2:fr(2,3.2),fl:fr(0,1),c:fr(-4,4),in:0});
  m.kh={t0:time,end:end||1,bats:bats}}
function khAllIn(m){const T=khT(),n=m.kh.bats.length;return T.ret+(n-1)*0.07+0.45}
// Where his open neck is (row 8, column 11 of the 24 x 29 picture): bats leave and come back through it.
function khNeck(m){return{x:Math.round(m.x)+(m.dir<0?0:-1),y:Math.round(m.y)+1-29+8}}
// Where bat b is at e seconds into the move (null: not out yet or back inside). y is the floor spot under it.
function khBat(m,b,e){const T=khT(),N=khNeck(m),born=T.born+b.i*0.06;if(e<born)return null;
  const R=T.ret+b.i*0.07,back=R+0.45;if(e>=back)return null;
  const orbit=q=>{const s=q-born,rr=b.r*(0.55+0.45*Math.cos(s*b.w2+b.ph));return{x:player.x+Math.cos(s*b.w+b.ph)*rr*1.3,y:player.y+Math.sin(s*b.w+b.ph)*rr*0.5+b.c}};
  const em=q=>{const u=Math.min(1,(q-born)/0.35);return{x:N.x+b.a*26*u,y:N.y+KH_LIFT-30*u+14*u*u}}; // bursts up out of the neck, fanning out
  if(e<born+0.35)return Object.assign(em(e),{s:1});
  if(e<R){const u=Math.min(1,(e-born-0.35)/0.45),k=u*u*(3-2*u),E=em(born+0.35),O=orbit(e);return{x:E.x+(O.x-E.x)*k,y:E.y+(O.y-E.y)*k}} // peels off into its swoop round you
  const u=(e-R)/0.45,k=u*u,O=orbit(R);return{x:O.x+(N.x-O.x)*k+Math.sin(u*Math.PI)*b.a*10,y:O.y+(N.y+KH_LIFT-O.y)*k-Math.sin(u*Math.PI)*8,back:1}} // swarms back in, speeding up
// The King's picture this frame while the move plays, or null (his normal picture). Called from render.js.
function kingHeadFrame(m){
  if(!m.kh){if(KINGHEAD&&m.type==='boss1'&&!m.khDone&&!m.dead&&m.hp<m.maxhp/2)kingHeadStart(m,KINGHEAD);else return null}
  const F=khImgs().k,K=KING_FX.king.t,e=time-m.kh.t0;m.pfL=0;
  if(e<K.tell[0])return F.tell1;
  if(e<K.tell[0]+K.tell[1]){const g=e-K.tell[0];return g<0.3?F.tell2:Math.floor(g*14)%2?F.tell3:F.tell4} // grips, then shudders faster than a walk
  let t=K.tell[0]+K.tell[1];for(let i=0;i<3;i++){t+=K.rip[i];if(e<t)return F['rip'+(i+1)]}
  const tIn=khAllIn(m);
  if(m.kh.end===2||e<tIn){const P=MOB_POSE_IMG.boss1,pf=poseFrame(m); // headless: his own swings, the head carried at his side
    if(pf===P.wind)return F.hwind;if(pf===P.smear)return F.hsmear;if(pf===P.hit)return F.hhit;if(pf===P.rec)return F.hrec;m.pfL=0;
    const mv=m.state!=='idle'&&!(m.near>0)&&!(m.root>0);if(mv&&Math.floor(m.walk*4)%2)return F.carrystep;
    return Math.floor(time*6)%3?F.carry:F.carry2}
  const o=e-tIn;if(o<K.on[0])return F.on1;if(o<K.on[0]+K.on[1])return F.on2;if(o<K.on[0]+K.on[1]+K.on[2])return F.on3;
  m.kh=null;m.khDone=1;return null}
// Bats and the glows. lit 0: the bats' bodies and shadows (before the lighting, so they sit in the room's dark); lit 1:
// their eyes, the violet light leaking from his ribs during the tell and from his open neck, over the dark.
function kingHeadDraw(lit){
  for(let j=0;j<mobs.length;j++){const m=mobs[j];if(!m.kh||m.dead)continue;const e=time-m.kh.t0,T=khT(),I=khImgs(),B=KING_FX.bat,N=khNeck(m);
    if(lit){const K=KING_FX.king.t;
      if(e<T.rip){const p=e/T.rip;lx.globalAlpha=(0.08+0.22*p)*(0.7+0.3*Math.sin(e*18));lx.fillStyle='#9a6aff';lx.fillRect(Math.round(m.x)-6,Math.round(m.y)-15,11,9);lx.globalAlpha=1} // the ribs light up, brighter as the rip nears
      else if(e<khAllIn(m)||m.kh.end===2){lx.globalAlpha=0.25+0.15*Math.sin(e*9);lx.fillStyle='#b48cff';lx.fillRect(N.x-1,N.y-1,3,3);lx.globalAlpha=1; // the open neck glows
        if(Math.random()<0.25)parts.push({x:N.x+fr(-1,1),y:N.y-1,vx:fr(-3,3),vy:-12,t:0,life:0.45,col:Math.random()<0.5?'#9a6aff':'#5a3f8a'})}}
    m.kh.bats.forEach(b=>{const p=khBat(m,b,e);
      if(!p){if(e>T.born&&!b.in&&e>=T.ret+b.i*0.07+0.45){b.in=1;if(!lit)fxBits(N.x,N.y,['#9a6aff','#2a2034','#b48cff'],4,10,2,0.5)}return} // a puff as each one goes back in
      const n=B.cycle[Math.floor((time+b.fl)/B.t)%B.cycle.length],im=I.bat[m.type==='boss1'?'swarm':'crypt'][n],x=Math.round(p.x)-(im.w>>1),y=Math.round(p.y)-KH_LIFT-im.h;
      if(lit){lx.fillStyle=B.eyes.swarm;I.eyes[n].forEach(([ex,ey])=>lx.fillRect(x+ex,y+ey,1,1));return}
      if(!p.s&&!p.back){lx.globalAlpha=0.4;lx.fillStyle='#000';lx.fillRect(Math.round(p.x)-2,Math.round(p.y),5,1);lx.globalAlpha=1} // its shadow on the floor (not while it bursts out of him or dives back in)
      lx.drawImage(im.c,x,y)})}}
