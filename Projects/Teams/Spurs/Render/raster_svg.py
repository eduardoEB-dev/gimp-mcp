"""Rasterize a layered preview SVG (M/C/L/Z paths, evenodd, one <g> per color) to a label map.
usage: python -I raster_svg.py <preview.svg> <out_prefix> [px_per_unit]
-> <out_prefix>_labels.npy (uint8, 0 = empty, i = i-th group), <out_prefix>_colors.json, <out_prefix>.png"""
import sys, re, json
import numpy as np
from PIL import Image, ImageDraw, ImageChops

src, pre = sys.argv[1], sys.argv[2]
K = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
txt = open(src, encoding="utf8").read()
vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', txt).group(1).split()]
W, H = int(round(vb[2] * K)), int(round(vb[3] * K))

def subpaths(d):
    tok = re.findall(r"[MCLZ]|-?\d*\.?\d+(?:e-?\d+)?", d); i = 0; cur = []; out = []; p = None
    while i < len(tok):
        t = tok[i]; i += 1
        if t == "M":
            if cur: out.append(cur)
            p = (float(tok[i]), float(tok[i + 1])); i += 2; cur = [p]
        elif t == "L":
            p = (float(tok[i]), float(tok[i + 1])); i += 2; cur.append(p)
        elif t == "C":
            c = [float(x) for x in tok[i:i + 6]]; i += 6
            for s in np.linspace(0, 1, 9)[1:]:
                u = 1 - s
                cur.append((u**3 * p[0] + 3*u*u*s * c[0] + 3*u*s*s * c[2] + s**3 * c[4],
                            u**3 * p[1] + 3*u*u*s * c[1] + 3*u*s*s * c[3] + s**3 * c[5]))
            p = (c[4], c[5])
        elif t == "Z":
            if cur: out.append(cur); cur = []
    if cur: out.append(cur)
    return out

lab = np.zeros((H, W), np.uint8); cols = []
for gi, m in enumerate(re.finditer(r'<g id="([^"]+)" fill="(#[0-9A-Fa-f]{6})"[^>]*>(.*?)</g>', txt, re.S)):
    name, hexc, body = m.groups(); cols.append({"name": name, "hex": hexc})
    mask = Image.new("1", (W, H), 0)
    for d in re.findall(r'd="([^"]+)"', body):
        for sp in subpaths(d):
            if len(sp) < 3: continue
            tmp = Image.new("1", (W, H), 0)
            ImageDraw.Draw(tmp).polygon([((x - vb[0]) * K, (y - vb[1]) * K) for x, y in sp], fill=1)
            mask = ImageChops.logical_xor(mask, tmp)
    lab[np.array(mask, bool)] = gi + 1
np.save(pre + "_labels.npy", lab)
json.dump({"colors": cols, "size": [W, H], "viewBox": vb}, open(pre + "_colors.json", "w"), indent=1)
pal = np.array([[255, 255, 255]] + [[int(c["hex"][j:j + 2], 16) for j in (1, 3, 5)] for c in cols], np.uint8)
Image.fromarray(pal[lab]).save(pre + ".png")
print("RASTER", W, H, {c["name"]: int((lab == i + 1).sum()) for i, c in enumerate(cols)})
