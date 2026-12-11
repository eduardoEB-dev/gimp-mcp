# read-only probe: arm / cuff / shoulder-pad pieces of the nutcracker (for arms.json hills). Writes arms_probe.txt + 2 zoomed crops here.
import os, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); IM = os.path.join(HERE, "..", "..", "Images")
src = np.asarray(Image.open(os.path.join(IM, "Warm beige nutcracker ornament.png")).convert("RGBA"))
out = np.asarray(Image.open(os.path.join(IM, "MTOrnament_text_tiers.png")).convert("RGBA"))
PAL = [(1,26,163),(248,194,4),(242,4,27),(8,6,5),(248,247,247),(247,201,155)]; NM = ["Blue", "Gold", "Red", "Black", "White", "Beige"]
P = np.array(PAL, float)
def classes(a):
    c = ((a[..., :3].astype(float)[..., None, :] - P) ** 2).sum(-1).argmin(-1); c[a[..., 3] <= 128] = -1; return c
cs, co = classes(src), classes(out)
X0, Y0, X1, Y1 = 120, 570, 400, 812                       # nutcracker shoulders .. gloves
L = []
flab, _ = nd.label((cs != 3) & (cs >= 0))                  # source pieces between black outlines (same as text_tiers2 flab)
for i, sl in enumerate(nd.find_objects(flab), 1):
    y, x = sl; m = flab[sl] == i; n = int(m.sum())
    if n < 20 or x.stop <= X0 or x.start >= X1 or y.stop <= Y0 or y.start >= Y1: continue
    cc = np.bincount(cs[sl][m], minlength=6)
    L.append(f"SRC piece bbox ({x.start}, {y.start}, {x.stop}, {y.stop}) px {n} colours " + ", ".join(f"{NM[k]} {cc[k]}" for k in np.argsort(-cc) if cc[k]))
for k in range(6):                                          # output image (outlines removed): one line per colour piece
    lab, _ = nd.label(co == k)
    for i, sl in enumerate(nd.find_objects(lab), 1):
        y, x = sl; n = int((lab[sl] == i).sum())
        if n < 20 or x.stop <= X0 or x.start >= X1 or y.stop <= Y0 or y.start >= Y1: continue
        L.append(f"OUT {NM[k]} piece bbox ({x.start}, {y.start}, {x.stop}, {y.stop}) px {n}")
open(os.path.join(HERE, "arms_probe.txt"), "w").write("\n".join(L) + "\n")
Z = 4
for nm, a in (("src", src), ("out", out)):
    c = Image.fromarray(a[Y0:Y1, X0:X1, :3].copy()).resize(((X1 - X0) * Z, (Y1 - Y0) * Z), Image.NEAREST); d = ImageDraw.Draw(c)
    for gx in range(X0 - X0 % 10 + 10, X1, 10):
        d.line([((gx - X0) * Z, 0), ((gx - X0) * Z, c.size[1])], fill=(0, 200, 0) if gx % 50 else (255, 0, 255), width=1)
        if gx % 50 == 0: d.text(((gx - X0) * Z + 2, 2), str(gx), fill=(255, 0, 255))
    for gy in range(Y0 - Y0 % 10 + 10, Y1, 10):
        d.line([(0, (gy - Y0) * Z), (c.size[0], (gy - Y0) * Z)], fill=(0, 200, 0) if gy % 50 else (255, 0, 255), width=1)
        if gy % 50 == 0: d.text((2, (gy - Y0) * Z + 2), str(gy), fill=(255, 0, 255))
    c.save(os.path.join(HERE, f"arms_crop_{nm}.png"))
print(f"PROBE DONE {len(L)} lines -> arms_probe.txt, arms_crop_src.png, arms_crop_out.png")
