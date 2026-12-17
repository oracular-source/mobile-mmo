"""Films the PC layout (UI3) for the Code showcase: a fight on the bar, then the bags (hover, Shift, right-click), with a drawn mouse pointer.
Run from the repo root: python3 tools/pc_clip.py <out folder> [extra url flags]. Writes fight.mp4, bags.mp4 and pets.png."""
import sys,http.server,threading,functools,subprocess,os
from playwright.sync_api import sync_playwright
out=sys.argv[1];flags=sys.argv[2] if len(sys.argv)>2 else '';os.makedirs(out,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=os.getcwd()))
threading.Thread(target=srv.serve_forever,daemon=True).start()
FPS=15
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
    pg=b.new_page(viewport={'width':1600,'height':900});pg.on('pageerror',lambda e:print('ERR',e))
    def go(cls,lvl,area):
        u=f'http://127.0.0.1:{srv.server_port}/index.html?debug&film&level={lvl}&area={area}&pc{flags}'
        pg.goto(u);pg.evaluate(f"localStorage.setItem('ashfen-class','\"{cls}\"')");pg.goto(u)
        # step the game's own clock: hold back requestAnimationFrame and hand it out one film frame at a time
        pg.wait_for_timeout(500);pg.evaluate("document.getElementById('start').click()");pg.wait_for_timeout(1500)
        pg.evaluate("wiz.orb=1;wiz.gift=1;wiz.seen=1;wiz.gemTip=1;document.querySelectorAll('.modal.show').forEach(m=>m.classList.remove('show'))")
        pg.evaluate("""()=>{const q=[];window.requestAnimationFrame=f=>q.push(f);let t=performance.now()+50;window.__step=()=>{for(let i=0;i<2;i++){t+=1000/30;const a=q.splice(0);a.forEach(f=>f(t))}}}""");pg.wait_for_timeout(100)
        pg.evaluate("""()=>{const c=document.createElement('div');c.id='ptr';c.style.cssText='position:fixed;z-index:99;left:0;top:0;pointer-events:none';
          c.innerHTML='<svg width="22" height="30" viewBox="0 0 11 15"><path d="M0 0V12L3 9.5L5 14L7 13L5 8.7H9Z" fill="#fff" stroke="#000"/></svg>';document.body.append(c);
          addEventListener('mousemove',e=>{c.style.transform='translate('+e.clientX+'px,'+e.clientY+'px)'},true)}""")
    def film(name,n,acts):
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-movflags','+faststart',f'{out}/{name}.mp4'],stdin=subprocess.PIPE)
        mx,my=800,500;path=[]
        for i in range(n):
            for k,f in acts:
                if k==i:
                    r=f()
                    if r:path=[(mx+(r[0]-mx)*s/8,my+(r[1]-my)*s/8) for s in range(1,9)]
            if path:mx,my=path.pop(0);pg.mouse.move(mx,my)
            pg.evaluate("__step()");ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
        ff.stdin.close();ff.wait()
    def mid(sel,i=0):
        r=pg.locator(sel).nth(i).bounding_box();return (r['x']+r['width']/2,r['y']+r['height']/2)
    key=lambda k:(lambda:pg.keyboard.press(k))
    go('druid',10,'crossroads')
    pg.evaluate("""()=>{const g=Object.keys(ITEMS).filter(i=>ITEMS[i].slot&&forMe(i)),by=s=>g.filter(i=>ITEMS[i].slot===s);
      ['head','chest','weapon','legs'].forEach(s=>{const a=by(s);if(a[0]){inv.equip[s]=a[0];inv.lv[s]=4}[1,2].forEach(k=>{if(a[k])inv.bags[inv.bags.indexOf(null)]={id:a[k],n:1,l:8}})});
      Object.keys(ITEMS).filter(i=>ITEMS[i].rar==='junk').slice(0,3).forEach((i,k)=>inv.bags[inv.bags.indexOf(null)]={id:i,n:k+2});
      player.x=26*16;player.y=22*16;const m=mobs.filter(m=>!m.dead).sort((a,b)=>b.lvl-a.lvl)[0];mobs.forEach(o=>{if(o!==m)o.dead=true});m.x=player.x+66;m.y=player.y;m.maxhp=m.hp=190;m.state='chase';m.threat={p:99,pet:0};player.target=m}""")
    film('fight',120,[(6,key('4')),(24,key('2')),(44,key('7')),(80,key('3'))])
    pg.evaluate("mobs.forEach(m=>m.dead=true);player.target=null;player.hp=maxHP(player.lvl)")
    film('bags',165,[(5,key('b')),(15,lambda:mid('.bc8.full',0)),(45,lambda:pg.keyboard.down('Shift')),(78,lambda:pg.keyboard.up('Shift')),(88,lambda:pg.mouse.click(*mid('.bc8.full',0),button='right')),(105,lambda:mid('.bc8.full',2)),(132,lambda:pg.mouse.click(*mid('.bc8.full',2)))])
    pg.keyboard.press('b');pg.evaluate("__step()")
    film('spells',190,[(5,lambda:mid('.gb[data-slot]',0)),(35,lambda:mid('.gb[data-slot]',3)),(65,lambda:pg.keyboard.down('Shift')),(105,lambda:pg.keyboard.up('Shift')),(110,lambda:mid('.gb[data-slot]',5)),(135,lambda:pg.evaluate("openModal('menuUI');setMenuTab('spells')")),(140,lambda:mid('#book .chip',1)),(165,lambda:mid('#book .chip',3))])
    pg.evaluate("document.querySelectorAll('.modal.show').forEach(m=>m.classList.remove('show'))")
    go('magician',14,'crossroads');i=pg.evaluate("loadout.findIndex(a=>ABI[a]&&ABI[a].kind==='pet')")
    pg.keyboard.press(str(i+1))
    for _ in range(75):pg.evaluate("__step()")
    pg.screenshot(path=f'{out}/pets.png');print('pet out:',pg.evaluate("myPets().length+' '+CLS"))
    b.close()
