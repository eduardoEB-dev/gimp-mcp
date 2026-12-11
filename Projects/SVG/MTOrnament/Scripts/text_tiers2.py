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
nutOut = (nd.distance_transform_edt(~tBlue) <= 14) & (cls == BL) & boxm(NUT) & ~tBlack
out_rgb = P[np.clip(cls, 0, None)].astype(np.uint8)          # snap every px to the palette (crisp edges)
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
# nutcracker zone (whole figure, for one flat height in the keychain): figure pieces + its solid black + its removed outlines
thick = nd.binary_opening(oblk, structure=disk); tlab, _ = nd.label(thick); near_fig = nd.distance_transform_edt(~fig) <= 14; tfig = np.zeros(al.shape, bool)
for i, sl in enumerate(nd.find_objects(tlab), 1):
    y, x = sl; c = tlab[sl] == i
    if x.start >= NUTC[0] and x.stop <= NUTC[2] and y.start >= NUTC[1] and y.stop <= NUTC[3] and (c & near_fig[sl]).any(): tfig[sl] |= c
tfig |= thick & boxm((195, 880, 332, 1008))                         # boots (their black joins the ribbon outlines below)
zsrc = fig | tfig
zone = zsrc | (thin & zsrc[iy, ix])
zone = nd.binary_fill_holes(nd.binary_closing(zone, structure=disk)) & al & boxm(NUTC)
import json, os
from shapely.geometry import box as sbox
from shapely.ops import unary_union
ys, xs = np.where(al); X0, Y0 = xs.min() - 4, ys.min() - 4          # same crop + x5 as image_to_layers.py
runs = []
for y in range(zone.shape[0]):
    r = np.flatnonzero(np.diff(np.r_[0, zone[y].astype(np.int8), 0]))
    for a0, a1 in zip(r[::2], r[1::2]): runs.append(sbox((a0 - X0) * 5, (y - Y0) * 5, (a1 - X0) * 5, (y + 1 - Y0) * 5))
zg = unary_union(runs).simplify(2.5)
json.dump({"units": "svg", "wkt": zg.wkt}, open(os.path.join(os.path.dirname(os.path.abspath(prev)), 'nut_zone.json'), 'w'))
Image.fromarray((zone * 255).astype(np.uint8)).save(os.path.join(os.path.dirname(os.path.abspath(prev)), 'nut_zone.png'))
print('nutcracker zone px', zone.sum())
# pillow regions for the keychain (--pillow): each region gets one smooth rounded top; regions = separate polygons (legs: valley between)
def piece(bb):
    m = np.zeros(al.shape, bool)
    for i, sl in enumerate(nd.find_objects(flab), 1):
        y, x = sl
        if (x.start, y.start, x.stop, y.stop) == bb: m[sl] |= flab[sl] == i
    return m
def region(m):                                              # source pieces + their half of the removed outline, holes filled
    return nd.binary_fill_holes(nd.binary_closing(m | (thin & m[iy, ix]), structure=disk))
def to_wkt(m):
    rr = []
    for y in range(m.shape[0]):
        r = np.flatnonzero(np.diff(np.r_[0, m[y].astype(np.int8), 0]))
        for a0, a1 in zip(r[::2], r[1::2]): rr.append(sbox((a0 - X0) * 5, (y - Y0) * 5, (a1 - X0) * 5, (y + 1 - Y0) * 5))
    return unary_union(rr).simplify(2.5).wkt
WD = os.path.dirname(os.path.abspath(prev))
gl = [region(piece((149, 753, 198, 801))), region(piece((326, 752, 371, 799)))]                # gloves
json.dump({"units": "svg", "wkts": [to_wkt(m) for m in gl]}, open(os.path.join(WD, 'gloves.json'), 'w'))
# lower body as hills (--pillow, "profile": "hill" = smooth inflated shape, no ridge): belt = one thin hill;
# legs (blue/gold/red skirt + white pants + gold cuffs) = two hills split at the centre; boots = two hills (blue line between = crease)
oc = ((out_rgb[..., None, :].astype(int) - P) ** 2).sum(-1).argmin(-1)
X = np.arange(al.shape[1])[None, :]; Y = np.arange(al.shape[0])[:, None]
MID = 263
def comps_in(m, x0, x1):                                    # pieces of m (per colour) lying inside x0..x1
    out = np.zeros(al.shape, bool)
    for c in range(len(PAL)):
        lab, _ = nd.label(m & (oc == c))
        for k, sl in enumerate(nd.find_objects(lab), 1):
            if sl[1].start >= x0 and sl[1].stop <= x1: out[sl] |= lab[sl] == k
    return out
belt = zone & boxm((190, 672, 334, 716)) & ((oc == BL) | (oc == GO))
bl_, n_ = nd.label(belt); belt = bl_ == (np.bincount(bl_.ravel())[1:].argmax() + 1)
belt = nd.binary_fill_holes(nd.binary_closing(belt, structure=disk)) & zone
yb = int(np.flatnonzero(belt.any(1)).max()) + 1
glv_d = nd.binary_dilation(gl[0] | gl[1], iterations=2)
legs = comps_in(zone & (Y >= 700) & (Y < 889) & ~glv_d, 190, 334) & (Y >= yb) & ~belt
legs = nd.binary_fill_holes(nd.binary_closing(legs, structure=disk)) & zone & ~belt & ~glv_d & (Y >= yb) & (Y < 889)
legL, legR = legs & (X < MID), legs & (X >= MID)
boots = zone & boxm((195, 888, 332, 1008)) & (oc == BL)
boots = nd.binary_opening(nd.binary_fill_holes(boots), iterations=1)
bootL, bootR = boots & (X < MID - 1), boots & (X > MID + 1)
hills = [belt, legL, legR, bootL, bootR]
HH, WW = al.shape
def cbox(x0, y0, x1, y1): return sbox((x0 - X0) * 5, (y0 - Y0) * 5, (x1 - X0) * 5, (y1 - Y0) * 5).wkt
cells = [cbox(0, 0, WW, yb), cbox(0, yb, MID, 889), cbox(MID, yb, WW, 889), cbox(0, 889, MID, HH), cbox(MID, 889, WW, HH)]   # straight split lines
json.dump({"units": "svg", "profile": "hill", "wkts": [to_wkt(m) for m in hills], "cells": cells}, open(os.path.join(WD, 'legs.json'), 'w'))
pv = np.zeros(al.shape, np.uint8)
for k, m in enumerate([gl[0] | gl[1]] + hills): pv[m] = 40 + 40 * k
Image.fromarray(pv).save(os.path.join(WD, 'pillows.png'))
print('pillow regions: gloves', [int(m.sum()) for m in gl], 'belt', int(belt.sum()), 'legs', int(legL.sum()), int(legR.sum()), 'boots', int(bootL.sum()), int(bootR.sum()), 'belt rows', int(np.flatnonzero(belt.any(1)).min()), yb)
# arms as hills (same as the legs): per arm 3 hills = shoulder pad (gold bar + 4 tassels), sleeve (red), cuff (gold). Source piece bboxes from work/arms_probe.txt.
# The red sleeve merges with the red torso once outlines go, so the keychain cuts it off on the region edge.
def pcs(*bbs):
    m = np.zeros(al.shape, bool)
    for bb in bbs: m |= piece(bb)
    return m
glv = gl[0] | gl[1]
padL = region(pcs((143, 595, 202, 614), (140, 618, 155, 654), (154, 618, 169, 654), (171, 618, 186, 655), (187, 618, 202, 654))) & zone
padR = region(pcs((322, 595, 377, 613), (322, 618, 336, 654), (338, 618, 351, 654), (353, 618, 367, 654), (366, 618, 380, 653))) & zone
cufL = region(pcs((148, 718, 197, 750))) & zone & ~glv
cufR = region(pcs((326, 717, 371, 749))) & zone & ~glv
slvL = region(pcs((154, 657, 194, 715))) & zone & ~padL & ~cufL & ~glv & ~belt
slvR = region(pcs((328, 657, 366, 714))) & zone & ~padR & ~cufR & ~glv & ~belt
arms = [padL, slvL, cufL, padR, slvR, cufR]
json.dump({"units": "svg", "profile": "hill", "wkts": [to_wkt(m) for m in arms]}, open(os.path.join(WD, 'arms.json'), 'w'))
pa = np.zeros(al.shape, np.uint8)
for k, m in enumerate(arms): pa[m] = 60 + 30 * k
Image.fromarray(pa[570:812, 120:400]).resize((280 * 4, 242 * 4), Image.NEAREST).save(os.path.join(WD, 'arms_regions.png'))
print('ARM REGIONS px pad/sleeve/cuff L', [int(m.sum()) for m in arms[:3]], 'R', [int(m.sum()) for m in arms[3:]])
# torso + beard as hills (same as legs/arms): left coat front (red), beard (white), right coat front (red). Buttons (gold domes) sit on the coat hills.
brd = region(pcs((238, 588, 293, 676))) & zone & ~belt
torL = region(pcs((201, 590, 257, 687))) & zone & ~padL & ~slvL & ~belt & ~brd
torR = region(pcs((275, 590, 324, 687))) & zone & ~padR & ~slvR & ~belt & ~brd
torso = [torL, brd, torR]
json.dump({"units": "svg", "profile": "hill", "wkts": [to_wkt(m) for m in torso]}, open(os.path.join(WD, 'torso.json'), 'w'))
pt = np.zeros(al.shape, np.uint8)
for k, m in enumerate(arms + torso): pt[m] = 40 + 20 * k
Image.fromarray(pt[570:812, 120:400]).resize((280 * 4, 242 * 4), Image.NEAREST).save(os.path.join(WD, 'torso_regions.png'))
print('TORSO REGIONS px coatL/beard/coatR', [int(m.sum()) for m in torso])
# head as hills (same as beard): hair L/R (white), face (beige), eyes L/R + mustache (solid black), nose (beige, own taller hill in nose.json).
# Source bboxes probed 2026-12-07 (flab = non-black pieces, blab = solid black pieces).
blab, _ = nd.label((cls == BL) & al)
def bpiece(bb):
    m = np.zeros(al.shape, bool)
    for i, sl in enumerate(nd.find_objects(blab), 1):
        y, x = sl
        if (x.start, y.start, x.stop, y.stop) == bb: m[sl] |= blab[sl] == i
    return m
nose = region(piece((259, 545, 276, 560))) & zone
eyeL = region(bpiece((227, 525, 247, 545))) & zone & ~nose
eyeR = region(bpiece((287, 525, 307, 545))) & zone & ~nose
must = region(bpiece((213, 540, 319, 579))) & zone & ~nose & ~eyeL & ~eyeR & ~brd
face = region(piece((198, 505, 329, 592))) & zone & ~nose & ~eyeL & ~eyeR & ~must & ~brd & ~torL & ~torR
hairL = region(piece((155, 509, 206, 589))) & zone & ~face & ~padL & ~torL
hairR = region(piece((321, 510, 368, 589))) & zone & ~face & ~padR & ~torR
head = [hairL, face, hairR, eyeL, eyeR, must]
json.dump({"units": "svg", "profile": "hill", "wkts": [to_wkt(m) for m in head]}, open(os.path.join(WD, 'head.json'), 'w'))
json.dump({"units": "svg", "profile": "hill", "wkts": [to_wkt(nose)]}, open(os.path.join(WD, 'nose.json'), 'w'))
ph = np.zeros(al.shape, np.uint8)
for k, m in enumerate(head + [nose]): ph[m] = 40 + 30 * k
Image.fromarray(ph[495:600, 145:380]).resize((235 * 4, 105 * 4), Image.NEAREST).save(os.path.join(WD, 'head_regions.png'))
print('HEAD REGIONS px hairL/face/hairR/eyeL/eyeR/mustache/nose', [int(m.sum()) for m in head + [nose]])
# only the black line around the outside of the ornament -> gold (inside outlines stay black)
blk = (out_rgb.astype(int) - np.array(PAL[BL])).__abs__().sum(-1) < 30
outer = blk & (nd.distance_transform_edt(al) <= 10)
dm = np.sqrt(((rgb[..., None, :] - P) ** 2).sum(-1)).min(-1)
outer |= nd.binary_dilation(outer, iterations=1) & (dm > 40) & al
out_rgb[outer] = PAL[GO]
print('outer outline->gold px', outer.sum())
out_rgb[tWhite] = (255, 255, 255); out_rgb[tBlack] = (0, 0, 0); out_rgb[tBlue] = (11, 34, 168)
o = np.dstack([out_rgb, np.where(al, 255, 0).astype(np.uint8)])
Image.fromarray(o, 'RGBA').save(out)
pv = out_rgb.copy(); pv[~al] = (120, 160, 200); Image.fromarray(pv).save(prev)
print('TextWhite', tWhite.sum(), 'TextBlack', tBlack.sum(), 'TextBlue', tBlue.sum(), 'nut outline->white', nutOut.sum())
