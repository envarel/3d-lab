import numpy as np
from PIL import Image,ImageDraw,ImageFilter
n=1024
rng=np.random.default_rng(719)
def noise(k):
 return np.array(Image.fromarray(rng.standard_normal((k,k)).astype('f')).resize((n,n),Image.Resampling.BICUBIC))
scratch=Image.new('L',(n,n));d=ImageDraw.Draw(scratch)
for i in range(1900):
 x,y=rng.uniform(0,n,2);a=rng.uniform(-3,3);l=rng.exponential(11)+1
 d.line((x,y,x+np.cos(a)*l,y+np.sin(a)*l),int(rng.uniform(25,175)),1)
for i in range(390):
 x,y=rng.uniform(0,n,2);r=rng.exponential(1.8)
 d.ellipse((x-r,y-r,x+r,y+r),int(rng.uniform(55,255)))
s=np.asarray(scratch)/255.
dust=noise(250)*.35+noise(48)*.5+noise(12)*.39+noise(1024)*.4
chip=np.clip((noise(135)+noise(412)*.65+noise(50)*.52-2.85)*1.55,0,1)
chip=np.maximum(chip,s)
v=np.clip(240+dust*6+noise(n)*7-chip*169,25,255)
Image.fromarray(np.uint8(np.stack([v,v*.994,v*.975],2))).save('Wear.png')
orm=np.stack([np.full_like(v,255),np.clip(201+dust*21-chip*100,64,255),np.clip(225+noise(156)*10,140,255)],2)
Image.fromarray(orm.astype('uint8')).save('Finish.png')
dy,dx=np.gradient(chip*.46+dust*.008)
Image.fromarray(np.clip(np.stack([128+dx*255,128-dy*255,255-(dx*dx+dy*dy)*124],2),0,255).astype('uint8')).save('Etch.png')
