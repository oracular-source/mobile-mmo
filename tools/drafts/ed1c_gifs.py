"""ED1c (Art 2, Dec 18): joins two films of the same graveyard scene into one clip that flips between them every second.
True brightness (never brightened), 3x nearest-pixel (the phone's own zoom), 255 colours, no dithering, 30 fps.
Run from the repo root after filming both with tools/showcase/film.py ed1cgraves clean (FILM_OUT=<folder>):
python3 tools/drafts/ed1c_gifs.py <folderA> <labelA> <folderB> <labelB> <out.gif>"""
import sys, glob
from PIL import Image, ImageDraw
A, la, B, lb, out = sys.argv[1:6]
fa = sorted(glob.glob(A + '/ed1cgraves*.png')); fb = sorted(glob.glob(B + '/ed1cgraves*.png'))
n = min(len(fa), len(fb)); K = 3; frames = []
for i in range(n * 2):
    useB = (i // 30) % 2 == 1; f = (fb if useB else fa)[i % n]
    im = Image.open(f).convert('RGB'); im = im.resize((im.width * K, im.height * K), Image.NEAREST)
    d = ImageDraw.Draw(im); t = lb if useB else la
    d.rectangle((4, 4, 12 + 6 * len(t), 18), fill=(0, 0, 0)); d.text((8, 6), t, fill=(240, 230, 200))
    frames.append(im.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
frames[0].save(out, save_all=True, append_images=frames[1:], duration=33, loop=0, disposal=1)
print(out, len(frames), 'frames')
