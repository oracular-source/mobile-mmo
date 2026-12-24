// BOAR2 (Art 2, Dec 23): the Boar boss's own tusk gore and his own death, from pictures (js/data/boarboss_gore8.js, drawn by
// tools/dir_boarboss_gore.py). Off unless ?boar2=1; without it he swings with the wind-up picture and dies dazed, as before
// (js/boarboss.js). Looks only: the hit lands on the same tick (m.atk), the wind-up is just drawn over its last part.
'use strict';
const BOAR2=/[?&]boar2=1/.test(location.search)&&typeof BOARGORE8!=='undefined';
// Seconds: the wind-up before the hit (dip, then the coil held to the end), then swipe, hook (the hit), follow, settle.
const BG={dip:0.18,wind:0.5,t:[0.06,0.13,0.1,0.14],lunge:[0.5,1,0.7,0.3]};
const BGIMG={};
// A set of patches over his standing picture (the same format and feet point as bbDir), decoded once.
function bgSet(key,d,q){if(BGIMG[key+d])return BGIMG[key+d];const S=BOARBOSS8.v[d],st=S.stand,n=st.length,[bx,by,bw,bh]=q.box,pal=Object.assign({},PAL,BOARBOSS8.pal,BOARGORE8.pal);
  const ox=S.box[0]-bbDir(d).box[0]; // his feet point: the middle of the stand
  return BGIMG[key+d]={box:[bx-ox,by],f:q.f.map(P=>{const g=[];for(let j=0;j<bh;j++)g.push(new Array(bw).fill('.'));
    const put=(y,x,s)=>{for(let i=0;i<s.length;i++)g[y-by][x+i-bx]=s[i]};
    st.forEach((r,i)=>put(i-(n-1),0,r));P.forEach(([y,x,s])=>put(y,x,s));return mk(g.map(r=>r.join('')),pal)})}}
// His swing has begun (js/anim.js animSwing): the same m.swT clock every monster uses, as long as his strike pictures.
function bgSwing(m){m.swDur=m.swT=BG.t.reduce((a,b)=>a+b,0)}
// The gore picture for now, or null (js/boarboss.js bcFrame).
function bgFrame(m,d,v){let i=-1,k=0;
  if(m.swT>0){let e=(m.swDur||0)-m.swT;i=2;while(i<5&&e>=BG.t[i-2]){e-=BG.t[i-2];i++}k=BG.lunge[i-2]}
  else if(m.near>0&&m.atk>0&&m.atk<BG.wind&&m.aimX!==undefined)i=m.atk>BG.wind-BG.dip?0:1;
  if(i<0)return null;const G=bgSet('g',d,BOARGORE8.gore[d]),L=(m.def.lunge||0)*k;
  return{im:G.f[i],box:G.box,dx:Math.round((m.swx||0)*L),dy:Math.round((m.swy||0)*L*0.7),nsh:-v.box[1]-2}}
// He goes down on the side he faces: forelegs, chest, rump, over onto his side, a last breath; lies on the floor, then fades.
function bgDeath(m){const V=m._b8?m._b8.d:'',d=/e/.test(V)?'e':/w/.test(V)?'w':m.dir<0?'w':'e',G=bgSet('d',d,BOARGORE8.death[d]);
  const D={t:BOARGORE8.deathMs.map(x=>x/1000),hold:1.2,fade:1,f:G.f.map(im=>({im:im,ax:-G.box[0],by:G.box[1]+im.h-1}))};
  fxo.push({k:'flip',D:D,x:m.x,y:m.y+1,dir:1,iw:bbDir(d).stand.w,sr:15,sy:m.y,fl:true,lie:'floor',t:0,life:deathLife(D),type:m.type,z:zoneId});return true}
