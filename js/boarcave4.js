// BOAR4 (Art 2, Dec 26; for Godot only, ?boar4=1): the boar cave beside the mudslide road and the rat tunnel's new floor (ROAD2, TUN4). It still had
// the old blotchy floor, a thin brown rim for walls, and black lines round its boulders. Same tiles, props, places, light and collision.
//   floor: the tunnel's earths and folds. Folds on the way in (it slopes down from daylight), where boars wallow round the straw, and
//          rooted up along the walls; between them earth trodden smooth, with split hoof prints going both ways.
//   walls: the rat tunnel's broken earth faces (tun2Walls). Boulders, pillars and the mouth in Wolfwood: outlined in their own dark.
'use strict';
const BOAR4=typeof location!=='undefined'&&/[?&]boar4=1\b/.test(location.search);
const boar4On=A=>BOAR4&&!!A&&A.id==='boar_cave';
const BOAR4_RUNS=[[[9,14.5],[8.9,10],[8.2,7.6],[7.9,5],[8.3,4]],[[8.9,10],[7,9.4],[4.8,8.6]],[[8.9,10],[11,8.4],[13.2,8.2]],[[8,5.6],[5,5.8],[3.6,7.4]],[[8.3,4.4],[11,3.8],[13,5]]]; // where they walk (tiles)
const BOAR4_ROOT=[[8.8,3.2,44],[4.4,8.4,28],[13.4,8.2,26],[2.9,6.6,24],[14.8,5,22],[10.8,10,20],[5.4,3.7,22]]; // wallowed and rooted up: x, y (tiles), size
function boar4Px(A,types,at,d32,W,H){
  const P=tun2Pack,base=['#2b221a','#32271d','#392d21','#403426'].map(P),worn=['#3d3024','#443628','#4a3b2c'].map(P);
  const big=noiseGrid(W+64,H+64,37,1501),mid=noiseGrid(W+64,H+64,13,1502),sml=noiseGrid(W+64,H+64,4.5,1503),bend=noiseGrid(W+64,H+64,22,1504);
  const wall=new Uint8Array(W*H);for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(!AREA_TILES[A.rows[y>>4][x>>4]].walk)wall[y*W+x]=1;
  const dE=g2Dist(wall,W,H,40),dR=new Float32Array(W*H).fill(99),steps=[];
  for(const L of BOAR4_RUNS){let far=0;for(let s=0;s+1<L.length;s++){const [ax,ay]=L[s],[bx,by]=L[s+1],len=Math.hypot(bx-ax,by-ay)*T,n=Math.ceil(len/3);
    for(let i=0;i<=n;i++){const cx=(ax+(bx-ax)*i/n)*T+(mid(i*3+ax*9|0,s*20+20)-0.5)*8,cy=(ay+(by-ay)*i/n)*T;far+=3;if(i%4===2)steps.push([cx,cy,Math.atan2(by-ay,bx-ax),steps.length]);
      for(let y=Math.max(0,cy-20|0);y<Math.min(H,cy+20);y++)for(let x=Math.max(0,cx-20|0);x<Math.min(W,cx+20);x++){const d=Math.hypot(x-cx,(y-cy)*1.15),k=y*W+x;if(d<dR[k])dR[k]=d}}}}
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x;if(wall[i]&&!(dE[Math.min(W*H-1,i+W*14)]>0||dE[Math.max(0,i-W*14)]>0||dE[Math.min(W*H-1,i+14)]>0||dE[Math.max(0,i-14)]>0))continue;
    const m=mid(x,y),s=sml(x,y),v=big(x,y)*0.55+m*0.45+(s-0.5)*0.24,e=dE[i];let c=base[v<0.38?0:v<0.5?1:v<0.63?2:3];
    const r=dR[i]+(m-0.5)*13+(s-0.5)*7,run=r<9&&e>1;if(run)c=worn[r<3.5&&s>0.45?2:r<6&&s>0.25?1:0];
    // the folds: how strongly the earth is slumped here
    let w=mid(x+20,y*1.3+9)*0.42+big(x+33,y+21)*0.3+(e<8?0.16:0)-(run?0.2:0);
    for(const [px,py,pr] of BOAR4_ROOT){const d=Math.hypot(x-px*T,(y-py*T)*1.4)/pr;if(d<1.3)w=Math.max(w,0.86-0.42*d+(m-0.5)*0.3)}
    if(y>10.6*T)w=Math.max(w,0.5+(y-10.6*T)/T*0.09+(m-0.5)*0.35);            // the slope down from the light
    let k=1+(ah(x>>1,y>>1,1507)-0.5)*0.14;w+=(s-0.5)*0.16;
    if(w>0.5){const q=(y+(bend(x,y*0.32|0)-0.5)*40+(mid(x+17,y>>1)-0.5)*12+(s-0.5)*5)/7,f=q-Math.floor(q);
      if(ah(Math.floor(q),(x+Math.floor(q)*5)/9|0,1508)>0.28){const z=Math.min(1,(w-0.5)*6);k*=f<0.24?1+0.32*z:f>0.8?1-0.34*z:1}}
    c=tun2Shade(c,k);if(e<3+m*7)c=tun2Shade(c,e<1.5+m*3?0.72:0.86);
    d32[i]=c}
  // split hooves: two short marks side by side, the far edge lit; left and right of the path in turn, some coming, some going
  const put=(x,y,k)=>{x|=0;y|=0;if(x>1&&y>1&&x<W-1&&y<H-1&&!wall[y*W+x])d32[y*W+x]=tun2Shade(d32[y*W+x],k)};
  steps.forEach(([cx,cy,a,n])=>{if(ah(n,3,1510)<0.22)return;const o=(n%2?1:-1)*(2.5+ah(n,5,1511)*2),x=Math.round(cx-Math.sin(a)*o),y=Math.round(cy+Math.cos(a)*o),flat=Math.abs(Math.cos(a))>0.75;
    if(flat)for(const j of [0,2]){put(x,y+j,0.52);put(x+1,y+j,0.52);put(x+2,y+j,0.66);put(x+3,y+j,1.18)}
    else for(const j of [0,2]){put(x+j,y,0.52);put(x+j,y+1,0.52);put(x+j,y+2,0.66);put(x+j,y+3,1.18)}});
  // clods thrown up, little pebbles by the walls: lit top, dark underside
  const dot=(x,y,h)=>{if(x>0&&y>0&&x<W&&y<H&&!wall[y*W+x])d32[y*W+x]=P(h)};
  for(let gy=0;gy<H/12;gy++)for(let gx=0;gx<W/12;gx++){const q=ah(gx,gy,1512),x=gx*12+Math.floor(ah(gx,gy,1513)*12),y=gy*12+Math.floor(ah(gx,gy,1514)*12);if(x>=W||y>=H-2)continue;const e=dE[y*W+x];
    if(e<2||q>(e<13?0.4:dR[y*W+x]<9?0.05:0.18))continue;const st=ah(gx,gy,1515)<0.35;for(let k=0,n=1+Math.floor(ah(gx,gy,1516)*3);k<n;k++){const X=x+Math.floor((ah(gx+k,gy,1517)-0.5)*11),Y=y+Math.floor((ah(gx,gy+k,1518)-0.5)*7);
      dot(X,Y,st?'#5d5549':'#54442f');dot(X+1,Y,st?'#494239':'#3d3023');dot(X,Y+1,'#19130d');dot(X+1,Y+1,'#19130d')}}
}
// Black outlines to each thing's own dark (owner, Dec 23: "get rid of all of the black").
if(BOAR4){const own=(P,m)=>{P.pal=P.pal.map(c=>m[c]||c)};
  for(const k in BOARCAVE_PROPS)if(k.startsWith('boulder'))own(BOARCAVE_PROPS[k],{'#0b0a0f':'#25251f'});
    else if(k.startsWith('pillar'))own(BOARCAVE_PROPS[k],{'#0b0a0f':'#25251f','#0e0b09':'#1c140e','#0c0a0c':'#1c140e','#0b0a0d':'#1c140e','#0b0a0e':'#1c140e','#0c0a0b':'#1c140e'});
  own(BOARCAVE_MOUTH.rock,{'#0b0a0f':'#20211a'})}
