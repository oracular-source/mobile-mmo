"""Lane showcases (owner, Nov 28): one small showcase page per chat lane, so the work a chat is on is right in front of
the owner instead of buried in the one big working showcase.
  python3 tools/showcase/lane.py character        -> tools/showcase/lanes/character.json (the page's lane.json)
                                                    and prints the publish_files list for that lane's artifact
Each page holds only the lane's newest clips (NEWEST, plus question cards from those rounds); the working showcase stays
the full archive. A clip's lane is its "lane" field in docs/media/clips/clips.json, else guessed from its tag (TAG_LANE).
Lane artifacts (slug per lane) are listed in tools/showcase/lanes.json; a new lane: run this, publish_files without a slug
(title "<Lane> lane showcase"), then add its slug there.
Questions (owner, Nov 29): put "ask": [...] on the clip entry it's about (shows under that clip). For one question about
several clips, a question card (no file, "ask") with "for": [clip file names] shows under that group of clips. A card with no
"for" still shows at the top of its round. "answered": true closes a clip's or card's questions. The page lists every open
question at the top; tapping one scrolls to it."""
import json,os,sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIPS=os.path.join(ROOT,'docs/media/clips')
NEWEST=24
TAGS=None
TITLES={'character':'Character lane','animation':'Art lane','map':'Map lane','mounts':'Mounts lane','spells':'Spells lane',
        'multiplayer':'Multiplayer lane','balance':'Balance lane','items':'Items lane','showcase':'Showcase and video','code':'Code lane','art2':'Art 2 lane'}
TAG_LANE={'Character':'character','Characters':'character','Impact':'character','Animation':'animation','Boss move':'animation',
          'Draft: animation round':'animation','Townsfolk':'map','Draft: townsfolk':'map','New area':'map','Area':'map',
          'Horses':'mounts','Video':'showcase','Public pick':'showcase','Spell':'spells'}
def lane_of(c):
    if c.get('lane'):return c['lane']
    t=c.get('tag','')
    if t.startswith('Draft: gear') or t.startswith('Draft: legs'):return 'character'
    return TAG_LANE.get(t,'other')
import re
def vnum(v):
    m=re.search(r'(\d+)\.(\d+)',v or '');return int(m.group(1))*1000+int(m.group(2)) if m else 0
def build(lane):
    allc=json.load(open(os.path.join(CLIPS,'clips.json')))
    # "open_only" in lanes.json (owner, Dec 15: "just show the latest work, the stuff I haven't passed"): only clips still called
    # DRAFT, FIXED or IN GAME (live, waiting on his look) or with an open question; once he passes one (its title becomes LIVE, its questions answered) it leaves the page.
    L=json.load(open(os.path.join(ROOT,'tools/showcase/lanes.json'))).get(lane,{})
    if L.get('open_only'):allc=[c for c in allc if lane_of(c)!=lane or ((c.get('title') or '').startswith(('DRAFT','FIXED','IN GAME')) or L.get('asks') and not c.get('answered')) and not c.get('passed') and vnum(c.get('version',''))>=L.get('since',0)]
    mine=sorted([c for c in allc if lane_of(c)==lane and (not TAGS or c.get('tag') in TAGS)],key=lambda c:-vnum(c.get('version','')))
    keep=[]   # whole rounds (one version each), newest first, until about NEWEST clips
    for c in mine:
        n=sum(1 for x in mine if x.get('file') and vnum(x['version']) in keep)
        if n>=NEWEST and not L.get('open_only'):break   # open_only pages hold only what he hasn't passed: never cut that off
        if vnum(c['version']) not in keep:keep.append(vnum(c['version']))
    files=[c for c in mine if c.get('file') and vnum(c['version']) in keep]
    kept={f['file'] for f in files}
    # question cards: those from the kept rounds, plus any whose "for" names a kept clip (it shows under that clip)
    clips=[c for c in mine if c.get('file') in kept or (not c.get('file') and (vnum(c.get('version')) in keep or kept & set(c.get('for') or [])))]
    out={'lane':lane,'title':TITLES.get(lane,lane.title()+' lane'),'clips':clips}
    if L.get('open_only'):out['sub']='Only new work you haven\'t passed yet. Each question sits right under its clip. Once you pass something, it leaves this page.'
    os.makedirs(os.path.join(ROOT,'tools/showcase/lanes'),exist_ok=True)
    p=os.path.join(ROOT,'tools/showcase/lanes/%s.json'%lane);json.dump(out,open(p,'w'),indent=1,ensure_ascii=False)
    pub=[{'as':'index.html','path':os.path.join(ROOT,'tools/showcase/lane.html')},{'as':'lane.json','path':p}]
    pub+=[{'as':c['file'],'path':os.path.join(CLIPS,c['file'])} for c in files]
    return out,pub
if __name__=='__main__':
    if len(sys.argv)>2:TAGS=set(sys.argv[2].split(','))  # optional: only these tags (e.g. the clips this chat made)
    out,pub=build(sys.argv[1])
    print(json.dumps(pub))
    print('# %d clips, %d question cards'%(sum(1 for c in out['clips'] if c.get('file')),sum(1 for c in out['clips'] if not c.get('file'))),file=sys.stderr)
