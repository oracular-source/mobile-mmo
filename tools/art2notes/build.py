"""Art 2 pixel notes (owner, Dec 14 18:13-18:14: one pixel tool, one page per lane). The page is the shared tool
(tools/pixelnotes/index.html: pixels with a 1/2/4 px brush, Move, Area, Pin, Remove); this lane's pictures are only
what Art 2 needs his eyes on right now (top of mind), listed in pics.json, image files in pics/.
Run: python3 tools/art2notes/build.py  -> tools/art2notes/pictures.json; then publish to the "Art 2 pixel notes"
artifact (slug in tools/showcase/lanes.json under art2notes): index.html from tools/pixelnotes/, pictures.json, pics/*.
Notes are in that artifact's database, collection "marks" (same format as Pixel notes)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
pics = json.load(open(os.path.join(H, 'pics.json')))
json.dump({'title': 'Art 2 pixel notes', 'lane': 'art2', 'pictures': pics}, open(os.path.join(H, 'pictures.json'), 'w'), indent=1)
print(len(pics), 'pictures')
