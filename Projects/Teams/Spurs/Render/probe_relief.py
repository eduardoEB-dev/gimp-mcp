import sys, numpy as np
from PIL import Image
d = np.load(sys.argv[1]); v, f = d["v"], d["f"]
top = v[np.abs(v[:, 2] - (v[:, 2].max() - 1.3)) < 0.4]
c = np.array([(top[:,0].min()+top[:,0].max())/2, (top[:,1].min()+top[:,1].max())/2])
cen = v[f].mean(1); r = np.hypot(cen[:,0]-c[0], cen[:,1]-c[1]); ang = np.degrees(np.arctan2(cen[:,0]-c[0], -(cen[:,1]-c[1])))
z = cen[:,2]-v[:,2].min()
m = (np.abs(ang) < 80)
# radius per z (median) baseline
zb = np.round(z[m]).astype(int); base = np.zeros(zb.max()+2)
for k in np.unique(zb): base[k] = np.median(r[m][zb==k])
dev = r[m]-base[zb]
img = np.zeros((130, 400)); 
xi = np.clip(((ang[m]+80)*2.5).astype(int),0,399); yi = np.clip((120-z[m]).astype(int),0,129)
np.maximum.at(img,(yi,xi),dev)
print("r median", np.median(r[m]), "dev pct", np.percentile(dev,[1,50,99,99.9]))
big = dev>0.3; print("relief ang", ang[m][big].min(), ang[m][big].max(), "z", z[m][big].min(), z[m][big].max())
Image.fromarray((np.clip(img,0,3)/3*255).astype(np.uint8)).resize((1200,390)).save(sys.argv[2])
