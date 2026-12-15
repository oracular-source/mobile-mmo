from playwright.sync_api import sync_playwright
INJ=r"""
(opt)=>{
const ic=(g,c)=>{const r=g.trim().split('\n'),w=Math.max(...r.map(x=>x.length));let s='';r.forEach((l,y)=>[...l].forEach((ch,x)=>{if(c[ch])s+=`<rect x="${x}" y="${y}" width="1.02" height="1.02" fill="${c[ch]}"/>`}));return `<svg width="${w*2}" height="${r.length*2}" viewBox="0 0 ${w} ${r.length}" shape-rendering="crispEdges">${s}</svg>`};
const sword=ic(`
........ww
.......www
......www.
.....www..
.g..www...
.ggwww....
..ggw.....
.b.gg.....
b.........`,{w:'#e8e6dc',g:'#8d8d96',b:'#9a6a3a'});
const menu=ic(`
wwwwwwwww
.........
.........
wwwwwwwww
.........
.........
wwwwwwwww`,{w:'#d9d2bd'});
const chat=ic(`
.wwwwwwwww.
w.........w
w.wwwwwww.w
w.........w
w.wwwww...w
w.........w
.wwwwwwwww.
..ww.......
..w........`,{w:'#d9d2bd'});
const iron='background:#1b1b20;border:2px solid #4c4c55;box-shadow:inset 0 0 0 1px #0b0a0f,0 0 0 1px #0b0a0f;border-radius:2px;color:#d9d2bd;';
const st=document.createElement('style');st.textContent=`
#toggles,#topbtns{display:none!important}
#mm{top:84px!important;width:116px!important;height:116px!important;border:2px solid #4c4c55!important}
.mk{position:absolute;z-index:6;display:flex;align-items:center;justify-content:center;padding:0;${iron}}
.mk.on{border-color:#c9a227}
#mkp{position:absolute;z-index:6;right:6px;top:252px;width:178px;${iron}padding:6px;font-size:13px}
#mkp div{display:flex;align-items:center;justify-content:space-between;height:40px;padding:0 8px}
#mkp div.l{border-top:1px solid #4c4c55;margin-top:4px;justify-content:flex-start;gap:10px;height:44px}
#mkp i{width:9px;height:9px;background:#ffd27a;border:1px solid #0b0a0f}
#logpanel{top:252px!important;height:258px!important;${iron}}
#jump{position:absolute;left:50%;transform:translateX(-50%);bottom:8px;${iron}border-color:#c9a227;color:#ffd27a;font-size:12px;padding:7px 12px}
#mlog{margin-top:0;margin-bottom:0;margin-left:auto;margin-right:8px;height:34px;padding:0 10px;display:flex;align-items:center;gap:8px;font-size:12px;${iron}}`;
document.head.appendChild(st);
const root=document.getElementById('mm').parentElement;
const btn=(x,w,h,on)=>{const b=document.createElement('button');b.className='mk'+(on?' on':'');b.style.cssText=`right:${x}px;top:206px;width:${w}px;height:40px`;b.innerHTML=h;root.appendChild(b)};
if(opt==='A'){btn(84,38,sword);btn(45,37,menu);btn(6,37,chat)}
else{btn(66,56,sword,opt==='B');btn(6,56,menu)}
if(opt==='B'){const p=document.createElement('div');p.id='mkp';p.innerHTML='<div>Pick next<i></i></div><div>Auto<i></i></div><div class="l">'+chat+'Chat log</div>';root.appendChild(p)}
if(opt==='C'){document.querySelectorAll('.mk').forEach(e=>e.style.zIndex=0);document.getElementById('menuUI').style.zIndex=50;document.getElementById('menuUI').classList.add('show');setMenuTab('spells');const x=document.querySelector('#menuUI .mx'),b=document.createElement('button');b.id='mlog';b.innerHTML=chat+'Chat log';x.before(b)}
if(opt==='L'){for(let i=0;i<9;i++)[['You killed a plague rat.','#e6e6e6'],['You loot a cracked ruby.','#9fd88a'],['A plague rat bites you for 6.','#d98a80'],['Your quest is updated.','#ffd27a']].forEach(([m,c])=>log(m,c));
toggleLogPanel(true);const l=document.getElementById('loglist');l.scrollTop=l.scrollHeight*.4;const j=document.createElement('div');j.id='jump';j.textContent='3 new messages ▼';document.getElementById('logpanel').appendChild(j)}
}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for o in 'ABCL':
        pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True)
        pg.on('pageerror',lambda e:print('ERR',e))
        pg.goto('file:///home/claude/mobile-mmo/index.html?debug&film&area=crossroads&level=6'); pg.wait_for_timeout(1000)
        pg.click('#start'); pg.wait_for_timeout(1500); pg.evaluate(INJ,o); pg.wait_for_timeout(400)
        pg.screenshot(path=f'/tmp/log/{o}.png',clip={'x':0,'y':0,'width':390,'height':530})
        if o=='B': pg.screenshot(path='/tmp/log/Bfull.png')
