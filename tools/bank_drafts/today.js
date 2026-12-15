  if(k==='bank'){
    shadow(X-1,B-2,W+4,4);const wt=B-28;
    R(X,wt,W,28,AP.out);for(let y=wt+1,r=0;y<B-1;y+=4,r++)for(let x=X+1+(r%2?0:3);x<X+W-1;x+=6)R(x,y,Math.min(5,X+W-1-x),3,ah(x,y,94)<0.5?'#8a8a96':'#7a7a86');
    [X+6,X+W-11].forEach(px=>{R(px,wt-2,5,30,AP.out);R(px+1,wt-1,3,28,'#b8b8c4');R(px+1,wt-1,1,28,'#d8d8e4');R(px-1,wt-3,7,2,AP.out)}); // two pillars
    const dx=X+W/2-6;R(dx,B-20,12,18,AP.out);R(dx+1,B-19,10,17,'#4a3424');[B-15,B-8].forEach(y=>{R(dx+1,y,10,2,AP.iron);R(dx+1,y,10,1,AP.ironHi)});R(dx+5,B-12,2,2,AP.bellHi);
    R(X-2,wt-6,W+4,5,AP.out);R(X-1,wt-5,W+2,3,'#9a9aa6');R(X-1,wt-5,W+2,1,'#c8c8d4'); // cornice
    townRoof(R,X-2,X+W+2,Y-10,wt-6,'#3e4a5e','#5a6a82','#2e3848');
    R(X+W/2-5,wt-16,10,10,AP.out);R(X+W/2-4,wt-15,8,8,'#c9a227');R(X+W/2-3,wt-14,6,6,'#e8c850');R(X+W/2-1,wt-13,2,4,'#8a6a10');return true} // gold coin sign
