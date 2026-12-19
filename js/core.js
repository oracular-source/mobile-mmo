// Shared basics: the screen canvas, tile size and current zone size. Loaded first.
'use strict';
const $=id=>document.getElementById(id);
// FPS4 (owner, Dec 18: low fps on his phone): every frame covers the whole screen canvas, so it's marked solid (alpha:false) and the
// phone doesn't have to blend it with the page behind it. Before the first frame it shows black (the page is #050507).
const cv=$('c'),cx=cv.getContext('2d',{alpha:false});
// lx: where the world is drawn. While a frame is painted it points at a small canvas, one pixel per game pixel, which then goes
// onto the screen enlarged in one step (render.js worldIn / worldOut, OPT1). The rest of the time it's the screen itself.
let lx=cx; // let, not const: FL1 (render.js) points it at a spare canvas for a moment to catch who stands in front of a flame
// Owner's Windows Firefox (Nov 29, graphics check page): off-screen canvases 256 px and up lose everything drawn on them with
// fillRect/drawImage (they read back 0,0,0,0), only putImageData survives; WebGL is unavailable there too. That's Firefox
// moving big canvases onto a graphics card path that fails silently, and it painted the ground, lights and minimap black.
// Test once; if a 256 px fill doesn't stick, every canvas made from here on asks for willReadFrequently, which keeps it on the
// plain (CPU) path. The screen canvas above is already made and stays as it was. Chrome, Edge and phones pass and change nothing.
let softCanvas=false;
try{const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');
  g.fillStyle='#3a7f1c';g.fillRect(0,0,256,256);if(g.getImageData(128,128,1,1).data[3]===0)softCanvas=true}catch(e){}
if(softCanvas){const gc=HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext=function(t,o){if(t==='2d'&&this!==cv)o=Object.assign({willReadFrequently:true},o);return gc.call(this,t,o)}}
// Can this browser read canvas pixels back? Firefox with fingerprinting protection (resistFingerprinting, or a canvas-blocking
// add-on) hands back blank or scrambled pixels from getImageData, which painted the ground black (owner, Nov 29). So nothing
// that matters may depend on reading pixels back; where something still reads them, it checks this first and has a fallback.
let _readsPx=null;
function readsPixels(){if(_readsPx!==null)return _readsPx;
  try{const c=document.createElement('canvas');c.width=c.height=4;const g=c.getContext('2d');
    g.fillStyle='#3a7f1c';g.fillRect(0,0,4,4);g.fillStyle='#c81e64';g.fillRect(1,2,2,1);
    const d=g.getImageData(0,0,4,4).data;let ok=true;
    for(let i=0;i<16;i++){const x=i%4,y=i>>2,pink=y===2&&x>=1&&x<=2,e=pink?[200,30,100,255]:[58,127,28,255];for(let k=0;k<4;k++)if(d[i*4+k]!==e[k])ok=false}
    _readsPx=ok}catch(e){_readsPx=false}
  return _readsPx}
// Lay pixels written into a fresh (see-through) ImageData over a canvas: the pixels written are opaque and replace what's
// there exactly, the rest stays as it was. Same result as getImageData + edit + putImageData, without reading anything back.
// NEW1 (owner, Dec 18): the same in strips of 64 rows, a step each (the area builders run it in slices).
function* putOverGen(g,img){const W=img.width,H=img.height,t=document.createElement('canvas');t.width=W;t.height=H;const q=t.getContext('2d');
  for(let y=0;y<H;y+=64){const h=Math.min(64,H-y);putPx(q,new ImageData(img.data.slice(y*W*4,(y+h)*W*4),W,h),0,y);yield}
  g.drawImage(t,0,0)}
function putOver(g,img){const t=document.createElement('canvas');t.width=img.width;t.height=img.height;
  putPx(t.getContext('2d'),img);g.drawImage(t,0,0)}
// Does putImageData really write pixels? In the owner's Windows Firefox it silently writes nothing (some canvas-blocking
// add-on or setting; Edge and Chrome are fine), so the ground, the light map and the minimap came out black (Nov 29).
// Write a known pattern and read it back; if it isn't there, or reads can't be trusted, putPx paints with fillRect instead.
let _putsPx=null;
function putsPixels(){if(_putsPx!==null)return _putsPx;
  _putsPx=false;if(!readsPixels())return false;
  try{const c=document.createElement('canvas');c.width=c.height=4;const g=c.getContext('2d'),img=g.createImageData(4,4);
    for(let i=0;i<16;i++)img.data.set(i===6?[200,30,100,255]:[58,127,28,255],i*4);
    g.putImageData(img,0,0);const d=g.getImageData(0,0,4,4).data;let ok=true;
    for(let i=0;i<64;i++)if(d[i]!==img.data[i])ok=false;
    _putsPx=ok}catch(e){}
  return _putsPx}
// putImageData that always shows up. Fallback: one fillRect per run of same-coloured pixels in a row (see-through ones
// skipped), so a 1120x768 ground costs a few hundred thousand rects once per area, not per frame. Only drawn on a fresh,
// see-through canvas (every caller does), so skipping clear pixels gives the same picture.
const _pxCol=new Map();
function putPx(g,img,x0,y0){x0=x0||0;y0=y0||0;
  if(putsPixels()){g.putImageData(img,x0,y0);return}
  const w=img.width,h=img.height,u=new Uint32Array(img.data.buffer,img.data.byteOffset,w*h),d=img.data;
  let last=-1;
  for(let y=0;y<h;y++){let x=0,r=y*w;
    while(x<w){const v=u[r+x];if(d[(r+x)*4+3]===0){x++;continue}
      let e=x+1;while(e<w&&u[r+e]===v)e++;
      if(v!==last){let s=_pxCol.get(v);if(!s){const i=(r+x)*4;s='rgba('+d[i]+','+d[i+1]+','+d[i+2]+','+(d[i+3]/255)+')';if(_pxCol.size<65536)_pxCol.set(v,s)}g.fillStyle=s;last=v}
      g.fillRect(x0+x,y0+y,e-x,1);x=e}}}
const T=16;let MW=40,MH=30,WW=MW*T,WH=MH*T,zoneId='over';
