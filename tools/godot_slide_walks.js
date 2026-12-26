// Walks into walls for godot/game/tests/slide_test.gd: the web game's own moveToward (js/fx.js, lifted out whole, not copied) is
// pushed against the real walls of a few areas, and where it ends up is written down. The Godot rules must end on the same pixel.
//   node tools/godot_slide_walks.js      -> godot/game/tests/slide_walks.json     (after a change to moveToward or the maps)
'use strict';
const fs=require('fs'),path=require('path'),ROOT=path.join(__dirname,'..');
const src=fs.readFileSync(path.join(ROOT,'js/fx.js'),'utf8'),take=(a,b)=>src.slice(src.indexOf(a),src.indexOf(b,src.indexOf(a)));
const code=take('function wadeDepth','function moveToward')+take('function moveToward','// Multiplayer (PT1.4');
const T=16,out={};
for(const id of ['rat_tunnel','crypt','graveyard']){
  const D=JSON.parse(fs.readFileSync(path.join(ROOT,'godot/game/areas/generated',id,'area.json'))),[w,h]=D.size_tiles,W=w*T,H=h*T,C=D.collision,solid=new Uint8Array(W*H);
  C.fine.rle.forEach((r,y)=>{let x=0,v=0;r.forEach(n=>{if(v)solid.fill(1,y*W+x,y*W+x+n);x+=n;v^=1})});
  const blocked=(x,y)=>{x=Math.floor(x);y=Math.floor(y);return x<0||y<0||x>=W||y>=H||solid[y*W+x]===1},c=C.coarse.cell_px,
    wetAt=(x,y)=>{x=Math.floor(x);y=Math.floor(y);return x>=0&&y>=0&&x<W&&y<H&&C.wet.rows[Math.floor(y/c)][Math.floor(x/c)]==='1'};
  const slowArea={w,h,slow:[...D.slow.join('')].map(Number),rows:D.tiles};
  const moveToward=new Function('T','WW','WH','blocked','wetAt','slowArea','WADE','finale','FINALE','player','wornTrick',code+';return moveToward')
    (T,W,H,blocked,wetAt,slowArea,0.6,{on:false},{},null,()=>null);
  let s=7;const rnd=()=>(s=(s*1103515245+12345)%2147483648)/2147483648,walks=[];
  while(walks.length<150){const x=Math.floor(rnd()*W)+0.5,y=Math.floor(rnd()*H)+0.5;if(blocked(x,y)||blocked(x-3,y)||blocked(x+3,y)||wetAt(x,y))continue;
    const a=Math.floor(rnd()*16)*Math.PI/8,e={x,y,def:{},walk:0},dx=Math.cos(a),dy=Math.sin(a);let caught=0; // caught: ticks he stood dead still against something
    for(let i=0;i<60;i++){const ox=e.x,oy=e.y;moveToward(e,e.x+dx*20,e.y+dy*20,62,1/30);if(Math.hypot(e.x-ox,e.y-oy)<0.2)caught++}
    if(Math.hypot(e.x-x-dx*124,e.y-y-dy*124)<1)continue; // met nothing
    walks.push([x,y,dx,dy,e.x,e.y,caught])}
  out[id]=walks}
fs.writeFileSync(path.join(ROOT,'godot/game/tests/slide_walks.json'),'{'+Object.entries(out).map(([k,v])=>JSON.stringify(k)+':[\n'+v.map(x=>JSON.stringify(x)).join(',\n')+']').join(',\n')+'}\n');
console.log(Object.entries(out).map(([k,v])=>k+': '+v.length+' walks into something, '+v.reduce((a,q)=>a+q[6],0)+' ticks stuck').join('\n'));
