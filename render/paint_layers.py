# render + mask -> base picture and one see-through layer per paintable part. usage: paint_layers.py RENDER_DIR IMG_DIR
import sys,numpy as np,os
from PIL import Image
D,K=sys.argv[1:3]  # folder with the renders, folder for the webp files
for a,b,s,parts in(('huis','house',1000,('muur','deur','kozijn')),('roller','roller',1300,('muur',)),('blik','can',900,('muur',))):
    n=os.path.join(D,b)
    if not os.path.exists(n+'-mask.png'): print('nog niet',a);continue
    im=Image.open(n+'.png').convert('RGBA');h=round(s*im.height/im.width)
    z=np.asarray(im.resize((s,h),Image.LANCZOS)).astype(float).copy();m=np.asarray(Image.open(n+'-mask.png').convert('RGBA').resize((s,h),Image.LANCZOS)).astype(float)
    if a=='roller':
        r=m[...,0]>128;y,x=np.where(r);print('roller hart x %.4f y %.4f  x-bereik %.3f %.3f y %.3f %.3f'%((x.min()+x.max())/2/s,(y.min()+y.max())/2/h,x.min()/s,x.max()/s,y.min()/h,y.max()/h))
    else:
        dx=np.minimum(np.arange(s),np.arange(s)[::-1])/(s*.12);dy=np.minimum(np.arange(h),np.arange(h)[::-1])/(h*.07);f=lambda q:(lambda c:c*c*(3-2*c))(np.clip(q,0,1));e=np.minimum.outer(f(dy),f(dx));w=np.clip((z[...,3]/255-.8)/.15,0,1);z[...,3]*=w+(1-w)*e
    bz=z.copy();k=np.clip(m[...,:3].sum(-1)/255,0,1);al=z[...,3]/255;bz[...,3]=np.where(al<.985,z[...,3]*(1-k),z[...,3])
    Image.fromarray(bz.round().clip(0,255).astype('uint8')).save(os.path.join(K,a)+'.webp',quality=88,method=6)
    for i,p in enumerate(parts):
        q=z.copy();q[...,3]=np.clip(m[...,i],0,255)*m[...,3]/255;y=q[...,:3];y[q[...,3]==0]=0;Image.fromarray(q.round().clip(0,255).astype('uint8')).save(K+f'/{a}-{p}.webp',quality=86,method=6)
