// Pixel notes (Art 1, owner Dec 14 17:31: "a way to mark pixels and show you where I'm talking about"): writes
// tools/pixelnotes/pictures.json, every picture the page can show (players in 8 directions, today's player stands,
// every monster's direction stands). Run: node tools/pixelnotes/build.js, then republish the "Pixel notes" artifact
// (index.html + pictures.json). Saved notes live in its database, collection "marks" (Claude reads them with db_list).
const fs=require('fs'),R=__dirname+'/../../';const g=s=>fs.readFileSync(R+s,'utf8');
const sp=g('js/data/sprites.js');const P=eval('('+sp.match(/const PLAYER15=([\s\S]*?\});\n/)[1]+')');const RC=eval('('+sp.match(/const RAG15_COMMON=(\{[^}]*\})/)[1]+')');
const md=g('js/data/mob_dirs.js');const t=md.slice(md.indexOf('const MOB_DIRS=')+15);const M=eval('('+t.slice(0,t.lastIndexOf('}')+1)+')');
eval(g('js/data/player_dirs.js').replace('const ','global.'));
const out=[];
for(const c in PLAYER_DIRS){const pal=Object.assign({},RC,P[c].c);for(const v in PLAYER_DIRS[c])for(const f of ['s','a','b'])out.push({id:'player/'+c+'/'+v+'/'+({s:'stand',a:'step1',b:'step2'})[f],group:'Players: '+c+' (8 directions)',rows:PLAYER_DIRS[c][v][f],pal})}
for(const c in P){const pal=Object.assign({},RC,P[c].c);out.push({id:'player/'+c+'/today/stand',group:'Players: today',rows:(P[c].ne||P[c].e||P[c]).s,pal})}
for(const k in M){const V=M[k].v;for(const d in V){if(V[d]&&V[d].stand)out.push({id:'monster/'+k+'/'+d+'/stand',group:'Monsters: '+k,rows:V[d].stand,pal:M[k].pal})}}
// Pictures added by hand when needed (area overviews etc.): tools/pixelnotes/pics.json, image files in pics/; listed first.
const extra=fs.existsSync(__dirname+'/pics.json')?JSON.parse(fs.readFileSync(__dirname+'/pics.json','utf8')):[];out.unshift(...extra);
fs.writeFileSync(__dirname+'/pictures.json',JSON.stringify(out));console.log(out.length,'pictures');
