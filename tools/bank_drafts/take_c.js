  if(k==='bank'){
    // Take C (TB1): a counting house with a vault tower. Two-storey stone front, heavy rusticated ground floor, a square tower over
    // the door with a gold-domed cupola and coin weathervane, a round vault door in a deep arch up two steps, barred windows,
    // a gold coin sign on an iron bracket, slate wings either side. Tops out ~92 px above B (under the ~100 px gatehouse).
    const disc=(cx,cy,r,c)=>{for(let dy=-r;dy<=r;dy++){const w=Math.floor(Math.sqrt(r*r-dy*dy)+0.35);R(cx-w,cy+dy,2*w+1,1,c)}};
    const cx=X+W/2,wt=B-34,gy=B-17,tt=B-68,tx=cx-14,tw=29;
    const GOLD='#c9a227',GOLDHI='#e8c850',GOLDDK='#8a6a10';
    const rust=(x0,x1,y0,y1,s)=>{for(let y=y0,r=0;y<y1;y+=5,r++)for(let x=x0-(r%2?5:0);x<x1;x+=10){const a=Math.max(x,x0),b=Math.min(x+9,x1);if(b<=a)continue;const h=Math.min(4,y1-y);
      R(a,y,b-a,h,ah(x,y,s)<0.5?'#8a8692':'#7e7a88');R(a,y,b-a,1,'#aeaab8');R(a,y+h-1,b-a,1,'#5a5664');R(b-1,y,1,h,'#64606e')}}; // big bevelled blocks
    const ashlar=(x0,x1,y0,y1,s,lt)=>{R(x0,y0,x1-x0,y1-y0,'#4e4a58');for(let y=y0,r=0;y<y1;y+=3,r++)for(let x=x0-(r%2?3:0);x<x1;x+=6){const a=Math.max(x,x0),b=Math.min(x+5,x1);if(b<=a)continue;
      R(a,y,b-a,Math.min(2,y1-y),ah(x,y,s)<0.5?(lt?'#a6a2b0':'#9692a0'):(lt?'#9a96a6':'#8a8694'))}};
    const win=(x,y,w,h)=>{R(x-1,y-1,w+2,h+2,AP.out);R(x,y,w,h,'#d89040');R(x,y,w,1,'#ffd890');for(let i=x+1;i<x+w;i+=2)R(i,y,1,h,AP.iron);R(x-1,y+h+1,w+2,1,'#b8b4c2')}; // lit, barred, sill
    shadow(X-1,B-2,W+4,4);
    // slate wings (one roof run; the tower covers the middle), gilded finials at the ends
    townRoof(R,X-2,X+W+2,Y-4,wt-3,'#3e4a5e','#5a6a82','#2e3848');
    [X-1,X+W].forEach(fx=>{R(fx-1,Y-10,3,5,AP.out);R(fx,Y-9,1,3,GOLDHI)});R(X-2,Y-6,W+4,1,GOLDDK);
    // front wall: ashlar upper storey, string course, rusticated ground floor on a dark plinth
    R(X,wt-1,W,B-wt+1,AP.out);ashlar(X+1,X+W-1,wt,gy-2,95,false);
    R(X,gy-2,W,2,'#b8b4c2');R(X,gy-1,W,1,'#6a6676');rust(X+1,X+W-1,gy,B-3,96);R(X+1,B-3,W-2,2,'#4a4652');R(X+1,B-3,W-2,1,'#5e5a68');
    R(X-2,wt-4,W+4,4,AP.out);R(X-1,wt-3,W+2,2,'#a8a4b2');R(X-1,wt-3,W+2,1,'#cac6d4');R(X-1,wt-1,W+2,1,GOLDDK); // cornice with a gilt edge
    // barred windows: two up, one down on each wing (the right ground window sits past the sign)
    [X+5,X+16,X+W-22,X+W-11].forEach(x=>win(x,wt+5,6,8));win(X+6,gy+5,7,6);win(X+W-12,gy+5,7,6);
    // the tower: rusticated base, ashlar above, quoins on both corners, a gold coin medallion near the top
    R(tx-1,tt-1,tw+2,B-tt+1,AP.out);ashlar(tx,tx+tw,tt,gy-2,97,true);R(tx,gy-2,tw,2,'#c8c4d2');R(tx,gy-1,tw,1,'#6a6676');rust(tx,tx+tw,gy,B-3,98);
    for(let y=tt+1,i=0;y<gy-3;y+=4,i++){const w=i%2?3:5;R(tx,y,w,3,'#bcb8c6');R(tx,y,1,3,'#d4d0de');R(tx+tw-w,y,w,3,'#8e8a9a');R(tx,y+3,w,1,'#4e4a58');R(tx+tw-w,y+3,w,1,'#4e4a58')}
    R(tx-1,B-3,tw+2,2,AP.out);R(tx,B-3,tw,1,'#5e5a68');
    disc(cx,tt+10,6,AP.out);disc(cx,tt+10,5,GOLDDK);disc(cx-1,tt+9,4,GOLD);R(cx-2,tt+7,2,1,GOLDHI);R(cx-3,tt+8,1,2,GOLDHI);R(cx,tt+8,1,5,GOLDDK);R(cx-1,tt+8,3,1,GOLDDK);R(cx-1,tt+12,3,1,GOLDDK); // stamped coin
    win(cx-3,tt+21,7,8); // tower window, over the roof line
    // tower top: cornice with a gilt band, lead flat seen from above, then the cupola
    R(tx-3,tt-4,tw+6,5,AP.out);R(tx-2,tt-3,tw+4,2,'#bcb8c6');R(tx-2,tt-3,tw+4,1,'#dcd8e6');R(tx-2,tt-1,tw+4,1,GOLD);
    R(tx-1,tt-7,tw+2,4,AP.out);R(tx,tt-6,tw,3,'#4a5468');R(tx,tt-6,tw,1,'#5e6a80');
    const cy=tt-6;R(cx-7,cy-9,15,10,AP.out);R(cx-6,cy-8,13,8,'#cac6d4');R(cx-6,cy-8,1,8,'#e2deec');R(cx-3,cy-7,2,6,'#16131c');R(cx+2,cy-7,2,6,'#16131c');R(cx-6,cy-1,13,1,'#8e8a9a'); // drum, two openings
    const half=(x0,y0,r,c)=>{for(let dy=-r;dy<=0;dy++){const w=Math.floor(Math.sqrt(r*r-dy*dy)+0.35);R(x0-w,y0+dy,2*w+1,1,c)}};
    half(cx,cy-9,8,AP.out);half(cx,cy-10,7,GOLDDK);half(cx-1,cy-10,6,GOLD);R(cx-4,cy-15,2,1,GOLDHI);R(cx-5,cy-14,1,2,GOLDHI);R(cx-3,cy-14,1,1,GOLDHI); // gold dome on the drum
    for(let i=-4;i<=4;i+=4)R(cx+i,cy-14+Math.abs(i)/2,1,4-Math.abs(i)/2,GOLDDK); // ribs
    R(cx-8,cy-10,17,2,AP.out);R(cx-7,cy-10,15,1,GOLDHI); // gilt ring at the dome's foot
    R(cx-1,cy-19,3,3,AP.out);R(cx,cy-18,1,1,GOLDHI);R(cx,cy-24,1,6,AP.out); // finial and rod
    R(cx-5,cy-22,11,1,AP.out);R(cx+4,cy-23,1,3,AP.out);R(cx+3,cy-24,1,5,AP.out);R(cx-5,cy-23,1,3,AP.out); // arrow
    disc(cx,cy-27,3,AP.out);disc(cx,cy-27,2,GOLD);R(cx-1,cy-28,1,1,GOLDHI);R(cx,cy-27,1,1,GOLDDK); // gold coin on the vane
    // deep arch with the round vault door, up two steps
    const ay=B-19;R(cx-11,ay-1,23,ay>0?B-ay-3:0,AP.out);disc(cx,ay,11,AP.out);disc(cx,ay,10,'#bcb8c6');R(cx-10,ay,21,B-ay-4,'#bcb8c6'); // voussoir ring
    for(let a=0;a<9;a++){const t=Math.PI*(a/8),px=Math.round(cx-Math.cos(t)*10),py=Math.round(ay-Math.sin(t)*10);R(px,py,1,1,'#6a6676')}
    R(cx-1,ay-11,3,3,GOLD);R(cx-1,ay-11,3,1,GOLDHI); // gilt keystone
    disc(cx,ay,8,'#16131c');R(cx-8,ay,17,B-ay-4,'#16131c');disc(cx,ay+1,7,'#221e2a'); // the deep, dark recess
    const vy=B-14;disc(cx,vy,7,AP.out);disc(cx,vy,6,'#6a6878');disc(cx-1,vy-1,5,'#8a8898');disc(cx,vy,4,'#4e4c5c');R(cx-5,vy-4,2,1,'#b0aec0'); // steel door, lit rim top-left
    [[0,-6],[4,-4],[6,0],[4,4],[0,6],[-4,4],[-6,0],[-4,-4]].forEach(([a,b])=>R(cx+a,vy+b,1,1,'#e2deec')); // bolts round the rim
    R(cx-3,vy,7,1,'#a07a24');R(cx,vy-3,1,7,'#a07a24');R(cx-2,vy-2,1,1,'#a07a24');R(cx+2,vy+2,1,1,'#a07a24');R(cx+2,vy-2,1,1,'#a07a24');R(cx-2,vy+2,1,1,'#a07a24'); // brass wheel spokes
    R(cx-1,vy-1,3,3,AP.out);R(cx,vy,1,1,GOLDHI); // hub
    R(cx-13,B-5,27,4,AP.out);R(cx-12,B-5,25,1,'#cac6d4');R(cx-12,B-4,25,1,'#8e8a9a');R(cx-15,B-3,31,3,AP.out);R(cx-14,B-3,29,1,'#bcb8c6');R(cx-14,B-2,29,1,'#7e7a88'); // two wide steps
    // gold coin sign on a wrought-iron bracket, off the tower's right corner
    const sx=tx+tw,sy=B-19;R(sx,sy-1,12,2,AP.out);R(sx+1,sy-1,10,1,AP.ironHi);R(sx+11,sy-3,2,2,AP.out);R(sx+1,sy+1,1,3,AP.out);R(sx+2,sy+1,3,1,AP.out); // arm with a curl, and its brace
    R(sx+7,sy+1,1,2,AP.out);disc(sx+7,sy+8,5,AP.out);disc(sx+7,sy+8,4,GOLDDK);disc(sx+6,sy+7,3,GOLD);R(sx+4,sy+5,2,1,GOLDHI);R(sx+3,sy+6,1,2,GOLDHI);R(sx+7,sy+5,1,6,GOLDDK);R(sx+6,sy+6,3,1,GOLDDK);R(sx+6,sy+10,3,1,GOLDDK); // gold coin sign
    return true}
