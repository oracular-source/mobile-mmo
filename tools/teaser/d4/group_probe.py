"""Probe: connect a group in an area, list the bosses there, save one frame. python3 group_probe.py <area> <level> <types...>"""
import sys, json, base64
sys.path.insert(0, __import__('os').path.dirname(__file__))
from group_lib import *

area, lvl, types = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ROSTER = [('monk', 'Kestrel', 'melee'), ('warrior', 'Torvald', 'tank'), ('cleric', 'Mirelle', 'heal')]
srv = serve()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-proxy-server'])
    g = Group(b, ROSTER, area, lvl)
    print(g.connect())
    print(g.ev(0, "(ts)=>mobs.filter(m=>!m.dead&&ts.indexOf(m.type)>=0).map(m=>[m.type,m.nid,Math.round(m.x),Math.round(m.y),m.hp,m.maxhp])", types))
    print(g.ev(0, "()=>[player.x,player.y,VW,VH,S,curArea().w,curArea().h,(curArea().holes||[]).length]"))
    print(g.ev(1, "()=>mobs.length"))
    url = g.host.evaluate("()=>document.getElementById('c').toDataURL()")
    open('/tmp/d4/probe.png', 'wb').write(base64.b64decode(url.split(',')[1]))
    print(g.errs[:10])
    g.close(); b.close()
srv.shutdown()
