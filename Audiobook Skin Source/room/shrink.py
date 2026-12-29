"""Saves room.png as the skin's room.webp, with shades too close together to tell apart made the same, which packs a third smaller.
The signs (rows 1500 to 1762) are outlines rather than shades, so they're kept exactly."""
import os; import numpy as np; from PIL import Image
here=os.path.dirname(os.path.abspath(__file__)); a=np.asarray(Image.open(os.path.join(here,"room.png")).convert("RGB")).astype(float)
q=lambda x,k: np.clip(np.round(x/k)*k,0,255)
b=q(a,3)
for y0,y1,x0,x1 in ((0,256,0,908),(730,926,0,404)):      # the woods, and the weave in their blue, of which only a hint is used
    b[y0:y1,x0:x1,:2]=q(a[y0:y1,x0:x1,:2],4); b[y0:y1,x0:x1,2]=q(a[y0:y1,x0:x1,2],16)
b[1500:1762]=a[1500:1762]
to=os.path.join(here,"..","..","Audiobook Skin","pictures","room.webp")
Image.fromarray(b.astype("uint8")).save(to,"WEBP",lossless=True,quality=100,method=6); print(os.path.getsize(to))
