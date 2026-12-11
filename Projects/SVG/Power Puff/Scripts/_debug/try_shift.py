import sys; sys.path.insert(0,'Scripts')
from face_mask import masks
import numpy as np; from PIL import Image
from scipy import ndimage as ndi
a,dark,bg,obj,col=masks('Images/girl 3.jpg')
for h in [60,100,140]:
    sh=np.zeros_like(obj); sh[:-h]=obj[h:]
    top=obj&sh
    v=a.copy().astype(np.uint8); e=top&~ndi.binary_erosion(top,iterations=3)
    v[e]=(255,0,0)
    Image.fromarray(v).resize((660,645)).save(f'Scripts/_debug/g3_h{h}.png')
