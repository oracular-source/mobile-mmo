#!/usr/bin/env python3
"""What the Drowned Prior and the Bellringer put on the floor, for Godot: the pale hands coming up, the ripple rings and the dark
patch of Grasp of the Deep, and where each weapon's tip lands in every view (js/boss8.js b8Lunge). Their bodies come from
tools/godot_export_mob.py prior bellringer, the drowned monks from tools/godot_export_mob.py drown.

  python3 tools/godot_export_monks.py   -> godot/assets/monks/monks.png + monks.json

Drawn by the same lines as js/render.js (Grasp of the Deep, hands) in headless Chrome. Rings and patch are white: the colour and
see-through are live. The Toll's wave depends on what stands in its way, so it is no picture (screen/fx/bosses/toll_wave.gdshader).
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot_export_mob as mob

CODE = r"""()=>{const out={hand:[],ring:[]},W=35,H=23,cx=17,cy=11;
  const pic=fn=>{const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.fillStyle='#fff';fn(g);return c.toDataURL('image/png')};
  for(let up=0;up<=6;up++)out.hand.push(pic(g=>{const x=cx,y=cy,f=(X,Y,w,hh,c)=>{g.fillStyle=c;g.fillRect(X,Y,w,hh)};
    f(x-3,y-up,2,up+1,'#b8c8c0');f(x+1,y-up,2,up+1,'#9fb4ac');f(x-4,y-up-2,1,2,'#cfdcd4');f(x-2,y-up-3,1,3,'#cfdcd4');f(x,y-up-3,1,3,'#cfdcd4');f(x+2,y-up-2,1,2,'#cfdcd4');f(x-4,y,9,1,'#33505c')}));
  const lo=GRASP.r*0.25,n=45;
  for(let k=0;k<=n;k++){const r=lo+(GRASP.r-lo)*k/n;out.ring.push(pic(g=>{for(let a=0;a<40;a++){if(a%5===0)continue;const an=a/40*6.283;g.fillRect(Math.round(cx+Math.cos(an)*r),Math.round(cy+Math.sin(an)*r*0.6),2,1)}}))}
  out.patch=[pic(g=>{g.beginPath();g.ellipse(cx,cy,GRASP.r,GRASP.r*0.6,0,0,7);g.fill()})];
  out.strike={};for(const k of['prior','bellringer']){const I=b8Get(k);out.strike[k]={tip:I.tip,aim_up:I.aimUp,wind:I.wind,hit:I.hit,px:B8_LUNGE,edge:B8_EDGE}}
  return out}"""


def main():
    r = mob.capture(['monks'], CODE)['monks']
    pics, js = {}, {'made_by': 'tools/godot_export_monks.py from js/render.js and js/boss8.js', 'strike': r['strike'], 'pics': {}}
    for k in ('hand', 'ring', 'patch'):
        for i, u in enumerate(r[k]):
            im = mob.img(u)
            bb = im.getchannel('A').getbbox()
            pics['%s_%02d' % (k, i)] = (im.crop(bb), bb[0] - 17, bb[1] - 11)
    sheet, spots = mob.pack({n: v[0] for n, v in pics.items()})
    for n in sorted(pics):                # [x, y, w, h, left, top]: left, top from the spot
        im, l, t = pics[n]
        js['pics'].setdefault(n[:-3], []).append([*spots[n], im.width, im.height, l, t])
    out = os.path.join(mob.ROOT, 'godot', 'assets', 'monks')
    os.makedirs(out, exist_ok=True)
    sheet.save(os.path.join(out, 'monks.png'), optimize=True)
    json.dump(js, open(os.path.join(out, 'monks.json'), 'w'), separators=(',', ':'))
    print('monks', sheet.size, len(pics), 'pictures')


if __name__ == '__main__':
    main()
