"""Showcase draft 4, group shots: real multiplayer group fights on bosses (see group_lib.py for how it works).
Run from anywhere: python3 tools/teaser/d4/group.py [shot names...]   (PREVIEW=10 saves every 10th frame and skips the mp4)
Frames: /tmp/d4/group_frames/<shot>/, videos and group.json: /tmp/d4/shots/."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from group_lib import *

PREVIEW = int(os.environ.get('PREVIEW', '0'))

# Host first (the camera's page). Roles drive spots and the healer's job.
ROSTER5 = [('monk', 'Kestrel', 'melee'), ('warrior', 'Torvald', 'tank'), ('cleric', 'Mirelle', 'heal'),
           ('wizard', 'Ashka', 'caster'), ('necro', 'Grimble', 'caster2')]
HEAL = {'cleric': 'mheal', 'druid': 'mend'}

# Spots round the boss (dx, dy) by role; flip=-1 mirrors left/right.
SPOTS = {'tank': (-15, 3), 'melee': (16, 1), 'heal': (-44, 24), 'caster': (-42, -18), 'caster2': (-58, 6)}
LEASH = {'heal': 22, 'caster': 26, 'caster2': 26}

# Host, every frame: the boss stays alive (health kept in a band), can't be feared away, and the tank holds it.
HOST_PRE = r"""(k)=>{__D.pre=function(){const m=mobs.find(o=>!o.dead&&o.type===k.boss&&!o.vanished);if(!m)return;
  const lo=window.__lo||k.lo;if(m.casting&&k.noint){m.stun=0}if(m.hp<m.maxhp*lo)m.hp=m.maxhp*lo+rng()*m.maxhp*0.02;m.fear=0;m.mez=0;
  if(k.tank&&m.state==='chase'){m.threat.a=m.threat.a||{};let top=Math.max(m.threat.p,m.threat.pet);for(const id in m.threat.a)if(id!==k.tank)top=Math.max(top,m.threat.a[id]);
    if((m.threat.a[k.tank]||0)<top*1.3+60)m.threat.a[k.tank]=top*1.3+60}
  (k.adds||[]).forEach(t=>mobs.forEach(o=>{if(!o.dead&&o.type===t&&o.hp<o.maxhp*0.3)o.hp=o.maxhp*0.3}));
  if(window.__extra)__extra(m)};
  __D.post=function(){const m=mobs.find(o=>!o.dead&&o.type===k.boss&&!o.vanished);if(m&&m.casting&&k.noint){m.stun=0;m.mez=0;m.fear=0}}}"""

SETUP_HOST = r"""(k)=>{const m=mobs.find(o=>!o.dead&&o.type===k.boss);if(!m)return null;
  mobs.forEach(o=>{if(o!==m&&!(k.keep||[]).some(t=>o.type===t)){o.dead=true;if(o.sp){o.sp.mob=null;o.sp.timer=Infinity}}});
  spawns.forEach(sp=>{if(sp.mob!==m)sp.timer=Infinity});
  if(k.at){m.x=k.at[0];m.y=k.at[1];m.hx=m.x;m.hy=m.y}
  return [m.x,m.y]}"""


def run_prep(g, frames=150):
    # Before the fight: every player does their prep (the Necromancer raises his skeleton, buffs go up), nothing else.
    for i in range(len(g.pages)):
        g.ev(i, "()=>{__D.pre=function(){if(!player.cast&&BOTS[CLS])BOTS[CLS].prep({mode:'A'})}}")
    g.step(frames)
    g.all("()=>{__D.pre=null;player.hp=maxHP(player.lvl);player.mp=maxMP(player.lvl);player.cds={};player.tx=null}")
    print('  after prep, pets:', g.all("()=>[CLS,!!pet,player.lvl,ABI.raise?ABI.raise.lvl:null,__D.log.slice(0,3)]"))


def place(g, bx, by, flip=1, spots=None, jitter=None):
    spots = spots or SPOTS
    for i, (cls, name, role) in enumerate(g.roster):
        dx, dy = spots[role]
        g.ev(i, "(a)=>__place(a[0],a[1],a[2],a[3])", [bx + dx * flip, by + dy, 1 if dx * flip < 0 else -1, LEASH.get(role, 0)])
    g.step(4)


def start_fight(g, k):
    """k: boss, lo, tank id, adds."""
    g.ev(0, HOST_PRE, k)
    for i, (cls, name, role) in enumerate(g.roster):
        g.ev(i, "(a)=>{__D.bot=true;__D.react=a[0];__D.heal=a[1]||null;__D.healAt=0.93}", [0.55 + 0.08 * i % 0.3, HEAL.get(cls) if role == 'heal' else None])
    # every player is in the fight (the host's monster knows each of them), the tank first
    g.ev(0, "(k)=>{const m=mobs.find(o=>!o.dead&&o.type===k.boss);if(!m)return;peersHere().forEach(p=>engage(m,false,p.id));engage(m);player.target=m;"
            "m.threat.a[k.tank]=80}", k)
    g.step(3)
    g.all("(k)=>{const m=mobs.find(o=>!o.dead&&o.type===k.boss);if(m)player.target=m}", k)


def errs_report(g, name):
    e = [x for x in g.errs if 'favicon' not in x]
    logs = g.all("()=>__D.log.slice(0,5)")
    print('  errors in', name, ':', e[:8], 'driver:', [l for l in logs if l])
    return e


def status(g, boss):
    return g.ev(0, "(t)=>{const m=mobs.find(o=>o.type===t&&!o.dead);return {boss:m?[Math.round(m.hp),m.maxhp,m.state,!!m.casting]:null,"
                   "players:[[CLS,Math.round(player.hp),Math.round(maxHP(player.lvl))]].concat(peersHere().map(p=>[p.cls,p.hp,p.mhp,!!p.cast])),adds:mobs.filter(o=>!o.dead&&o!==m).length}}", boss)


RESULTS = {}


def shot(fn):
    RESULTS[fn.__name__] = fn
    return fn


def finish(g, name, n, k, cam, tick=None, crop=None, scale=1, bright=0.0, sat=1.0, gamma=1.0):
    d = g.film(name, n, cam, every=PREVIEW or None, tick=tick)
    print('  end status:', status(g, k['boss']))
    e = errs_report(g, name)
    if not PREVIEW:
        encode(name, d, n, crop=crop, scale=scale, bright=bright, sat=sat, gamma=gamma)
    return e


def cam_js(boss, ox=0, oy=0, bw=2):
    return "()=>(" + CAM + ")(" + json.dumps({'boss': boss, 'ox': ox, 'oy': oy, 'bw': bw}) + ")"


@shot
def g_gnawbone(b):
    g = Group(b, ROSTER5, 'rat_tunnel', 7)
    g.connect(); run_prep(g)
    k = {'boss': 'gnaw', 'lo': 0.42, 'tank': 'g1', 'adds': ['brat', 'rat'], 'noint': 1}
    bx, by = g.ev(0, SETUP_HOST, k)
    place(g, bx, by)
    start_fight(g, k)
    g.ev(0, "(k)=>{const m=mobs.find(o=>!o.dead&&o.type===k.boss);m.hp=m.maxhp*0.8;window.__lo=0.75}", k)
    g.step(100)
    print('  warm status:', status(g, 'gnaw'))
    print('  host sees pets:', g.ev(0, "()=>peersHere().map(p=>[p.id,(p.pets||[]).map(q=>[q.img,Math.round(q.x),Math.round(q.y)])])"), g.ev(4,"()=>pet&&[pet.img,Math.round(pet.x),Math.round(pet.y),pet.hp]"))
    def tick(i):
        if i == 20: g.ev(0, "()=>{const m=mobs.find(o=>!o.dead&&o.type==='gnaw');window.__lo=0;if(m&&m.hp>m.maxhp*0.67)m.hp=m.maxhp*0.67}")
    g.ev(0, cam_js('gnaw').replace('(k)', '(k)').replace('"bw": 2', '"bw": 2, "snap": 1'))
    e = finish(g, 'g_gnawbone', 150, k, cam_js('gnaw', bw=3), tick=tick, gamma=1.3)
    g.close(); return e


@shot
def g_bellringer(b):
    g = Group(b, ROSTER5, 'dungeon1_f2', 15)
    g.connect(); run_prep(g)
    k = {'boss': 'bellringer', 'lo': 0.5, 'tank': 'g1', 'noint': 1}
    bx, by = g.ev(0, SETUP_HOST, k)
    place(g, bx, by)
    start_fight(g, k)
    g.ev(0, "()=>{const m=mobs.find(o=>!o.dead&&o.type==='bellringer');m.hp=m.maxhp*0.8;m.tollCd=99}")
    g.step(90)
    print('  warm status:', status(g, 'bellringer'))
    def tick(i):
        if i == 15: g.ev(0, "()=>{const m=mobs.find(o=>!o.dead&&o.type==='bellringer');if(m)m.tollCd=0.01}")
        if i == 16: g.ev(0, "()=>{const m=mobs.find(o=>!o.dead&&o.type==='bellringer');if(m)m.tollCd=99}")
    g.ev(0, cam_js('bellringer').replace('"bw": 2', '"bw": 2, "snap": 1'))
    e = finish(g, 'g_bellringer', 150, k, cam_js('bellringer'), tick=tick, bright=0.03)
    g.close(); return e


@shot
def g_prior(b):
    g = Group(b, ROSTER5, 'dungeon1', 15)
    g.connect(); run_prep(g)
    k = {'boss': 'prior', 'lo': 0.5, 'tank': 'g1', 'adds': ['risen', 'drowned'], 'noint': 1}
    # hold the portcullis until we're filming (the room's lock is checked on the host)
    g.ev(0, "()=>{window.__lockHold=true;const f=checkLocks;window.checkLocks=function(A){if(!window.__lockHold)return f(A)}}")
    bx, by = g.ev(0, SETUP_HOST, k)
    place(g, bx, by)
    start_fight(g, k)
    g.ev(0, "()=>{const m=mobs.find(o=>!o.dead&&o.type==='prior');m.hp=m.maxhp*0.8;m.graspCd=99}")
    g.step(90)
    print('  warm status:', status(g, 'prior'))
    def tick(i):
        if i == 8: g.ev(0, "()=>{window.__lockHold=false}")
        if i == 70: g.ev(0, "()=>{const m=mobs.find(o=>!o.dead&&o.type==='prior');if(m)m.graspCd=0.01}")
    g.ev(0, cam_js('prior').replace('"bw": 2', '"bw": 2, "snap": 1'))
    e = finish(g, 'g_prior', 180, k, cam_js('prior'), tick=tick, bright=0.03)
    g.close(); return e


@shot
def g_greyfang(b):
    g = Group(b, ROSTER5, 'wolfwood', 10)
    g.connect(); run_prep(g)
    k = {'boss': 'greyfang', 'lo': 0.45, 'tank': 'g1', 'keep': ['wolf'], 'adds': ['wolf'], 'at': [648, 552], 'noint': 1}
    bx, by = g.ev(0, SETUP_HOST, k)
    # his pack waits far off (out of his howl's reach) until we film the howl
    print('  pack:', g.ev(0, "()=>{const m=mobs.find(o=>!o.dead&&o.type==='greyfang');const pk=[];mobs.forEach(o=>{if(o.type==='wolf'&&!o.dead){if(pk.length<3&&o.sp.group&&o.sp.group===m.sp.group){pk.push(o);o.x=o.hx=o.tx=900;o.y=o.hy=o.ty=700+pk.length*20;o.state='idle'}else{o.dead=true;o.sp.timer=Infinity}}});window.__pack=pk;return pk.length}"))
    place(g, bx, by)
    start_fight(g, k)
    g.ev(0, "()=>{const m=mobs.find(o=>!o.dead&&o.type==='greyfang');m.hp=m.maxhp*0.85}")
    g.step(80)
    print('  warm status:', status(g, 'greyfang'))
    def tick(i):
        if i == 10: g.ev(0, """()=>{const m=mobs.find(o=>!o.dead&&o.type==='greyfang');if(!m)return;
          __pack.forEach((o,j)=>{const p=__open(m.x+125+j*12,m.y-30+j*28);o.x=o.hx=o.tx=p.x;o.y=o.hy=o.ty=p.y;o.dir=-1});m.howled=false;engage(m,false,'g1')}""")
    g.ev(0, cam_js('greyfang').replace('"bw": 2', '"bw": 2, "snap": 1'))
    e = finish(g, 'g_greyfang', 120, k, cam_js('greyfang'), tick=tick, gamma=1.15)
    g.close(); return e


ROSTERW = [('warrior', 'Torvald', 'tank'), ('monk', 'Kestrel', 'melee'), ('cleric', 'Mirelle', 'heal'),
           ('wizard', 'Ashka', 'caster'), ('necro', 'Grimble', 'caster2')]


@shot
def g_wide(b):
    # The group walking together into Gnawbone's den: the tank leads, each player follows the one ahead (Menu → Group → Follow).
    g = Group(b, ROSTERW, 'rat_tunnel', 7)
    g.connect(); run_prep(g)
    k = {'boss': 'gnaw', 'lo': 0.9}
    g.ev(0, SETUP_HOST, k)
    T = 16
    start = [(29, 18.5), (28.6, 16.2), (28.2, 14.2), (27.6, 12.4), (27, 10.8)]
    for i, (tx, ty) in enumerate(start):
        g.ev(i, "(a)=>__place(a[0],a[1],1,0)", [tx * T + 8, ty * T + 8])
    g.step(15)
    ids = ['h', 'g1', 'g2', 'g3']
    for i in range(1, len(g.pages)):
        g.ev(i, "(id)=>{netFollow(id)}", ids[i - 1])
    g.ev(0, "()=>{const g=walkGoal(player,31*16+8,27.6*16);player.tx=g.x;player.ty=g.y;player.tapGoal=g}")
    g.step(20)
    print('  follow:', g.all("()=>[net.myId,player.follow,Math.round(player.x),Math.round(player.y)]"))
    g.ev(0, cam_js('gnaw', bw=0, oy=10).replace('"bw": 0', '"bw": 0, "snap": 1'))
    e = finish(g, 'g_wide', 100, k, cam_js('gnaw', bw=0, oy=10), gamma=1.3)
    print('  end:', g.all("()=>[net.myId,Math.round(player.x),Math.round(player.y)]"))
    g.close(); return e


def main(names):
    srv = serve(); allerr = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-proxy-server'])
        for nm, fn in RESULTS.items():
            if names and nm not in names: continue
            print('shot', nm); sys.stdout.flush()
            allerr[nm] = fn(b)
        b.close()
    srv.shutdown()
    print('ERRORS', json.dumps(allerr)[:2000])


if __name__ == '__main__':
    main(sys.argv[1:])
