// CREEK2 (owner, Dec 26: "it's going the wrong way and wouldn't make sense for it to end at the graveyard. Maybe we should have it pass
// the graveyard and it's leaking into the graveyard?"). Web game: off unless the address has ?creek2=1.
// LIVE in Godot since his yes (Dec 26): the exporters and tools/godot_import_map.py always switch it on. The web game keeps the old creek.
// The creek comes in from the east, goes under the road bridge, turns south at the graveyard, passes under the west road by a small
// bridge and leaves south of the graveyard. A trickle breaks off at the bend and soaks through the broken fence into its pond.
// Loaded after the maps and before anything builds them; js/water2.js works the current out again for the new shape.
'use strict';
const CREEK2=/[?&]creek2=1/.test(location.search);
// [row, first column, tiles] on the crossroads' map
const CREEK2_TILES=[[18,1,'~~~w'],[19,1,'w~~w'],[20,1,'w~~,'],[21,2,'~~w'],[22,2,'w~~w'],[23,3,'~~,'],[24,2,'w~~w'],[25,2,'~~~,'],[26,2,'~~,,'],[27,1,'w~~'],[28,2,'~~w'],[29,2,'~~'],
  [30,2,'HH'],[31,2,'HH'],[32,2,'~~'],[33,2,'~~w'],[34,2,'~~'],[35,1,'~~~'],[36,1,'~~w'],[37,1,'~~,'],[38,1,'~~~,'],[39,2,'~~'],[40,2,'~~w'],[41,2,'~~'],[42,2,'~~T'],[43,2,'~~'],[44,2,'~~']];
if(CREEK2){
  const X=MAPS.crossroads,G=MAPS.graveyard,put=(r,x,s)=>r.slice(0,x)+s+r.slice(x+s.length);
  CREEK2_TILES.forEach(([y,x,s])=>X.tiles[y]=put(X.tiles[y],x,s));
  for(let y=5;y<G.tiles.length;y++)G.tiles[y]=put(G.tiles[y],45,X.tiles[y-5].slice(0,3)); // the three columns both maps share
  X.edge.push(['south',2,3,'water']);
  X.join=X.join.map(j=>j[0]==='south'?['south','town1',-5,-42,5]:j); // left of Town 1's fence the picture is the creek's own way out, not the town's woods
  // Left of Town 1's map the picture is the crossroads' too, or the creek stops dead at the town's corner (you can walk up to it).
  // Looks only: the rules importer (tools/godot_import_map.py, &rules=1) leaves it out, so nothing lives on that side twice.
  if(!/[?&]rules=1/.test(location.search))MAPS.town1.join.push(['west','crossroads',5,42,0]);
  G.things=G.things.replace('exit east_creek 47 24','exit east_creek 47 27');       // the old spot is mid-creek now; this one is on the marshy bank
  X.things=X.things.replace('critter deer 3.4 36.6','critter deer 5.6 36.6');
}
// The small bridge on the west road: you walk across the screen, so the boards run up and down, with a low rail along either side.
function creek2Bridge(R,X,Y){const c={a:'#1f1612',b:'#33251b',c:'#4b3828',d:'#634b34',e:'#7e6143',f:'#9d7d57',F:'#c0a077',n:'#435634'},x0=X-3,W=38;
  R(x0+1,Y+31,W-2,3,'rgba(4,9,14,0.55)');                                              // its shadow on the water
  for(let x=0;x<W;x++){const k=Math.floor(x/4),r=ah(k,7,1401),gap=x%4===3,top=2+(ah(k,3,1402)<0.25?1:0),bot=28+(ah(k,4,1402)<0.3?-1:0);
    R(x0+x,Y+top,1,bot-top,gap?c.b:r>0.75?c.c:r<0.2?c.e:c.d);if(!gap){if(x%4===0)R(x0+x,Y+top,1,bot-top,r>0.75?c.d:c.e);if(ah(x,k,1403)<0.4)R(x0+x,Y+6+Math.floor(ah(x,k,1404)*18),1,3,c.c)}
    R(x0+x,Y+bot,1,3,gap?c.a:c.b)}                                                      // the boards' cut ends
  for(const y of [3,26])for(let k=0;k<9;k++)R(x0+1+k*4,Y+y,1,1,c.a);                     // nails
  const rail=(y,h)=>{R(x0,Y+y+3,W,1,'rgba(10,6,4,0.45)');R(x0+1,Y+y,W-2,1,c.f);R(x0+1,Y+y+1,W-2,1,c.c);
    for(const x of [0,12,24,35]){R(x0+x,Y+y-2,3,h,c.b);R(x0+x,Y+y-2,2,h-1,c.d);R(x0+x,Y+y-2,2,1,c.F);R(x0+x,Y+y-1,1,h-2,c.e)}};
  rail(-3,7);rail(22,10);R(x0,Y+27,2,1,c.n);R(x0+25,Y+27,1,1,c.n)}
