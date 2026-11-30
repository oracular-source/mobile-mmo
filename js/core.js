// Shared basics: the screen canvas, tile size and current zone size. Loaded first.
'use strict';
const $=id=>document.getElementById(id);
const cv=$('c'),cx=cv.getContext('2d');
// The world draws straight onto the screen canvas, scaled up by whole steps (v0.45). It used to draw on a small
// low-res canvas that was then blown up, which made the camera move in whole game pixels: diagonal walking stair-stepped.
const lx=cx;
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
function putOver(g,img){const t=document.createElement('canvas');t.width=img.width;t.height=img.height;
  t.getContext('2d').putImageData(img,0,0);g.drawImage(t,0,0)}
const T=16;let MW=40,MH=30,WW=MW*T,WH=MH*T,zoneId='over';
