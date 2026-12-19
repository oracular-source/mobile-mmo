// Speed report (FPS2, owner, Dec 16: "a system that reports these things back to you, like copy helpful context"). Remembers how fast the
// game ran and what was going on, and copies it as text: click the FPS number (with a mouse) or Settings → Copy FPS report.
'use strict';
// Always on, and cheap: a few clock reads a frame, one small line a second, the last PERF_KEEP seconds. Nothing is saved or sent.
const PERF_KEEP=300,PERF_PARTS=['game','build','net','ground','movers','light','text','panels'],perfLog=[]; // ground to text: the parts of drawing
// FPS7 (owner's phone, Dec 18: 'light' is 10-13 ms a frame in fights, ~1 calm): the light part split into its pieces, so one
// report says which piece costs the time on the phone itself (the test computer has no real graphics chip to measure).
const PERF_LIGHT=['effects','darkness','glow','layers','flames','lit fx','cast glow+aura','rest'];
const perfNow={t0:0,n:0,max:0,p:new Float64Array(8),l:new Float64Array(8)};let perfSubClk=0;
function perfSub(i){const t=performance.now();if(i>=0)perfNow.l[i]+=t-perfSubClk;perfSubClk=t}
let perfClk=0,perfAt=0,perfPX=0,perfPY=0;
const perfAdd=i=>{const t=performance.now();perfNow.p[i]+=t-perfClk;perfClk=t}; // the time since the last mark goes to part i
function perfPart(k){if(k===0){perfClk=performance.now();perfAt=3}else{perfAdd(perfAt);perfAt=3+k}} // marks inside renderFrame (js/render.js)
const perfFight=()=>mobs.filter(m=>!m.dead&&m.state!=='idle'&&m.state!=='return'&&Math.hypot(m.x-player.x,m.y-player.y)<220).length;
// Once a frame, from the loop (js/main.js), with the real time between frames. Every second it writes one line.
function perfFrame(ts,gap){if(!running||document.hidden||gap>1000){perfNow.n=0;perfNow.t0=ts;perfNow.max=0;perfNow.p.fill(0);perfNow.l.fill(0);return}
  const N=perfNow;N.n++;if(gap>N.max)N.max=gap;if(ts-N.t0<1000)return;
  const dx=player.x-perfPX,dy=player.y-perfPY,a=Math.abs(dx),b=Math.abs(dy);perfPX=player.x;perfPY=player.y;
  perfLog.push({at:Date.now(),fps:Math.round(N.n*1000/(ts-N.t0)),max:Math.round(N.max),p:Array.from(N.p,v=>+(v/N.n).toFixed(2)),l:Array.from(N.l,v=>+(v/N.n).toFixed(2)),
    area:(curArea()||{}).id||zoneId,foes:perfFight(),near:mobs.length,tgt:player.target&&!player.target.dead?1:0,
    go:a+b<4?'still':Math.min(a,b)>Math.max(a,b)*0.5?'diagonal':'straight',ride:riding()?1:0,squares:runsOn.reduce((s,r)=>s+r[2]*r[3],0)/((VW+2)*(VH+2)),fx:parts.length+floats.length+fxo.length,poof:horsePuffs.length,zm:S,res:settings.res||'full',fing:Object.keys(fingers).length});
  if(perfLog.length>PERF_KEEP)perfLog.shift();N.n=0;N.t0=ts;N.max=0;N.p.fill(0);N.l.fill(0)}
function perfText(){const o=['Ashfen Hollow FPS report',((document.querySelector('#intro .hint')||{}).textContent||'').trim(),'When: '+new Date(),
    'Browser: '+navigator.userAgent,'Graphics: '+(cardInfo()||'none reported')+(noCard?' (drawing the way for no graphics card)':' (drawing the way for a graphics card)')+(softCanvas?', spare canvases on the processor':''),
    'Screen: '+innerWidth+'x'+innerHeight+' @'+devicePixelRatio+', canvas '+cv.width+'x'+cv.height+', zoom '+S+', '+(navigator.hardwareConcurrency||'?')+' cores',
    'Playing: '+C.name+' Lv '+player.lvl+', '+(net.state==='on'?'in a group':'solo'),'Best second: '+Math.max(0,...perfLog.map(l=>l.fps))+' fps',''];
  // By situation: where, calm or how big a fight, standing or which way you walk. ms = milliseconds a frame.
  const G=new Map();perfLog.forEach(l=>{const k=(l.res||'full')+' zoom '+l.zm+' | '+l.area+' | '+(l.foes?l.foes<4?'fight 1-3':l.foes<8?'fight 4-7':'fight 8+':'calm')+' | '+l.go+(l.ride?' riding':'');let g=G.get(k);if(!g)G.set(k,g=[]);g.push(l)});
  const av=(L,f)=>L.reduce((s,l)=>s+f(l),0)/L.length,row=L=>Math.round(av(L,l=>l.fps))+' fps, slowest second '+Math.min(...L.map(l=>l.fps))+', longest frame '+Math.max(...L.map(l=>l.max))+' ms, ms a frame: '+
    PERF_PARTS.map((n,i)=>n+' '+av(L,l=>l.p[i]).toFixed(1)).join(', ')+', squares '+Math.round(av(L,l=>l.squares)*100)+'%'+
    (L[0].l?'\n    light split: '+PERF_LIGHT.map((n,i)=>n+' '+av(L,l=>l.l?l.l[i]:0).toFixed(1)).join(', '):'');
  o.push('By situation (detail zoom | area | fight | walking):');[...G].sort((a,b)=>av(a[1],l=>l.fps)-av(b[1],l=>l.fps)).forEach(([k,L])=>o.push(k+' ('+L.length+' s): '+row(L)));
  o.push('','Last 40 seconds (fps, longest frame ms, fighting you, target, walking, effects, detail, zoom, fingers on the screen):');
  perfLog.slice(-40).forEach(l=>o.push(new Date(l.at).toTimeString().slice(0,8)+' '+l.area+' '+l.fps+' '+l.max+' '+l.foes+' '+(l.tgt?'target':'-')+' '+l.go+(l.ride?' riding':'')+(l.poof?' poof':'')+' '+l.fx+' '+(l.res||'full')+' z'+l.zm+' f'+(l.fing||0)));
  return o.join('\n')}
const perfCopy=()=>copyReport(perfText(),'FPS report');
