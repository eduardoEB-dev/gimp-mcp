"""Power Puff: isolate the printed top face from a product photo.
Object = everything not reachable from the border via non-dark px (sand bg).
Top face = fill_holes(dilate(colored px)) [+ shift trick for black hair], ∩ object."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi

def masks(path, dark_t=80):
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    mx = a.max(2)
    dark = mx < dark_t
    nondark = ~dark
    lab, _ = ndi.label(nondark)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    bg = np.isin(lab, list(border))
    obj = ndi.binary_fill_holes(~bg)
    obj = ndi.binary_opening(obj, iterations=2)
    colored = obj & nondark
    colored = ndi.binary_opening(colored, iterations=1)
    return a, dark, bg, obj, colored

if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    a, dark, bg, obj, colored = masks(src)
    v = np.zeros(a.shape, np.uint8)
    v[obj] = (255, 0, 0); v[colored] = (0, 255, 0)
    Image.fromarray(v).resize((660, a.shape[0]//2)).save(out)

# Buttercup (girl 3): black hair = black walls, so the top-face lower rim was picked by eye
# from a contrast-boosted grid view (Scripts/_debug/g3_grid*.png), full-res px.
G3_RIM = [(98, 0), (98, 355), (104, 450), (110, 550), (140, 620), (200, 700), (300, 795), (420, 860),
          (560, 905), (650, 914), (800, 900), (950, 850), (1090, 760), (1150, 700), (1190, 600),
          (1202, 500), (1215, 300), (1215, 0)]

def top_face(path, w=9):
    from PIL import ImageDraw
    a, dark, bg, obj, colored = masks(path)
    if 'girl 3' in path.lower():
        im = Image.new('L', (a.shape[1], a.shape[0]), 0)
        ImageDraw.Draw(im).polygon(G3_RIM, fill=255)
        top = obj & (np.asarray(im) > 0)
        top = ndi.binary_opening(top, structure=np.ones((3, 3)), iterations=6)
    else:
        big = ndi.binary_opening(colored, iterations=3)
        lab, n = ndi.label(big); sz = ndi.sum(big, lab, range(1, n + 1))
        big = np.isin(lab, 1 + np.flatnonzero(sz > 400))
        top = ndi.binary_fill_holes(ndi.binary_dilation(big, iterations=w)) & obj
    top = ndi.binary_opening(top, iterations=2)
    lab, n = ndi.label(top); sz = ndi.sum(top, lab, range(1, n + 1))
    top = lab == 1 + int(np.argmax(sz))
    return a, top

def write_png(path, out):
    a, top = top_face(path)
    ys, xs = np.nonzero(top); pad = 20
    y0, y1, x0, x1 = max(ys.min() - pad, 0), ys.max() + pad, max(xs.min() - pad, 0), xs.max() + pad
    rgba = np.dstack([a.astype(np.uint8), (top * 255).astype(np.uint8)])[y0:y1, x0:x1]
    Image.fromarray(rgba, 'RGBA').save(out)
    print(out, rgba.shape)
