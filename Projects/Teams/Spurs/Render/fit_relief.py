import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
d = np.load(sys.argv[1]); v, f = d["v"], d["f"]
top = v[np.abs(v[:, 2] - (v[:, 2].max() - 1.3)) < 0.4]
c = np.array([(top[:,0].min()+top[:,0].max())/2, (top[:,1].min()+top[:,1].max())/2])
cen = v[f].mean(1); r = np.hypot(cen[:,0]-c[0], cen[:,1]-c[1]); ang = np.arctan2(cen[:,0]-c[0], -(cen[:,1]-c[1]))
z = cen[:,2]-v[:,2].min()
R0 = None
m = (np.abs(np.degrees(ang)) < 60) & (z > 50) & (z < 112)
# body radius at those heights: low percentile
zb = np.round(z[m]).astype(int); base = {k: np.percentile(r[m][zb==k], 20) for k in np.unique(zb)}
dev = r[m]-np.array([base[k] for k in zb])
R0 = np.median([base[k] for k in base]); print("R0", R0, "dev", np.percentile(dev,[5,50,95]))
s = ang[m]*R0
G = 0.25; xs = np.arange(-60, 60, G); zs = np.arange(50, 112, G)
img = np.zeros((len(zs), len(xs))); cnt = np.zeros_like(img)
xi = ((s+60)/G).astype(int); yi = ((z[m]-50)/G).astype(int)
ok = (xi>=0)&(xi<len(xs))&(yi>=0)&(yi<len(zs))
np.maximum.at(img,(yi[ok],xi[ok]),dev[ok]); 
mask = nd.binary_fill_holes(nd.binary_closing(img > 0.4, iterations=4))
lab, n = nd.label(mask); big = np.argmax(nd.sum(mask, lab, range(1,n+1)))+1; mask = lab==big
ys, xs_ = np.nonzero(mask)
print("relief bbox s", xs[xs_.min()], xs[xs_.max()], "z", zs[ys.min()], zs[ys.max()], "dev plateau", np.median(img[mask]))
np.save(sys.argv[2], mask); Image.fromarray((mask[::-1]*255).astype(np.uint8)).save(sys.argv[2].replace(".npy",".png"))
json.dump({"R0": float(R0), "G": G, "s0": -60, "z0": 50, "c": c.tolist(), "zmin": float(v[:,2].min())}, open(sys.argv[2].replace(".npy",".json"),"w"))
