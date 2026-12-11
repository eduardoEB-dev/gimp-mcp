import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
src, out, prev = sys.argv[1:4]
a = np.asarray(Image.open(src).convert('RGBA')).copy()
rgb = a[..., :3].astype(float); al = a[..., 3] > 128
PAL = [(1,26,163),(248,194,4),(242,4,27),(8,6,5),(248,247,247),(247,201,155)]
P = np.array(PAL, float)
cls = ((rgb[..., None, :] - P) ** 2).sum(-1).argmin(-1); cls[~al] = -1
BL, WH, GO = 3, 4, 1
def comps(ci, b, minpx, maxpx):
    lab, _ = nd.label(cls == ci); m = np.zeros(al.shape, bool)
    for i, sl in enumerate(nd.find_objects(lab), 1):
        y, x = sl
        if x.start < b[0] or x.stop > b[2] or y.start < b[1] or y.stop > b[3]: continue
        c = lab[sl] == i; s = c.sum()
        if not (minpx <= s <= maxpx): continue
        if ci == BL and (cls[sl][nd.binary_fill_holes(c) & ~c] == GO).sum() > 20: continue
        m[sl] |= c
    return m
def boxm(b):
    m = np.zeros(al.shape, bool); m[b[1]:b[3], b[0]:b[2]] = True; return m
NUT = (375, 595, 910, 765)
tBlack = comps(BL, (440, 520, 810, 630), 100, 10**6) | comps(BL, (480, 830, 770, 935), 100, 10**6)
tWhite = comps(WH, (330, 312, 930, 425), 250, 30000) | comps(WH, (355, 955, 890, 1082), 250, 30000)
tBlue = comps(WH, NUT, 250, 30000)
# Nutcracker outline (black around/inside the letters) -> white field
tBlue |= nd.binary_dilation(tBlue, iterations=1) & boxm(NUT) & ~tBlack
dmin = np.sqrt(((rgb[..., None, :] - P) ** 2).sum(-1)).min(-1)
nutOut = (nd.distance_transform_edt(~tBlue) <= 14) & boxm(NUT) & ~tBlue & ~tBlack & ((cls == BL) | (cls == 0) | (dmin > 40))
out_rgb = a[..., :3].copy()
# hat gem: its black ring -> red (gem fills to the gold; built as a dome)
gem = np.zeros(al.shape, bool); gem[443:467, 252:277] = cls[443:467, 252:277] == 2
ring = (nd.distance_transform_edt(~gem) <= 8) & (cls != GO) & ~gem
ring |= (nd.distance_transform_edt(~gem) <= 8) & (cls == GO) & (np.sqrt(((rgb[..., None, :] - P) ** 2).sum(-1)).min(-1) > 40)
out_rgb[ring] = PAL[2]
gem2 = np.zeros(al.shape, bool); gem2[1137:1160, 609:633] = cls[1137:1160, 609:633] == 2   # bottom crown gem
ring2 = (nd.distance_transform_edt(~gem2) <= 8) & ~gem2 & ((cls != GO) | (np.sqrt(((rgb[..., None, :] - P) ** 2).sum(-1)).min(-1) > 40))
out_rgb[ring2] = PAL[2]
print('gem ring px', ring.sum())
out_rgb[nutOut] = PAL[WH]
# leftover small black bits near the word (outline remnants) -> white
rest = (cls == BL) & ~nutOut & ~tBlack & boxm((375, 595, 845, 778)) & (nd.distance_transform_edt(~tBlue) <= 30)
rl, _ = nd.label(rest)
for i, sl in enumerate(nd.find_objects(rl), 1):
    c = rl[sl] == i
    if c.sum() < 400: nutOut[sl] |= nd.binary_dilation(c, iterations=1) & ~tBlue[sl]
out_rgb[nutOut] = PAL[WH]
print('nut remnants cleared')
# snowflakes + bars next to them: black outline -> white field (shapes stay plain gold)
dmin2 = np.sqrt(((rgb[..., None, :] - P) ** 2).sum(-1)).min(-1)
glab, _ = nd.label(cls == GO); keep = np.zeros(al.shape, bool)
for i, sl in enumerate(nd.find_objects(glab), 1):
    y, x = sl
    for b in [(576, 405, 676, 516), (572, 741, 672, 847), (404, 508, 557, 525), (693, 508, 842, 525), (695, 790, 839, 809), (398, 791, 553, 809)]:
        if abs(x.start - b[0]) <= 2 and abs(x.stop - b[2]) <= 2 and abs(y.start - b[1]) <= 2 and abs(y.stop - b[3]) <= 2: keep[sl] |= glab[sl] == i
near = nd.distance_transform_edt(~nd.binary_fill_holes(keep)) <= 9
yy = np.arange(al.shape[0])[:, None] >= 404
sf = (nd.binary_fill_holes(keep) | near) & yy & ~keep & ~((cls == GO) & (dmin2 <= 40)) & ~tBlack & ~tBlue & ~tWhite
out_rgb[sf] = PAL[WH]
print('snowflake outline px', sf.sum())
# gold band across the top of the nutcracker hat -> black (part of the hat)
glab2, _ = nd.label(cls == GO); band = np.zeros(al.shape, bool)
for i, sl in enumerate(nd.find_objects(glab2), 1):
    y, x = sl
    if abs(x.start - 181) <= 3 and abs(x.stop - 341) <= 3 and abs(y.start - 368) <= 3 and abs(y.stop - 397) <= 3: band[sl] |= glab2[sl] == i
dmb = np.sqrt(((rgb[..., None, :] - P) ** 2).sum(-1)).min(-1)
band |= nd.binary_dilation(band, iterations=3) & boxm((176, 363, 346, 402)) & ~((cls == 0) & (dmb <= 40)) & ~((cls == BL) & (dmb <= 12)) & al
out_rgb[band] = PAL[BL]
print('hat band px', band.sum())
# gold ball on top of the hat: black outline on top/sides -> blue background (line under it stays: hat); built as a gold dome
glab3, _ = nd.label(cls == GO); ball = glab3 == glab3[347, 263]
ball |= nd.binary_dilation(ball, iterations=1) & (dmb > 40) & ~(cls == 0)
dball = nd.distance_transform_edt(~ball)
doth = nd.distance_transform_edt(~((cls == GO) & (dmb <= 40) & ~ball))
bring = (dball <= 11) & ~ball & ((cls == BL) | (dmb > 40)) & (dball < doth) & (np.arange(al.shape[0])[:, None] < 361) & boxm((225, 315, 302, 361))
out_rgb[ball] = PAL[GO]; out_rgb[bring] = PAL[0]
print('ball outline px', bring.sum())
# hat brim: span the full hat width (black outline at its left/right ends -> gold)
glab4, _ = nd.label(cls == GO); brim = glab4 == glab4[495, 265]; bext = np.zeros(al.shape, bool)
for y in range(480, 510):
    xs = np.where(brim[y])[0]
    if len(xs) == 0 or xs.min() > 195: continue
    for x0, st in ((xs.min() - 1, -1), (xs.max() + 1, 1)):
        x = x0
        while abs(x - x0) < 20 and al[y, x] and (cls[y, x] == BL or (dmb[y, x] > 40 and cls[y, x] != GO)): bext[y, x] = True; x += st
bext |= (nd.distance_transform_edt(~(brim | bext)) <= 3) & boxm((180, 478, 350, 510)) & ~((cls == BL) & (dmb <= 12)) & (cls != 0) & (cls != 2) & al
out_rgb[bext | brim] = PAL[GO]
print('brim ends px', bext.sum())
# nutcracker: no black outlines -- thin black lines take the nearest neighbour colour; solid black (hat, boots, belt, mustache, eyes) stays
NUTC = (128, 322, 390, 1008)
oc = out_rgb.astype(float); dmo = np.sqrt(((oc[..., None, :] - P) ** 2).sum(-1)).min(-1)
oblk = (np.abs(out_rgb.astype(int) - np.array(PAL[BL])).sum(-1) < 60) | ((((oc[..., None, :] - P) ** 2).sum(-1).argmin(-1) == BL) & al)
yy2, xx2 = np.mgrid[-6:7, -6:7]; disk = xx2 ** 2 + yy2 ** 2 <= 36
flab, _ = nd.label((cls != BL) & al); fig = np.zeros(al.shape, bool)
NOTFIG = [(191, 797, 204, 834), (311, 797, 387, 920), (169, 806, 208, 875), (174, 930, 220, 998)]   # background/ring/ribbon pieces inside the box
for i, sl in enumerate(nd.find_objects(flab), 1):
    y, x = sl; bb = (x.start, y.start, x.stop, y.stop)
    if x.start >= NUTC[0] and x.stop <= NUTC[2] and y.start >= NUTC[1] and y.stop <= NUTC[3] and bb not in NOTFIG and (flab[sl] == i).sum() > 30: fig[sl] |= flab[sl] == i
thin = oblk & ~nd.binary_opening(oblk, structure=disk) & boxm(NUTC) & (nd.distance_transform_edt(~fig) <= 12) & ~tBlack & ~tWhite & ~tBlue
thin |= nd.binary_dilation(thin, iterations=2) & ((dmo > 40) | (dmb > 40)) & boxm(NUTC) & al
src_ok = ~thin & (((dmo <= 40) & (dmb <= 40)) | ~boxm(NUTC)) & al
_, (iy, ix) = nd.distance_transform_edt(~src_ok, return_indices=True)
out_rgb[thin] = P[(((oc[iy, ix][..., None, :] - P) ** 2).sum(-1)).argmin(-1)][thin].astype(np.uint8)
print('nutcracker outline px', thin.sum())
# line between the boots: white -> royal blue (user 2026-12-04); box = the gap at x 263, ankle (889) down to the boot soles
ocb = ((out_rgb[..., None, :].astype(int) - P) ** 2).sum(-1).argmin(-1)
dkb = np.sqrt(((rgb - np.array(PAL[BL], float)) ** 2).sum(-1))         # source distance to black
bline = boxm((253, 889, 273, 1003)) & al & ~((ocb == BL) & (dkb <= 60))   # all but solid boot black (incl. the line's soft grey edges: traced as White/Gold specks)
out_rgb[bline] = PAL[0]
print('boot line -> blue px', bline.sum())
# only the black line around the outside of the ornament -> gold (inside outlines stay black)
blk = (out_rgb.astype(int) - np.array(PAL[BL])).__abs__().sum(-1) < 30
outer = blk & (nd.distance_transform_edt(al) <= 10)
dm = np.sqrt(((rgb[..., None, :] - P) ** 2).sum(-1)).min(-1)
outer |= nd.binary_dilation(outer, iterations=1) & (dm > 40) & al
out_rgb[outer] = PAL[GO]
print('outer outline->gold px', outer.sum())
out_rgb[tWhite] = (0, 255, 0); out_rgb[tBlack] = (255, 0, 255); out_rgb[tBlue] = (0, 255, 255)
o = np.dstack([out_rgb, np.where(al, 255, 0).astype(np.uint8)])
Image.fromarray(o, 'RGBA').save(out)
pv = out_rgb.copy(); pv[~al] = (120, 160, 200); Image.fromarray(pv).save(prev)
print('TextWhite', tWhite.sum(), 'TextBlack', tBlack.sum(), 'TextBlue', tBlue.sum(), 'nut outline->white', nutOut.sum())
