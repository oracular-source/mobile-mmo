import os,sys,asyncio,subprocess
ROOT='/home/claude/mobile-mmo';sys.argv=[sys.argv[0]]
src=open(ROOT+'/tools/showcase/malrec_gifs.py').read().split("args = sys.argv")[0]
ns={'__file__':ROOT+'/tools/showcase/malrec_gifs.py'};exec(src,ns)
S,A,C=ns['SETUP'],ns['AREA'],ns['CLIPS'];mal=ns['ns']['_mal']
base=mal+"m.state='chase';m.threat={p:999,pet:0};m.root=99;m.atk=1.0;const F=malF(m);F.sc=99;W.n=%d;"
S['tossR']=base%200+"P.x=m.x+24;P.y=m.y-2;W.focus={x:m.x+8,y:m.y-14};"
S['tossD']=base%200+"P.x=m.x-14;P.y=m.y+20;W.focus={x:m.x-4,y:m.y-8};"
S['toss2']=base%220+"m.hp=m.maxhp*0.45;F.p2=6;F.bt=[-9,null,null,null,null,null];P.x=m.x+22;P.y=m.y+6;W.focus={x:m.x+6,y:m.y-14};"
for k in ('tossR','tossD','toss2'):A[k]='dungeon1_f2';C[k]=(k,150,100,(0,0))
async def go(k,out):
  fr,errs=await ns['film'](k,save=False);print(k,len(fr),errs)
  d='/tmp/'+k;os.makedirs(d,exist_ok=True)
  for i,f in enumerate(fr):f.save(f'{d}/{i:04d}.png')
  subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',d+'/%04d.png','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out])
for k in (sys.argv[1:] if len(sys.argv)>1 else []):pass
import sys as s2
ks=os.environ.get('K','tossR tossD toss2').split();pre=os.environ.get('PRE','/tmp/out-')
for k in ks:asyncio.run(go(k,pre+k+'.mp4'))
