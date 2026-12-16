"""Contact sheet of a class in 8 directions, drawn by the game's own code (P8): for checking while drawing, not for the owner.
Columns n ne e se s sw w nw; rows: empty-handed, equipped standing, equipped step, then every beat of the main attack and of
each other move. Run: python3 tools/showcase/dirs_sheet.py <class> <weapon|-> <offhand|-> <out.png> [draft player_dirs.js]"""
import base64, io, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); CLS, WID, OH, OUT = sys.argv[1:5]
WID, OH = WID.strip('-'), OH.strip('-'); D = open(sys.argv[5] if len(sys.argv) > 5 else R + '/js/data/player_dirs.js').read()
JS = """([cls,wid,oh])=>{const V=['n','ne','e','se','s','sw','w','nw'],CW=46,CH=46,E=(w,o)=>({id:'x',cls:cls,w:w,oh:o,ch:'',hd:'',lg:'',x:0,y:0,dir:1,walk:0,fightT:time});
 const G=p8Gear(E(wid,oh)),rows=[v=>p8Img(v,E('','')),v=>p8Img(v,E(wid,oh)),v=>p8Img(v,E(wid,oh)).steps[0]],nm=['bare','equipped','step'];
 const add=(n,W,g)=>{if(W)W.T.forEach((t,k)=>{nm.push(n+k);rows.push(v=>p8Swing(g,W,v,k,W.v[v].b[k].l||0).im)})};
 if(wid)add('main',G.A&&G.A.sw,G);const CX=G.A&&(!wid&&G.A.cxe||G.A.cx);if(CX)CX.v.n.b.forEach((b,k)=>{if([0,2,3,5].includes(k)){nm.push('cast'+k);rows.push(v=>p8Swing(G,CX,v,k,0).im)}});const CS=G.A&&(!wid&&G.A.cse||G.A.cs);for(const c in CS||{})[0,3,4,5].forEach(k=>{nm.push(c+k);rows.push(v=>p8Swing(G,CS[c],v,k,CS[c].v[v].b[k].l||0).im)});const g2=p8Gear(E(cls==='monk'?'':wid,oh));for(const k in (G.A&&G.A.sk)||{})add(k,!wid&&G.A.ske&&G.A.ske[k]||G.A.sk[k],G);for(const k in (G.A&&G.A.mv)||{})add(k,G.A.mv[k],/^p\\d|main/.test(k)?p8Gear(E('',oh)):g2);
 if(G.D&&PLAYER_DIRS[cls].L){const L=E(wid,oh);L.fightT=null;nm.push('calm','calmstep');rows.push(v=>p8Img(v,L),v=>p8Img(v,L).steps[0]);const GL=p8Gear(L);for(const k in (GL.A&&GL.A.sk)||{})add('lute '+k,GL.A.sk[k],GL)}
 const c=document.createElement('canvas');c.width=CW*8;c.height=CH*rows.length;const g=c.getContext('2d');g.fillStyle='#7a8a5c';g.fillRect(0,0,c.width,c.height);
 rows.forEach((f,r)=>V.forEach((v,i)=>{const im=f(v);if(!im){nm[r]+=' MISSING '+v;return}const x=i*CW+(CW>>1),y=r*CH+34;g.fillStyle='#5c6a44';g.fillRect(x-4,y-1,9,1);g.drawImage(im.c,x-(im.w>>1),y-im.h+(im.by||0)+1)}));
 return [c.toDataURL(),nm]}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); g = b.new_page(); g.on('pageerror', lambda e: print('ERR', e))
    g.route('**/player_dirs.js*', lambda r: r.fulfill(body=D, content_type='text/javascript'))
    g.goto('file://' + R + '/index.html?debug'); g.wait_for_timeout(800); u, names = g.evaluate(JS, [CLS, WID, OH]); b.close()
im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); im.resize((im.width * 4, im.height * 4), Image.NEAREST).save(OUT); print(OUT, names)
