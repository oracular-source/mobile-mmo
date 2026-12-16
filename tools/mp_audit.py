"""MP1 audit: what does a teammate see of each move? Two real games linked with ?net=local: a guest uses every ability of its
class on two pinned monsters, and the host only watches. For each move it writes down what each screen got (monster effects,
flying things, words, circles) and lays both screens side by side on one sheet per class.
Run: python3 tools/mp_audit.py [class ...]   -> /tmp/mp/<class>.png and /tmp/mp/audit.json"""
import os, sys, json, io, re, base64
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'teaser', 'd4'))
import group_lib as G
from PIL import Image, ImageDraw
G.PATCHES = {'render.js': G.PATCHES['render.js']}
from playwright.sync_api import sync_playwright
OUT = '/tmp/mp'
CLS = 'druid warrior rogue necro cleric enchanter paladin shadowknight wizard magician ranger monk shaman bard'.split()
SHOTS = [3, 8, 18, 45, 75]      # frames after the press (30 a second)
BOX = 92                        # game pixels shown around the fight

SETUP = r"""(a)=>{const l=mobs.filter(m=>!m.dead&&!m.def.named&&!m.def.boss).sort((x,y)=>dist(x,player)-dist(y,player)).slice(0,2);
  window.__pin=l.map((m,i)=>({m:m,x:a.x+22,y:a.y-4+i*13}));
  mobs.filter(m=>l.indexOf(m)<0).forEach(m=>{const i=mobs.indexOf(m);mobs.splice(i,1)});spawns.forEach(s=>{if(!l.some(m=>m.sp===s)){s.timer=Infinity;s.mob=null}});
  __D.pre=()=>{__pin.forEach(p=>{const m=p.m;m.dead=false;m.maxhp=99999;m.hp=99999;m.atk=5;m.bolt=9;if(!(m.fear>0)&&!(m._kbT>0)){m.x=p.x;m.y=p.y}m.hx=p.x;m.hy=p.y})};return l.map(m=>m.type)}"""
CLEAR = r"""()=>{__pin.forEach(p=>{Object.assign(p.m,{root:0,snare:0,stun:0,mez:0,fear:0,aslow:0,chill:0,mark:0,discord:0,lost:0,crack:0,weak:null,_oth:{}});p.m.dots.length=0})}"""
CLEARG = r"""()=>{mirrors.forEach(m=>{Object.assign(m,{root:0,snare:0,stun:0,mez:0,fear:0,aslow:0,chill:0,mark:0,discord:0,lost:0,crack:0,weak:null,_mine:{},_last:{}});m.dots.length=0});
  player.buffs={};player.songs=[];player.hots=[];player.fd=0;player.shroud=0;grounds.length=0;traps.length=0;decoy=null;player.cds={};player.cast=null;player.pose=null;player.sit=false}"""
REC = r"""()=>{const r=window.__rec={fx:{},fl:{},beam:0,part:0};const p0=fxo.push.bind(fxo),b0=beams.push.bind(beams),q0=parts.push.bind(parts),f0=floats.push.bind(floats);
  if(!window.__hooked){window.__hooked=1;fxo.push=(...a)=>{a.forEach(f=>__rec.fx[f.k]=(__rec.fx[f.k]||0)+1);return p0(...a)};beams.push=(...a)=>{__rec.beam++;return b0(...a)};parts.push=(...a)=>{__rec.part++;return q0(...a)};floats.push=(...a)=>{a.forEach(f=>__rec.fl[f.text||f.s||f.txt||JSON.stringify(f).slice(0,60)]=1);return f0(...a)}}}"""
MOBFX = r"""(g)=>(g?[...mirrors.values()]:__pin.map(p=>p.m)).map(m=>{const o={};['root','snare','stun','mez','fear','aslow','chill','mark','discord','lost','crack'].forEach(k=>{if(m[k]>0)o[k]=Math.round(m[k]*10)/10});if(m.weak&&m.weak.t>0)o.weak=1;if(m.dots.length)o.dots=m.dots.map(d=>d.id);return o})"""
CAM = r"""(a)=>{window.__cam={x:a.x+8-VW/2,y:a.y-8-VH/2}}"""
CROP = r"""(b)=>{const c=document.getElementById('c'),w=b*S,o=document.createElement('canvas');o.width=o.height=Math.round(w);o.getContext('2d').drawImage(c,c.width/2-w/2,c.height/2-w/2,w,w,0,0,o.width,o.height);return o.toDataURL()}"""

def img(u): return Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB')

def run(br, cls, level=12):
    g = G.Group(br, [('warrior', 'You', ''), (cls, 'Mate', '')], 'crossroads', level)
    g.connect(); spot = g.ev(0, "()=>{const s=__open(player.x,player.y);return s}")
    g.ev(0, SETUP, spot); g.ev(0, "a=>{__place(a.x-4,a.y+26,1)}", spot); g.ev(1, "a=>{dev.god=true;settings.autoCast=false;__place(a.x,a.y,1)}", spot)
    g.step(40)
    abl = g.ev(1, "()=>CLASSES[CLS].abilities.map(a=>a.id)")
    out, rows = [], []
    for aid in abl:
        g.ev(0, CLEAR); g.ev(1, CLEARG); g.step(12); g.ev(0, CLEAR); g.ev(1, CLEARG)
        g.ev(1, "a=>{__place(a.x,a.y,1);player.mp=maxMP(player.lvl);const A=ABI[%s];if(/petheal|petbuff|detonate/.test(A.kind)||A.shroud){const s=AB.find(b=>b.kind==='pet');if(s&&!pet)raisePet(s.pet)}if(A.kind==='crescendo')player.songs=['dirge']}" % json.dumps(aid), spot)
        for i in (0, 1): g.ev(i, CAM, spot)
        g.step(20); g.all(REC)
        r = g.ev(1, "()=>{const A=ABI[%s];const t=[...mirrors.values()].sort((a,b)=>dist(a,player)-dist(b,player))[0];player.target=t;seedRng(5);let k=0;for(;k<8;k++){if(applyAbilityCore(A,A.tgt?t:null,false)!=='miss')break}return {n:A.name,kind:A.kind,lvl:A.lvl,tries:k}}" % json.dumps(aid))
        shots = []; k = 0
        for f in SHOTS:
            g.step(f - k); k = f
            shots.append([img(x) for x in g.all(CROP, BOX)])
            if f == 18: r['mob_you'] = g.ev(1, MOBFX, 1); r['mob_mate'] = g.ev(0, MOBFX, 0)
        for i, w in ((1, 'caster'), (0, 'mate')):
            r[w] = g.ev(i, "()=>({fx:__rec.fx,beam:__rec.beam,part:__rec.part,fl:Object.keys(__rec.fl).slice(0,8)})")
        r['id'] = aid; out.append(r); rows.append((r['n'], shots))
    errs = g.errs; g.close()
    s = 150; n = len(SHOTS); sheet = Image.new('RGB', (70 + s * n * 2 + 12, (s + 4) * len(rows) + 16), '#222'); d = ImageDraw.Draw(sheet)
    d.text((74, 2), 'CASTER', fill='white'); d.text((86 + s * n, 2), 'TEAMMATE SEES', fill='#9fd8ff')
    for y, (nm, sh) in enumerate(rows):
        Y = 16 + y * (s + 4); d.text((2, Y + 60), nm[:11] + '\n' + nm[11:], fill='white')
        for x, (mate, me) in enumerate(sh):
            sheet.paste(me.resize((s, s)), (70 + x * s, Y)); sheet.paste(mate.resize((s, s)), (82 + (n + x) * s, Y))
    sheet.save('%s/%s.png' % (OUT, cls)); return out, errs

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); G.serve(); res = {}
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for c in sys.argv[1:] or CLS:
            res[c], e = run(br, c); print(c, len(res[c]), 'errors', e[:3], flush=True)
            json.dump(res, open(OUT + '/audit%s.json' % ('_' + c if len(sys.argv) > 1 else ''), 'w'), indent=1)
