from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter
from pathlib import Path
rng=np.random.default_rng(47)
base=np.array(Image.open("Coat.png").convert("RGB"))
tone=base.mean(axis=2)/255
fine=rng.normal(size=tone.shape).astype('f')
grain=gaussian_filter(fine,(.67,1.4))
height=grain+.14*fine
dy,dx=np.gradient(height)
n=np.stack((-.29*dx,.29*dy,np.ones_like(dy)),axis=-1)
n/=np.linalg.norm(n,axis=2,keepdims=True)
r=np.clip(.49+.13*(.31-tone)+.125*grain+.022*fine,.3,.72)
orm=np.stack([np.ones_like(r),r,np.zeros_like(r)],axis=2)
for image,name in [(base,'BaseColor'),(np.round(255*orm),'ORM'),(np.round(127.5*(n+1)),'Normal')]:
    a=Image.fromarray(image.astype('uint8'))
    for size in [2048,1024,512,256]:
        path=Path('textures')/str(size)
        path.mkdir(exist_ok=True,parents=True)
        a.resize((size,size),Image.Resampling.LANCZOS).save(path/(name+'.png'))
Image.fromarray(np.round(255*r).astype('uint8')).save('textures/2048/Roughness.png')
