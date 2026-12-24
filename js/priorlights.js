// The Drowned Prior's fires (D1PASS, owner, Dec 23 21:45: "as the water fills ... we should have the lights flicker off ... I like the
// ominous feeling ... when the fight ends, the lights flicker back on"; the Bellringer's stay on). When the portcullis slams, the fires
// in his chamber sputter and die one by one, from the door behind you toward the stairs; a wisp of smoke rises from each. The two
// shafts of daylight stay, so you can always make yourself out. He's gone (or you died): they catch again the same way.
// Looks only, no rule reads this. Everyone's phone plays it from its own copy of the door (L.shut), so guests see it too.
// How: the area's light map is baked whole as always; for the dark it also needs one map without these fires and one per fire
// (light multiplies, so base x each fire = the whole). They're baked a few ms a tick once you're on the floor, and only drawn while
// any of them is less than fully lit, so the rest of the dungeon costs what it did.
const PRL={out0:0.6,outGap:0.42,in0:1.4,inGap:0.4,dur:1.1,smoke:2.6,slice:3};
const PRL_OUT=[1,0.6,0.95,0.4,0.8,0.25,0.6,0.12,0.35,0.08,0],PRL_IN=[0.2,0,0.45,0.1,0.7,0.3,0.9,0.6,1,0.85,1];
// Area build (area.js, before the light bake): number the chamber's fires, the ones by the door first.
function priorLightTag(A){const L=(A.locks||[]).find(l=>l.by==='drowned_prior');if(!L)return;const r=L.room,inR=q=>q.x>r.x0*T-8&&q.x<(r.x1+1)*T+8&&q.y>(r.y0-1)*T&&q.y<(r.y1+1)*T+4;
  const F=A.lights.filter(l=>l.w>0&&inR(l)).sort((a,b)=>b.y-a.y||a.x-b.x);if(!F.length)return;F.forEach((l,i)=>{l.pr=i});
  A.flames.forEach(f=>{if(!inR(f))return;let b=30;F.forEach(l=>{const d=Math.hypot(l.x-f.x,l.y-f.y);if(d<b){b=d;f.pr=l.pr}})});A.prl={L:L,n:F.length,k:F.map(()=>1),off:F.map(()=>-99),dark:false,t:0,shut:false,gen:null,maps:null}}
function* priorLightBake(A){const P=A.prl,m={base:{},one:[]};yield* bakeLightGen(A,l=>l.pr===undefined,m.base);for(let i=0;i<P.n;i++){m.one[i]={};yield* bakeLightGen(A,l=>l.pr===i,m.one[i])}P.maps=m}
function priorLightTick(A){const P=A.prl;if(!P)return;
  if(!P.maps){P.gen=P.gen||priorLightBake(A);const end=performance.now()+PRL.slice;do{if(P.gen.next().done)break}while(performance.now()<end||P.dark)}
  if(!!P.L.shut!==P.shut){P.shut=!!P.L.shut;P.t=time;P.dark=true;log(P.shut?'One by one, the fires gutter out.':'The fires catch again.',P.shut?'#9fb0c8':'#f0c890')}
  if(!P.dark)return;let all=true;
  for(let i=0;i<P.n;i++){const s=(time-P.t-(P.shut?PRL.out0+i*PRL.outGap:PRL.in0+i*PRL.inGap))/PRL.dur,C=P.shut?PRL_OUT:PRL_IN,was=P.k[i];
    if(s>=0)P.k[i]=s>=1?C[10]:C[Math.floor(s*11)];else if(P.shut&&!P.k[i])P.k[i]=0;
    if(P.shut&&was>0&&P.k[i]===0)P.off[i]=time;if(P.k[i]<1)all=false}
  if(all&&!P.shut&&time-P.t>PRL.in0+P.n*PRL.inGap+PRL.dur)P.dark=false}
// How lit a light or flame is, 0 to 1.
function priorLit(l){if(l.pr===undefined)return 1;const A=curArea(),P=A&&A.prl;return P?P.k[l.pr]:1}
// render.js: which light maps to lay down, each with its strength.
function priorMaps(A,key,draw){const P=A.prl;if(!P||!P.dark||!P.maps){draw(A[key],1);return}draw(P.maps.base[key],1);P.k.forEach((k,i)=>{if(k>0)draw(P.maps.one[i][key],k)})}
// A fire that's out: a thin wisp of smoke for a moment.
function priorSmoke(f){const P=curArea().prl,t=time-P.off[f.pr];if(t<0||t>PRL.smoke)return;for(let i=0;i<5;i++){const q=(t*0.9+i*0.21)%1;lx.globalAlpha=0.45*(1-q)*(1-t/PRL.smoke);lx.fillStyle='#8a909c';lx.fillRect(Math.round(f.x+Math.sin(q*5+i*2)*2),Math.round(f.y-3-q*15),1,2)}lx.globalAlpha=1}
