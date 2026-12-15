"""Art 1 pixel notes: the classes under review (armed, standing, 8 directions) taken from the game's own drawing code.
Run: python3 tools/art1notes/classes.py [draft player_dirs.js]  -> tools/art1notes/pictures.json"""
import json, os, sys
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H)); D = sys.argv[1] if len(sys.argv) > 1 else None
SETS = [['wizard', 'Wizard', 'lowmoon', 'lantern', 1], ['necro', 'Necromancer', 'lowmoon', 'lantern', 1], ['enchanter', 'Enchanter', 'emberscep', 'lantern', 1], ['magician', 'Magician', 'emberscep', 'lantern', 1],
        ['druid', 'Druid', 'mosscrook', 'lantern', 1], ['shaman', 'Shaman', 'wolfspear', 'fentotem', 1]]
JS = """S=>{const A='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789',out=[];
 S.forEach(([c,n,w,o,ft])=>['n','ne','e','se','s','sw','w','nw'].forEach(v=>{const im=p8Img(v,{cls:c,w:w,oh:o,ch:'',hd:'',lg:'',fightT:ft?time:null}),d=im.c.getContext('2d').getImageData(0,0,im.w,im.h).data,p={},pal={};let k=0,rows=[];
  for(let y=0;y<im.h;y++){let r='';for(let x=0;x<im.w;x++){const i=(y*im.w+x)*4;if(!d[i+3]){r+='.';continue}
   const q='#'+[0,1,2].map(j=>d[i+j].toString(16).padStart(2,'0')).join('');if(!p[q]){p[q]=A[k++];pal[p[q]]=q}r+=p[q]}rows.push(r)}
  while(rows.every(r=>r[0]==='.'))rows=rows.map(r=>r.slice(1));while(rows.every(r=>r.endsWith('.')))rows=rows.map(r=>r.slice(0,-1));
  out.push({id:'player/'+c+(ft?'':'-lute')+'/'+v+'/stand',group:n+', round 1 (8 directions)',rows:rows,pal:pal})}));return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); g = b.new_page()
    if D: g.route('**/player_dirs.js*', lambda r: r.fulfill(body=open(D).read(), content_type='text/javascript'))
    g.goto('file://' + R + '/index.html?debug'); g.wait_for_timeout(800); o = g.evaluate(JS, SETS); b.close()
old = json.load(open(os.path.join(H, 'pictures.json')))
json.dump(dict(old, pictures=o) if isinstance(old, dict) else o, open(os.path.join(H, 'pictures.json'), 'w')); print(len(o), type(old).__name__)
