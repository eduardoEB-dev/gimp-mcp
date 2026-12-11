import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
src, out, prev = sys.argv[1:4]
im = np.asarray(Image.open(src).convert('RGB')).astype(float)
H, W, _ = im.shape
mx, mn = im.max(2), im.min(2)
lum = im.mean(2)
bgish = (mx - mn < 34) & (lum > 120)          # white bg + gray shadow
bgish[:, 1090:] = True                        # palette panel
core = nd.binary_erosion(bgish, iterations=6, border_value=1)
lab, n = nd.label(core)
edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
bg = np.isin(lab, list(edge))
bg = nd.binary_dilation(bg, iterations=8, mask=bgish)
lab, n = nd.label(bgish)
hole = lab == lab[77, 617]                    # hanger ring hole
bg |= hole
fg = ~bg
fg = nd.binary_opening(fg, iterations=2)
l2, n2 = nd.label(fg)
sizes = nd.sum(fg, l2, range(1, n2 + 1))
fg = l2 == (np.argmax(sizes) + 1)
fg = nd.binary_fill_holes(fg) & ~hole
a = (fg * 255).astype(np.uint8)
rgba = np.dstack([im.astype(np.uint8), a])
Image.fromarray(rgba, 'RGBA').save(out)
chk = np.where(fg[..., None], im, [120, 160, 200]).astype(np.uint8)
Image.fromarray(chk).save(prev)
print('fg px', fg.sum(), 'hole px', hole.sum())
