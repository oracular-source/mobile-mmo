"""Films a scene from the real game frame by frame at 30 fps, for the showcase (docs/media/clips, owner Nov 27).
Run from the repo root: python3 tools/showcase/film.py skel [clean]   (clean = no floating numbers, for the public showcase; scenes: skel, king, throw, crowd, howl; add new ones to SETUP)
Frames land in /tmp/film/<scene>NNN.png (FILM_OUT=<folder> to use another); crop and join them into a GIF with Pillow (see the showcase notes in docs/board.md).
W.nums=1: draw the floating numbers on a cropped film, big enough to read.
W.crop=[w,h] in a scene saves only that many game pixels round W.focus, one image pixel per game pixel (long scenes film in seconds).
The game loop is paused (simState.busy) and stepped by hand, so every clip plays at true speed however slow the machine is."""
import asyncio,base64,sys
from playwright.async_api import async_playwright
import os
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SETUP={
'skel':'''const m=G.mobs.find(m=>m.type==='cskel'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x-24;P.y=m.y+6;m.state='idle';W.focus=m;W.at=6;W.act=()=>killMob(m);W.n=60;''',
'king':'''const m=G.mobs.find(m=>m.def.boss);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x-30;P.y=m.y+10;m.state='idle';W.focus=m;W.at=6;W.act=()=>killMob(m);W.n=70;''',
'throw':'''const m=G.mobs.find(m=>m.def.boss);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+30;P.y=m.y+60;m.state='chase';m.threat={p:999,pet:0};m.bolt=0.01;W.focus={x:(m.x+P.x)/2,y:(m.y+P.y)/2};W.n=84;W.god=1;''',
'howl':'''const m=G.mobs.find(m=>m.type==='greyfang'&&!m.dead);const pk=G.mobs.filter(o=>o!==m&&!o.dead&&o.sp.group&&o.sp.group===m.sp.group);
  G.mobs.forEach(o=>{if(o!==m&&pk.indexOf(o)<0)o.dead=true});P.x=m.x+110;P.y=m.y+14;m.state='idle';m.dir=1;
  pk.forEach((o,i)=>{o.x=m.x-40-i*26;o.y=m.y-30+i*44;o.state='idle';o.dir=1});W.at=6;W.act=()=>engage(m);W.n=120;W.god=1;''',
'crowd':'''const sk=G.mobs.filter(m=>m.type==='cskel'&&!m.dead).slice(0,3);G.mobs.forEach(o=>{if(sk.indexOf(o)<0)o.dead=true});const K=G.mobs.find(m=>m.def.boss);
  sk.forEach((m,i)=>{m.x=P.x-12+i*12;m.y=P.y-9+(i%2)*3;m.state='chase';m.threat={p:999,pet:0};m.atk=0.2+i*0.55});W.focus=P;W.n=96;W.god=1;''',
'swing':'''const m=G.mobs.find(m=>m.type==='cskel'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+10;P.y=m.y-4;m.state='chase';m.threat={p:999,pet:0};m.atk=0.5;W.focus={x:m.x+5,y:m.y};W.n=84;W.god=1;''',
'kingswing':'''const m=G.mobs.find(m=>m.def.boss);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+10;P.y=m.y-4;m.state='chase';m.threat={p:999,pet:0};m.atk=0.6;m.bolt=99;W.focus={x:m.x+5,y:m.y};W.n=84;W.god=1;''',
'bite':'''const m=G.mobs.find(m=>m.type==='wolf'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+10;P.y=m.y-4;m.state='chase';m.threat={p:999,pet:0};m.atk=0.4;W.focus={x:m.x+5,y:m.y};W.n=84;W.god=1;''',
'greyfangbite':'''const m=G.mobs.find(m=>m.type==='greyfang'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+12;P.y=m.y-4;m.state='chase';m.howled=true;m.threat={p:999,pet:0};m.atk=0.4;W.n=84;W.god=1;''',
'scarbite':'''const m=G.mobs.find(m=>m.type==='wolf'&&!m.dead);m.type='oldscar';m.def=TYPES.oldscar;G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+10;P.y=m.y-4;m.state='chase';m.threat={p:999,pet:0};m.atk=0.4;W.n=84;W.god=1;''',
'ratbite':'''const m=G.mobs.find(m=>m.type==='rat'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+10;P.y=m.y-3;m.state='chase';m.threat={p:999,pet:0};m.atk=0.5;W.at=40;W.act=()=>killMob(m);W.n=80;W.god=1;''',
'bratbite':'''const m=G.mobs.find(m=>m.type==='brat'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+12;P.y=m.y-3;m.state='chase';m.threat={p:999,pet:0};m.atk=0.5;W.at=44;W.act=()=>killMob(m);W.n=84;W.god=1;''',
'palebite':'''const m=G.mobs.find(m=>m.type==='brat'&&!m.dead);m.type='palerat';m.def=TYPES.palerat;G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+12;P.y=m.y-3;m.state='chase';m.threat={p:999,pet:0};m.atk=0.5;W.at=44;W.act=()=>killMob(m);W.n=84;W.god=1;''',
'gnawbite':'''const m=G.mobs.find(m=>m.type==='brat'&&!m.dead);m.type='gnaw';m.def=TYPES.gnaw;G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+16;P.y=m.y-3;m.state='chase';m.threat={p:999,pet:0};m.atk=0.5;W.n=84;W.god=1;''',
'stairs':'''const m=G.mobs.find(m=>m.type==='malrec')||G.mobs[0];const hx=m.hx,hy=m.hy;G.mobs.forEach(o=>o.dead=true);P.x=17*16;P.y=8*16+12;P.dir=1;P.tx=null;W.at=15;W.act=()=>dungeonCleared(hx,hy);W.n=200;W.god=1;'''
}
# PLAY2 (Code, Dec 17): level-up confetti, the quest eye over your head while the top-left stone looks at you, the stone's blink.
SETUP['confetti']="G.mobs.forEach(o=>o.dead=true);W.focus={x:P.x,y:P.y-16};W.crop=[96,80];W.at=8;W.act=()=>{P.xp=need(P.lvl);levelUps()};W.n=80;W.god=1;"
SETUP['questeye']="G.mobs.forEach(o=>o.dead=true);W.focus={x:P.x,y:P.y-16};W.crop=[96,80];W.at=8;W.act=()=>questEyeShow();W.n=80;W.god=1;"
# Front/back in the game (v0.333, card W3): a mire beetle walks down to you, you step away north and it turns and walks up.
SETUP['beetlens']="G.enterZone('arena');G.mobs.forEach(o=>o.dead=true);const ax=ARENA.start.x+40,ay=ARENA.start.y-40;const m=arenaMob('beetle',3,ax,ay);P.x=ax+2;P.y=ay+70;m.state='chase';m.threat={p:999,pet:0};W.focus={x:ax,y:ay+30};W.at=66;W.act=()=>{P.x=m.x+2;P.y=m.y-80};W.n=150;W.god=1;"
AREA={'beetlens':'crossroads','stairs':'dungeon1_f2','howl':'wolfwood','bite':'wolfwood','greyfangbite':'wolfwood','scarbite':'wolfwood','ratbite':'graveyard','bratbite':'rat_tunnel','palebite':'rat_tunnel','gnawbite':'rat_tunnel'}  # scenes outside the crypt
# ED1 (Art 2, Dec 14): closed wood round the chapel. North path, west side, and the road out to Wolfwood.
for _k,(_x,_y,_tx,_ty) in {'edgenorth':(6.5,1.7,15,1.7),'edgewest':(6.5,13.5,1.5,13.5),'edgesouth':(28.5,33.5,28.5,36.6)}.items():
  SETUP[_k]="G.mobs.forEach(o=>o.dead=true);P.x=%s*16;P.y=%s*16;W.focus=P;W.at=8;W.act=()=>{P.tx=%s*16;P.ty=%s*16};W.n=110;W.god=1;"%(_x,_y,_tx,_ty)
  AREA[_k]='chapel'
# RS1 (Art 2, Dec 14): a rare with no glowing circle under it (the Weeping Bride).
SETUP['rareshadow']="const A=curArea();let m=G.mobs.find(m=>m.def.rare);if(!m){A.rare.sp.up=true;spawn(A.rare.sp);m=G.mobs.find(m=>m.def.rare)}G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+46;P.y=m.y+10;P.dir=-1;m.state='idle';W.focus=m;W.n=75;W.god=1;"
AREA['rareshadow']='graveyard'
# SLIDE1 (Dec 19): walk east into a headstone, then push north while still leaning into it: you slide round it, never glued.
SETUP['slide']=("G.mobs.forEach(o=>o.dead=true);P.x=70;P.y=167;P.tx=null;W.focus={x:84,y:160};W.crop=[96,72];W.n=120;W.god=1;"
  "W.acts=[];for(let f=0;f<W.n;f++)W.acts.push([f,()=>{joy.active=true;if(f<45){joy.dx=1;joy.dy=0}else{joy.dx=0.3;joy.dy=-1}}]);")
AREA['slide']='graveyard'
SETUP['rareshadow2']=SETUP['rareshadow'];AREA['rareshadow2']='chapel'
for _k,_a in {'rarerat':'rat_tunnel','rarescar':'wolfwood'}.items(): SETUP[_k]=SETUP['rareshadow'];AREA[_k]=_a
# ED1 in every outdoor area (Dec 14): both sides of each border, and the rat tunnel's dark rock.
for _k,(_a,_x,_y,_tx,_ty) in {'edxroadw':('crossroads',8,31,2.2,31),'edgravee':('graveyard',41,36,45.5,36),'edxcreek':('crossroads',8,14.5,1.5,15.2),
    'edxeast':('crossroads',40,9,46,7.6),'edgraven':('graveyard',30.5,5,31,2),'edwoods':('wolfwood',12.5,41,12.5,45),'edwoodn':('wolfwood',40.5,7,40.5,2.2),'edden':('rat_tunnel',33,29,33,33.5),'edgate':('crossroads',26,32,26,37.5)}.items():
  SETUP[_k]="G.mobs.forEach(o=>o.dead=true);P.x=%s*16;P.y=%s*16;W.focus=P;W.at=8;W.act=()=>{P.tx=%s*16;P.ty=%s*16};W.n=100;W.god=1;"%(_x,_y,_tx,_ty);AREA[_k]=_a
# GD1 (Art 2, Dec 14): the gravedigger by his shed; the corpse on the path and the second out of the open grave; his buried lockbox.
SETUP['digger']="G.mobs.forEach(o=>o.dead=true);P.x=7.4*16;P.y=30.4*16;P.dir=-1;P.tx=null;W.focus={x:5*16,y:28.2*16};W.at=25;W.act=()=>{const A=curArea();folkOpen(A.folk[0])};W.n=150;W.god=1;"
SETUP['gravescare']="const A=curArea();G.mobs.forEach(o=>{if(!(o.x<8*16&&o.y<20*16))o.dead=true});const w=G.mobs.find(o=>!o.dead&&!o.lying);w.x=w.hx=1.5*16;w.y=w.hy=9*16;P.x=1.5*16+4;P.y=19*16;P.dir=-1;P.lvl=6;P.tx=P.x;P.ty=12.6*16;W.focus={x:3.2*16,y:13.2*16};W.n=190;W.god=1;"
SETUP['lockbox']="G.mobs.forEach(o=>{if(!(o.x<8*16&&o.y<20*16))o.dead=true});const z=G.mobs.filter(o=>!o.dead);const w=z.find(o=>!o.lying),l=z.find(o=>o.lying);w.x=w.hx=2.2*16;w.y=w.hy=11.3*16;P.x=3.6*16;P.y=11.4*16;P.lvl=12;l.lying=0;l.x=5*16;l.y=13.3*16;z.forEach(o=>{o.state='chase';o.threat={p:999,pet:0};o.maxhp=o.hp=60});W.acts=[[14,()=>killMob(w)],[34,()=>killMob(l)],[66,()=>{P.tx=6*16;P.ty=11*16}]];W.focus={x:4.5*16,y:12*16};W.n=125;W.god=1;"
AREA['digger']=AREA['gravescare']=AREA['lockbox']='graveyard'
SETUP['bankfrog']="G.mobs.length=0;const c=curArea().crit||areaCritters(curArea());const g=c.find(q=>q.kind==='frog'&&!q.rock&&Math.abs(q.hx-12.5*16)<3);g.croak=0.2;P.x=g.hx-2;P.y=g.hy+78;P.dir=-1;W.focus={x:g.hx-14,y:g.hy+30};W.acts=[[45,()=>{P.tx=g.hx+10;P.ty=g.hy+12}],[110,()=>{P.tx=g.hx-2;P.ty=g.hy+80}]];W.crop=[130,130];W.n=400;W.god=1;"
AREA['bankfrog']='crossroads'
# The croak up close in three eye colours (owner, Dec 14 21:59): he picked red (22:04).
for _k,_c in {'croaka':'#ffb238','croakb':'#e8503a','croakc':'#9fe0f0'}.items():
  SETUP[_k]="G.mobs.length=0;CRIT_PAL.E='%s';const g=(curArea().crit||areaCritters(curArea())).find(q=>q.rock);g.croak=0.4;g.dir=1;P.x=g.hx+62;P.y=g.hy+34;P.dir=-1;W.focus={x:g.hx,y:g.hy-9};W.acts=[[34,()=>{g.croak=0.01}],[62,()=>{g.croak=0.01}]];W.crop=[34,28];W.n=90;W.god=1;"%_c
  AREA[_k]='crossroads'
# The cistern ambush (Art 2, PT4(2), owner Dec 14 15:41): you walk up from the stairs into an empty-looking room and all six dead rise.
SETUP['cistern']="P.x=16.5*16;P.y=55*16;P.dir=1;P.tx=16.5*16;P.ty=50.2*16;W.focus={x:16.5*16,y:47.5*16};W.n=150;W.god=1;"
SETUP['cisbones']="P.x=11.5*16;P.y=49.5*16;P.dir=-1;W.focus={x:11*16+8,y:45*16};W.n=85;W.god=1;"
AREA['cisbones']='dungeon1_f2'
SETUP['cishole']="P.x=14.5*16;P.y=49.8*16;P.dir=-1;W.focus={x:11*16+8,y:48*16};W.n=80;W.god=1;"
AREA['cishole']='dungeon1_f2'
AREA['cistern']='dungeon1_f2'
# Family animations (v0.134): one attack, then the death. type, how far you stand, which area.
for _k,(_t,_g,_a) in {'beetlebite':('beetle',12,'crossroads'),'ironbite':('ironshell',20,'crossroads'),'boarbite':('boar',16,'wolfwood'),
    'wispbite':('wisp',10,'chapel'),'zealotbite':('zealot',12,'chapel'),'ashbite':('ashcaller',12,'chapel'),'chantbite':('chanter',12,'chapel')}.items():
  SETUP[_k]=("const m=G.mobs.find(m=>m.type==='%s'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+%d;P.y=m.y-3;m.state='chase';"
    "m.threat={p:999,pet:0};m.atk=0.5;m.bolt=99;m.castT=99;m.chargeCd=99;W.focus={x:m.x+%d,y:m.y-4};W.at=42;W.act=()=>killMob(m);W.n=84;W.god=1;")%(_t,_g,_g//2)
  AREA[_k]=_a
# Cultist deaths (v0.136): the three ways a cultist falls, each forced in turn (the game picks one at random).
for _k,_r in {'cultdeath1':0.0,'cultdeath2':0.5,'cultdeath3':0.9}.items():
  SETUP[_k]=("const m=G.mobs.find(m=>m.type==='zealot'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+22;P.y=m.y-3;m.state='idle';"
    "W.at=8;W.act=()=>{const R=Math.random;Math.random=()=>%s;killMob(m);Math.random=R};W.n=80;W.god=1;")%_r
  AREA[_k]='chapel'
# Cast poses (v0.147): the ashcaller's Ash Bolt from range, and the Bellringer heaving and slamming the clapper.
SETUP['ashcast']=("const m=G.mobs.find(m=>m.type==='ashcaller'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+56;P.y=m.y-2;m.state='chase';"
  "m.threat={p:999,pet:0};m.root=99;m.atk=99;m.bolt=0.1;W.focus={x:m.x+28,y:m.y-6};W.n=66;W.god=1;")
AREA['ashcast']='chapel'
SETUP['toll']=("const m=G.mobs.find(m=>m.type==='bellringer'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+34;P.y=m.y-2;m.state='chase';"
  "m.threat={p:999,pet:0};m.root=99;m.atk=99;m.tollCd=0.1;W.focus={x:m.x+17,y:m.y-6};W.n=80;W.god=1;")
AREA['toll']='dungeon1_f2'
# v0.175: the toll's one shockwave rolling out and catching you at mid range (slowed and hurt, not stunned).
SETUP['tollwave']=("const m=G.mobs.find(m=>m.type==='bellringer'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+80;P.y=m.y+10;m.state='chase';"
  "m.threat={p:999,pet:0};m.root=99;m.atk=99;m.tollCd=0.1;W.n=125;W.god=1;")
AREA['tollwave']='dungeon1_f2'
# Dec 18 (HOP2 out): you step behind the foundry's right pillar while he winds up, and the shockwave breaks on it.
SETUP['tollcover']=("const m=G.mobs.find(m=>m.type==='bellringer'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=300;P.y=604;P.tx=350;P.ty=604;P.dir=1;m.state='chase';"
  "m.threat={p:999,pet:0};m.root=99;m.atk=99;m.tollCd=0.1;W.focus={x:m.x+30,y:m.y+40};W.crop=[150,110];W.n=125;W.god=1;")
AREA['tollcover']='dungeon1_f2'
# Old Gnawbone's screech (v0.155): drop him just under 2/3 health so he squeals and rats claw out of the wall holes.
SETUP['gnawsqueal']=("const m=G.mobs.find(m=>m.type==='gnaw'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+34;P.y=m.y-2;m.state='chase';"
  "m.threat={p:999,pet:0};m.root=99;m.atk=99;m.hp=m.maxhp*0.65;W.n=105;W.god=1;")
AREA['gnawsqueal']='rat_tunnel'
# HS1 (Art 2, Dec 14): the paddock horses and the stable horses snort and toss their heads, one after another (timers
# set so all five go in 5 s; in the game each waits 8-15 s). You stand between the stable and the paddock.
SETUP['hs1']=("P.x=26.6*16;P.y=23.2*16;P.dir=1;P.tx=null;G.mobs.length=0;W.god=1;const A=curArea();"
  "A.crit.filter(c=>c.kind==='horse').forEach((c,i)=>{c.pose='stand';c.hop=99;c.walk=0;c.ns='';c.toss=null;c.snort=[0.4,2.3][i]});"
  "(A.stalls||[]).forEach((s,i)=>{s.toss=null;s.snort=[1.3,3.1,3.9][i]});W.focus=P;W.n=165;")
AREA['hs1']='town'
# Town 1's townsfolk (v0.158): stand by the hearth and watch the square for 6 s: every idle loop plays.
SETUP['town']="P.x=23.5*16;P.y=22*16;P.dir=-1;P.tx=null;G.mobs.length=0;W.n=180;W.god=1;"
AREA['town']='town'
# Marrow the Peddler up close (v0.252, hat and sack pass): stand a few steps to his right and watch his hat-tip loop.
SETUP['peddler']="P.x=18.6*16;P.y=21.9*16;P.dir=-1;P.tx=null;G.mobs.length=0;W.focus={x:15.3*16+24,y:21.6*16-10};W.n=120;W.god=1;"
AREA['peddler']='town'
# DEV mount (v0.211; mounts build v0.223): the Wizard trots the saddled chestnut past the paddock (the new horses) and back.
SETUP['mount']="dev.mount=true;P.x=21.5*16;P.y=21.3*16;P.dir=1;P.tx=P.x+72;P.ty=P.y;G.mobs.length=0;W.focus=P;W.at=50;W.act=()=>{P.tx=P.x-72;P.ty=P.y};W.n=110;W.god=1;"
AREA['mount']='town'
# Bare hands and whistling (character lane, v0.173): W.casts = [[frame, ability id], ...] fired through the real cast();
# CLASS picks the class, W.weapon what's in the hand ('' = none).
_fight=("const m=G.mobs.find(m=>m.type==='%s'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+%d;P.y=m.y-2;P.dir=-1;P.tx=null;"
  "m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;m.hp=m.maxhp=9999;P.target=m;W.focus={x:m.x+%d,y:m.y-6};W.god=1;")
SETUP['rocktoss']=_fight%('beetle',58,29)+"W.weapon='';W.casts=[[6,'shoot'],[30,'shoot'],[54,'shoot']];W.n=80;"
SETUP['bardwhistle']=_fight%('beetle',14,7)+"W.weapon='';W.casts=[[2,'smend'],[4,'dirge'],[10,'slash'],[40,'slash'],[70,'slash']];W.song=0.4;W.n=150;"
SETUP['bardrapier']=_fight%('beetle',14,7)+"W.weapon=Object.keys(ITEMS).find(k=>ITEMS[k].wt==='rapier'&&ITEMS[k].look===2);W.casts=[[8,'slash'],[38,'slash'],[68,'slash']];W.n=96;"
SETUP['bowshot']=_fight%('beetle',58,29)+"W.weapon='yewbow';W.casts=[[6,'shoot'],[34,'shoot'],[62,'ensnare']];W.n=90;"
SETUP['bardlute']=_fight%('beetle',14,7)+"W.weapon=Object.keys(ITEMS).find(k=>ITEMS[k].wt==='rapier'&&ITEMS[k].look===2);W.off='lute';W.casts=[[20,'slash'],[48,'slash'],[78,'smend'],[100,'slash']];W.n=250;"
CLASS={'mount':'wizard','bardlute':'bard','bowshot':'ranger','rocktoss':'ranger','bardwhistle':'bard','bardrapier':'bard'}
# Impacts and the big-hit gleam (character lane, v0.198): the main attack four times: normal, big, biggest, biggest crit
# (sizes forced with impForce so every weapon shows all three). W.casts entries: [frame, ability, tier, crit].
_wpn="W.weapon=Object.keys(ITEMS).find(k=>ITEMS[k].wt===CLASS_WEAPON[CLS][0]&&ITEMS[k].look===2);"
for _c,_ab,_g in [('shadowknight','sstrike',14),('monk','palm',13),('warrior','strike',14),('rogue','stab',13),('bard','slash',14),('paladin','pstrike',14),('shaman','jab',15),('ranger','shoot',58)]:
  SETUP['imp_'+_c]=_fight%('beetle',_g,_g//2)+("W.weapon='';" if _c=='monk' else ("W.weapon='yewbow';" if _c=='ranger' else _wpn))+\
    "const _A=curArea();_A.tint=_A.tint||'film';AREA_TINT[_A.tint]=Object.assign({col:'0,0,0'},AREA_TINT[_A.tint],{amb:0.86});"+\
    "W.hold=1;W.casts=[[8,'%s',0],[40,'%s',1],[72,'%s',2],[104,'%s',2,1]];W.n=134;"%(_ab,_ab,_ab,_ab)
  CLASS['imp_'+_c]=_c
# Spells grow with level (card 0d, v0.270): the same Wizard casts Frost Bolt, Fireball and Frost Bolt again at level 4
# (Fireball's first level) and at 15, so the staff glow and the bolts can be compared. Crits off so both clips match.
for _l in (4,15):
  SETUP['glow%d'%_l]=_fight%('beetle',58,29)+"P.lvl=%d;CRIT.base=0;CRIT.cls={};"%_l+\
    "const _A=curArea();_A.tint=_A.tint||'film';AREA_TINT[_A.tint]=Object.assign({col:'0,0,0'},AREA_TINT[_A.tint],{amb:0.86});"+\
    "W.hold=1;W.casts=[[6,'frost'],[34,'fireball'],[124,'frost']];W.n=156;"
  CLASS['glow%d'%_l]='wizard'
for _k in CLASS:
  if _k!='mount':AREA[_k]='crossroads'
# Dungeon 1 boss moves (v0.188): the Prior wails and sinks in his flooded room (W.pre: frames run before filming starts,
# here so the room has flooded), the Bellringer's last toll and melt into the dark, Malrec's Candle Wake (the call, the
# flare, the wisp tearing free and its candle going dark), a wisp melting into him, and both coming back in the finale.
_boss="const m=G.mobs.find(m=>m.type==='%s'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;m.tollCd=99;m.graspCd=99;m.bolt=99;W.god=1;"
SETUP['priorvanish']=_boss%'prior'+"P.x=m.x+46;P.y=m.y+6;P.dir=-1;P.tx=null;W.pre=120;W.focus=m;W.at=8;W.act=()=>{m.hp=m.maxhp*0.24;vanishMob(m)};W.n=105;"
SETUP['bellvanish']=_boss%'bellringer'+"P.x=m.x+62;P.y=m.y+8;P.dir=-1;P.tx=null;W.at=8;W.act=()=>{m.hp=m.maxhp*0.24;vanishMob(m)};W.n=110;"
SETUP['candlewake']=_boss%'malrec'+"m.entSeen=1;m.ent=null;run.malStage=4;P.x=m.x+40;P.y=m.y+20;P.dir=-1;P.tx=null;m.healCd=99;W.at=8;W.act=()=>{m.hp=m.maxhp*0.82};W.n=120;"
SETUP['wakemelt']=_boss%'malrec'+"P.x=m.x+40;P.y=m.y+20;P.dir=-1;P.tx=null;m.healCd=99;m.hp=m.maxhp*0.82;W.pre=165;W.n=50;"
SETUP['finale']="const m=G.mobs.find(m=>m.type==='malrec'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+20;P.y=m.y+44;P.dir=-1;P.tx=null;W.focus={x:m.x,y:m.y+20};W.at=6;W.act=()=>killMob(m);W.n=80;W.god=1;"
SETUP['priordrain']=_boss%'prior'+"P.x=m.x+46;P.y=m.y+6;P.dir=-1;P.tx=null;W.pre=120;W.at=4;W.act=()=>{m.hp=m.maxhp*0.24;vanishMob(m)};W.n=200;"  # v0.198: the flood drains to the middle
AREA['priordrain']='dungeon1'
# Smooth rising water (card, owner Nov 21): stand in the Prior's doorway, step in, the portcullis slams and the flood spreads.
SETUP['priorrise']=_boss%'prior'+"P.x=23*16;P.y=16*16+12;P.dir=-1;P.tx=null;W.focus=m;W.at=6;W.act=()=>{P.y=12*16+8};W.n=130;"
AREA['priorrise']='dungeon1'
# PB8 (Art 1, Dec 19): the new 8-direction Prior in the game. You stand off his front-right; he swings the anchor, casts his
# Grasp, then you walk round him (he drags after you and turns, swinging the way he faces). priordeath: killed for good.
SETUP['prior8fight']=_boss%'prior'+"m.root=0;m.atk=1.0;m.graspCd=5.5;P.x=m.x+17;P.y=m.y+12;P.dir=-1;P.tx=null;W.focus={x:m.x,y:m.y-4};W.crop=[150,120];W.acts=[[230,()=>{P.tx=m.x-20;P.ty=m.y+16}],[330,()=>{P.tx=m.x-24;P.ty=m.y-14}],[430,()=>{P.tx=m.x+16;P.ty=m.y-22}],[530,()=>{P.tx=m.x+44;P.ty=m.y+8}]];W.n=640;"
SETUP['priordeath']=_boss%'prior'+"P.x=m.x+30;P.y=m.y+8;P.dir=-1;P.tx=null;W.focus={x:m.x,y:m.y-8};W.crop=[90,70];W.at=12;W.act=()=>{m.finale=1;m.hp=0;killMob(m)};W.n=150;"
SETUP['prior8vanish']=_boss%'prior'+"P.x=m.x+30;P.y=m.y+8;P.dir=-1;P.tx=null;W.focus={x:m.x,y:m.y-8};W.crop=[90,70];W.at=8;W.act=()=>{m.hp=m.maxhp*0.24;vanishMob(m)};W.n=110;"
for _k in ('prior8fight','priordeath','prior8vanish'):AREA[_k]='dungeon1'
# The lunge check (owner, Dec 19: the anchor missed you): you stand at his reach to the east, south-east, south, then north-west; one swing each.
SETUP['priorhit']=_boss%'prior'+"m.atk=0.6;P.x=m.x+m.def.reach;P.y=m.y;P.dir=-1;P.tx=null;W.focus={x:m.x,y:m.y-4};W.crop=[110,90];const R=m.def.reach,at=(a,b)=>()=>{P.x=m.x+a*R;P.y=m.y+b*R;m.atk=0.6};W.acts=[[60,at(0.66,0.66)],[120,at(0,0.95)],[180,at(-0.66,-0.66)]];W.n=240;"
AREA['priorhit']='dungeon1'
# PB8 (Art 1, Dec 19): the Bellringer in 8 directions in the game. bellhit: one maul smash each from his right, lower right, below
# and upper left; bell8fight: smash, then his Toll (rattle, maul up, down on the bell, the ring), then you walk round him; belldeath.
SETUP['bellhit']=_boss%'bellringer'+"m.atk=0.6;P.x=m.x+m.def.reach;P.y=m.y;P.dir=-1;P.tx=null;W.focus={x:m.x,y:m.y-8};W.crop=[120,100];const R=m.def.reach,at=(a,b)=>()=>{P.x=m.x+a*R;P.y=m.y+b*R;m.atk=0.6};W.acts=[[60,at(0.66,0.66)],[120,at(0,0.95)],[180,at(-0.66,-0.66)]];W.n=240;"
SETUP['bell8fight']=_boss%'bellringer'+"m.root=0;m.atk=1.0;m.tollCd=2.5;P.x=m.x+19;P.y=m.y+10;P.dir=-1;P.tx=null;W.focus={x:m.x,y:m.y-6};W.crop=[170,140];W.acts=[[260,()=>{P.tx=m.x-20;P.ty=m.y+16}],[360,()=>{P.tx=m.x-24;P.ty=m.y-14}],[460,()=>{P.tx=m.x+16;P.ty=m.y-22}]];W.n=560;"
SETUP['belldeath']=_boss%'bellringer'+"P.x=m.x+34;P.y=m.y+8;P.dir=-1;P.tx=null;W.focus={x:m.x,y:m.y-10};W.crop=[100,80];W.at=12;W.act=()=>{m.finale=1;m.hp=0;killMob(m)};W.n=130;"
SETUP['bell8vanish']=_boss%'bellringer'+"P.x=m.x+34;P.y=m.y+8;P.dir=-1;P.tx=null;W.focus={x:m.x,y:m.y-10};W.crop=[100,80];W.at=8;W.act=()=>{m.hp=m.maxhp*0.24;vanishMob(m)};W.n=110;"
for _k in ('bellhit','bell8fight','belldeath','bell8vanish'):AREA[_k]='dungeon1_f2'
# MALREC12 (Art 1, Dec 19): walk over each boss's empty robe once it lies there: you stand on it, it never covers you.
for _k,_t,_a,_w in (('robeprior','prior','dungeon1',75),('robebell','bellringer','dungeon1_f2',75),('robeiris','malrec','dungeon1_f2',110)):
  SETUP[_k]=_boss%_t+("m.entSeen=1;m.ent=null;run.malStage=4;m.y+=40;" if _t=='malrec' else "")+("P.x=m.x-4;P.y=m.y-26;P.dir=1;P.tx=null;W.focus={x:m.x,y:m.y-8};W.crop=[90,80];W.at=4;"
    "W.act=()=>{m.finale=1;m.hp=0;killMob(m)};W.acts=[[%d,()=>{P.tx=m.x+2;P.ty=m.y+22}]];W.n=%d;")%(_w,_w+60)
  AREA[_k]=_a
SETUP['bellsolid']=SETUP['robebell'].replace("W.acts=[[75,()=>{P.tx=m.x+2;P.ty=m.y+22}]];W.n=135;","W.acts=[[75,()=>{P.tx=m.x+2;P.ty=m.y+22}],[125,()=>{P.tx=m.x+30;P.ty=m.y-4}],[160,()=>{P.tx=m.x+30;P.ty=m.y+20}],[190,()=>{P.tx=m.x+2;P.ty=m.y+22}]];W.n=230;")
AREA['bellsolid']='dungeon1_f2'  # the fallen bell is solid: walk into it, then round it (owner, Dec 19 22:31)
for _k,_a in {'priorvanish':'dungeon1','bellvanish':'dungeon1_f2','candlewake':'dungeon1_f2','wakemelt':'dungeon1_f2','finale':'dungeon1_f2'}.items():AREA[_k]=_a
# Malrec finale (v0.308, Art 2): two demon souls leave his robes and wrap into the Bellringer and the Prior (finalesouls);
# the watching eye hangs over the fight, its pupil following you as you walk, then flees when both fall (finaleeye; W.pre
# runs the souls first). The bosses are held still (root, no casts) so the clip is about the looks.
_fin="const m=G.mobs.find(m=>m.type==='malrec'&&!m.dead);m.noLoot=1;G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+6;P.y=m.y+52;P.dir=-1;P.tx=null;W.god=1;W.focus={x:m.x,y:m.y+6};"
_hold="finale.mobs.forEach(o=>{o.root=99;o.atk=99;o.tollCd=99;o.graspCd=99;o.bolt=99;o.state='idle'});"
SETUP['finalesouls']=_fin+"W.acts=[[6,()=>killMob(m)],[7,()=>{finale.cd=99;%s}]];W.n=150;"%_hold
SETUP['finaleeye']=_fin+"W.preAct=()=>{};killMob(m);finale.cd=99;W.pre=110;W.acts=[[0,()=>{%s}],[20,()=>{P.tx=P.x-50;P.ty=P.y-6}],[70,()=>{P.tx=P.x+90;P.ty=P.y}],[140,()=>finale.mobs.forEach(o=>{if(!o.dead)killMob(o)})]];W.n=230;"%_hold
AREA['finalesouls']=AREA['finaleeye']='dungeon1_f2'
# Malrec pass (v0.285, Art 2): the BEFORE clip: Brother Malrec standing, then two swings of his censer-staff at you close up.
SETUP['malrecbefore']=("const m=G.mobs.find(m=>m.type==='malrec'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+14;P.y=m.y-3;P.dir=-1;P.tx=null;"
  "m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=1.4;m.bolt=99;m.healCd=99;m.tollCd=99;m.graspCd=99;W.focus={x:m.x+7,y:m.y-6};W.n=120;W.god=1;")
AREA['malrecbefore']='dungeon1_f2'
# Malrec's new body (v0.308, Art 2): idle then the walk bob, a swing at you, Ash Bolt from the lantern, Rite of Mending,
# and the death: the empty robes stay on the floor while the finale starts (owner, Nov 30).
_mal="const m=G.mobs.find(m=>m.type==='malrec'&&!m.dead);m.entSeen=1;m.ent=null;run.malStage=4;G.mobs.forEach(o=>{if(o!==m)o.dead=true});m.bolt=99;m.healCd=99;m.tollCd=99;m.graspCd=99;P.tx=null;P.dir=-1;W.god=1;"
SETUP['malrecwalk']=_mal+"m.state='idle';P.x=m.x+80;P.y=m.y+4;W.focus={x:m.x+40,y:m.y-8};W.at=50;W.act=()=>{m.state='chase';m.threat={p:999,pet:0};m.atk=99};W.n=130;"
SETUP['malrecswing']=_mal+"P.x=m.x+19;P.y=m.y-3;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=1.0;W.focus={x:m.x+11,y:m.y-8};W.n=78;"
SETUP['malrecbolt']=_mal+"P.x=m.x+80;P.y=m.y-2;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;m.bolt=0.05;W.focus={x:m.x+40,y:m.y-10};W.n=82;"
SETUP['malrecrite']=_mal+"P.x=m.x+60;P.y=m.y-2;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=99;W.focus={x:m.x+20,y:m.y-10};W.at=4;W.act=()=>{m.hp=m.maxhp*0.6;m.casting={name:'Rite of Mending',t:0,dur:2,heal:1,who:m,boss:1}};W.n=80;"
SETUP['malrecheap']=_mal+"P.x=m.x+30;P.y=m.y+40;m.state='idle';W.focus={x:m.x+6,y:m.y+8};W.at=6;W.act=()=>killMob(m);W.n=165;"
# v0.309: the same swing facing left (you on his left), for checking the mirrored frames
SETUP['malrecswingl']=_mal+"P.x=m.x-19;P.y=m.y-3;P.dir=1;m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=1.0;W.focus={x:m.x-11,y:m.y-8};W.n=78;"
for _k in ('malrecswingl','malrecwalk','malrecswing','malrecbolt','malrecrite','malrecheap'):AREA[_k]='dungeon1_f2'
# Malrec's entrance (Art 2, v0.308, take A): walk up the carpet through the dark sanctum; 3.5 tiles from him he rises, his
# lantern flares and the candles relight out toward you, then he and his deacons turn on you.
SETUP['malrecent']=("const m=G.mobs.find(m=>m.type==='malrec'&&!m.dead);const sq=G.mobs.filter(o=>o.sp&&o.sp.group===m.sp.group);G.mobs.forEach(o=>{if(sq.indexOf(o)<0)o.dead=true});"
  "P.x=m.x+8;P.y=m.y+118;P.dir=1;P.tx=m.x+8;P.ty=m.y+34;W.focus={x:m.x+8,y:m.y+30};W.acts=[[150,()=>{sq.forEach(o=>{o.root=99;o.atk=99;o.bolt=99;o.healCd=99})}]];W.n=170;W.god=1;")
AREA['malrecent']='dungeon1_f2'
# The first horse (Code M1, v0.286): W.acts = [[frame, function], ...]; simState.film lets the horse work while the filmer
# steps the game (the sim never sets it). horsepuff: call the horse at the stable, trot off, send it away. automount: a beetle
# knocks you off, you kill it, 3 calm seconds later you're back on.
_ride="simState.film=true;horse.on=false;settings.autoMount=true;G.mobs.length=0;"
SETUP['horsepuff']=_ride+"horse.own=1;P.x=25.6*16;P.y=29.6*16;P.dir=1;P.tx=null;W.focus={x:P.x+20,y:P.y-8};W.acts=[[12,()=>horseToggle()],[14,()=>{P.tx=P.x+60;P.ty=P.y}],[70,()=>{P.tx=P.x-40;P.ty=P.y}],[110,()=>horseToggle()],[112,()=>{P.tx=P.x+40;P.ty=P.y}]];W.n=150;"
AREA['horsepuff']='town'
SETUP['automount']=("simState.film=true;settings.autoMount=true;horse.own=1;const m=G.mobs.find(m=>m.type==='beetle'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});"
  "P.x=m.x+40;P.y=m.y-2;P.dir=-1;P.tx=null;horse.on=true;rideT.hp=P.hp;m.state='idle';W.focus={x:m.x+30,y:m.y-6};"
  "W.acts=[[4,()=>{P.tx=m.x+12;P.ty=m.y-2}],[14,()=>{m.state='chase';m.threat={p:999,pet:0};m.atk=0.15}],[60,()=>killMob(m)],[170,()=>{P.tx=P.x+60;P.ty=P.y}]];W.n=200;")
AREA['automount']='crossroads';CLASS['automount']='warrior'
# P8 pilot (Art 1, Dec 14): the Warrior walks a star round a point in the crossroads, one leg per direction (E, SE, S, SW,
# W, NW, N, NE), standing a beat after each so the standing view shows too. Unarmed (no weapon, no off hand).
SETUP['p8walk']=("G.mobs.forEach(o=>o.dead=true);const x0=P.x,y0=P.y;W.weapon=null;W.off=null;W.god=1;W.focus=P;"
  "const D=[[1,0],[1,1],[0,1],[-1,1],[-1,0],[-1,-1],[0,-1],[1,-1]];W.acts=[];"
  "D.forEach((d,i)=>{const f=i*34;const k=Math.hypot(d[0],d[1]);W.acts.push([f,()=>{P.x=x0;P.y=y0;P.tx=x0+40*d[0]/k;P.ty=y0+40*d[1]/k}])});W.n=8*34;")
AREA['p8walk']='crossroads';CLASS['p8walk']='warrior'
# The finale flood stays (Code F1, v0.310; full room v0.311): Malrec dies before filming, W.pre runs the 60 s rise, then you wade (slowed),
# the two returning bosses fall, and the water stays as the stairs out rise.
SETUP['floodstays']=("const m=G.mobs.find(m=>m.type==='malrec'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+20;P.y=m.y+44;P.dir=-1;P.tx=null;"
  "const fx=m.x,fy=m.y+30;killMob(m);W.focus={x:fx,y:fy};W.pre=1900;W.god=1;"
  "W.acts=[[10,()=>{P.tx=P.x-60;P.ty=P.y}],[75,()=>finale.mobs.forEach(o=>{if(!o.dead)killMob(o)})],[120,()=>{P.tx=P.x+60;P.ty=P.y+10}]];W.n=230;")
AREA['floodstays']='dungeon1_f2'
# Wolf pilot round 4 in the game (v0.379): the three wolves in 8 directions. You stand right of the wolf, then left, then
# above, then below (its bite turns to face you each time), then walk off down-right, up-left and straight up so it chases
# you through the diagonals, front and back. wolf8 = a blight wolf pack, scar8 = Old Scar, grey8 = Greyfang.
_d8=("const _A=curArea();if(_A){_A.tint=_A.tint||'film';AREA_TINT[_A.tint]=Object.assign({col:'0,0,0'},AREA_TINT[_A.tint],{amb:0.86})}"  # lit up so the looks read
  "P.x=m.x+40;P.y=m.y-2;P.dir=-1;P.tx=null;m.state='chase';m.threat={p:999,pet:0};m.atk=0.6;W.god=1;"
  "F.forEach(o=>{o.hp=o.maxhp=9999;o.howled=true;o.state='chase';o.threat={p:999,pet:0};o.atk=0.3+F.indexOf(o)*0.45});"
  "const T=(x,y)=>()=>{P.x=x();P.y=y();P.tx=null};"
  "W.acts=[[48,T(()=>m.x-28,()=>m.y-2)],[100,T(()=>m.x,()=>m.y-30)],[152,T(()=>m.x,()=>m.y+28)],"
  "[204,()=>{P.tx=P.x+60;P.ty=P.y+42}],[262,()=>{P.tx=P.x-70;P.ty=P.y-50}],[330,()=>{P.tx=P.x;P.ty=P.y-50}],[380,()=>{P.tx=P.x+60;P.ty=P.y}]];W.n=420;")
_ar="G.mobs.forEach(o=>o.dead=true);const ax=724,ay=488;"  # Wolfwood's one open clearing (no trees in 160 x 120 px)
SETUP['wolf8']=_ar+"const F=[arenaMob('wolf',9,ax,ay,'pk'),arenaMob('wolf',9,ax-30,ay-24,'pk'),arenaMob('wolf',9,ax-34,ay+26,'pk')],m=F[0];"+_d8
SETUP['scar8']=_ar+"const m=arenaMob('oldscar',11,ax,ay),F=[m];"+_d8
SETUP['grey8']=_ar+"const m=arenaMob('greyfang',11,ax,ay),F=[m];"+_d8
AREA['wolf8']=AREA['scar8']=AREA['grey8']='wolfwood'
# W5 in the game (Dec 13): the same walk-around for the boar, the small rats, the big rats, Gnawbone and the beetles.
for _k,_f in {'boar8':"[arenaMob('boar',9,ax,ay)]",'rat8':"[arenaMob('trat',3,ax,ay,'pk'),arenaMob('rat',3,ax-26,ay-20,'pk'),arenaMob('crat',3,ax-28,ay+22,'pk')]",
    'brat8':"[arenaMob('brat',5,ax,ay,'pk'),arenaMob('palerat',5,ax-34,ay+22,'pk')]",'gnaw8':"[arenaMob('gnaw',6,ax,ay)]",
    'beetle8':"[arenaMob('beetle',3,ax,ay,'pk'),arenaMob('ironshell',3,ax-40,ay+26,'pk')]"}.items():
  SETUP[_k]=_ar+"const F="+_f+",m=F[0];"+_d8;AREA[_k]='wolfwood'
# ID1 in the game (Dec 14): idles on the 8-direction side stands. idle8 = boar, big rat, Pale Rat, Gnawbone, Ironshell standing
# side-on (top row facing right, bottom row facing left), then the boar and Gnawbone stroll off (out of a fight) with the
# loop carrying on over the walk where the steps don't move it. kingstroll = the Skeleton King strolling, head held off.
_lit="const _A=curArea();if(_A){_A.tint=_A.tint||'film';AREA_TINT[_A.tint]=Object.assign({col:'0,0,0'},AREA_TINT[_A.tint],{amb:0.86})}"
SETUP['idle8']=_ar+_lit+("const F=[['boar',ax-50,ay-30,1],['brat',ax+10,ay-30,1],['gnaw',ax+60,ay-30,1],['palerat',ax-50,ay+20,-1],['ironshell',ax+5,ay+20,-1],['gnaw',ax+62,ay+20,-1]]"
  ".map(([t,x,y,d])=>{const o=arenaMob(t,9,x,y);o.aloof=true;o.dir=d;o.state='idle';o.wx=o.x;o.wy=o.y;o.wt=999;o.hx=x+(d>0?3:7);o.hy=y;return o});"
  "P.x=ax;P.y=ay+70;P.tx=null;W.god=1;W.acts=[[120,()=>{F[0].wx=F[0].x+46;F[2].wx=F[2].x-60;F[5].wx=F[5].x-60}]];W.n=230;")
AREA['idle8']='wolfwood'
SETUP['kingstroll']=_lit+("const m=G.mobs.find(m=>m.def.boss);G.mobs.forEach(o=>{if(o!==m)o.dead=true});m.aloof=true;m.state='idle';m.wt=999;m.wx=m.x;m.wy=m.y;"
  "P.x=m.x-10;P.y=m.y+50;P.tx=null;const x0=m.x;W.god=1;W.acts=[[20,()=>{m.wx=x0+40}],[95,()=>{m.wx=x0-10}],[170,()=>{m.wx=x0+40}]];W.n=240;")
# FROG1 (Art 2, Dec 14): the frog on its rock in the Marsh pond. You walk up, it croaks, jumps in; you back off and it
# swims home and crawls out onto the rock. True speed, croak and waits inside the game's own ranges.
SETUP['frogrock']=("G.mobs.forEach(o=>o.dead=true);const F=areaCritters(curArea()).find(c=>c.rock);F.croak=0.9;P.x=206;P.y=140;P.dir=-1;P.tx=null;W.god=1;"
  "W.focus={x:172,y:98};W.acts=[[60,()=>{P.tx=192;P.ty=72}],[150,()=>{P.tx=207;P.ty=144}]];W.crop=[124,108];W.n=430;")
AREA['frogrock']='crossroads'
# CR1 (Art 2, Dec 14): crows leave off the screen and fly back in to land. Only the time away is shortened (CROW_T.wait). crowperch: the
# gravedigger's corner; crowground: the crossroads; crowveer: you walk back under the perch while they come in, then leave again.
_crow="G.mobs.length=0;areaCritters(curArea());P.tx=null;W.god=1;CROW_T.wait=[0.5,1.3];CROW_T.retry=[1,1.6];W.focus=P;"
SETUP['crowperch']=_crow+"P.x=1.7*16;P.y=13.4*16;P.dir=1;W.crop=[260,240];W.acts=[[25,()=>{P.tx=2.5*16;P.ty=11*16}],[100,()=>{P.tx=1.8*16;P.ty=15.4*16}]];W.n=330;"
SETUP['crowveer']=_crow+"P.x=1.7*16;P.y=12.6*16;P.dir=1;W.crop=[260,240];W.acts=[[10,()=>{P.tx=2.5*16;P.ty=11*16}],[60,()=>{P.tx=1.8*16;P.ty=15.2*16}],[132,()=>{P.tx=2.5*16;P.ty=11*16}],[250,()=>{P.tx=1.8*16;P.ty=15.6*16}]];W.n=420;"
SETUP['crowground']=_crow+"P.x=19.6*16;P.y=30.4*16;P.dir=-1;W.crop=[260,240];W.acts=[[20,()=>{P.tx=17*16;P.ty=30*16}],[75,()=>{P.tx=20.6*16;P.ty=30.6*16}]];W.n=330;"
AREA['crowperch']=AREA['crowveer']='graveyard';AREA['crowground']='crossroads'
# ED1 (Art 2, Dec 14): the walk across the crossroads / Wolfwood border and back, and Greyfang on his loop past his own prints.
_walk="P.tx=null;W.god=1;W.focus=P;W.crop=[176,220];W.calm=()=>G.mobs.forEach(m=>{m.aloof=true});W.calm();"
# ED1 one for one (Dec 14): one tap on a spot past the border, and he walks straight through to it.
_tap="buildArea('crossroads');buildArea('wolfwood');const tap=(x,y)=>{const g=walkGoal(P,x*16,y*16);g.raw=[x*16,y*16];P.tx=g.x;P.ty=g.y;P.tapGoal=g};"
SETUP['entrancein']=_walk+_tap+"P.x=26.3*16;P.y=7.5*16;W.acts=[[8,()=>tap(25.6,-4.5)]];for(let i=20;i<200;i+=4)W.acts.push([i,W.calm]);W.n=215;"
SETUP['entranceback']=_walk+_tap+"P.x=56.6*16;P.y=40.5*16;W.acts=[[8,()=>tap(56.8,52.5)]];for(let i=20;i<200;i+=4)W.acts.push([i,W.calm]);W.n=215;"
# ED1 (2), Wolfwood / chapel (v0.578): north into the chapel grounds and back again in one take.
SETUP['chapelborder']=_walk+_tap.replace("'crossroads'","'chapel'")+"P.x=40*16;P.y=9*16;W.acts=[[8,()=>tap(39.6,-6)],[175,()=>tap(28,46)]];for(let i=12;i<340;i+=4)W.acts.push([i,W.calm]);W.n=345;"
AREA['chapelborder']='wolfwood';CLASS['chapelborder']='warrior'
# ED1 (2), crossroads / graveyard, the first east/west one: along the road and through the gate, back out again, and a wade across by the creek.
_gtap=_tap.replace("'wolfwood'","'graveyard'")
SETUP['gravein']=_walk+_gtap+"P.x=8.6*16;P.y=31*16;W.acts=[[8,()=>tap(-2.1,31.2)],[172,()=>tap(39.4,33.1)]];for(let i=12;i<240;i+=4)W.acts.push([i,W.calm]);W.n=236;"
SETUP['graveback']=_walk+_gtap+"P.x=39.5*16;P.y=33.3*16;W.acts=[[8,()=>tap(43.6,36)],[84,()=>tap(54.4,36.2)]];for(let i=12;i<250;i+=4)W.acts.push([i,W.calm]);W.n=245;"
SETUP['gravecreek']=_walk+_gtap+"P.x=4.5*16;P.y=16.6*16;W.acts=[[8,()=>tap(-2.5,19.4)],[130,()=>tap(51,21.6)]];for(let i=12;i<260;i+=4)W.acts.push([i,W.calm]);W.n=255;"
AREA['gravein']=AREA['gravecreek']='crossroads';AREA['graveback']='graveyard';CLASS['gravein']=CLASS['graveback']=CLASS['gravecreek']='warrior'
# ED1 (Dec 15), the last two borders: the town gate in and back out, and the graveyard's north road into Wolfwood and back.
_ttap=_tap.replace("'wolfwood'","'town1'")+"W.where=[];W.crop=[190,300];"
SETUP['gatein']=_walk+_ttap+"P.x=26*16;P.y=35.5*16;W.acts=[[8,()=>tap(26,48.5)],[150,()=>tap(21,-5)]];for(let i=12;i<300;i+=4)W.acts.push([i,W.calm]);W.n=290;"
SETUP['wolfroad']=_walk+_tap.replace("'crossroads'","'graveyard'")+"W.crop=[190,300];P.x=30.8*16;P.y=7.5*16;W.acts=[[8,()=>tap(32.4,-4.6)],[165,()=>tap(17,47)]];for(let i=12;i<330;i+=4)W.acts.push([i,W.calm]);W.n=320;"
AREA['gatein']='crossroads';AREA['wolfroad']='graveyard';CLASS['gatein']=CLASS['wolfroad']='warrior'
SETUP['greytracks']=("const m=G.mobs.find(m=>m.sp&&m.sp.route);P.x=44*16;P.y=26.6*16;P.tx=null;P.dir=-1;W.god=1;G.mobs.forEach(o=>{o.aloof=true;if(o!==m)o.dead=true});"
  "m.x=45*16;m.y=21.6*16;m.state='idle';m.ri=4;W.focus={x:43*16,y:24.6*16};W.crop=[170,130];W.n=260;")
AREA['entrancein']='crossroads';AREA['entranceback']='wolfwood';AREA['greytracks']='wolfwood'
CLASS['entrancein']=CLASS['entranceback']='warrior'
# ED1 (Dec 15): the next area's monsters, seen before you cross. Walk up, look, walk over; then a wolf chases you back out and walks home.
_past="P.tx=null;W.god=1;W.focus=P;W.crop=[190,300];"+_tap+"W.pre=45;"
SETUP['bordermobs']=_past+"P.x=26.3*16;P.y=8*16;W.acts=[[6,()=>tap(25.8,1.6)],[115,()=>tap(25.6,-3.6)]];W.n=230;"
SETUP['borderchase']=_past+("P.x=56.4*16;P.y=42.4*16;const w=G.mobs.filter(m=>m.type==='wolf').sort((a,b)=>dist(a,P)-dist(b,P))[0];w.x=P.x-40;w.y=P.y-22;"
  "W.acts=[[6,()=>engage(w)],[20,()=>tap(56.8,48.4)]];W.n=190;")
AREA['bordermobs']='crossroads';AREA['borderchase']='wolfwood';CLASS['bordermobs']=CLASS['borderchase']='warrior'
# CR1 part 2 (Art 2, Dec 14): the rabbit and the deer bolt into real cover, stay hidden, and wander back out of it. Only the time away is
# shortened (FUR_T wait). You walk up, stand a moment, and back off.
_fur=("G.mobs.length=0;P.tx=null;W.god=1;FUR_T.rabbit.wait=FUR_T.deer.wait=[1.2,1.2];const fc=areaCritters(curArea()).filter(c=>c.kind==='%s')[%d];furReady(curArea(),fc,true);"
  "const _A=curArea();_A.tint=_A.tint||'film';AREA_TINT[_A.tint]=Object.assign({col:'0,0,0'},AREA_TINT[_A.tint]);AREA_TINT[_A.tint].amb=FUR_AMB;").replace('FUR_AMB',os.environ.get('FILM_AMB','0.86'))  # a little lighter than the night, so small dark animals read
SETUP['rabbit']=_fur.replace('%s','rabbit').replace('%d','3')+"P.x=fc.hx+62;P.y=fc.hy+18;P.dir=-1;fc.hop=9;fc.nib=1.5;W.crop=[200,170];W.focus={x:fc.hx+14,y:fc.hy-14};W.acts=[[25,()=>{P.tx=fc.hx+30;P.ty=fc.hy+14}],[100,()=>{P.tx=fc.hx+62;P.ty=fc.hy-4}],[130,()=>{P.tx=fc.hx+80;P.ty=fc.hy-46}]];W.n=440;"
SETUP['deer']=_fur.replace('%s','deer').replace('%d','0')+"P.x=fc.hx-56;P.y=fc.hy+78;P.dir=1;fc.hop=9;W.crop=[230,166];W.focus={x:fc.hx+2,y:fc.hy+18};W.acts=[[25,()=>{P.tx=fc.hx-14;P.ty=fc.hy+40}],[150,()=>{P.tx=fc.hx-90;P.ty=fc.hy+80}]];W.n=600;"
VIEW={'rabbit':(1100,780,1),'deer':(1300,840,1)}  # a wide screen, so the whole dash and the way back fit in one still frame
AREA['rabbit']='crossroads';AREA['deer']='wolfwood';CLASS['rabbit']=CLASS['deer']='druid'
# M8 (Art 2, Dec 15): the crypt skeleton in 8 directions, as in the game. He fights you on all four sides, then follows you
# round the crypt's biggest open floor.
SETUP['skel8']=("G.mobs.forEach(o=>o.dead=true);let best=[0,0,0];const Z=curArea();for(let y=80;y<Z.h*16-80;y+=8)for(let x=80;x<Z.w*16-80;x+=8){let r=0;"
    "while(r<96&&[0,1,2,3,4,5,6,7].every(i=>!blocked(x+Math.cos(i*0.785)*(r+8),y+Math.sin(i*0.785)*(r+8))))r+=8;if(r>best[0])best=[r,x,y]}"
    "const ax=best[1],ay=best[2];W.room=best;const m=arenaMob('cskel',5,ax,ay),F=[m];"+_d8+"W.focus={get x(){return (m.x+P.x)/2},get y(){return (m.y+P.y)/2-8}};W.crop=[150,130];")
AREA['skel8']='crypt'
# M8 (Dec 15): the zombie and the Skeleton King (head on, then headless) the same way. The King's Bone Throw is held back, and for the
# headless one the head-rip has already happened (its bats are left out).
SETUP['dead8']=SETUP['skel8'].replace("'cskel',5","'dead',5")
SETUP['king8']=SETUP['skel8'].replace("arenaMob('cskel',5,ax,ay)","arenaMob('boss1',7,ax,ay)").replace("W.crop=[150,130]","m.added=true;m.bolt=999;W.crop=[170,150]")
SETUP['king8h']=SETUP['king8'].replace("m.added=true;","m.added=true;m.kh={e:9,n:0,want:0,out:true,bats:[]};")
# His Bone Throw from three sides (he turns to you), then a stroll with the head pop.
SETUP['kingbone']=SETUP['king8'].replace("m.bolt=999","m.bolt=0.2")+("const N=()=>{m.bolt=0.01;m.atk=2};W.acts=[[0,()=>{P.x=m.x+70;P.y=m.y+40;P.tx=null}],[84,()=>{P.x=m.x-70;P.y=m.y-6;N()}],[170,()=>{P.x=m.x+4;P.y=m.y+70;N()}],[256,()=>{P.x=m.x;P.y=m.y-60;N()}]];"
  "for(let i=0;i<344;i+=1)W.acts.push([i,()=>{if(!m.casting)m.root=99;else m.root=99}]);W.crop=[200,190];W.n=340;")
SETUP['kingstroll']=SETUP['king8']+"P.x=m.x+30;P.y=m.y+80;m.state='idle';m.threat={p:0,pet:0};m.aloof=true;m.lv=1;const path=[[40,0],[40,40],[0,60],[-40,40],[-40,0],[0,-20]];W.focus=m;W.acts=[];const x0=m.x,y0=m.y;for(let i=0;i<360;i++)W.acts.push([i,()=>{const q=path[Math.floor(i/60)],dx=x0+q[0]-m.x,dy=y0+q[1]-m.y,d=Math.hypot(dx,dy);m.state='idle';if(d>1){m.x+=dx/d*0.6;m.y+=dy/d*0.6;m.walk+=1/30*1.1;m.dir=dx<0?-1:1}}]);W.crop=[110,100];W.n=360;"
SETUP['bride8']=SETUP['skel8'].replace("'cskel',5","'bride',5").replace("W.crop=[150,130]","m.addsDone=1;W.crop=[150,130]") # the Weeping Bride
SETUP['bridewail']=SETUP['bride8']+"W.acts=[[20,()=>{m.addsDone=0;m.hp=m.maxhp*0.49}]];W.crop=[200,170];W.n=210;" # she wails and her dead come up
SETUP['zealot8']=SETUP['skel8'].replace("'cskel',5","'zealot',10").replace("W.crop=[150,130]","W.crop=[110,96]") # the chapel cult's zealot
SETUP['brideatk']=SETUP['bride8']+("const x0=m.x,y0=m.y,Q=[[26,-2],[-26,-2],[0,26],[0,-26]];m.spd=0;W.acts=[];" # BRIDE1: one claw attack to each side, close up
  "Q.forEach((q,i)=>W.acts.push([i*54,()=>{m.x=x0;m.y=y0;P.x=x0+q[0];P.y=y0+q[1];P.tx=null;m.state='chase';m.atk=0.8}]));W.focus={x:x0,y:y0-10};W.crop=[90,84];W.n=216;")
for _k in ('bridewail','brideatk','zealot8','bride8','dead8','king8','king8h','kingbone','kingstroll'): AREA[_k]='crypt'
# CULT8 (Art 1, Dec 20): the rest of the chapel cult in 8 directions in the game, two at a time on the chapel's most open spot, at the
# game's true light (owner, Dec 18: never brightened): you step round them (left, behind, in front) and walk off so they follow every way.
_d8true=_d8.split("{amb:0.86})}",1)[1]
_open8=SETUP['skel8'][:SETUP['skel8'].index("const m=arenaMob")]
for _k,(_a,_b) in {'cult8a':('chanter','mender'),'cult8b':('summoner','deacon'),'cult8c':('acolyte','ashcaller')}.items():
  SETUP[_k]=_open8+("const m=arenaMob('%s',14,ax,ay),F=[m,arenaMob('%s',14,ax+6,ay+22)];F.forEach(o=>{o.noLoot=1;o.aloof=false});"%(_a,_b))+_d8true+\
    "W.focus={get x(){return (m.x+P.x)/2},get y(){return (m.y+P.y)/2-8}};W.crop=[160,130];"
  AREA[_k]='chapel';CLASS[_k]='warrior'
# CR1 (Art 2, Dec 15): the graveyard tower's bell swings as it tolls; you walk behind the tower as it dies down. The audio
# clock follows the film's, and the toll's wait is cut short. With its sound: film_sound.py belltoll.
SETUP['belltoll']=("G.mobs.forEach(o=>o.dead=true);const o=curArea().objs.find(o=>o.kind==='bell_tower');P.x=(o.x+1)*16+2;P.y=(o.y+4)*16+2;P.dir=1;P.tx=null;W.god=1;"
  "W.focus={x:(o.x+1.5)*16,y:o.y*16+16};W.crop=[80,120];sfxOn=()=>true;audioWake();const a0=actx.currentTime,t0=time;"
  "Object.defineProperty(actx,'currentTime',{get:()=>a0+time-t0});Object.defineProperty(actx,'state',{get:()=>'running'});ambStart('graveyard');"
  "const k=ambNow.A0.spots.findIndex(s=>s.s==='amb_gy_bell');ambNow.next[k]=actx.currentTime+2.5;"
  "W.acts=[[260,()=>{P.x=(o.x+1.4)*16;P.y=o.y*16-6}]];W.n=450;")
AREA['belltoll']='graveyard';CLASS['belltoll']='druid'
# MALREC2 (Art 2, Dec 16): his entrance, his first half, breaking open, his second half. The player steers himself round the fires
# at walking speed: he looks a second ahead and takes the clearest way (DODGE), so a clip also shows the moves can be walked through.
_DODGE="""P.lvl=15;P.maxhp=P.hp=400;const m=G.mobs.find(m=>m.type==='malrec');G.mobs.forEach(o=>{if(o!==m)o.dead=true});W.hits=0;W.god=1;W.focus={x:272,y:104};W.crop=[272,172];
const pr=[0,0];const DODGE=f=>{if(P.dead)return;const F=m.mf,C=[];if(!F)return;const dr=[(F.r[0]-pr[0])*30,(F.r[1]-pr[1])*30];pr[0]=F.r[0];pr[1]=F.r[1];if(f%4)return;
  const mv=F.mv,out=mv&&mv.t>malPull(mv)*0.6,lap=mv?F.lapN||MFT[mv.k].lap:3;let best=null;
  for(let k=-1;k<16;k++){const a=k*Math.PI/8,vx=k<0?0:Math.cos(a)*34,vy=k<0?0:Math.sin(a)*34;let near=40;
    for(let h=0.1;h<1.05;h+=0.1){const x=P.x+vx*h,y=P.y+vy*h;if(out)for(let i=0;i<F.o.length;i++){const p=i>>1,r=Math.max(15,F.r[p]+dr[p]*h),q=F.a[p]+(i&1)*Math.PI+(p?-1:1)*6.283/lap*h;near=Math.min(near,Math.hypot(x-m.x-r*Math.cos(q),y-m.y-2-r*malSq(r)*Math.sin(q)))}}
    const x=P.x+vx*0.4,y=P.y+vy*0.4;if(Math.hypot((x-m.x)/1.2,y-m.y)<22||x<170||x>374||y<70||y>172)near-=60;
    const s=Math.min(near,24)-0.05*Math.hypot(x-m.x-(W.sx||6),y-m.y-34)-(k<0?0:0.3);if(!best||s>best[0])best=[s,k,vx,vy]}
  if(best[1]<0){P.tx=null}else{P.tx=P.x+best[2]*0.5;P.ty=P.y+best[3]*0.5}};
const each=fn=>{W.acts=W.acts||[];for(let i=0;i<W.n;i++)W.acts.push([i,()=>fn(i)])};const up=()=>{run.malStage=4;m.ent=null;m.entSeen=1;m.state='chase';m.threat={p:999,pet:0}};m.lv=15;"""
SETUP['malpray']=_DODGE+"run.malStage=0;m.entSeen=0;P.x=272;P.y=180;P.tx=null;W.n=230;W.focus={x:264,y:92};W.crop=[160,118];W.acts=[[70,()=>{P.tx=272;P.ty=120}]];"
# malentA (Art 1, Dec 19): take A "hauled up" in the game: the heap at the altar, you walk up, he is hauled up, the candles ripple, a beat of the fight.
SETUP['malentA']=_DODGE+"run.malStage=0;m.entSeen=0;m.ent=null;P.x=m.x+6;P.y=m.y+88;P.tx=null;W.n=200;W.focus={x:m.x,y:m.y-14};W.crop=[176,120];W.acts=[[36,()=>{P.tx=m.x+6;P.ty=m.y+40}]];"
SETUP['malone']=_DODGE+"up();m.x=272;m.y=99;P.x=278;P.y=125;malF(m).sc=6;m.bolt=99;m.wakes=2;W.n=560;P.target=null;each(f=>DODGE(f));"
SETUP['malbreak']=_DODGE+"up();m.x=272;m.y=99;P.x=278;P.y=132;m.bolt=99;W.n=260;W.acts=[[30,()=>{m.hp=m.maxhp*0.49}]];"
# maltwo: the Warrior fights back (he can be hit all through the second half); his health is walked down so the candles go out one by one.
SETUP['maltwo']=_DODGE+("up();m.x=272;m.y=99;P.x=278;P.y=124;m.bolt=99;m.maxhp=99999;m.hp=m.maxhp*0.51;W.nums=1;W.n=860;W.focus={x:272,y:100};W.crop=[230,172];W.weapon=Object.keys(ITEMS).find(k=>ITEMS[k].wt===CLASS_WEAPON[CLS][0]&&ITEMS[k].look===2);"
  "each(f=>{P.target=m;if(f===24)m.hp=m.maxhp*0.499;if(f>190)m.hp=Math.max(m.maxhp*0.04,m.hp-m.maxhp*0.00085);const mv=m.mf&&m.mf.mv;if(mv&&mv.t>0.5)DODGE(f);else if(dist(P,m)>27){if(f%8===0){P.tx=m.x+5;P.ty=m.y+24}}else{P.tx=null;if(f%40===10){P.gcd=0;P.cds.strike=0;cast(ABI.strike,true)}}});")
SETUP['maldie']=_DODGE+"up();m.x=272;m.y=99;P.x=290;P.y=122;m.bolt=99;m.hp=m.maxhp*0.49;W.pre=170;W.n=210;W.focus={x:272,y:92};W.crop=[210,124];W.acts=[[25,()=>killMob(m)]];"
# malfire: his fires close up: at rest, thrown by each arm in turn, the start of the sweep.
# Owner, Dec 19 02:56: two orbs only; from half health the same pair sweeps faster and more often (sweep2). Break, then the first fast sweep.
# MALREC10 (Dec 19): a circling fire burns you at rest; his Ash Bolt thrown as a fireball from across the room; the faster ring as the arms tear out
SETUP['malrest']=_DODGE+"up();m.x=272;m.y=99;P.x=304;P.y=101;P.dir=-1;m.bolt=99;malF(m).sc=99;m.root=99;m.atk=99;W.god=0;W.nums=1;W.focus={x:282,y:70};W.crop=[132,100];W.n=150;P.target=null;"
SETUP['malfling']=_DODGE+"up();m.x=272;m.y=99;P.x=360;P.y=118;P.dir=-1;malF(m).sc=99;m.root=99;m.bolt=0.05;W.god=0;W.nums=1;W.focus={x:318,y:72};W.crop=[180,104];W.n=100;P.target=null;"
SETUP['maltear']=_DODGE+"up();m.x=272;m.y=99;P.x=272;P.y=140;m.bolt=99;malF(m).sc=99;W.focus={x:272,y:80};W.crop=[140,116];W.n=210;W.acts=[[20,()=>{m.hp=m.maxhp*0.49}]];P.target=null;"
# probe (no clip needed): counts every time a fire swaps in front of / behind him while overlapping his body (that reads as clipping through the robe)
_PROBE="const st={flips:0,bad:0,worst:0,fr:0};const last=[null,null];each(f=>{if(f===W.n-6)log('PROBE '+JSON.stringify(st));const F=m.mf;if(!F||!F.o||!m.malP)return;st.fr++;F.o.forEach((o,i)=>{const bk=o.y<m.y+2;let ov=0;const X=Math.round(o.x),Y=Math.round(o.y-o.h);for(let dy=-6;dy<=6;dy++)for(let dx=-6;dx<=6;dx++)if(dx*dx+dy*dy<=36&&malCovers(m,X+dx,Y+dy))ov++;if(last[i]!==null&&last[i]!==bk){st.flips++;if(ov>0){st.bad++;st.worst=Math.max(st.worst,ov)}}last[i]=bk})});"
SETUP['malprobe1']=_DODGE+"up();m.x=272;m.y=99;P.x=272;P.y=150;m.bolt=99;malF(m).sc=3;W.n=900;W.crop=[40,40];P.target=null;"+_PROBE
SETUP['malprobe2']=_DODGE+"up();m.x=272;m.y=99;P.x=272;P.y=150;m.bolt=99;m.maxhp=99999;m.hp=m.maxhp*0.49;malF(m).sc=3;W.n=900;W.crop=[40,40];P.target=null;"+_PROBE
# MALREC11 draft: the flow (owner Dec 19 16:06): fires breathing out and in together; first half, second half
SETUP['malcaster']=_DODGE+"up();m.x=272;m.y=99;P.x=298;P.y=166;P.dir=-1;m.bolt=99;malF(m).sc=99;m.root=99;m.atk=99;W.god=0;W.nums=1;W.focus={x:300,y:100};W.crop=[230,170];W.n=500;P.target=null;W.acts=[[250,()=>{P.x=356;P.y=100}]];"
SETUP['malreach']=_DODGE+"up();m.x=272;m.y=99;P.x=298;P.y=166;m.bolt=99;malF(m).sc=99;m.root=99;m.atk=99;W.n=300;W.crop=[40,40];P.target=null;const st={dy:0,dx:0,k:0,hp:0};each(f=>{const F=m.mf;if(f===W.n-6)log('REACH '+JSON.stringify(st));if(!F||!F.o)return;st.k=Math.max(st.k,F.flk||0);F.o.forEach(o=>{st.dy=Math.max(st.dy,Math.round(o.y-m.y));st.dx=Math.max(st.dx,Math.round(Math.abs(o.x-m.x)))});st.near=Math.min(st.near||99,...F.o.map(o=>Math.round(Math.hypot(P.x-o.x,P.y-o.y))))});"
# coverage probe (MALREC11 round 2): how often a fire passes within its hit size of a player standing still at each distance, in front and to his side, over 30 s
SETUP['malcover']=_DODGE+"up();if(W.p2)m.hp=m.maxhp*0.49;m.x=272;m.y=99;P.x=272;P.y=190;m.bolt=99;malF(m).sc=99;m.root=99;m.atk=99;W.n=900;W.crop=[40,40];P.target=null;const D=[24,30,36,44,52,62,72,84],st={};D.forEach(d=>{st['s'+d]=0;st['f'+d]=0});const cd={};each(f=>{const F=m.mf;if(f===W.n-6)log('COVER '+JSON.stringify(st));if(!F||!F.o)return;D.forEach(d=>{[['s',m.x+d,m.y+2],['f',m.x,m.y+2+Math.round(d*0.85)]].forEach(([k,x,y])=>{const K=k+d;cd[K]=(cd[K]||0)-1/30;if(cd[K]<=0&&F.o.some(o=>Math.hypot(x-o.x,y-o.y)<10)){st[K]++;cd[K]=1}})})});"
SETUP['malcover2']=SETUP['malcover'].replace('up();','up();m.maxhp=99999;m.hp=m.maxhp*0.49;W.pre=175;')
SETUP['malflingl']=_DODGE+"up();m.x=272;m.y=99;P.x=184;P.y=118;P.dir=1;malF(m).sc=99;m.root=99;m.bolt=0.05;MFT.flow.on=0;W.god=0;W.nums=1;W.focus={x:228,y:72};W.crop=[180,104];W.n=100;P.target=null;"
SETUP['malflow3']=_DODGE+"up();m.x=272;m.y=99;P.x=340;P.y=104;P.dir=-1;m.bolt=99;malF(m).sc=99;m.root=99;m.atk=99;W.god=0;W.nums=1;W.focus={x:272,y:100};W.crop=[230,170];W.n=600;P.target=null;"
SETUP['malflow1']=_DODGE+"MFT.flow.on=1;up();m.x=272;m.y=99;P.x=292;P.y=118;P.dir=-1;m.bolt=99;malF(m).sc=14;W.god=0;W.nums=1;W.focus={x:272,y:84};W.crop=[200,150];W.n=600;P.target=null;"
SETUP['malflow2']=_DODGE+"MFT.flow.on=1;up();m.x=272;m.y=99;P.x=292;P.y=118;P.dir=-1;m.bolt=99;m.maxhp=99999;m.hp=m.maxhp*0.49;W.pre=175;malF(m).sc=99;W.god=0;W.nums=1;W.focus={x:272,y:84};W.crop=[200,150];W.n=360;P.target=null;"
SETUP['malsweep2']=_DODGE+"up();m.x=272;m.y=99;P.x=286;P.y=126;m.bolt=99;m.hp=m.maxhp*0.49;W.pre=175;W.focus={x:272,y:100};W.crop=[230,160];W.n=300;P.target=null;each(f=>DODGE(f));"
SETUP['malfire']=_DODGE+"up();m.x=272;m.y=99;P.x=286;P.y=126;malF(m).sc=4;m.bolt=99;m.wakes=2;W.focus={x:272,y:94};W.crop=[170,120];W.n=260;P.target=null;each(f=>DODGE(f));"
for _k in ('malfire','malsweep2','malpray','malentA','malone','malbreak','maltwo','maldie','malrest','malfling','maltear','malprobe1','malprobe2','malflow1','malflow2','malcaster','malreach','malcover','malcover2','malflingl','malflow3'): AREA[_k]='dungeon1_f2'; CLASS[_k]='warrior'; VIEW[_k]=(1200,1500,1)
# The chapel cult's new looks in the game (Art 2, Dec 16). cultline: all six idling in the chapel; cultfight: a real camp against a Warrior;
# tallow: Brother Tallow, Ember Brand under you, a wisp born from his hands, his Ember Bolt as you step off, his death. cultcheck: every picture of every one, for checking.
_chap="P.tx=null;W.god=1;{const _A=curArea();AREA_TINT[_A.tint]=Object.assign({},AREA_TINT[_A.tint],{amb:0.78})}"  # lifted a little so the looks read
SETUP['cultline']=("G.mobs.forEach(o=>o.dead=true);const ax=27.5*16,ay=25.2*16;"+_chap+"['zealot','ashcaller','chanter','mender','summoner','deacon'].forEach((t,i)=>{const o=arenaMob(t,12,ax-95+i*38,ay);o.aloof=true;o.dir=1;o.state='idle';o.wt=999;o.wx=o.x;o.wy=o.y});"
  "P.x=ax;P.y=ay+110;W.focus={x:ax,y:ay-17};W.crop=[236,58];W.pre=10;W.n=115;")
SETUP['cultfight']=("const z=G.mobs.find(m=>m.type==='zealot'&&Math.abs(m.hx/16-14)<1.2&&Math.abs(m.hy/16-31)<1.2),F=G.mobs.filter(m=>m.sp.group&&m.sp.group===z.sp.group);G.mobs.forEach(o=>{if(F.indexOf(o)<0)o.dead=true});"
  "P.lvl=12;P.x=z.x+44;P.y=z.y+8;P.dir=-1;P.tx=null;W.weapon=Object.keys(ITEMS).find(k=>ITEMS[k].wt===CLASS_WEAPON[CLS][0]&&ITEMS[k].look===2);W.god=1;"
  +_chap+"F.forEach(o=>{o.maxhp=9999;o.hp=9999;o.noLoot=1});const c=F.find(o=>o.type==='chanter'),a=F.find(o=>o.type==='ashcaller');c.x=P.x+46;c.y=P.y-4;a.x=P.x-4;a.y=P.y-27;a.root=99;W.focus={x:P.x+2,y:P.y-12};W.crop=[150,104];engage(z);F.forEach(o=>{if(o.type!=='zealot'){o.atk=0.8}});"
  "const hit=t=>()=>{const m=F.find(o=>o.type===t&&!o.dead);if(m){P.target=m;P.gcd=0;P.cds.strike=0;cast(ABI.strike,true)}};W.acts=[];"
  "[40,75,110,145].forEach(f=>W.acts.push([f,hit('zealot')]));W.acts.push([150,()=>killMob(F.find(o=>o.type==='zealot'))]);[190,225].forEach(f=>W.acts.push([f,hit('chanter')]));W.acts.push([262,()=>{a.root=0}]);"
  "W.acts.push([260,()=>killMob(F.find(o=>o.type==='chanter'))]);[285,315].forEach(f=>W.acts.push([f,hit('ashcaller')]));W.acts.push([330,()=>killMob(F.find(o=>o.type==='ashcaller'))]);W.n=390;")
SETUP['tallow']=("const m=G.mobs.find(m=>m.type==='acolyte'&&!m.dead)||spawnRare(curArea());G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.lvl=14;P.x=m.x+34;P.y=m.y+10;P.dir=-1;P.tx=null;m.maxhp=m.hp=9999;m.noLoot=1;"+_chap+
  "W.weapon=Object.keys(ITEMS).find(k=>ITEMS[k].wt===CLASS_WEAPON[CLS][0]&&ITEMS[k].look===2);W.god=1;W.focus={x:m.x+14,y:m.y-4};W.crop=[160,112];m.brandCd=2.6;m.birthCd=6;m.bolt=99;engage(m);"
  "const hit=()=>{const w=G.mobs.find(o=>o.type==='wisp'&&!o.dead)||m;P.target=w;P.gcd=0;P.cds.strike=0;cast(ABI.strike,true)};W.acts=[[92,()=>{P.tx=m.x+26;P.ty=m.y+34}],[132,()=>{P.tx=m.x+22;P.ty=m.y+6}]];"
  "[40,70,160,235].forEach(f=>W.acts.push([f,hit]));W.acts.push([225,()=>{m.bolt=0.01}],[238,()=>{P.tx=W.focus.x+44;P.ty=W.focus.y+38}],[305,()=>G.mobs.forEach(o=>{if(o.type==='wisp'&&!o.dead)killMob(o)})],[345,hit],[350,()=>killMob(m)]);W.n=450;")
# Question 34 (Art 1, Dec 20, "fix both"): at the game's true light (no _chap lift), one monster per clip (owner, Dec 20).
# tallow34: Brother Tallow's Ember Brand now drawn from every side. chant34: one chanter alone, you step round him so he stops beside
# you from every side (reach 21 now, so his swinging censer no longer hangs into you).
SETUP['tallow34']=SETUP['tallow'].replace(_chap,"P.tx=null;W.god=1;");AREA['tallow34']=AREA.get('tallow','chapel')
SETUP['chant34']=_open8+"const m=arenaMob('chanter',14,ax,ay),F=[m];F.forEach(o=>{o.noLoot=1;o.aloof=false});"+_d8true+\
  "W.focus={get x(){return (m.x+P.x)/2},get y(){return (m.y+P.y)/2-8}};W.crop=[120,100];"
AREA['chant34']='chapel';CLASS['chant34']='warrior'
# CHAPEL1 (Art 1, Dec 20): the whole Ruined Chapel from above at true game pixels and light, no monsters, for the before/after
# layout mock-up. One frame. Zoom forced to 2: a 1700x1500 window shows 850x750 game pixels, the whole area; the crop takes it 1 for 1.
SETUP['chapelall']="G.mobs.forEach(o=>o.dead=true);P.x=24*16;P.y=21*16;P.tx=null;W.god=1;{const c=$('c');S=2;VW=Math.ceil(c.width/2);VH=Math.ceil(c.height/2)}W.focus={x:24*16,y:21*16};W.crop=[800,720];W.pre=20;W.n=1;"
AREA['chapelall']='chapel';VIEW['chapelall']=(1700,1500,1)
# chapelwest: the spot of his CHAPEL1 screenshot (Dec 20 02:08): the west path by the wall gap, a PC-wide view at true light.
SETUP['chapelwest']="G.mobs.forEach(o=>o.dead=true);P.x=6.5*16;P.y=23*16;P.dir=1;P.tx=null;W.god=1;{const c=$('c');S=2;VW=Math.ceil(c.width/2);VH=Math.ceil(c.height/2)}W.focus={x:8*16,y:21*16};W.crop=[480,250];W.pre=20;W.n=1;"
AREA['chapelwest']='chapel';VIEW['chapelwest']=(1700,1500,1)
# chapelcamp: the new camp clearing below the wall (CHAPEL1 draft), true light.
SETUP['chapelcamp']="G.mobs.forEach(o=>o.dead=true);P.x=20*16;P.y=34.5*16;P.dir=-1;P.tx=null;W.god=1;{const c=$('c');S=2;VW=Math.ceil(c.width/2);VH=Math.ceil(c.height/2)}W.focus={x:18*16,y:31*16};W.crop=[480,250];W.pre=20;W.n=1;"
AREA['chapelcamp']='chapel';VIEW['chapelcamp']=(1700,1500,1)
# deaconbonk: the deacon's scepter held high, then straight down on your head, from your left and then from your right.
SETUP['deaconbonk']=("G.mobs.forEach(o=>o.dead=true);P.x=27.5*16;P.y=26*16;P.dir=-1;P.lvl=15;W.weapon=Object.keys(ITEMS).find(k=>ITEMS[k].wt===CLASS_WEAPON[CLS][0]&&ITEMS[k].look===2);"+_chap+
  "const m=arenaMob('deacon',15,P.x-17,P.y,'pk');m.maxhp=m.hp=9999;m.noLoot=1;m.state='chase';m.threat={p:999,pet:0};m.atk=0.9;W.focus={x:P.x,y:P.y-18};W.crop=[110,96];"
  "W.acts=[[100,()=>{m.x=P.x+17;m.y=P.y;m.atk=0.9;P.dir=1}]];W.n=200;")
# The indoor three (mender, summoner, deacon), both ways round: each swings, the mender heals the hurt deacon, the summoner lashes, all fall.
SETUP['cultcheck']=("G.mobs.forEach(o=>o.dead=true);P.x=27.5*16;P.y=26*16;P.dir=1;W.weapon=Object.keys(ITEMS).find(k=>ITEMS[k].wt===CLASS_WEAPON[CLS][0]&&ITEMS[k].look===2);"+_chap+
  "const F=[['mender',-40,-2],['summoner',40,-2],['deacon',2,-44]].map(([t,x,y])=>{const o=arenaMob(t,14,P.x+x,P.y+y,'pk');o.maxhp=o.hp=9999;o.noLoot=1;o.state='chase';o.threat={p:999,pet:0};return o}),[a,b,c]=F;"
  "a.healCd=2;b.bolt=3;a.atk=1.2;b.atk=0.8;W.focus={x:P.x,y:P.y-14};W.crop=[130,100];W.acts=[[20,()=>{c.hp=4000}],[200,()=>killMob(a)],[225,()=>killMob(b)],[250,()=>killMob(c)]];W.n=300;")
for _k in ('cultline','cultfight','cultcheck','tallow','deaconbonk'): AREA[_k]='chapel';CLASS[_k]='warrior'
# ED1c (Art 2, Dec 18): the graveyard's headstone rows by the flooded corner, walking past the one open grave left.
SETUP['ed1cgraves']="G.mobs.forEach(o=>o.dead=true);P.x=34*16;P.y=22.6*16;P.dir=-1;P.tx=30*16;P.ty=22.6*16;W.focus={x:32*16,y:22*16};W.crop=[208,144];W.n=90;W.god=1;"
SETUP['ed1cchapel']="G.mobs.forEach(o=>o.dead=true);P.x=19*16;P.y=25*16;P.tx=null;W.focus={x:16*16,y:24.5*16};W.crop=[120,90];W.n=2;W.god=1;"
AREA['ed1cchapel']='chapel';AREA['ed1cgraves']='graveyard';VIEW['ed1cgraves']=(960,720,1)  # wide, so the camera holds the whole block of rows
# BIRD1 (Art 2, Dec 19): the crossroads songbirds (?birds). birdsground: by the two ground birds, spooked off, then back to land;
# birdsclose: the two perched on the signpost and the wagon plus one on the ground, you stay away so they sit and peck.
QS={'birdsground':'&birds','birdsclose':'&birds'}
SETUP['birdsclose']=_crow+"P.x=20.8*16;P.y=30.2*16;P.dir=-1;const B=curArea().crit.filter(c=>c.kind==='crow');[[15.1,29.7,1,1],[15.6,29.95,2,-1],[16.15,29.75,3,-1]].forEach(([x,y,l,d],i)=>{const c=B[i];c.hx=c.x=x*16;c.hy=c.y=y*16;c.look=l;c.ground=true;c.dir=d;c.st='sit';c.t=0;c.pk=0.4+i*0.5});W.focus={x:15.8*16,y:29.4*16};W.crop=[64,40];W.acts=[[120,()=>{P.tx=16.8*16;P.ty=29.9*16}],[200,()=>{P.tx=20.8*16;P.ty=30.2*16}]];W.n=600;"
AREA['birdsclose']='crossroads';VIEW['birdsclose']=(780,844,2);VIEW['birdsground']=(1200,900,2)  # wide enough to see the perch while you stand far enough off for them to come back
SETUP['birdsground']=_crow+"P.x=20.4*16;P.y=30.4*16;P.dir=-1;W.focus={x:16.1*16,y:30.4*16};W.crop=[160,100];W.acts=[[60,()=>{P.tx=16.4*16;P.ty=29.8*16}],[115,()=>{P.tx=20.4*16;P.ty=30.4*16}]];W.n=480;"
AREA['birdsground']='crossroads'
# LOOT2a (Art 2, Dec 20, draft): loot sacks by four corpses (plain, blue, pink, orb) with you standing by, at true light.
# Needs FILM_PATCH=/home/claude/out/sacks/sack_patch.js and FILM_QS='&sack=A|B|C' (run by tools/loot_sacks.py --film); '&sackwide' = one wide still to pick a spot.
# Spots are open ground picked by eye (tiles): the row of four sits on them, you stand just south of its middle.
# Lay: where each of the four corpses lies, from the spot (game pixels; the sack sits 12 px east of its corpse). The boar is
# long, so the crossroads row is spread wider; Wolfwood's clearing is narrow between the old tree and the stumps, so two by two.
_LAY={'row30':'[[-45,0],[-15,3],[15,0],[45,3]]','row38':'[[-57,0],[-19,3],[19,0],[57,3]]','sq':'[[-28,0],[16,2],[-28,18],[16,20]]','sqw':'[[-30,0],[22,2],[-30,18],[22,20]]'}
for _k,(_a,_t,_x,_y,_l) in {'sackx':('crossroads','boar',25,33.6,'sqw'),'sackg':('graveyard','rat',33,29.6,'row30'),'sackw':('wolfwood','wolf',35.6,17.2,'sq')}.items():
  SETUP[_k]=("G.mobs.forEach(o=>o.dead=true);const s=(location.search.match(/sack=(\\w+)/)||[])[1]||'A';const cx=Math.round(%s*16),by=Math.round(%s*16);window.SACKS=[];"
    "['plain','blue','pink','orb'].forEach((q,i)=>{const L=%s[i],x=cx+L[0]-6,y=by+L[1];const m=arenaMob('%s',3,x,y);m.noLoot=1;m.dir=1;killMob(m);"
    "const f=fxo[fxo.length-1];if(f&&f.k==='flip'){f.D=Object.assign({},f.D,{stay:1});f.life=Infinity}SACKS.push({x:x+12,y:y+3,s:s,st:q})});"
    "P.x=cx;P.y=by-18;P.dir=-1;P.tx=null;W.preAct=()=>{pillars.length=0;parts.length=0};W.pre=45;W.focus={x:cx,y:by-10+(%s)};W.crop=[176,72];W.n=96;W.god=1;"
    "if(/sackwide/.test(location.search)){W.crop=[290,200];W.n=1}")%(_x,_y,_LAY[_l],_t,'8' if _l[:2]=='sq' else '0')
  AREA[_k]=_a;VIEW[_k]=(1200,900,1)
# BOAR1 (Art 2, Dec 20): stills of the two closed Wolfwood caves and Gnawbone's den, for the boar cave pilot page.
for _k,(_a,_x,_y) in {'cavehill':('wolfwood',9.5,15),'caveden':('wolfwood',28,5.5),'cavegnaw':('rat_tunnel',34.5,30)}.items():
  SETUP[_k]="G.mobs.forEach(o=>o.dead=true);P.x=%s*16;P.y=%s*16+40;P.tx=null;W.focus={x:%s*16,y:%s*16};W.crop=[240,160];W.n=2;W.god=1;"%(_x,_y,_x,_y);AREA[_k]=_a

# BOAR1 build (Art 2, Dec 20): the boar cave in the game. boarwalkin: up Wolfwood's worn path, through the mouth (take C), into
# the room (true light, no names), a look round it (the boars, the pillars, the boss's straw at the back). One crop for both
# maps: the mouth and its hillside in Wolfwood, then the whole room (it is 18 x 16 tiles, 288 x 256 game px).
SETUP['boarwalkin']=("G.mobs.forEach(o=>{if(Math.hypot(o.x-28*16,o.y-6*16)<200)o.dead=true});P.x=28.6*16;P.y=11.6*16;P.dir=-1;P.tx=28.6*16;P.ty=7.4*16;W.god=1;W.crop=[288,256];{const c=$('c');S=3;VW=Math.ceil(c.width/3);VH=Math.ceil(c.height/3)}"
  "W.focus={get x(){return zoneId==='boarcave'?9*16:28*16},get y(){return zoneId==='boarcave'?8*16:5.6*16}};W.acts=[[75,()=>{P.tx=27.5*16;P.ty=6.5*16}]];"
  "for(let f=0;f<400;f++)W.acts.push([f,()=>{if(zoneId==='boarcave'&&!W.inC){W.inC=f;P.tx=9*16+8;P.ty=11.6*16}"
  "}]);W.n=250;")
AREA['boarwalkin']='wolfwood';VIEW['boarwalkin']=(1200,1000,2)

# Question 46 (Art 1, Dec 20): the rite at the Ring of Ash. Tallow and the two chanters chant round the circle (true light), you
# watch from the path, then walk up: the chant breaks off and they turn on you.
SETUP['rite46']="const A=curArea();if(A.rare)spawnRare(A);const R={x:36.5*16,y:21.5*16+2};G.mobs.forEach(o=>{if(!o.dead&&Math.hypot(o.hx-R.x,o.hy-R.y)>60)o.dead=true});G.mobs.forEach(o=>{if(!o.dead){o.x=o.hx;o.y=o.hy;o.state='idle';o.noLoot=1}});"+\
  "P.x=36.5*16;P.y=27.5*16;P.dir=-1;P.tx=null;W.god=1;W.focus={x:36.5*16,y:22*16};W.crop=[160,150];W.pre=10;W.acts=[[300,()=>{P.tx=36.5*16;P.ty=24.6*16}]];W.n=420;"
AREA['rite46']='chapel';CLASS['rite46']='warrior'

# OLD1 campfire pilot (Art 1, Dec 20): one campfire up close at true light, you standing beside it for scale. FILM_QS='&fire=A' (B, C)
# films that take; without it, today's campfire. firecross: the crossroads fire; firechap: the cult camp below the chapel wall.
for _k,(_a,_x,_y) in {'firecross':('crossroads',20,25),'firechap':('chapel',16,31),'firewolf':('wolfwood',53,28.4),'firetown':('town',20.5,10)}.items():
  SETUP[_k]="G.mobs.forEach(o=>o.dead=true);P.x=%s*16+30;P.y=%s*16+14;P.dir=-1;P.tx=null;W.god=1;W.focus={x:%s*16+8,y:%s*16+4};W.crop=[96,64];W.n=60;"%(_x,_y,_x,_y);AREA[_k]=_a

# OLD1 lantern pilot (Art 1, Dec 20): one lantern up close at true light, you beside it. FILM_QS='&lamp=A' (B, C) films a take.
for _k,(_a,_x,_y) in {'lampcross':('crossroads',4,28),'lampgrave':('graveyard',7,28),'lamptown':('town',25,7),'lampsink':('crossroads',37,24),'lampgy2':('graveyard',37,30),'lampgy3':('graveyard',21,24),'lampbank':('town',28,6),'lampgem':('town',13,9),'lampwolf':('wolfwood',38,7)}.items():
  SETUP[_k]="G.mobs.forEach(o=>o.dead=true);P.x=%s*16+30;P.y=%s*16+14;P.dir=-1;P.tx=null;W.god=1;W.focus={x:%s*16+8,y:%s*16};W.crop=[96,72];W.n=60;"%(_x,_y,_x,_y);AREA[_k]=_a

# OLD1 add-on (Art 1, Dec 20): one fallen log / candle up close at true light, you beside it. FILM_QS='&log=A' or '&candle=A' films a take.
for _k,(_a,_x,_y,_w) in {'logwolf':('wolfwood',47,26,24),'logwolf2':('wolfwood',15,25,24),'loggrave':('graveyard',30,27,24),'candrite':('chapel',34,19,40),'candwall':('chapel',11,20,8),'canddun2':('dungeon1',15,23,8),'candstair':('dungeon1_f2',15,54,24),'candwisp':('dungeon1_f2',6,17,8),'logcross':('crossroads',19,27,24),'logchap':('chapel',22,31,24),'candchap':('chapel',29,22,8),'candgrave':('graveyard',12,18,8),'canddun':('dungeon1',26,28,8),'candcult':('chapel',38,23,8)}.items():
  SETUP[_k]="G.mobs.forEach(o=>o.dead=true);P.x=%s*16+%d;P.y=%s*16+22;P.dir=-1;P.tx=null;W.god=1;W.focus={x:%s*16+%d,y:%s*16+4};W.crop=[%d,64];W.n=60;"%(_x,_w*2+10,_y,_x,_w,_y,112 if _w>8 else 80);AREA[_k]=_a

# OLD1 last props (Art 1, Dec 20): FILM_QS='&boulder=A' '&bush=W' '&stones=A' '&cart=A' (A|B|C, M a mix, W Wolfwood's bushes).
for _k,(_a,_x,_y,_px,_py,_w,_h) in {'opboulder':('crossroads',45.5,17.2,46.6,18.6,112,80),'ophill':('chapel',46,24.5,44,25.5,144,112),'opbush':('crossroads',17.5,37.5,16.4,37.8,160,112),'oplineup':('crossroads',14,36.6,16.6,36.6,192,96),'opgravebush':('graveyard',31.5,28.3,33.4,29.8,144,96),'opdead':('graveyard',33,6.5,34.4,7.6,96,72),'opdead2':('graveyard',36.5,26.8,38,28,96,72),'opbushtown':('town',14.5,17,16,18.2,160,112),'opstones':('crossroads',44.5,23.3,43,24,96,80),
    'opcartgrave':('graveyard',7,24.3,9,25.4,96,72),'opcartchap':('chapel',20,29.3,22,30.4,96,72),'opcartwolf':('wolfwood',46.2,11.3,48.4,13,112,80),'opgarden':('town',17.4,18.2,18.7,20.6,160,128),'optownw':('town',12.5,8,13.2,12.6,160,144),'opcartrat':('rat_tunnel',11,6.3,13,7.4,96,72)}.items():
  SETUP[_k]="G.mobs.forEach(o=>o.dead=true);P.x=%s*16;P.y=%s*16;P.dir=-1;P.tx=null;W.god=1;W.focus={x:%s*16,y:%s*16};W.crop=[%d,%d];W.n=60;"%(_px,_py,_x,_y,_w,_h);AREA[_k]=_a

# BLD1 stable pilot (Art 1, Dec 20): Town 1's stable up close at true light, you standing by the hitching rail.
# FILM_QS='&stable=A' (B, C) films a take.
SETUP['stable']="G.mobs.forEach(o=>o.dead=true);P.x=21*16+4;P.y=17*16+10;P.dir=1;P.tx=null;W.god=1;W.focus={x:22*16+58,y:14*16+18};W.crop=[176,120];W.n=90;";AREA['stable']='town'

# STALL1 gem cutter's stall pilot (Art 1, Dec 20): the stall up close at true light, him beside it and you as the customer.
# FILM_QS='&gems=A' (B, C) films a take; without it, what is in the game.
SETUP['gemstall']="G.mobs.forEach(o=>o.dead=true);P.x=16*16+10;P.y=11*16+14;P.dir=-1;P.tx=null;W.god=1;W.focus={x:14*16+12,y:10*16+0};W.crop=[112,96];W.n=360;";AREA['gemstall']='town'
SETUP['gembehind']="G.mobs.forEach(o=>o.dead=true);P.x=15*16;P.y=9*16+10;P.dir=1;P.tx=null;W.god=1;W.focus={x:14*16+12,y:10*16+0};W.crop=[112,96];W.n=2;";AREA['gembehind']='town'
# GATE1 (Art 1, Dec 20): the crossroads gate and a stretch of wall at true light, you on the road. FILM_QS='&gate=A' (B, C) films a take.
SETUP['gatefront']="G.mobs.forEach(o=>o.dead=true);P.x=26.6*16;P.y=36.3*16;P.dir=1;P.tx=null;W.god=1;W.pre=30;W.focus={x:26*16,y:39*16};W.crop=[200,136];W.n=90;";AREA['gatefront']='crossroads'
SETUP['gatewalk']="G.mobs.forEach(o=>o.dead=true);P.x=26*16;P.y=35.6*16;P.dir=1;P.tx=26*16;P.ty=40*16;W.god=1;W.pre=2;W.focus={x:26*16,y:39*16};W.crop=[200,136];W.n=130;";AREA['gatewalk']='crossroads'
SETUP['gatetown']="G.mobs.forEach(o=>o.dead=true);P.x=21*16;P.y=3*16;P.dir=1;P.tx=null;W.god=1;W.focus={x:21*16,y:3*16};W.crop=[224,144];W.n=2;";AREA['gatetown']='town'
# LINES1 review (Art 1, Dec 23): Town 1 pieces at true light. FILM_QS='&lines2=1' for the no-black pictures.
SETUP['lineN']="G.mobs.forEach(o=>o.dead=true);P.x=21*16;P.y=11*16;P.tx=null;W.god=1;W.focus={x:21*16,y:6.5*16};W.crop=[320,176];W.n=2;";AREA['lineN']='town'
SETUP['lineS']="G.mobs.forEach(o=>o.dead=true);P.x=21*16;P.y=16*16;P.tx=null;W.god=1;W.focus={x:21*16,y:15*16};W.crop=[320,176];W.n=2;";AREA['lineS']='town'
SETUP['linebank']="G.mobs.forEach(o=>o.dead=true);P.x=21*16;P.y=11*16;P.tx=null;W.god=1;W.focus={x:24.5*16,y:5*16};W.crop=[110,100];W.n=2;";AREA['linebank']='town'
VIEW['lineN']=VIEW['lineS']=VIEW['linebank']=(1500,1000,1)
# LINES1 tree pilot (Art 1, Dec 20): one tree of each kind in a row, with rats walking in front and you beside them, true light.
# FILM_QS='&treeline=A' (B); without it, today's trees. treerow: the crossroads; treewolf: real Wolfwood trees with a wolf in front.
SETUP['treerow']="const A=curArea();A.trees=A.trees.filter(t=>t.y<27*16||t.y>40*16);['oak','birch','poplar','pine','fir','spruce','deadoak'].forEach((k,i)=>A.trees.push(treeAt(tree2Img(k,1,0,0),(4+i*3)*16,33*16,34*16-2)));A.trees.sort((a,b)=>a.y-b.y);"\
  "const ms=G.mobs.filter(m=>m.type==='rat'||m.type==='beetle').slice(0,4);G.mobs.forEach(o=>{if(ms.indexOf(o)<0)o.dead=true});ms.forEach((m,i)=>{m.x=m.hx=(5+i*5)*16+6;m.y=m.hy=34*16-1;m.state='idle';m.root=99});P.x=13.2*16;P.y=34*16;P.dir=1;P.tx=null;W.god=1;W.hold=1;W.focus={x:13.4*16,y:32*16+2};W.crop=[352,112];W.n=30;";AREA['treerow']='crossroads'
SETUP['treewolf']="const m=G.mobs.find(m=>m.type==='wolf'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});m.x=m.hx=46.2*16;m.y=m.hy=22.6*16;m.state='idle';m.root=99;P.x=44*16;P.y=23*16;P.dir=1;P.tx=null;W.god=1;W.hold=1;W.focus={x:45*16,y:20.4*16};W.crop=[224,144];W.n=30;";AREA['treewolf']='wolfwood'
VIEW['treerow']=(1500,900,1);VIEW['gatefront']=VIEW['gatewalk']=(1200,1400,1);VIEW['gatetown']=VIEW['treewolf']=(1200,900,1)
# The whole square in one still, for comparing the buildings' drawing style side by side (LINES1).
SETUP['townwide']="G.mobs.forEach(o=>o.dead=true);P.x=19*16;P.y=13*16;P.tx=null;W.god=1;W.focus={x:20*16,y:9.6*16};W.crop=[340,260];W.n=2;";AREA['townwide']='town';VIEW['townwide']=(1400,1100,1)

# BOAR1 (Code helper for Art 2, Dec 20): the Boar boss's charge in the testing grounds (the cave map comes from its own helper).
# Charge 1: you sidestep, he runs out, skids and stands open. Then you walk under the north brazier; charge 2: you sidestep
# again and he runs headlong into it: stunned. Your character steps out of his lane the way the sim's player does (bcDodge).
SETUP['boarfight']=("G.enterZone('arena');G.mobs.forEach(o=>o.dead=true);P.lvl=13;P.x=12*16;P.y=11*16;P.tx=null;W.god=1;"
  "const m=arenaMob('boarboss',13,5*16,11*16);m.noLoot=1;m.state='chase';m.threat={p:999,pet:0};addAggro(m,P);"
  "W.focus={get x(){return Math.max(130,Math.min(286,(m.x+P.x)/2))},get y(){return Math.max(86,Math.min(234,(m.y+P.y)/2-10))}};W.crop=[260,172];"
  "W.acts=[];for(let f=0;f<640;f++)W.acts.push([f,()=>{if(!bcDodge()&&!(m.bc&&m.bc.ph))P.tx=W.go?W.go.x:null,P.ty=W.go?W.go.y:null}]);"
  "W.acts.push([215,()=>{W.go={x:13*16+8,y:4*16}}]);W.n=640;")
AREA['boarfight']='crossroads';VIEW['boarfight']=(1170,800,1)
# boarfight2 (Dec 20): the same fight in the real boar cave: boars cleared, he wakes on his straw, you stand south of the middle pillar
SETUP['boarfight2']=("G.mobs.forEach(o=>o.dead=true);P.lvl=13;P.x=9.5*16;P.y=10*16;P.tx=null;W.god=1;"
  "const m=arenaMob('boarboss',13,9.5*16,4*16);m.noLoot=1;m.state='chase';m.threat={p:999,pet:0};addAggro(m,P);"
  "W.focus={get x(){return 9.5*16},get y(){return 7*16}};W.crop=[260,200];"
  "W.acts=[];for(let f=0;f<640;f++)W.acts.push([f,()=>{if(!bcDodge()&&!(m.bc&&m.bc.ph))P.tx=W.go?W.go.x:null,P.ty=W.go?W.go.y:null}]);"
  "W.acts.push([215,()=>{W.go={x:9.5*16,y:8.2*16}}]);W.n=640;")
AREA['boarfight2']='boar_cave';VIEW['boarfight2']=(1170,800,1)
# HB4 (Art 1, Dec 23): push into the tanning rack and the fallen logs from each side; walk behind both.
_push="G.mobs.forEach(o=>o.dead=true);P.x=%d;P.y=%d;P.tx=null;W.focus={x:%d,y:%d};W.crop=[%d,%d];W.n=%d;W.god=1;W.acts=[];const L=%s;for(let f=0;f<W.n;f++)W.acts.push([f,()=>{let k=L[0];L.forEach(l=>{if(f>=l[0])k=l});joy.active=!!(k[1]||k[2]);joy.dx=k[1];joy.dy=k[2]}]);"
def _hb(k,area,x,y,fx,fy,w,h,n,legs): SETUP[k]=_push%(x,y,fx,fy,w,h,n,legs);AREA[k]=area
_rx,_ry=57*16,28*16 # the rack
_hb('hb4rackS','wolfwood',_rx+16,_ry+40,_rx+16,_ry+4,96,88,45,'[[0,0,-1]]')
_hb('hb4rackN','wolfwood',_rx+16,_ry-36,_rx+16,_ry+4,96,88,45,'[[0,0,1]]')
_hb('hb4rackW','wolfwood',_rx-20,_ry+4,_rx+16,_ry+4,96,88,45,'[[0,1,0]]')
_hb('hb4rack','wolfwood',_rx-26,_ry+34,_rx+16,_ry+4,112,96,230,'[[0,1,-0.35],[34,0,-1],[60,1,0],[75,1,-1],[95,0,-1],[125,-1,0],[150,0,1],[185,-1,0]]')
for _k,_a,_x,_y in (('hb4logA','crossroads',19,27),('hb4logB','wolfwood',47,26),('hb4logC','graveyard',30,27),('hb4logD','chapel',22,31)):
  _hb(_k+'N',_a,_x*16+24,_y*16-20,_x*16+24,_y*16+2,96,72,40,'[[0,0,1]]')
  _hb(_k+'S',_a,_x*16+24,_y*16+36,_x*16+24,_y*16+2,96,72,40,'[[0,0,-1]]')
  _hb(_k,_a,_x*16-14,_y*16-6,_x*16+24,_y*16+2,112,80,130,'[[0,1,0.45],[70,0.3,-1],[84,-1,0.45]]')
# PRIOR4 (Art 1, Dec 23): the whole room, water draining, then the floor it leaves; priordry = the room before the fight.
SETUP['priorfloor']=_boss%'prior'+"P.x=m.x+46;P.y=m.y+6;P.dir=-1;P.tx=null;W.pre=140;W.focus={x:23*16,y:9.5*16};W.crop=[368,240];W.at=4;W.act=()=>{m.finale=1;m.hp=0;killMob(m)};W.n=210;"
SETUP['priordry']="G.mobs.forEach(o=>o.dead=true);P.x=23*16;P.y=19*16;P.tx=null;W.focus={x:23*16,y:9.5*16};W.crop=[368,240];W.n=2;W.god=1;"
AREA['priorfloor']=AREA['priordry']='dungeon1';VIEW['priorfloor']=VIEW['priordry']=(1640,1000,1)
# D1PASS (Art 1, Dec 23): the Prior's chamber: dry with the pool, the gate slamming and the flood, its south door, close-ups.
SETUP['d1dry']="G.mobs.forEach(o=>o.dead=true);P.x=25*16;P.y=13.6*16;P.tx=null;W.focus={x:23*16,y:9*16};W.crop=[368,272];W.n=30;W.god=1;"
SETUP['d1finale']="const m=G.mobs.find(m=>m.type==='malrec'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+20;P.y=m.y+44;P.tx=null;W.focus={x:16.5*16,y:7*16};W.crop=[330,240];W.at=6;W.act=()=>killMob(m);W.n=320;W.god=1;";AREA['d1finale']='dungeon1_f2';VIEW['d1finale']=(1640,1200,1)
SETUP['d1stream']=_boss%'prior'+"P.x=26*16;P.y=6*16;P.dir=-1;P.tx=null;W.pre=140;W.preAct=()=>{m.finale=1;m.hp=0;killMob(m);for(let i=0;i<260;i++){time+=1/30;update(1/30)}};W.focus={x:23*16,y:6*16};W.crop=[176,176];W.n=124;";AREA['d1stream']='dungeon1';VIEW['d1stream']=(1640,1200,1)
SETUP['d1water']="G.mobs.forEach(o=>o.dead=true);(curArea().locks||[]).forEach(l=>{l.done=true});P.x=20*16;P.y=13.2*16;P.dir=1;P.tx=null;W.focus={x:21.5*16,y:10.6*16};W.crop=[224,112];W.n=145;W.god=1;";AREA['d1water']='dungeon1';VIEW['d1water']=(1640,1200,1)
SETUP['d1gate']=_boss%'prior'+"P.x=23*16;P.y=16*16+12;P.dir=-1;P.tx=null;W.focus={x:23*16,y:12.5*16};W.crop=[160,144];W.at=6;W.act=()=>{P.y=12*16+8};W.n=130;"
SETUP['d1fight']=_boss%'prior'+"P.x=m.x+46;P.y=m.y+6;P.dir=-1;P.tx=null;W.pre=140;W.focus={x:23*16,y:9*16};W.crop=[368,272];W.n=30;"
SETUP['d1gateup']=_boss%'prior'+"P.x=23*16;P.y=13*16;P.dir=-1;P.tx=null;W.pre=140;W.focus={x:23*16,y:16*16};W.crop=[72,64];W.n=2;"
SETUP['d1puddle']=_boss%'prior'+"P.x=25*16;P.y=13.6*16;P.dir=-1;P.tx=null;W.pre=140;W.preAct=()=>{m.finale=1;m.hp=0;killMob(m);for(let i=0;i<260;i++){time+=1/30;update(1/30)}};W.focus={x:23*16,y:7.6*16};W.crop=[300,220];W.n=60;"
SETUP['d1stairs']=_boss%'prior'+"P.x=23*16;P.y=5.2*16;P.dir=-1;P.tx=null;W.pre=140;W.preAct=()=>{m.finale=1;m.hp=0;killMob(m);for(let i=0;i<200;i++){time+=1/30;update(1/30)}};W.focus={x:23*16,y:3.2*16};W.crop=[144,96];W.n=60;"
for _r,_a,_x,_y,_w,_h in(('hall','dungeon1',23,24,300,240),('cata','dungeon1',23,38,368,240),('foundry','dungeon1_f2',16,33,300,220),('wisp','dungeon1_f2',16,20,330,240),('cist','dungeon1_f2',16,45,300,200),('sanct','dungeon1_f2',16,7,330,240)):
  SETUP['d1_'+_r]="G.mobs.forEach(o=>o.dead=true);P.x=%d*16;P.y=%d*16;P.tx=null;W.focus={x:%d*16,y:%d*16};W.crop=[%d,%d];W.n=36;W.god=1;"%(_x,_y,_x,_y,_w,_h);AREA['d1_'+_r]=_a;VIEW['d1_'+_r]=(1640,1200,1)
# The stream's bed for the pixel notes page: the pool's rim to the top of the stairs, nobody in it.
SETUP['d1bed']=SETUP['d1stream'].replace("P.x=26*16;P.y=6*16;","P.x=453;P.y=120;").replace("W.focus={x:23*16,y:6*16};W.crop=[176,176];W.n=124;","W.focus={x:23*16,y:104};W.crop=[152,208];W.n=70;");AREA['d1bed']='dungeon1';VIEW['d1bed']=(1640,1200,1)
# The old props he named (Dec 23 23:07), as they are today: the hall's pyre, cage and chest, the catacomb's skull pile.
for _r,_x,_y in(('pyre',24,21),('cage',28,24),('chest',15,22),('skulls',12,40)):
  SETUP['d1old_'+_r]="G.mobs.forEach(o=>o.dead=true);P.x=%d*16;P.y=%d*16;P.tx=null;W.focus={x:%d*16+8,y:%d*16+4};W.crop=[80,72];W.n=24;W.god=1;"%(_x+3,_y+2,_x,_y);AREA['d1old_'+_r]='dungeon1';VIEW['d1old_'+_r]=(1640,1200,1)
# Any spot, any prop: FILM_SPOT="area,px,py,cx,cy,w,h,n" (player tile, centre tile, crop in game pixels, frames) python3 tools/showcase/film.py spot
if os.environ.get('FILM_SPOT'):
  _a,*_v=os.environ['FILM_SPOT'].split(',');_v=[float(v) for v in _v]
  SETUP['spot']=("" if os.environ.get('FILM_MOBS') else "G.mobs.forEach(o=>o.dead=true);")+"P.x=%g*16;P.y=%g*16;P.tx=null;W.focus={x:%g*16,y:%g*16};W.crop=[%d,%d];W.n=%d;W.god=1;"%tuple(_v);AREA['spot']=_a;VIEW['spot']=(1640,1200,1)
# LEFT4 (Art 1, Dec 24): Brother Iris's altar with its candles burning (he's gone). FILM_QS='&left4=1' = each candle its own light.
SETUP['altarlit']="G.mobs.forEach(o=>o.dead=true);run.malStage=4;P.x=16.5*16;P.y=7.4*16;P.tx=null;W.focus={x:16.5*16+8,y:4*16+8};W.crop=[176,112];W.n=24;W.god=1;";AREA['altarlit']='dungeon1_f2';VIEW['altarlit']=(1640,1200,1)
# The Prior's fires: walk in with them lit, the gate, the flood and the dark, a moment of the fight, he goes, they catch again.
SETUP['d1lights']=_boss%'prior'+"P.x=23*16;P.y=16*16+12;P.dir=-1;P.tx=null;W.focus={x:23*16,y:9*16};W.crop=[368,272];W.acts=[[20,()=>{P.y=13*16}],[190,()=>{m.finale=1;m.hp=0;killMob(m)}]];W.n=380;"
for _k in('d1lights','d1dry','d1gate','d1fight','d1gateup','d1stairs','d1puddle'):AREA[_k]='dungeon1';VIEW[_k]=(1640,1200,1)
# KING2 (Art 2, Dec 23): the Skeleton King's second look in his own throne room, true light. k2swing / k2hswing: his chop to all 8
# sides, head on / headless; k2walk: he follows you round; k2throw: his own rib from four sides; k2half: half health, head off, bats, headless
# fight, death; k2dead: killed with his head still on.
_k2=("const m=G.mobs.find(m=>m.def.boss);G.mobs.forEach(o=>{if(o!==m)o.dead=true});const x0=m.x,y0=m.y+34;m.x=x0;m.y=y0;m.state='chase';m.threat={p:999,pet:0};m.added=true;m.bolt=999;m.hp=m.maxhp*0.9;W.god=1;"
     "W.focus={x:x0,y:y0-12};W.crop=[130,120];const Q=[0,1,2,3,4,5,6,7].map(i=>[Math.sin(i*0.7854),Math.cos(i*0.7854)]);W.acts=[];")
_off="m.kh={e:9,n:0,want:0,out:true,bats:[]};"
SETUP['k2swing']=_k2+"m.spd=0;Q.forEach((q,i)=>W.acts.push([i*54,()=>{m.x=x0;m.y=y0;P.x=x0+q[0]*19;P.y=y0+q[1]*19;P.tx=null;m.atk=1.0;m.swT=0;m.near=1}]));W.n=432;"
SETUP['k2hswing']=SETUP['k2swing']+_off
SETUP['k2walk']=_k2+"m.atk=9;for(let i=0;i<300;i++)W.acts.push([i,()=>{m.atk=9;const a=i/300*6.2832;P.x=x0+Math.sin(a)*52;P.y=y0+Math.cos(a)*40;P.tx=null}]);W.focus={x:x0,y:y0-8};W.crop=[150,130];W.n=300;"
SETUP['k2throw']=_k2+"m.spd=0;[[60,30],[-60,20],[0,60],[10,-40]].forEach((q,i)=>W.acts.push([i*92,()=>{m.x=x0;m.y=y0;P.x=x0+q[0];P.y=y0+q[1];P.tx=null;m.atk=9;m.bolt=0.05}]));for(let i=0;i<368;i++)W.acts.push([i,()=>{m.atk=9}]);W.crop=[160,140];W.n=368;"
SETUP['k2hthrow']=SETUP['k2throw']+_off
SETUP['k2half']=_k2+"m.added=false;P.x=x0-22;P.y=y0+10;m.atk=0.9;W.acts=[[50,()=>{m.hp=m.maxhp*0.49}],[250,()=>{m.bolt=0.01}],[340,()=>{killMob(m)}]];W.crop=[160,130];W.n=500;"
SETUP['k2dead']=_k2+"P.x=x0-26;P.y=y0+12;W.acts=[[14,()=>{killMob(m)}]];W.n=130;"
for _k in ('k2swing','k2hswing','k2walk','k2throw','k2hthrow','k2half','k2dead'): AREA[_k]='crypt';CLASS[_k]='warrior'
# GARDEN2 + STALL2 (Art 2, Dec 23): Town 1's garden gate from both sides, and the stable's horses (waits shortened here only).
# FILM_QS='&gate3=1&stall3=1' turns the new looks on.
SETUP['t3gate']=("G.mobs.forEach(o=>o.dead=true);P.x=18.6*16;P.y=20.7*16;P.dir=-1;P.tx=null;W.god=1;W.focus={x:16*16,y:18.2*16};W.crop=[104,112];"
  "const go=(f,x,y)=>W.acts.push([f,()=>{const g=walkGoal(P,x*16,y*16);P.tx=g.x;P.ty=g.y;P.tapGoal=g;P.stuckT=0}]);W.acts=[];go(8,16.5,17.7);go(75,14.6,19.4);go(130,18.6,20.7);W.n=215;")
SETUP['t3stable']=("G.mobs.forEach(o=>o.dead=true);P.x=21*16+4;P.y=17*16+12;P.dir=1;P.tx=null;W.god=1;W.focus={x:22*16+58,y:14*16+27};W.crop=[132,60];"
  "const S3=curArea().stalls;update(0.001);S3[0].ear=0.5;S3[0].snort=2.6;S3[2].ear=1.5;S3[2].snort=6.2;S3[1].move=0.8;S3[1].next=2;"
  "W.acts=[[150,()=>{S3[1].move=0.1;S3[1].next=0}],[215,()=>{S3[0].ear=0;S3[1].move=0.6;S3[1].next=1}],[255,()=>{S3[1].f='stand';S3[1].move=9}]];W.n=270;")
AREA['t3gate']=AREA['t3stable']='town'
# CBATS (helper for Art 2, Dec 23): the crypt bats as a monster family (?cryptbats=1), true light. cbwake: a trio asleep in the
# coffin hall, you walk in, they drop and come. cbfight: a Warrior beats them. cbdeath: one dies, close up. cbviews: one circles you. cbroost: the other two roosts.
_cb=("const near=(x,y,n)=>G.mobs.filter(m=>m.type==='cbat').sort((a,b)=>Math.hypot(a.hx-x,a.hy-y)-Math.hypot(b.hx-x,b.hy-y)).slice(0,n);const ms=near(%d,%d,%d);G.mobs.forEach(o=>{if(ms.indexOf(o)<0)o.dead=true});"
     "P.lvl=7;P.hp=P.maxhp;P.mp=999;arriveEnd();P.tx=null;W.god=1;W.clean=1;")
SETUP['cbwake']=_cb%(420,362,3)+"P.x=26*16+4;P.y=29*16;P.dir=1;W.pre=40;W.focus={x:26*16,y:24.4*16};W.crop=[150,120];W.acts=[[66,()=>{P.tx=26*16+4;P.ty=25.1*16}]];W.n=330;"
SETUP['cbfight']=_cb%(420,362,3)+"P.x=26*16+4;P.y=26.6*16;W.pre=30;W.focus={x:26*16,y:24.8*16};W.crop=[150,120];ms.forEach(m=>{m.state='chase';m.threat={p:99,pet:0}});P.target=ms[0];W.casts=[];for(let f=70;f<420;f+=46)W.casts.push([f,'strike']);W.acts=[];for(let f=0;f<420;f++)W.acts.push([f,()=>{const q=ms.filter(m=>!m.dead).sort((a,b)=>Math.hypot(a.x-P.x,a.y-P.y)-Math.hypot(b.x-P.x,b.y-P.y))[0];W.focus.x=26*16;if(q)P.target=q}]);W.n=420;"
SETUP['cbdeath']=_cb%(420,362,3)+"W.pre=2;P.x=23*16-14;P.y=26.7*16;P.dir=1;ms.forEach((m,i)=>{m.lying=0;m.sp={};m.root=99;m.x=m.hx=23*16+12+i*26;m.y=m.hy=26.5*16+(i%2)*9;m.state='chase';m.threat={p:9,pet:0};m.atk=99;m.dir=i%2?1:-1});W.focus={x:24*16+10,y:26*16};W.crop=[104,72];W.acts=[[20,()=>hitMob(ms[0],14,'dot','x')],[45,()=>killMob(ms[0])],[70,()=>killMob(ms[1])],[95,()=>killMob(ms[2])]];W.n=215;"
SETUP['cbviews']=_cb%(420,362,1)+"P.x=26*16+4;P.y=26*16+4;W.pre=2;const m=ms[0];m.state='chase';m.threat={p:99,pet:0};W.focus={x:P.x,y:P.y-10};W.crop=[104,88];W.n=300;"
SETUP['cbroostA']=_cb%(480,618,2)+"P.x=27*16;P.y=39*16;W.focus={x:30*16,y:38*16+2};W.crop=[130,80];W.n=60;"
SETUP['cbroostB']=_cb%(136,362,2)+"P.x=7.5*16;P.y=27*16;W.focus={x:7*16,y:24*16};W.crop=[130,110];W.n=60;"
for _k in ('cbwake','cbfight','cbdeath','cbviews','cbroostA','cbroostB'): AREA[_k]='crypt';CLASS[_k]='warrior';QS[_k]='&cryptbats=1';VIEW[_k]=(1000,900,1)
# RISE2 (Art 2 helper, Dec 23): the dead getting up. u2grave: the corpse out of the old open grave, then he shambles off;
# u2heap: one cistern skeleton from heap to standing, then he walks; u2amb: the cistern ambush. FILM_QS='&rise2=1' for the new frames.
SETUP['u2grave']=("const m=G.mobs.find(o=>o.lying&&!o.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+W_SIDE*30;P.y=m.y+34;P.dir=-W_SIDE;P.lvl=6;P.tx=null;m.root=0;"
  "W.focus={x:m.x+8,y:m.y-6};W.crop=[104,84];W.at=18;W.act=()=>{lieUp(m);m.state='chase';m.threat={p:999,pet:0}};W.n=92;W.god=1;").replace('W_SIDE','(1)')
SETUP['u2graveL']=SETUP['u2grave'].replace('(1)','(-1)')
SETUP['u2heap']=("const m=G.mobs.find(o=>o.lying&&o.def.img==='skel'&&!o.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+46;P.y=m.y+30;P.dir=-1;P.tx=null;"
  "W.focus={x:m.x+14,y:m.y+2};W.crop=[104,84];W.at=24;W.act=()=>{lieUp(m);m.state='chase';m.threat={p:999,pet:0}};W.n=100;W.god=1;")
SETUP['u2amb']="P.x=16.5*16;P.y=51.6*16;P.dir=1;P.tx=16.5*16;P.ty=50.2*16;W.focus={x:16.5*16,y:47.5*16};W.crop=[220,130];W.n=120;W.god=1;"
# u2drown: a drowned draft in the pool (FILM_QS='&drown=A' or B): rises, then stands and sways. u2fall: a crypt skeleton's death (FILM_QS='&bonefall2=1').
SETUP['u2drown']=("const m=G.mobs.find(o=>o.lying&&o.x===216);G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x-36;P.y=m.y+26;P.dir=1;P.tx=null;m.spd=0;"
  "W.focus={x:m.x-8,y:m.y+2};W.crop=[104,84];W.at=20;W.act=()=>{m.def=Object.assign({},m.def,{spd:0});lieUp(m);m.state='idle';m.root=0};W.acts=[];for(let i=21;i<220;i++)W.acts.push([i,()=>{m.state='idle';m.x=m.hx;m.y=m.hy;m.hp=m.maxhp}]);W.n=180;W.god=1;")
SETUP['u2dry']="const m=G.mobs.find(o=>o.lying&&o.x===216);G.mobs.forEach(o=>{if(o!==m)o.dead=true});m.lying=0;m.def=Object.assign({},m.def,{spd:0});m.x=m.hx=192;m.y=m.hy=792;P.x=m.x-24;P.y=m.y+4;P.dir=1;P.tx=null;W.focus={x:m.x-8,y:m.y-8};W.crop=[72,48];W.acts=[];for(let i=0;i<132;i++)W.acts.push([i,()=>{m.state='idle';m.x=m.hx;m.y=m.hy;m.hp=m.maxhp}]);W.n=130;W.god=1;"
AREA['u2dry']='dungeon1_f2';VIEW['u2dry']=(900,700,1)
SETUP['u2fall']="const m=G.mobs.find(m=>m.type==='cskel'&&!m.dead);G.mobs.forEach(o=>{if(o!==m)o.dead=true});m.x+=22;m.y+=26;m.hx=m.x;m.hy=m.y;P.x=m.x-30;P.y=m.y+10;m.state='idle';m.spd=0;W.focus={x:m.x-6,y:m.y-4};W.crop=[90,74];W.at=14;W.act=()=>killMob(m);W.n=112;"
AREA['u2fall']='crypt';AREA['u2drown']='dungeon1_f2';VIEW['u2fall']=VIEW['u2drown']=(900,700,1)
AREA['u2grave']=AREA['u2graveL']='graveyard';AREA['u2heap']=AREA['u2amb']='dungeon1_f2'
VIEW['u2grave']=VIEW['u2graveL']=VIEW['u2heap']=VIEW['u2amb']=(900,700,1)
# HIDE8 (Art 2, Dec 23): Ironshell pulling into his shell in his own glade, hit from every side in turn; hide8walk: hit as he chases you round.
_h8=("const m=G.mobs.find(m=>m.type==='ironshell')||arenaMob('ironshell',7,P.x,P.y);m.dead=false;G.mobs.forEach(o=>{if(o!==m)o.dead=true});const x0=m.x-14,y0=m.y-26;m.x=x0;m.y=y0;m.state='chase';m.threat={p:999,pet:0};m.hp=m.maxhp=9999;m.lvl=1;W.god=1;"
  "W.acts=[];W.focus={x:x0,y:y0-8};const D8=[[1,0],[1,1],[0,1],[-1,1],[-1,0],[-1,-1],[0,-1],[1,-1]];")
SETUP['hide8']=_h8+("m.spd=0;P.lvl=1;for(let i=0;i<336;i++)W.acts.push([i,()=>{const q=D8[Math.floor(i/42)];m.x=x0;m.y=y0;m.atk=9;P.x=x0+q[0]*26;P.y=y0+q[1]*24;P.tx=null;P.dir=q[0]>0?-1:1;"
  "const v=(q[1]>0?'s':q[1]<0?'n':'')+(q[0]>0?'e':q[0]<0?'w':'');mobDirView=()=>v;m.near=0;m.dir=q[0]<0?-1:1;if(i%42===8){m.cpK=null;hitMob(m,3,'direct','Slash')}}]);W.crop=[104,88];W.n=336;")
SETUP['hide8walk']=_h8+"for(let i=0;i<300;i++)W.acts.push([i,()=>{m.atk=9;const a=i/300*6.2832;P.x=x0+Math.sin(a)*42;P.y=y0+Math.cos(a)*32;P.tx=null;if(i%46===20){m.cpK=null;hitMob(m,3,'direct','Arrow')}}]);W.crop=[150,130];W.n=300;"
for _k in ('hide8','hide8walk'): AREA[_k]='crossroads';CLASS[_k]='warrior'
# HR1 drafts (Art 2, Dec 23): the riding horse today / take A / take B (tools/horse2/frames.json put in the game's place for the film only).
def _hr(t):
    if not t: return ''
    import json;f=json.load(open(os.path.join(ROOT,'tools','horse2','frames.json')))[t]
    return "const F2="+json.dumps({k:f[k] for k in ('stand','trot')},separators=(',',':'))+";const kk={};Object.keys(HORSE_PAL).forEach(k=>kk[HORSE_PAL[k]]=k);let nn=0;const lt=v=>{if(!v)return'.';if(!kk[v]){const c=String.fromCharCode(200+nn++);HORSE_PAL[c]=v;kk[v]=c}return kk[v]};['stand','trot'].forEach(s=>{HORSES.ridden[s]=F2[s].map(g=>g.map(r=>r.map(lt).join('')));if(HORSE_IMG.ridden)delete HORSE_IMG.ridden[s]});"
for _k,_t in {'hr1now':None,'hr1a':'a','hr1b':'b'}.items():
    SETUP[_k]=_hr(_t)+"G.mobs.forEach(o=>o.dead=true);W.god=1;P.x=11.6*16;P.y=31*16;simState.film=1;dev.mount=true;P.tx=null;P.dir=1;W.focus={x:P.x,y:P.y-14};W.crop=[72,56];W.acts=[];const px0=P.x;for(let i=0;i<124;i++)W.acts.push([i,()=>{W.focus.x=P.x;W.focus.y=P.y-14;if(i===48){P.tx=px0+500;P.ty=P.y}}]);W.n=124;"
    AREA[_k]='crossroads';CLASS[_k]='warrior'
# WATER1 (Art 2, Dec 23): the creek, the Marsh pond, the graveyard's pond, and wading over the border. Film with FILM_QS='&water2=1' (without: the old water).
_w2="G.mobs.forEach(o=>o.dead=true);W.god=1;W.clean=1;P.tx=null;W.acts=[];"
SETUP['w2creek']=_w2+"P.x=498;P.y=196;W.focus={x:503,y:166};W.crop=[210,120];W.n=216;"
SETUP['w2marsh']=_w2+"P.x=70;P.y=140;W.focus={x:116,y:88};W.crop=[190,130];W.n=240;"
SETUP['w2grave']=_w2+"P.x=600;P.y=262;W.focus={x:566,y:196};W.crop=[230,140];W.n=360;"
SETUP['w2border']=_w2+"buildArea('graveyard');P.x=34;P.y=274;W.focus={get x(){return curArea().id==='graveyard'?712:-8},get y(){return curArea().id==='graveyard'?338:258}};W.crop=[170,130];W.n=216;for(let f=0;f<216;f++)W.acts.push([f,()=>{G.mobs.forEach(o=>o.dead=true);joy.active=f>30&&f<140;joy.dx=-1;joy.dy=f>75?-0.7:0}]);" # you wade over the border, the picture stays put
for _k in ('w2creek','w2marsh','w2border'): AREA[_k]='crossroads'
AREA['w2grave']='graveyard'
# BOAR2 (Art 2, Dec 23): the Boar boss's own swing and death; FILM_QS='&boar2=1' for the new ones, without it today's. boargore: his
# swing to all 8 sides on the crossroads (lighter, to see it); boargorecave: a fight's worth of swings in his cave, then he dies; boardie: his
# death both ways.
_bb=("const m=arenaMob('boarboss',13,%s*16,%s*16);m.noLoot=1;m.state='chase';m.threat={p:9999,pet:0};addAggro(m,P);m.bc={ph:'',t:0,cd:999};m.spd=0;W.god=1;P.lvl=13;const x0=m.x,y0=m.y;"
     "const Q=[0,1,2,3,4,5,6,7].map(i=>[Math.sin(i*0.7854),Math.cos(i*0.7854)]);W.acts=[];")
SETUP['boargore']="G.mobs.forEach(o=>o.dead=true);"+_bb%(26.5,33)+"W.focus={x:x0,y:y0-10};W.crop=[120,100];Q.forEach((q,i)=>W.acts.push([i*45,()=>{m.x=x0;m.y=y0;P.x=x0+q[0]*32;P.y=y0+q[1]*27;P.tx=null;m.atk=0.7;m.swT=0;m.near=1}]));W.n=360;"
SETUP['boardie']="G.mobs.forEach(o=>o.dead=true);"+_bb%(26.5,33)+"W.focus={x:x0,y:y0-4};W.crop=[130,90];P.x=x0+38;P.y=y0+6;m.atk=9;W.acts=[[16,()=>killMob(m)],[170,()=>{const b=arenaMob('boarboss',13,x0,y0);b.noLoot=1;b.state='chase';b.bc={ph:'',t:0,cd:999};b.spd=0;b.atk=9;P.x=x0-38;P.y=y0+6;W.b=b}],[190,()=>killMob(W.b)]];W.n=340;"
SETUP['boargorecave']="G.mobs.forEach(o=>o.dead=true);"+_bb%(9.5,9)+"W.focus={x:x0,y:y0-6};W.crop=[150,112];P.x=x0+32;P.y=y0+4;P.dir=-1;m.atk=0.8;W.acts=[[62,()=>{P.x=x0-22;P.y=y0+17;m.atk=0.7}],[118,()=>{P.x=x0-32;P.y=y0-1;m.atk=0.7}],[165,()=>killMob(m)]];W.n=330;"
AREA['boargore']=AREA['boardie']='crossroads';AREA['boargorecave']='boar_cave'
for _k in('boargore','boardie','boargorecave'):VIEW[_k]=(1170,800,1);CLASS[_k]='warrior'
# LIGHT2 (Art 2, Dec 23): every light in the crypt and the boar cave, before / after with FILM_QS='&light2=1'.
for _k,_a,_x,_y,_w,_h in(('l2landing','crypt',22,39.5,260,150),('l2tunnel','crypt',38,3.5,230,120),('l2oss','crypt',6,28,200,260),('l2embalm','crypt',38,27,190,240),('l2hall','crypt',22,27,390,200),('l2ante','crypt',22,17,220,130),('l2throne','crypt',22,7,340,210),('l2cave','boar_cave',9.5,8,288,256)):
  SETUP[_k]="G.mobs.forEach(o=>o.dead=true);P.x=%s*16;P.y=%s*16;P.tx=null;W.god=1;W.focus={x:%s*16,y:%s*16};W.crop=[%d,%d];W.n=W.still||%d;"%({'l2tunnel':39.5,'l2landing':20.5}.get(_k,_x),{'l2tunnel':3.8,'l2landing':41,'l2hall':28.5,'l2cave':10}.get(_k,_y),_x,_y,_w,_h,90 if _k in('l2landing','l2tunnel') else 2)
  AREA[_k]=_a;VIEW[_k]=(1640,1100,1);CLASS[_k]='warrior'
# WIND2 (Art 2 DRAFT, Dec 23): a gust crossing the crossroads, Wolfwood, the graveyard's dead trees and Town 1; bushes brushed past (?wind2=1).
_w2="G.mobs.length=0;P.tx=null;W.god=1;WIND_AREA[curArea().id].every=[99,99];windReset(curArea());windS.next=time+2.6;windS.loose=time+99;"
for _k,(_a,_x,_y,_fx,_fy,_cw,_ch,_n) in {'w2cross':('crossroads',22,23.5,345,352,230,170,250),'w2wolf':('wolfwood',24.5,35.5,380,500,230,180,250),'w2grave':('graveyard',24.2,28.5,372,425,230,170,250),'w2chapel':('chapel',28,33,448,508,230,170,250)}.items():
  SETUP[_k]=_w2+"P.x=%s*16;P.y=%s*16;P.dir=-1;W.focus={x:%s,y:%s};W.crop=[%d,%d];W.n=%d;"%(_x,_y,_fx,_fy,_cw,_ch,_n);AREA[_k]=_a;QS[_k]='&wind2=1'
# WINDALL (Dec 24): every tree answers. Wide, trees all round, the player standing in the open.
for _k,(_a,_x,_y,_fx,_fy,_cw,_ch,_n) in {'waWolf':('wolfwood',44,41,704,600,256,210,250),'waGrave':('graveyard',24.2,28.5,390,405,256,210,250),'waGrave2':('graveyard',13.4,10.4,214,106,240,190,250),'waChapel':('chapel',32,8,512,90,256,200,250),'waTown':('town1',20,26,322,400,240,200,250),'waCross':('crossroads',11,7,180,90,256,200,250)}.items():
  SETUP[_k]=_w2+"P.x=%s*16;P.y=%s*16;P.dir=-1;W.focus={x:%s,y:%s};W.crop=[%d,%d];W.n=%d;"%(_x,_y,_fx,_fy,_cw,_ch,_n);AREA[_k]=_a;QS[_k]='&wind2=1'
SETUP['w2bush']=("const m=G.mobs.find(m=>m.type==='beetle'&&!m.dead)||G.mobs[0];G.mobs.length=0;W.god=1;P.tx=null;windReset(curArea());windS.next=windS.loose=time+99;"
  "const e=curArea().trees.filter(e=>e.bush).sort((a,b)=>Math.hypot(a.px-45,a.py-334)-Math.hypot(b.px-45,b.py-334))[0],bx=(e.b[0]+e.b[2])/2,by=e.b[3];G.mobs.push(m);m.x=m.hx=bx+75;m.y=m.hy=by+4;m.state='idle';m.root=0;m.atk=99;"
  "P.x=bx-38;P.y=by+2;W.focus={x:bx,y:by-10};W.crop=[110,80];W.acts=[[12,()=>{P.tx=bx+40;P.ty=by+3}],[75,()=>{P.tx=bx+30;P.ty=by-14}],[92,()=>{P.tx=bx-28;P.ty=by-15}]];"
  "for(let f=125;f<230;f++)W.acts.push([f,()=>{m.x=bx+52-(f-125)*0.9;m.y=by+4;m.dir=-1;m.state='idle'}]);W.n=240;");AREA['w2bush']='crossroads';QS['w2bush']='&wind2=1'
# TUN2 (Art 2, Dec 23): the rat tunnel love pass, true light; FILM_QS='&tun2=1' for the new look, nothing for today's. Same camera both ways.
for _k,_x,_y,_fx,_fy,_w,_h,_n in(('in',7.5,7.6,8.5,4.6,176,160,60),('mid',10.5,19.6,13,19.5,176,144,60),('den',30.5,29.5,31.8,29.4,224,152,60),('pool',19,22.5,13.5,23.5,176,120,60),('warren',20,10,20,10,208,152,2),('side',30,6.5,30.5,5.5,160,112,2),('hall',7.5,14,7.5,14,144,176,2)):
  SETUP['tun2'+_k]="G.mobs.forEach(o=>o.dead=true);P.x=%d;P.y=%d;P.dir=1;P.tx=null;W.focus={x:%d,y:%d};W.crop=[%d,%d];W.n=%d;W.god=1;"%(_x*16,_y*16,_fx*16,_fy*16,_w,_h,_n);AREA['tun2'+_k]='rat_tunnel';VIEW['tun2'+_k]=(1200,1100,1)
# CHAP3 (Dec 23): the chapel yard's floor and props, no monsters about. Old look: as is; new look: FILM_QS='&chap3=1'
_c3=("W.god=1;const go=(x,y)=>()=>{P.tx=x*16;P.ty=y*16;P.tapGoal=null},set=(x,y)=>{P.x=x*16;P.y=y*16;P.tx=null};W.acts=[];"
     "for(let i=0;i<400;i++)W.acts.push([i,()=>{G.mobs.length=0}]);G.mobs.length=0;W.pre=20;")
SETUP['c3door']=_c3+"set(18.4,22.8);W.focus={x:23.6*16,y:21*16};W.crop=[250,170];W.acts.push([10,go(27.4,24.8)],[150,go(18.4,22.8)]);W.n=290;"
SETUP['c3sleep']=_c3+"set(24.4,7.4);W.focus={x:28*16,y:5*16};W.crop=[220,130];W.acts.push([10,go(26,5.2)],[56,go(29.2,7)],[104,go(29.4,4.9)],[160,go(29.8,7.2)],[198,go(24.4,7.4)]);W.n=280;"
SETUP['c3ring']=_c3+"set(17,21.6);W.focus={x:20.6*16,y:18.9*16};W.crop=[220,140];W.acts.push([10,go(19.6,19)],[80,go(22.4,20.4)],[124,go(17,21.6)]);W.n=216;"
SETUP['c3robes']=_c3+"set(37,15.6);W.focus={x:40.2*16,y:13.6*16};W.crop=[190,130];W.acts.push([10,go(43,15.8)],[104,go(43.4,13.6)],[140,go(37.4,13.4)],[232,go(37,15.6)]);W.n=272;"
SETUP['c3road']=_c3+"set(27.8,36.6);W.focus={x:22.6*16,y:32.4*16};W.crop=[250,170];W.acts.push([8,go(27.4,33.9)],[56,go(18.6,33.4)],[196,go(18.4,32.4)]);W.n=226;"
for _k in ('c3door','c3sleep','c3ring','c3robes','c3road'): AREA[_k]='chapel';CLASS[_k]='warrior';VIEW[_k]=(1700,1100,1)
# CRIT2 (Art 2, Dec 23): ?crit2=1. crit2deer: the two does in the glade bolt round the trees and come back (crit2deer0: the same walk without
# the switch); crit2pair / crit2rab / crit2doe: nobody near, the new placements at home. Math.random is seeded so before and after match.
_seed="let _s=%d;Math.random=()=>{_s=(_s*16807)%%2147483647;return _s/2147483647};"
_c2=(_seed+"G.mobs.length=0;P.tx=null;W.god=1;FUR_T.deer.wait=[1.5,2];const fa=areaCritters(curArea()).filter(c=>c.kind==='%s'),fc=fa[%d];fa.forEach(c=>furReady(curArea(),c,true));")
SETUP['crit2deer']=_c2%(7,'deer',0)+"FUR_T.deer.calm=88;FUR_T.deer.hold=60;P.x=fc.hx-62;P.y=fc.hy+34;P.dir=1;W.crop=[210,186];W.focus={x:fc.hx+14,y:fc.hy-14};W.acts=[[40,()=>{P.tx=fc.hx-14;P.ty=fc.hy+32}],[140,()=>{P.tx=fc.hx-90;P.ty=fc.hy+24}]];W.n=600;"   # only the wait is shortened
SETUP['crit2deer0']=SETUP['crit2deer']
SETUP['crit2pair']=_c2%(11,'deer',2)+"P.x=fc.hx+130;P.y=fc.hy-60;W.crop=[130,96];W.focus={x:fc.hx+16,y:fc.hy-10};W.pre=60;W.n=360;"
SETUP['crit2rab']=_c2%(5,'rabbit',4)+"P.x=fc.hx-120;P.y=fc.hy+50;W.crop=[120,90];W.focus={x:fc.hx+6,y:fc.hy-10};W.pre=60;W.n=360;"
SETUP['crit2doe']=_c2%(3,'deer',0)+"P.x=fc.hx+130;P.y=fc.hy-10;W.crop=[130,110];W.focus={x:fc.hx+20,y:fc.hy-18};W.pre=60;W.n=360;"
for _k in ('crit2deer','crit2deer0','crit2pair','crit2rab','crit2doe'):
  VIEW[_k]=(1300,840,1);CLASS[_k]='druid';AREA[_k]='crossroads' if _k in ('crit2rab','crit2doe') else 'wolfwood'
  if _k!='crit2deer0': QS[_k]='&crit2=1'
# His death in the throne room at the game's true light (SWORD1, Dec 24): head off first, and killed before he tore it off.
SETUP['kingdeath']=("const m=G.mobs.find(o=>o.type==='boss1');G.mobs.forEach(o=>{if(o!==m)o.dead=true});P.x=m.x+46;P.y=m.y+22;P.tx=null;m.state='chase';m.threat={p:999,pet:0};m.dir=1;"
  "m.kh={e:9,n:0,want:0,out:true,bats:[]};rollLoot=()=>[];W.clean=1;const H=()=>{if(!m.dead){m.root=99;m.atk=99;m.bolt=99}};H();W.god=1;W.focus={x:m.x+2,y:m.y-14};W.crop=[112,84];W.acts=[];for(let i=0;i<20;i++)W.acts.push([i,H]);W.acts.push([20,()=>killMob(m)]);W.n=230;")
SETUP['kingdeath_on']=SETUP['kingdeath'].replace("m.kh={e:9,n:0,want:0,out:true,bats:[]};","m.added=true;")
SETUP['kingdeath_wall']=SETUP['kingdeath'].replace("P.x=m.x+46","while(!blocked(m.x-26,m.y+5))m.x-=2;P.x=m.x+46",1)   # a wall on his left: the sword lands in front of him
for _k in ('kingdeath','kingdeath_on','kingdeath_wall'): AREA[_k]='crypt'
# HR1 built out (Art 2, Dec 24): the redrawn horse; FILM_QS='&horse2=1' (without: today's). h2ring: a rider going round in all 8
# directions; h2stop: he stops after each one; h2paddock: the paddock horses graze, look, swish, toss and amble; h2coats: the three coats walking every way.
_h2="G.mobs.length=0;W.god=1;simState.film=1;P.tx=null;W.acts=[];"
SETUP['h2ring']=_h2+"P.x=26*16;P.y=31*16;dev.mount=true;const x0=P.x,y0=P.y,Q=[[1,0],[.72,.7],[0,1],[-.72,.7],[-1,0],[-.72,-.7],[0,-1],[.72,-.7]];W.focus={x:x0,y:y0-14};W.crop=[72,60];let fx=0,fy=0;for(let i=0;i<288;i++)W.acts.push([i,()=>{const q=Q[Math.floor(i/36)];joy.active=true;joy.dx=q[0];joy.dy=q[1];W.focus.x=P.x;W.focus.y=P.y-14}]);W.n=288;"
SETUP['h2stop']=_h2+"P.x=26*16;P.y=31*16;dev.mount=true;const Q=[[1,0],[.72,.7],[0,1],[-.72,.7],[-1,0],[-.72,-.7],[0,-1],[.72,-.7]];W.focus={x:P.x,y:P.y-14};W.crop=[72,60];for(let i=0;i<256;i++)W.acts.push([i,()=>{const q=Q[Math.floor(i/32)];joy.active=i%32<16;joy.dx=q[0];joy.dy=q[1];W.focus.x=P.x;W.focus.y=P.y-14}]);W.n=256;"
SETUP['h2ns']=SETUP['h2stop'].replace('Q=[[1,0],[.72,.7],[0,1],[-.72,.7],[-1,0],[-.72,-.7],[0,-1],[.72,-.7]]','Q=[[0,1],[0,-1]]').replace('i/32','i/72').replace('i%32<16','i%72<52').replace('i<256','i<144').replace('W.n=256','W.n=144')  # straight toward you, straight away
for _c in ('chestnut','bay','grey','black'): SETUP['h2c'+_c]=SETUP['h2ring']+"horse.coat='%s';"%_c;AREA['h2c'+_c]='crossroads';CLASS['h2c'+_c]='warrior'
for _k in ('h2ring','h2stop','h2ns'): AREA[_k]='crossroads';CLASS[_k]='warrior'
for _k,_c,_w in (('h2wiz','wizard','oakstaff'),('h2arm','warrior','axe')): SETUP[_k]=SETUP['h2stop']+"W.weapon='%s';"%_w;AREA[_k]='crossroads';CLASS[_k]=_c
SETUP['h2paddock']="W.god=1;P.tx=null;W.acts=[];const H=curArea().crit.filter(c=>c.kind==='horse'),hs0=horseState;P.x=H[1].x-10;P.y=H[1].y+90;W.focus={x:(H[0].x+H[1].x)/2,y:(H[0].y+H[1].y)/2-8};W.crop=[120,84];let ff=0;"
SETUP['h2paddock']+="H.forEach((c,k)=>{c.x=c.hx;c.y=c.hy;c.coat=[0,2][k];c.ph=k*.3});const Q=[[['graze',75],['alert',45],['toss',23],['stand',22],['swish',19],['walk',45,-9,3],['stand',20],['walk',45,9,-3],['stand',6]],[['stand',10],['swish',19],['stand',16],['walk',36,8,4],['stand',12],['walk',36,-8,-4],['alert',35],['toss',23],['stand',13],['graze',100]]];"
SETUP['h2paddock']+="const at=k=>{let f=ff;for(const q of Q[k]){if(f<q[1])return[q,f];f-=q[1]}return[['stand',1],0]};horseState=c=>{const k=H.indexOf(c);if(k<0)return hs0(c);const[q,f]=at(k),ms=f*1000/30;if(q[0]==='walk'){c.walk=1;const r=hs0(c);return r}if(q[0]==='toss')return['toss',tossFrame({toss:ms/1000})];return[q[0],q[0]==='graze'?Math.floor(ms/HORSE_T.graze):q[0]==='swish'?Math.floor(ms/HORSE_T.swish):q[0]==='alert'?Math.floor(ms/500)%3===1?1:0:0]};"
SETUP['h2paddock']+="for(let i=0;i<300;i++)W.acts.push([i,()=>{ff=i;H.forEach((c,k)=>{const[q]=at(k);c.hop=9;c.snort=99;c.toss=null;c.swish=0;c.pose='stand';c.look=0;if(q[0]==='walk'){c.walk=1;c.vx=q[2];c.vy=q[3];c.dir=c.vx>0?1:-1}else{c.walk=0;c.ns=''}})}]);W.n=300;"
for _k,_x,_y in (('road3hole',35.5,24),('road3cross',26,25.5),('road3grass',19,21)):   # ROAD3: the stretch from the crossroads to the sinkhole; FILM_QS='&road3=1'
  SETUP[_k]="W.god=1;G.mobs.forEach(o=>o.dead=true);P.x=(%s)*16;P.y=(%s)*16;P.tx=null;W.focus={x:P.x,y:P.y};W.crop=[190,150];W.acts=[];W.n=6;"%(_x,_y);AREA[_k]='crossroads';CLASS[_k]='warrior'
SETUP['road3walk']="W.god=1;G.mobs.forEach(o=>o.dead=true);P.x=22*16;P.y=25.6*16;W.focus=P;W.crop=[176,132];W.acts=[];P.tx=37*16;P.ty=23.6*16;W.n=200;";AREA['road3walk']='crossroads';CLASS['road3walk']='warrior'
SETUP['h2amble']="W.god=1;P.tx=null;W.acts=[];const H=curArea().crit.filter(c=>c.kind==='horse');P.x=H[1].x-10;P.y=H[1].y+90;W.focus={x:(H[0].x+H[1].x)/2,y:(H[0].y+H[1].y)/2-8};W.crop=[120,84];H.forEach((c,k)=>{c.coat=[3,2][k];c.hop=99;c.snort=99;c.pose='stand'});const go=(k,vx,vy,t)=>()=>{const c=H[k];c.vx=vx;c.vy=vy;c.dir=vx>0?1:-1;c.walk=t;c.pose='stand'};W.acts.push([15,go(0,-12.5,2,1.2)],[70,go(1,12,4,1.5)],[60,()=>{H[0].pose='graze'}],[125,()=>{H[1].pose='graze'}],[165,go(1,-12,-4,1.5)],[215,go(0,12.5,-2,1.2)],[262,()=>{H[0].pose=H[1].pose='stand'}]);W.n=265;"  # the real thing: they cover ground (nothing here moves or draws them but the game)
AREA['h2amble']='town';CLASS['h2amble']='warrior'
AREA['h2paddock']='town';CLASS['h2paddock']='warrior'
# DROWN8 (Art 2 helper, Dec 24): the cistern's drowned monk (?drown=A). mkturn: all 8 views, standing then walking; mkgrab: four of them grab
# you from each side; mkfight: the real room, they rise, fight and die; mkdeath: his two deaths close up, stone and water.
_mk=("const ms=G.mobs.filter(o=>o.sp&&o.sp.group==='g_cis'&&o.type==='dead');G.mobs.forEach(o=>{if(ms.indexOf(o)<0)o.dead=true});W.god=1;W.clean=1;P.tx=null;W.acts=[];"
     "const more=n=>{while(ms.length<n){const q=ms[0],o=Object.assign({},q,{nid:9000+ms.length,dots:[],threat:{p:0,pet:0}});ms.push(o);G.mobs.push(o)}ms.forEach((o,i)=>{if(i>=n)o.dead=true;o.lying=0;o.getUp=0})};")
SETUP['mkturn']=_mk+("more(8);const D=['nw','n','ne','w','e','sw','s','se'],P9=[[0,0],[1,0],[2,0],[0,1],[2,1],[0,2],[1,2],[2,2]],X=SPOTX,Y=SPOTY;P.x=X+30;P.y=Y+34;let go=0;"
  "mobDirView=m=>D[ms.indexOf(m)]||'e';mobMoveTrack=m=>m._mv=!!go;for(let i=0;i<244;i++)W.acts.push([i,()=>{go=i>=66;ms.forEach((m,j)=>{m.state='idle';m.hx=m.x=X+P9[j][0]*30;m.hy=m.y=Y+P9[j][1]*32;m.stun=0;m.near=0;m.walk=go?(i-66)/30:0;m.spd=0});P.target=null}]);"
  "W.focus={x:X+30,y:Y+24};W.crop=[92,100];W.n=238;")
SETUP['mkgrab']=_mk+("more(4);const X=SPOTX+30,Y=SPOTY+34;P.x=X;P.y=Y;P.dir=1;const S4=[[1,0],[-1,0],[0,1],[0,-1]];ms.slice(0,4).forEach((m,j)=>{m.x=X-S4[j][0]*17;m.y=Y-S4[j][1]*17;m.hx=m.x;m.hy=m.y;m.state='chase';m.threat={p:999,pet:0};m.atk=0.6+j*0.5;m.hp=m.maxhp=9999});"
  "for(let i=0;i<260;i++)W.acts.push([i,()=>{P.x=X;P.y=Y;P.tx=null;P.target=null}]);W.focus={x:X,y:Y-8};W.crop=[92,84];W.n=200;")
SETUP['mkprior']=("P.lvl=15;P.hp=P.maxhp;const pr=G.mobs.find(o=>o.type==='prior');G.mobs.forEach(o=>{if(!(o.sp&&o.sp.group==='g_prior'))o.dead=true});W.god=1;W.clean=1;pr.graspCd=99;pr.riseCd=5;P.x=pr.x+6;P.y=pr.y+60;P.dir=1;P.tx=null;"
  "G.mobs.filter(o=>!o.dead).forEach(o=>{o.state='chase';o.threat={p:9999,pet:0};addAggro(o,P)});W.focus={x:pr.x,y:pr.y+26};W.crop=[206,130];W.acts=[];const kill=o=>()=>{if(!o.dead)killMob(o)};const ad=G.mobs.filter(o=>!o.dead&&o!==pr);W.acts.push([150,kill(ad[0])],[200,kill(ad[1])]);W.n=330;");AREA['mkprior']='dungeon1';CLASS['mkprior']='warrior'
SETUP['mkfight']=("P.lvl=15;P.hp=P.maxhp;P.x=16.5*16;P.y=51.6*16;P.dir=1;P.tx=16.5*16;P.ty=49.6*16;W.focus={x:16.6*16,y:47.6*16};W.crop=[206,112];W.god=1;W.clean=1;G.mobs.forEach(o=>{if(!(o.sp&&o.sp.group==='g_cis'))o.dead=true});"
  "const c=G.mobs.filter(o=>!o.dead);W.acts=[];const kill=[190,250,300,340];for(let f=0;f<420;f++)W.acts.push([f,()=>{const q=c.filter(m=>!m.dead&&!m.lying).sort((a,b)=>Math.hypot(a.x-P.x,a.y-P.y)-Math.hypot(b.x-P.x,b.y-P.y))[0];if(q)P.target=q;const k=kill.indexOf(f);if(k>=0&&q)killMob(q)}]);"
  "W.casts=[];for(let f=80;f<340;f+=40)W.casts.push([f,'strike']);W.n=420;")
SETUP['mkdeath']=_mk+("more(2);const at=[[14.3*16,50*16,1],[17.4*16,48.3*16,-1]];P.x=19.6*16;P.y=50.4*16;P.dir=-1;for(let i=0;i<130;i++)W.acts.push([i,()=>{P.target=null;ms.slice(0,2).forEach((m,j)=>{if(m.dead)return;m.x=m.hx=at[j][0];m.y=m.hy=at[j][1];m.dir=at[j][2];m.state='idle'})}]);"
  "W.acts.push([30,()=>killMob(ms[0])],[66,()=>killMob(ms[1])]);W.focus={x:16.4*16,y:48.7*16};W.crop=[112,68];W.n=165;")
for _k in ('mkturn','mkgrab','mkfight','mkdeath'):
    SETUP[_k]=SETUP[_k].replace('SPOTX','(SX*16)').replace('SPOTY','(SY*16)').replace('SX','9.6').replace('SY','20.6');AREA[_k]='dungeon1_f2';CLASS[_k]='warrior';QS[_k]='&drown=A';VIEW[_k]=(1000,900,1)
async def main(scene):
  os.makedirs(OUT,exist_ok=True)
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    vw=VIEW.get(scene,(390,844,2));pg=await b.new_page(viewport={'width':vw[0],'height':vw[1]},device_scale_factor=vw[2])
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    if os.environ.get('FILM_PATCH'):   # ED1c: append a draft file to js/area.js (a later function of the same name wins), to film drafts without touching the game
      _extra=open(os.environ['FILM_PATCH']).read()
      async def _patch(route):
        await route.fulfill(body=open(ROOT+'/js/area.js').read()+'\n'+_extra,content_type='text/javascript')
      await pg.route('**/js/area.js*',_patch)
    if scene in CLASS:
      await pg.goto('file://'+ROOT+'/index.html?debug&film');await pg.evaluate("c=>{localStorage['ashfen-class']=JSON.stringify(c)}",CLASS[scene])
    await pg.goto('file://'+ROOT+'/index.html?debug&film&level=9&area='+AREA.get(scene,'crypt')+QS.get(scene,'')+os.environ.get('FILM_QS',''))   # FILM_QS='&birds': film with a draft URL flag on
    await pg.wait_for_timeout(1500)
    try: await pg.click('text=Play',timeout=1500)
    except Exception: pass
    await pg.wait_for_timeout(1500)
    if scene in ('gatefront','gatewalk'): await pg.wait_for_timeout(5000)   # the town past the gate is built a moment after you arrive
    if AREA.get(scene)=='town':   # Town 1 is DEV-only (no ?area= entry yet): walk in by hand and let it build
      await pg.evaluate("()=>__game.enterZone('town')");await pg.wait_for_timeout(2500)
    js='''()=>{const G=__game,P=G.player,W={};simState.busy=true;'''+SETUP[scene]+('W.clean=1;' if CLEAN else '')+'''
      if(scene==='crowd'){}const cv=document.querySelector('canvas'),out=[];const dt=1/30;
      if('weapon' in W){if(W.weapon)inv.equip.weapon=W.weapon;else delete inv.equip.weapon}if('off' in W){if(W.off)inv.equip.offhand=W.off;else delete inv.equip.offhand}if(W.song)P.songNext=W.song;
      for(let i=0;i<(W.pre||0);i++){if(W.god)P.hp=P.maxhp;time+=dt;update(dt)}if(W.preAct)W.preAct();floats.length=0;
      for(let i=0;i<W.n;i++){if(W.god)P.hp=P.maxhp;if(W.hold)G.mobs.forEach(m=>{if(!m.dead)m.root=99});if(i===W.at&&W.act)W.act();
        (W.acts||[]).forEach(([f,fn])=>{if(f===i)fn()});(W.casts||[]).forEach(([f,id,tier,crit])=>{if(f===i){P.gcd=0;P.cds[id]=0;P.mp=999;P.target=W.focus&&G.mobs.find(m=>!m.dead)||P.target;impForce=tier==null?null:{tier:tier,crit:crit};cast(ABI[id],true);impForce=null}});time+=dt;update(dt);if(W.clean)floats.length=0;render();
        if(W.crop){const k=W.k||(W.k=document.createElement('canvas')),g=(k.width=W.crop[0],k.height=W.crop[1],k.getContext('2d'));g.imageSmoothingEnabled=false;
          g.drawImage(cv,Math.round((W.focus.x-W.crop[0]/2-camX)*S),Math.round((W.focus.y-W.crop[1]/2-camY)*S),W.crop[0]*S,W.crop[1]*S,0,0,W.crop[0],W.crop[1]);if(W.nums)floats.forEach(f=>{if(f.t<0)return;const p=f.t/f.life;g.globalAlpha=p<0.65?1:Math.max(0,1-(p-0.65)/0.35);g.font='700 9px ui-monospace,Menlo,monospace';g.textAlign='center';g.lineWidth=2;g.strokeStyle='#000';const X=Math.round(f.x-W.focus.x+W.crop[0]/2),Y=Math.round(f.y-12*(1-(1-p)*(1-p))-W.focus.y+W.crop[1]/2);g.strokeText(f.txt,X,Y);g.fillStyle=f.col;g.fillText(f.txt,X,Y)});g.globalAlpha=1;out.push(k.toDataURL())}
        else out.push(cv.toDataURL())}
      return out}'''.replace("scene==='crowd'","true")
    shots=await pg.evaluate(js)
    for i,s in enumerate(shots): open(f'{OUT}/{scene}{i:03d}.png','wb').write(base64.b64decode(s.split(',')[1]))
    if scene.startswith('mal'): print('log',await pg.evaluate("()=>[...document.querySelectorAll('#log div')].slice(-14).map(e=>e.textContent)"))
    print(scene,len(shots),'errors',errs,'S',await pg.evaluate('()=>S')); await b.close()
OUT=os.environ.get('FILM_OUT','/tmp/film')
CLEAN=len(sys.argv)>2 and sys.argv[2]=='clean'
asyncio.run(main(sys.argv[1]))
