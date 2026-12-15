  if(k==='bank'){
    // Take B "Merchant guild hall" (TB1): dressed pale stone with quoins, a round-arched door with a carved keystone and
    // iron-bound double doors up two steps, tall barred windows lit warm, lanterns, burgundy coin banners, a steep
    // verdigris copper roof with gilded finials and a dormer holding the gold coin sign.
    const G='#c9a227',GH='#e8c850',GD='#8a6a10',S1='#aaa392',S2='#a09988',SM='#7a7468',SH='#cec7b4',SD='#857e70';
    const C1='#3e7a6a',C2='#5e9e88',C3='#2a5448',CS='#7cc0a8';
    const oct=(x,y,s,c)=>{const q=s>=6?2:1;R(x+q,y,s-2*q,1,c);if(q>1)R(x+1,y+1,s-2,1,c);R(x,y+q,s,s-2*q,c);if(q>1)R(x+1,y+s-2,s-2,1,c);R(x+q,y+s-1,s-2*q,1,c)};
    const coin=(x,y,s)=>{oct(x-1,y-1,s+2,AP.out);oct(x,y,s,G);R(x+1,y+2,1,s-4,GH);R(x+2,y+1,s-4,1,GH);if(s>=6)R(x+s/2-1,y+2,2,s-4,GD);else R(x+2,y+2,1,1,GD)};
    const arch=(cx,top,w,h,c)=>{const r=w/2;for(let y=0;y<h;y++){let hw=r;if(y<r){const dy=r-y-0.5;hw=Math.sqrt(Math.max(0,r*r-dy*dy))}hw=Math.round(hw);if(hw>0)R(cx-hw,top+y,hw*2,1,c)}};
    shadow(X-1,B-2,W+4,4);const wt=B-40,cx=X+42;
    // wall: ashlar in pale dressed stone, darker plinth course, shade under the cornice
    R(X,wt,W,B-wt,AP.out);R(X+1,wt+1,W-2,B-wt-2,SM);
    for(let y=wt+1,r=0;y<B-6;y+=4,r++)for(let x=X+1-(r%2?4:0);x<X+W-1;x+=8){const x0=Math.max(X+1,x),x1=Math.min(X+W-1,x+7);if(x1>x0){R(x0,y,x1-x0,3,ah(x,y,96)<0.5?S1:S2);R(x0,y,x1-x0,1,SH)}}
    R(X+1,B-6,W-2,5,SD);R(X+1,B-6,W-2,1,S1);R(X+1,wt+1,W-2,2,'rgba(0,0,0,0.35)');R(X+W-6,wt+1,5,B-wt-2,'rgba(0,0,0,0.12)');
    // quoins: long and short corner blocks, brighter
    for(let y=wt+3,i=0;y<B-6;y+=5,i++){const w=i%2?4:7;R(X+1,y,w,4,AP.out);R(X+1,y,w-1,3,'#ddd6c2');R(X+1,y+2,w-1,1,SH);R(X+W-1-w,y,w,4,AP.out);R(X+W-w,y,w-1,3,SH);R(X+W-w,y,w-1,1,'#ddd6c2')}
    // tall arched windows with iron bars, warm light behind, stone sills
    [cx-28,cx+28].forEach(wx=>{const t=wt+7,h=17;arch(wx,t-2,12,h+2,AP.out);arch(wx,t-1,10,h+1,SH);arch(wx,t,8,h,AP.out);arch(wx,t+1,6,h-1,'#ffb860');R(wx-3,t+1,6,4,'#ffe0a0');
      R(wx-2,t+1,1,h-1,AP.iron);R(wx+1,t+1,1,h-1,AP.iron);R(wx-3,t+9,6,1,AP.iron);R(wx-2,t+9,1,1,AP.ironHi);R(wx+1,t+9,1,1,AP.ironHi);
      R(wx-6,t+h,12,3,AP.out);R(wx-5,t+h,10,1,SH);R(wx-5,t+h+1,10,1,SD)});
    // banners on gilded rods, a gold coin on each, swallowtail ends; lanterns below them by the door
    [cx-18,cx+18].forEach(bx=>{R(bx-5,wt+2,11,2,AP.out);R(bx-4,wt+2,9,1,AP.ironHi);R(bx-5,wt+2,1,1,G);R(bx+5,wt+2,1,1,G);
      R(bx-4,wt+4,9,15,AP.out);R(bx-3,wt+4,7,14,'#7a1e2e');R(bx-3,wt+4,2,14,'#9a2e3e');R(bx+3,wt+4,1,14,'#561420');R(bx-3,wt+5,7,1,G);
      R(bx-1,wt+16,3,3,AP.out);R(bx,wt+15,1,4,AP.out);coin(bx-2,wt+8,5);
      const ly=B-21;R(bx-1,ly-2,3,2,AP.out);R(bx,ly-2,1,1,AP.iron);g.fillStyle='rgba(255,190,100,0.16)';g.fillRect(bx-5,ly-3,11,13);
      R(bx-2,ly-1,5,2,AP.out);R(bx-3,ly+1,7,7,AP.out);R(bx-2,ly+1,5,1,AP.ironHi);R(bx-2,ly+2,5,4,AP.iron);R(bx-1,ly+2,3,4,'#ffc860');R(bx,ly+3,1,2,'#fff0c0');R(bx-2,ly+6,5,1,AP.ironHi);R(bx-1,ly+8,3,1,AP.out)});
    // grand round-arched doorway: voussoir band, carved keystone, iron-bound double doors
    const dw=18,dt=B-31,dh=25;arch(cx,dt-4,dw+8,dh+4,AP.out);arch(cx,dt-3,dw+6,dh+3,SH);
    for(let i=0;i<7;i++){const a=Math.PI*(i+0.5)/7,r=(dw+6)/2-1;R(Math.round(cx-Math.cos(a)*r),Math.round(dt-3+(dw+6)/2-Math.sin(a)*r),1,1,SD)}
    arch(cx,dt-1,dw+2,dh+1,AP.out);arch(cx,dt,dw,dh,'#4a2e1c');
    for(let x=cx-8;x<cx+9;x+=3)R(x,dt+2,1,dh-2,'#3a2214');R(cx-1,dt,2,dh,AP.out);
    [dt+8,dt+17].forEach(y=>{R(cx-9,y,18,2,AP.iron);R(cx-9,y,18,1,AP.ironHi);for(let x=cx-7;x<cx+8;x+=4)R(x,y,1,1,AP.ironTip)});
    R(cx-4,dt+12,2,2,G);R(cx+2,dt+12,2,2,G);R(cx-4,dt+12,1,1,GH);R(cx+2,dt+12,1,1,GH);
    R(cx-3,dt-7,6,7,AP.out);R(cx-2,dt-6,4,6,SH);R(cx-2,dt-6,4,1,'#e2dccb');R(cx-1,dt-4,2,2,G);
    // two wide steps up to the door
    R(cx-14,B-7,28,4,AP.out);R(cx-13,B-6,26,2,SH);R(cx-13,B-5,26,1,SD);
    R(cx-17,B-4,34,4,AP.out);R(cx-16,B-3,32,2,SH);R(cx-16,B-2,32,1,SD);
    // steep verdigris copper roof (hipped), standing seams, gilded ridge
    const y0=Y-22,y1=wt-4;for(let y=y0-1;y<y1;y++){const t=(y-y0)/(y1-y0),ins=Math.round(12*(1-t))-2;R(X+ins-1,y,W-2*ins+2,1,AP.out);if(y<y0)continue;
      R(X+ins,y,W-2*ins,1,t<0.2?C2:t>0.8?C3:C1);R(X+ins,y,3,1,C2);for(let sx=X+ins+3;sx<X+W-ins-1;sx+=5)R(sx,y,1,1,(y-y0)%7===3?C3:C2)}
    for(let i=0;i<14;i++){const sx=X+8+Math.floor(ah(i,7,97)*(W-16)),sy=y0+3+Math.floor(ah(i,9,98)*(y1-y0-6));R(sx,sy,1,2,CS)}
    R(X+9,y0-2,W-18,1,AP.out);R(X+10,y0-1,W-20,1,G);
    // cornice: pale moulding with dentils and a gilded band
    R(X-2,wt-5,W+4,6,AP.out);R(X-1,wt-4,W+2,2,SH);R(X-1,wt-2,W+2,1,G);for(let x=X;x<X+W;x+=3)R(x,wt-1,2,1,SD);
    // dormer with the gold coin sign
    R(cx-8,Y-10,16,12,AP.out);R(cx-7,Y-9,14,11,SH);R(cx-7,Y-9,14,1,'#e2dccb');coin(cx-5,Y-7,10);
    for(let i=0;i<8;i++){R(cx-2-i,Y-18+i,4+2*i,1,AP.out);if(i>0)R(cx-1-i,Y-18+i,2+2*i,1,i<3?C2:C1)}R(cx-10,Y-11,20,1,AP.out);
    R(cx-1,Y-22,2,4,AP.out);R(cx,Y-21,1,3,G);
    // gilded finials at both ends of the ridge
    [X+10,X+W-12].forEach(fx=>{R(fx-2,y0-3,6,3,AP.out);R(fx-1,y0-2,4,1,G);R(fx-1,y0-6,4,4,AP.out);R(fx,y0-5,2,3,G);R(fx-2,y0-11,6,6,AP.out);R(fx-1,y0-10,4,4,G);R(fx-1,y0-10,2,2,GH);R(fx,y0-14,2,4,AP.out);R(fx,y0-13,1,2,GH)});
    return true}
