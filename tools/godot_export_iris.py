#!/usr/bin/env python3
"""Brother Iris, his fires, candles and the finale's souls and watching eye, captured from the web game for Godot.

  python3 tools/godot_export_iris.py     -> godot/assets/iris/iris_moves.png + iris_moves.json   (iris.png stays: his plain poses and death)

The game runs in headless Chrome and hands over its own pictures pixel for pixel (js/malrec*.js); nothing is redrawn or scaled.
His eye is its own small picture laid over an empty hood, so five ways to look don't make five sheets of poses.

The json: `pics` name -> list of [x, y, w, h, ox, oy]: where it is on the sheet, and its top-left from the spot it stands on (his
feet; an orb's middle; a candle's foot). Pixel 0,0 of the sheet is white, for loose dots. Bosses in the finale are mirrored
when they face left: ox becomes odd[name] - ox - w.
"""
import json, os
from PIL import Image
from playwright.sync_api import sync_playwright

import godot_export_mob as mob

mob.PORT = 8791
OUT = os.path.join(mob.ROOT, 'godot', 'assets', 'iris')
SHEET_W = 1024
STEPS = 16                                  # pictures of a soul's shape filling out (js/malrec_finale.js finSoulDrawLit, 0.65 s)

CAPTURE = r"""(STEPS)=>{
const P={},odd={},url=c=>c.toDataURL('image/png');
const add=(n,c,ox,oy)=>{(P[n]=P[n]||[]).push([url(c),ox,oy])};
const cvs=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const film=(w,h,fx,fy,fn)=>{const c=cvs(w,h),g=c.getContext('2d'),was=lx;g.imageSmoothingEnabled=false;g.translate(fx,fy);lx=g;try{fn()}finally{lx=was}return c};
// ---- his body: every frame of the fight with an empty hood, and the eye by itself (malPose, m8Eye)
const M=MALREC8,B=M.box,pic=(n,rows,box,o)=>add(n,m8Im(rows).c,box[0]+(o?o[0]:0),box[1]+(o?o[1]:0));
for(const k of ['idle2','idle4','cast2L','cast2R','cast4L','cast4R','spin2','spin4','strain','rip'])
  M.seq[k].forEach((s,i)=>pic(k,m8Rows(k,i),B,(M.off[k]||[])[i]));
[-2,-1,0,1,2].forEach(l=>pic('eye',M.eye[String(l)],M.eye.box));
const off={};for(const k in M.off)if(!['spawn','emerge'].includes(k))off[k]=M.off[k];
// ---- the entrance: praying, rising; the rise's eye as what changes for each way it looks (drawn looking 1)
const E=MALREC_ENTA,eyes={};
['pray','rise'].forEach(k=>{const S=E[k];for(let i=0;i<S.ms.length;i++)pic(k,i?m8Apply(S.rows,S.p[i-1]):S.rows,E.box)});
for(const l of [-2,-1,0,2])E.rise.ms.forEach((_,i)=>{const e=(E.rise.eyes[String(l)]||[])[i]||[],g=E.rise.rows.map(r=>'.'.repeat(r.length));
  pic('rise_eye'+l,e.length?m8Apply(g,e):g,E.box)});
// ---- fires, shots, candles
for(const r in M.orb)M.orb[r].forEach(q=>pic('orb'+r,q.rows,q.box));
M.shot.forEach(d=>d.forEach(q=>pic('shot',q.rows,q.box)));
for(const k of ['up','dead']){const t=D1SET['cstick_'+k],w=Math.max(...t.rows.map(r=>r.length)),h=t.rows.length;
  add('candle_'+k,film(w,h,-t.ox,-t.oy,()=>malCandPic(k,0,0)),t.ox,t.oy)}odd.candle_dead=1;
// ---- the altar's eye
const alt=curArea().objs.find(o=>o.kind==='altar'),at=D1SET[D1USE.altar[0]];film(4,4,0,0,()=>altarEye({eye:alt}));
add('altar_eye',altEyePic,26,11);
// ---- shadows (js/render.js shadow)
const rs=[...new Set(E.pray.sh.concat(E.rise.sh,[TYPES.malrec.shadow]))].sort((a,b)=>a-b);
rs.forEach(r=>add('shadow'+r,film(2*r+1,3,r,1,()=>shadow(0,0,r)),-r,-1));
// ---- the finale: souls, the two shapes filling out, the watching eye
const I=finImgs(),N=MFN,tint=MFIN_FX.soul.tint;
for(const k of ['bell','prior'])I.soul[k].forEach(im=>add('soul_'+k,im.c,-(im.w>>1),-(im.h>>1)));
for(const [k,type] of [['bell','bellringer'],['prior','prior']]){const m={x:0,y:0,dir:1,def:{img:type}},S=finShape(m),L=S.w>>1;
  odd['shape_'+k]=odd['rim_'+k]=S.w&1;
  for(let i=0;i<=STEPS;i++){const u=i<STEPS?(i+0.5)/STEPS:1,r=S.dmax*finEase(u)+1,SH=N.shape,
      go=(n,col)=>add(n,film(S.w,S.h,0,0,()=>S.P.forEach(p=>{if(p.d>r)return;const c=col(p,p.d>r-2&&u<1);if(c){lx.fillStyle=c;lx.fillRect(p.x,p.y,1,1)}})),-L,1-S.h);
    go('shape_'+k,()=>SH.fill);go('rim_'+k,(p,f)=>f?SH.hot:p.hot?tint[k].e:p.rim?(p.hash<SH.tintShare?tint[k].t:SH.rim):null)}}
const X=MFIN_FX.eye,W=X.ball[0].length,H=X.ball.length,ox=-(W>>1),oy=-(H>>1),was=MFIN.eye,drip=N.eye.drip;
const eye=(e,h,y0)=>{MFIN.eye=Object.assign({x:0,y:0,t:10,look:{x:0,y:0},lean:0,blinkT:0},e);return film(W,h,-ox,-oy-y0,()=>finEyeDrawLit())};
for(let y=-1;y<=1;y++)for(let x=-3;x<=3;x++)add('ball',eye({look:{x,y}},H-1,0),ox,oy);
add('ball_stare',eye({flee:{t:0}},H-1,0),ox,oy);
for(let f=0;f<X.tendrils.length;f++)add('veins',eye({t:10+(f+0.01)/X.tfps},18,H-1),ox,oy+H-1);
for(let n=1;n<=H-2;n++)add('lid',film(W,H,0,0,()=>{for(let yy=1;yy<=n;yy++)for(let xx=0;xx<W;xx++)if('wWsva'.includes(X.ball[yy][xx])){lx.fillStyle=yy===n?X.lid.edge:X.lid.lid;lx.fillRect(xx,yy,1,1)}}),ox,oy);
add('eye_whole',finEyeFull(),ox,oy);MFIN.eye=was;
return{P,odd,data:{
  ms:{pray:E.pray.ms,rise:E.rise.ms},shadow:{pray:E.pray.sh,rise:E.rise.sh,stand:TYPES.malrec.shadow},off,spin:M.spin,
  altar:[alt.x*T+at.ox,alt.y*T+at.oy],stands:MALREC_ENTRANCE.candles,
  lights:curArea().lights.filter(l=>l.ent).map(l=>({x:l.x,y:l.y,r:l.r,w:l.w,stage:l.ent,stand:!!l.cand})),
  hood_out:MALREC_AT.hoodOut,eye_out:MALREC_AT.eyeOut,eye_out_t:MALREC_AT.eyeOutT,tips:X.tips,ball:[W,H]}}}"""


def capture():
    srv, errors = mob.serve(), []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
            pg = b.new_page(viewport={'width': 390, 'height': 844})
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.goto('http://127.0.0.1:%d/index.html?debug&film&area=dungeon1_f2' % mob.PORT, wait_until='load')
            pg.wait_for_function('window.__game', timeout=60000)
            pg.evaluate('startGame()')
            pg.wait_for_function("()=>{const A=curArea();return A&&A.id==='dungeon1_f2'&&!buildJob}", timeout=60000)
            res = pg.evaluate(CAPTURE, STEPS)
            b.close()
    finally:
        srv.shutdown()
    if errors:
        print('page errors:', errors)
    return res


def main():
    res = capture()
    ims, spots = {('dot', 0): Image.new('RGBA', (1, 1), (255, 255, 255, 255))}, {}
    for n, list_ in res['P'].items():
        for i, (u, ox, oy) in enumerate(list_):
            im = mob.img(u)
            bb = im.getchannel('A').getbbox()
            if bb:
                ims[n, i], spots[n, i] = im.crop(bb), (ox + bb[0], oy + bb[1])
    dot = ims.pop(('dot', 0))
    mob.SHEET_W = SHEET_W
    packed, at = mob.pack({k: v for k, v in ims.items()})
    low = max(at[k][1] + ims[k].height for k in ims)
    sheet = Image.new('RGBA', (SHEET_W, (low + 2 + 3) // 4 * 4), (0, 0, 0, 0))   # two rows down: the white dot has the top one
    sheet.paste(packed.crop((0, 0, SHEET_W, low)), (0, 2))
    sheet.paste(dot, (0, 0))
    sheet.save(os.path.join(OUT, 'iris_moves.png'), optimize=True)
    pics = {n: [[at[n, i][0], at[n, i][1] + 2, *ims[n, i].size, *spots[n, i]] if (n, i) in ims else 0 for i in range(len(l))]
            for n, l in res['P'].items()}
    head = {'made_by': 'tools/godot_export_iris.py from js/malrec*.js', 'odd': res['odd'], **res['data']}
    with open(os.path.join(OUT, 'iris_moves.json'), 'w') as f:
        f.write('{\n' + ''.join(' %s: %s,\n' % (json.dumps(k), json.dumps(v, separators=(',', ':'))) for k, v in head.items()))
        f.write(' "pics": {\n' + ',\n'.join('  %s: %s' % (json.dumps(k), json.dumps(v, separators=(',', ':'))) for k, v in pics.items()) + '\n }\n}\n')
    print('iris_moves: %d pictures, sheet %dx%d, %d KB' % (len(ims), *sheet.size, os.path.getsize(os.path.join(OUT, 'iris_moves.png')) // 1024))


if __name__ == '__main__':
    main()
