  if(k==='bank'){
    // Bank take A "Temple front" (TB1): a classical bank on a stepped plinth. Four pale columns hold a carved cornice and a
    // triangular pediment with a big gold coin in it; bronze double doors with gold studs in the middle bay, barred windows in
    // the outer bays, a dark slate roof running back from the pediment with a thin gold ridge and gold finials.
    shadow(X-1,B-2,W+4,4);const cx=X+W/2,sc='#c4c0cc',sh='#e2deea',sd='#8e8a9c',sk='#6a6678';
    const st=B-9,top=B-40; // stylobate (top step) and the underside of the entablature
    // dark slate roof seen from above, running back from the pediment; ridge straight up from its apex
    const rx0=X+2,rx1=X+W-2,rt=Y-27,pb=B-48,ph=19;
    R(rx0-1,rt-1,rx1-rx0+2,pb-rt+1,AP.out);
    for(let y=rt,row=0;y<pb;y+=3,row++)for(let x=rx0+(row%2?3:0),i=0;x<rx1;x+=6,i++){const L=x+3<cx;R(x,y,Math.min(5,rx1-x),2,L?(ah(i,row,97)<0.5?'#3e4a5e':'#465470'):(ah(i,row,97)<0.5?'#2e3848':'#344058'));R(x,y+2,Math.min(5,rx1-x),1,'#222a36')}
    R(rx0,rt,rx1-rx0,1,'#5a6a82');R(cx-2,rt-1,4,pb-rt-ph+1,AP.out);R(cx-1,rt-1,2,pb-rt-ph+1,'#c9a227');R(cx-1,rt-1,1,pb-rt-ph+1,'#e8c850'); // gold ridge
    // pediment: raking cornice (pale, outlined) round a slightly darker tympanum
    for(let y=0;y<=ph;y++){const hw=Math.round((W/2-1)*y/ph);R(cx-hw-2,pb-ph+y-1,hw*2+4,1,AP.out)}
    for(let y=1;y<=ph;y++){const hw=Math.round((W/2-1)*y/ph)-1;R(cx-hw,pb-ph+y-1,hw*2,1,sh);if(y>2&&hw>4)R(cx-hw+3,pb-ph+y-1,hw*2-6,1,y%3?'#a8a4b4':'#a09cac')}
    [[-1,0],[1,0]].forEach(([s])=>{R(s<0?X+1:X+W-5,pb-5,4,5,AP.out);R(s<0?X+2:X+W-4,pb-4,2,3,'#e8c850')}); // corner finials
    R(cx-2,pb-ph-5,4,5,AP.out);R(cx-1,pb-ph-4,2,3,'#e8c850'); // apex finial
    // the big gold coin medallion
    const my=pb-8;[[7,AP.out],[6,'#8a6a10'],[5,'#c9a227']].forEach(([r,c])=>{for(let y=-r;y<=r;y++){const hw=Math.round(Math.sqrt(r*r-y*y+0.5));R(cx-hw,my+y,hw*2,1,c)}});
    for(let y=-3;y<=3;y++){const hw=Math.round(Math.sqrt(9.5-y*y));R(cx-hw,my+y,hw*2,1,'#e8c850')}
    R(cx-3,my-4,2,2,'#fff2b0');R(cx-1,my-3,2,6,'#8a6a10');R(cx-2,my-2,4,1,'#8a6a10');R(cx-2,my+1,4,1,'#8a6a10'); // shine, stamped mark
    // carved cornice and frieze
    R(X,pb,W,8,AP.out);R(X+1,pb+1,W-2,2,sh);R(X+1,pb+3,W-2,1,sd);for(let x=X+2;x<X+W-2;x+=3)R(x,pb+3,1,1,sk); // cornice with dentils
    R(X+2,pb+4,W-4,3,sc);R(X+2,pb+4,W-4,1,sh);R(X+3,pb+5,W-6,1,'#c9a227'); // frieze with a gilded band
    R(X+3,top-1,W-6,2,AP.out);R(X+4,top-1,W-8,1,sd); // architrave edge
    // recessed back wall in shadow between the columns
    R(X+6,top+1,W-12,st-top-1,AP.out);for(let y=top+1,r=0;y<st;y+=4,r++)for(let x=X+7+(r%2?0:3);x<X+W-7;x+=6)R(x,y,Math.min(5,X+W-7-x),3,ah(x,y,98)<0.5?'#5e5a6c':'#56526a');
    R(X+7,top+1,W-14,3,'rgba(0,0,0,0.45)'); // shadow under the entablature
    // barred windows in the outer bays (warm lamplight inside)
    [X+17,X+W-26].forEach(wx=>{R(wx,top+7,9,14,AP.out);R(wx+1,top+8,7,12,'#b86a28');R(wx+1,top+8,7,7,'#e09a48');R(wx+1,top+8,7,3,'#ffd080');
      [2,4,6].forEach(bx=>R(wx+bx,top+8,1,12,AP.out));R(wx+1,top+14,7,1,AP.out);R(wx-1,top+21,11,2,AP.out);R(wx,top+21,9,1,sd)});
    // bronze double doors with gold studs, under a gold-keyed lintel
    const dw=14,dh=21,dx=cx-dw/2,dy=st-dh;R(dx-1,dy-3,dw+2,dh+3,AP.out);R(dx,dy-2,dw,2,sd);R(cx-1,dy-3,2,3,'#c9a227');
    R(dx+1,dy,dw-2,dh,'#4a3014');[dx+1,cx].forEach(px=>{R(px,dy,6,dh,'#9a6a2a');R(px,dy,2,dh,'#c4904a');R(px+5,dy,1,dh,'#6a4418')});R(cx-1,dy,1,dh,AP.out);
    [dy+3,dy+10,dy+17].forEach(y=>{R(dx+1,y,dw-2,1,'#5a3a14');[dx+2,dx+4,cx+2,cx+4].forEach(x=>R(x,y-1,1,1,'#e8c850'))});R(cx-3,dy+8,1,2,'#e8c850');R(cx+2,dy+8,1,2,'#e8c850'); // bands, studs, ring pulls
    // four pale fluted columns
    [X+12,X+30,X+W-30,X+W-12].forEach(c=>{const x=c-3;R(x-2,top,11,st-top,AP.out);
      R(x,top+3,7,st-top-5,sc);R(x,top+3,2,st-top-5,sh);R(x+5,top+3,2,st-top-5,sd);R(x+3,top+3,1,st-top-5,'#a8a4b4'); // shaft, lit left
      R(x-1,top+1,9,2,sh);R(x-1,top+2,9,1,sd); // capital
      R(x-1,st-2,9,2,sc);R(x-1,st-2,9,1,sh)}); // base
    // the stepped plinth: three wide steps
    [[X+5,st,W-10],[X+2,st+3,W-4],[X,st+6,W]].forEach(([x,y,w])=>{R(x,y,w,3,AP.out);R(x+1,y,w-2,2,'#9a96a8');R(x+1,y,w-2,1,'#bcb8c8');R(x+1,y+2,w-2,1,'#5e5a6c')});
    R(X,B-1,W,1,AP.out);return true}
