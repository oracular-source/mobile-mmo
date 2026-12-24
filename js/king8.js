// The Skeleton King (KING2, take A "the fallen king", live since Dec 23): every pose a picture, in 8 directions, with his head on and
// off; his head-off move, his bats and his death. Pictures: js/data/king8.js (tools/king2_export.py), bats js/data/kingbats2.js
// (tools/king2/cryptbats.py). Looks only: the rules (when the move starts, the bats as real mobs, his death) are in js/world.js.
'use strict';
const KH_LIFT=11,KH_BURST=0.35,KH_STAGGER=0.06,KH_BACK=0.45; // bats: px they fly above the floor; seconds each takes to burst out of his neck; the gap between bats; the flight home when he dies
const K8_TELL=1.32,K8_RIP=[0.12,0.2,0.14],K8_SHOW=0.74; // the rules' clock, unchanged since Nov 29 (the sim depends on it): gripping and shuddering, then the rip. K8_SHOW: how long the rip's pictures run; the last bit plays on while he's already free to act
const K8_CYCLE=['up','mid','flat','down','flat','mid'],K8_FLAP=0.06;
// The head-off move's beats (rip = the skull comes off, born = the first bat leaves his neck, out = he fights on), and how far in he is.
function khT(){return{rip:K8_TELL,born:K8_TELL+K8_RIP[0]+0.03,out:K8_TELL+K8_RIP[0]+K8_RIP[1]+K8_RIP[2]}}
function khE(m){return m.kh?m.kh.e:0}
const K8=(()=>{const D=BOSS8.boss1,ms={};Object.keys(D.ms).forEach(n=>{let t=0;ms[n]={end:D.ms[n].map(x=>(t+=x/1000)),len:t}});
  return{D:D,ms:ms,pal:Object.assign({},PAL,D.pal),im:{}}})();
// One picture, built the first time it's needed. g = how many ribs he has already torn out (0-3): the gaps stay empty.
function k8Im(d,mv,i,g){const k=d+mv+i+'g'+g;if(K8.im[k])return K8.im[k];const q=K8.D.v[d];
  let r=mv==='stand'?q.stand:b8Rows(q.stand,q[mv][i]);const G=q.gap&&(q.gap[mv==='stand'?'idle':mv]||[])[i];if(g&&G&&G[g-1])r=b8Rows(r,G[g-1]);
  return K8.im[k]={im:mk(r,K8.pal),box:q.box}}
// The same for the moves he only does facing you: his head coming off, and his two deaths.
function k8F(n,i,g){const k=n+i+'f'+g;if(K8.im[k])return K8.im[k];const q=K8.D.f[n];
  let r=i?b8Rows(q.rows,q.p[i-1]):q.rows;const G=q.gap&&q.gap[i];if(g&&G&&G[g-1])r=b8Rows(r,G[g-1]);return K8.im[k]={im:mk(r,K8.pal),box:q.box}}
const k8Off=m=>!!m.kh&&khE(m)>=khT().out; // his head is off and held up in his left hand
// Which picture he shows now (called from b8Frame). Order: tearing his head off, a cast, a swing, walking, standing.
function k8Frame(m,mmv){const g=m.ribs||0,T=khT();
  if(m.state==='idle'&&m.hp>=m.maxhp&&!m.casting)m.ribs=0; // home and healed: whole again
  if(m.kh&&(khE(m)<T.out||khE(m)<T.rip+K8_SHOW&&!mmv&&!(m.swT>0)&&!m.casting&&!(m.near>0&&m.atk<mobT('boss1')[0]))){m._b8={d:'s'};return k8F('headoff',k8HeadAt(khE(m),T),g)}
  const h=k8Off(m)?'h':'',d=b8View(m,mmv),M=K8.ms,tw=mobT('boss1');
  if(m.stun>0||m.mez>0){m._hurl=null;return h?k8Im(d,'hidle',0,g):k8Im(d,'stand',0,g)}
  if(m.casting&&m.casting.bone){const c=m.casting,t=c.t||0,L=(c.dur||2)-BONE_FLIGHT,C=M[h+'cast'];
    if(!c._rib&&t>=C.end[0]){c._rib=1;m.ribs=Math.min(3,g+1);sfxMove('bone_hit',{x:m.x,y:m.y-14},1.25);const N=k8Hand(m,d,h);fxBits(m.x,m.y-16,['#ece4cc','#c8bfa6','#b48cff'],5,14,5,0.4)} // crack: another rib out, and it stays out
    const G=m.ribs||0;
    if(t>=L){if(!c._hurl){c._hurl=1;m._hurl=time-(t-L);m._hurlH=h}}
    else{if(t<C.end[1])return k8Im(d,h+'cast',t<C.end[0]?0:1,G);
      const u=Math.floor((t-C.end[1])/(L-t<0.5?0.07:0.22))%2;return k8Im(d,h+'cast',2+u,G)}} // held overhead, shaking harder as the throw comes
  if(m._hurl!=null){const e=time-m._hurl,C=M[h+'cast'],a=C.end[4]-C.end[3],b=C.end[5]-C.end[3];if(e>=0&&e<b&&m._hurlH===h)return k8Im(d,h+'cast',e<a?4:5,g);m._hurl=null}
  const S=M[h+'slam'],I={wind:K8.D.wind,hit:K8.D.hit,aimUp:K8.D.aimUp,tip:h?K8.D.htip:K8.D.tip,v:{[d]:{slam:K8.D.ms.slam}}},
    pic=i=>{const F=k8Im(d,h+'slam',i,g);return b8Lunge(m,I,d,i,{im:F.im,box:F.box})};
  if(m.swT>0)return pic(Math.min(S.end.length-1,b8At(S,S.end[I.wind-1]+(m.swDur||0)-m.swT)));
  if(m.near>0&&m.atk>0&&m.atk<tw[0]&&m.aimX!==undefined&&!m.casting)return pic(Math.min(I.wind-1,b8At(S,tw[0]-m.atk)));
  if(mmv)return k8Im(d,h+'walk',b8At(M[h+'walk'],time%M[h+'walk'].len),g);
  return k8Im(d,h+'idle',b8At(M[h+'idle'],time%M[h+'idle'].len),g)}
// Tearing his head off, on the rules' own clock (khT): he grips it, shudders until the rip, lifts it clear, up high, down.
function k8HeadAt(e,T){if(e<0.22)return 1;if(e<T.rip)return Math.floor(e*9)%2?2:3;return e<T.rip+0.14?4:e<T.rip+0.4?5:6}
// Where his throwing hand is up over his head, and where his open neck is, on the floor plan.
function k8Hand(m,d,h){const p=(h?K8.D.hhand:K8.D.hand)[d]||[0,-34];return{x:m.x+p[0],y:m.y+p[1]}}
function k8Neck(m){const d=m.kh&&khE(m)<khT().out?'s':(m._b8&&m._b8.d)||'s',p=K8.D.neck[d]||[0,-25];return{x:Math.round(m.x)+p[0],y:Math.round(m.y)+p[1]}}
// The rib he tears out: the very bar that's missing from his chest (its own pixels, tools/king2/moves.py rib_pixels), turned to
// any angle on whole pixels with his black outline round it.
const K8_RIB=['#c8bfa6','#ece4cc','#ece4cc','#c8bfa6','#c8bfa6','#8c8272'];
function k8Rib(x,y,ang,a,n){const c=Math.cos(ang),s=Math.sin(ang),N=n||K8_RIB.length,P=[];lx.globalAlpha=a==null?1:a;
  for(let i=0;i<N;i++){const u=i-(N-1)/2,b=0.09*(u*u-6);P.push([Math.round(x+c*u-s*b),Math.round(y+s*u+c*b),K8_RIB[i]])} // a slight bow, like a rib
  lx.fillStyle='#0b0a0f';P.forEach(p=>{lx.fillRect(p[0]-1,p[1],3,1);lx.fillRect(p[0],p[1]-1,1,3)});P.forEach(p=>{lx.fillStyle=p[2];lx.fillRect(p[0],p[1],1,1)});lx.globalAlpha=1}
// While he holds it up: grave-light gathers into the rib in his hand (the rib itself is in his pictures).
function k8CastGlow(m){const c=m.casting;if(!c._rib||c.t<K8.ms[(k8Off(m)?'h':'')+'cast'].end[1])return;const p=Math.min(1,c.t/c.dur),N=k8Hand(m,(m._b8&&m._b8.d)||'s',k8Off(m)?'h':'');boneGlow(N.x,N.y,4+p*4,0.1+p*0.14);
  if(Math.random()<(0.3+p*0.5)*fk){const a=fr(0,6.3),r=fr(8,14);parts.push({x:N.x+Math.cos(a)*r,y:N.y+Math.sin(a)*r,vx:-Math.cos(a)*r*2.5,vy:-Math.sin(a)*r*2.5,t:0,life:0.35,col:'#b48cff'})}}

/* ---------- His bats: plain crypt bats, a bit bigger (owner, Dec 23), with a dive on the bite ---------- */
const K8B=(()=>{const B=KINGBATS2,o={im:{},ey:B.eyes,ox:B.ox,oy:B.oy};Object.keys(B.f).forEach(n=>o.im[n]=mk(B.f[n],B.pal));return o})();
{const r=KINGBATS2.f.mid.slice();for(let i=0;i<KH_LIFT-3;i++)r.push('.'.repeat(r[0].length));IMG.kbat=mk(r,KINGBATS2.pal)} // the box a tap picks it by
function k8Bat(n,x,y){lx.drawImage(K8B.im[n].c,Math.round(x)-K8B.ox,Math.round(y)-K8B.oy)} // x, y = the middle of its skull
function k8BatDraw(m){if(m._t0==null)m._t0=time;const C=K8_CYCLE,an=mobAnim(m),up=Math.max(0,1-(time-m._t0)/KH_BURST)*14,bite=m.swT>0,
    n=bite?'dive':C[Math.floor((time+(m.nid||0)*0.13)/K8_FLAP)%C.length],bob=Math.round(Math.sin(time*5+(m.nid||0))),
    x=Math.round(m.x+an.dx),y=Math.round(m.y+an.dy)-KH_LIFT-4-Math.round(up)+(bite?4:bob);
  m._bx=x;m._by=y;m._bn=n;if(up<4){lx.globalAlpha=0.4;lx.fillStyle='#000';lx.fillRect(Math.round(m.x)-3,Math.round(m.y),7,1);lx.globalAlpha=1}
  k8Bat(n,x,y)}
function k8BatEyes(x,y,n){lx.fillStyle='#d8b8ff';K8B.ey.forEach(e=>lx.fillRect(x+e[0],y+e[1],1,1))}
// Over the dark (called from render.js): bat eyes, light leaking between his ribs before the rip, his open neck.
function k8Lit(){for(const m of mobs){if(m.dead)continue;if(m.def.swoop&&m._bn){k8BatEyes(m._bx,m._by,m._bn);continue}if(!m.kh)continue;const e=khE(m),T=khT();
    if(e<T.rip){const p=e/T.rip;lx.globalAlpha=(0.06+0.2*p)*(0.7+0.3*Math.sin(e*18));lx.fillStyle='#9a6aff';lx.fillRect(Math.round(m.x)-5,Math.round(m.y)-21,11,9);lx.globalAlpha=1}
    else k8NeckGlow(k8Neck(m),e)}
  fxo.forEach(f=>{if(f.k==='king8'&&f.t<f.on0&&f.kh){k8NeckGlow(k8FNeck(f),f.t);k8Home(f,(x,y,n)=>k8BatEyes(x,y,n))}})}
function k8NeckGlow(N,e){lx.globalAlpha=0.22+0.12*Math.sin(e*9);lx.fillStyle='#b48cff';lx.fillRect(N.x-1,N.y-1,3,3);lx.globalAlpha=1;
  if(Math.random()<0.25*fk)parts.push({x:N.x+fr(-1,1),y:N.y-1,vx:fr(-3,3),vy:-12,t:0,life:0.45,col:Math.random()<0.5?'#9a6aff':'#5a3f8a'})}

/* ---------- His death: bats home into his neck, then he falls apart ---------- */
// Living bats fly back in first (kept from the old death, owner: "it looks cool") while he stands holding his skull up. Then the
// approved frames: stagger, knees go, the bones and cape drop, the skull lands whole and crumbles, and last the crown falls.
// Killed before he tore his head off: the same death with his head still on (death_on).
const K8_LIE=4; // seconds the cape, bones and crown lie there
function k8DeathStart(m){const off=k8Off(m),n=off?'death':'death_on',M=K8.ms[n],back=(m.kh&&m.kh.back)||[],tb=back.length?KH_BACK+(back.length-1)*KH_STAGGER+0.1:0,f0=M.end[2]; // f0: the moment he collapses
  fxo.push({k:'king8',n:n,kh:off,g:m.ribs||0,x:m.x,y:m.y,def:m.def,back:back.map((b,i)=>({x:b.x,y:b.y,i:i,in:0})),on0:tb,tc:tb+f0,crown:tb+M.end[9],sw0:M.end[1],skid:blocked(m.x-34,m.y+5)||blocked(m.x-24,m.y+5)?16:0,t:0,life:tb+M.len-1.5+K8_LIE,z:zoneId})}
const k8FNeck=f=>({x:Math.round(f.x)+K8.D.neck.s[0],y:Math.round(f.y)+K8.D.neck.s[1]});
function k8Home(f,fn){const N=k8FNeck(f),C=K8_CYCLE;f.back.forEach(b=>{const s=f.t-b.i*KH_STAGGER,by=b.y-KH_LIFT-4,u=Math.max(0,Math.min(1,s/KH_BACK));if(u>=1)return;const k=u*u;
  fn(Math.round(b.x+(N.x-b.x)*k+Math.sin(u*Math.PI)*(b.i%2?6:-6)),Math.round(by+(N.y-by)*k-Math.sin(u*Math.PI)*8),C[Math.floor(time/K8_FLAP+b.i)%C.length])})}
function k8DeathTick(f){f.back.forEach(b=>{if(!b.in&&f.t-b.i*KH_STAGGER>=KH_BACK){b.in=1;const N=k8FNeck(f);fxBits(N.x,N.y,['#9a6aff','#2a2034','#b48cff'],4,10,2,0.5)}});
  const M=K8.ms[f.n],e=f.t-f.on0,once=(k,t,fn)=>{if(!f[k]&&e>=t){f[k]=1;fn()}};
  once('fell',M.end[2],()=>{sfxMove('king_crumble',f);fxBits(f.x,f.y-8,['#ece4cc','#c8bfa6','#8c8272'],8,24,10,0.7);fxBits(f.x,f.y,['#5e5662','#8c8272','#3d2a63'],8,18,4,0.9)});
  once('sw',f.sw0+K8.ms.dsword.end[K8.D.swordHit-1],()=>{sfxMove('king_sword',f);fxBits(f.x-26+f.skid,f.y+6,['#9298ac','#d4d8e2'],4,14,5,0.5)}); // the clank, on the picture where the sword hits the floor
  [6,7,8].forEach(i=>once('d'+i,M.end[i],()=>fxBits(f.x+18,f.y-2,['#ece4cc','#c8bfa6','#8c8272','#4e4658'],5,11,4,0.6))); // the skull going to dust
  once('cr',M.end[9],()=>{sfxMove('king_crown',f);fxBits(f.x+18,f.y,['#e4cc74','#8c8272'],3,10,4,0.4)})} // the crown hits the floor
function k8DeathDraw(f,floor){const M=K8.ms[f.n],e=f.t-f.on0,i=e<0?0:Math.min(M.end.length-1,b8At(M,e)),F=k8F(f.n,i,f.g),x=Math.round(f.x),y=Math.round(f.y+1)-1;if((i>=4)!==!!floor){k8SwordDraw(f,floor,e,x,y);return} // once the cape is down it lies with the floor, under everyone's feet
  lx.globalAlpha=f.t>f.life-0.5?Math.max(0,(f.life-f.t)/0.5):1;if(i<3)shadow(f.x,f.y,10);lx.drawImage(F.im.c,x+F.box[0],y+F.box[1]);lx.globalAlpha=1;k8SwordDraw(f,floor,e,x,y);
  if(e<0)k8Home(f,(X,Y,n)=>k8Bat(n,X,Y))}
// His sword from the moment his hand opens, on its own clock over the body's pictures (owner, Dec 24: it has to show): it stands,
// topples clear of the cape, hits, bounces. Standing or falling it's drawn with him; from the hit on it lies with the floor, over the heap.
function k8SwordDraw(f,floor,e,x,y){const S=K8.ms.dsword,u=e-f.sw0;if(u<0)return;const j=Math.min(S.end.length-1,b8At(S,u));if((j>=K8.D.swordHit)!==!!floor)return;
  const F=k8F('dsword',j,0);x+=Math.round(f.skid*Math.max(0,Math.min(1,(j-2)/3))); // a wall on his left: the point skids out instead and it lands in front of him
  lx.globalAlpha=f.t>f.life-0.5?Math.max(0,(f.life-f.t)/0.5):1;lx.drawImage(F.im.c,x+F.box[0],y+F.box[1]);lx.globalAlpha=1}
IMG.boss1=b8Portrait('boss1'); // portraits, target ring and name height go by his standing picture
