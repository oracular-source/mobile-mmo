"""Save frames as a review GIF with true colours (Art 1, Dec 23): the usual palette pick goes by area, so in a dark room a small
flame turned grey. Here every colour counts by the log of how often it shows.
  from gif import save_gif; save_gif([PIL frames], "docs/media/clips/x.gif", ms_per_frame, extra_ms_on_the_last)"""
import math
import numpy as np
from PIL import Image
def save_gif(F,out,ms,hold=0):
    # palette: every colour in the clip counts by the log of how often it shows, so small bright things (a flame) keep theirs
    al=np.concatenate([np.asarray(f).reshape(-1,3) for f in F[::max(1,len(F)//20)]]).astype(np.uint32);u,n=np.unique(al[:,0]<<16|al[:,1]<<8|al[:,2],return_counts=True)
    rep=np.repeat(u,np.maximum(1,(np.log2(n+1)**1.3).astype(int)));w=int(math.ceil(len(rep)**.5));rep=np.pad(rep,(0,w*w-len(rep)),mode='edge')
    im=Image.fromarray(np.stack([rep>>16&255,rep>>8&255,rep&255],-1).astype(np.uint8).reshape(w,w,3));pal=im.quantize(255,method=Image.MEDIANCUT,kmeans=3,dither=0)
    q=[f.quantize(palette=pal,dither=0) for f in F]
    q[0].save(out,save_all=True,append_images=q[1:],duration=[ms]*(len(q)-1)+[ms+hold],loop=0)
