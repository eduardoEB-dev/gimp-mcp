"""Render-only recolor of the Spurs Color cooler cup (3MF is all one white filament):
grey body, black lid/handle/pins/spigot, Spurs_v4 colors fitted onto the cup's front banner relief,
flat v4 spur painted on the lid top. Runs as run_renders.py "post_extract" hook.

usage: python -I recolor_spurs.py <Work_dir>      (needs v4_labels.npy / v4_colors.json next to this file,
                                                    from raster_svg.py on Spurs_v4_AllColors_preview.svg)
"""
import sys, os, json
import numpy as np
from scipy import ndimage as nd

WORK = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
BODY, BLACK = "#7A7D80", "#111111"
L = np.load(os.path.join(HERE, "v4_labels.npy"))
cols = json.load(open(os.path.join(HERE, "v4_colors.json")))["colors"]
names = [c["name"] for c in cols]
FIL = [BODY, BLACK] + [c["hex"] for c in cols if c["name"] != "Black"]
EXT = np.zeros(len(cols) + 1, np.int32)  # label -> extruder (0 = object default)
for i, c in enumerate(cols): EXT[i + 1] = 2 if c["name"] == "Black" else FIL.index(c["hex"]) + 1
iB, iW, iG = (names.index(n) + 1 for n in ("Black", "White", "Grey"))

# logo silhouette: drop the black exterior (black connected to the border)
lab, _ = nd.label(L == iB)
edge = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); edge = edge[edge > 0]
Lc = L.copy(); Lc[np.isin(lab, edge)] = 0
logo = Lc > 0

man = json.load(open(os.path.join(WORK, "manifest.json")))
man["filaments"] = FIL
for o in man["objects"]: o["extruder"] = 1 if o["role"] == "cup" else 2
json.dump(man, open(os.path.join(WORK, "manifest.json"), "w"), indent=1)
REC = {o["role"]: o for o in man["objects"]}

def subdivide(v, f, sel, maxe):
    """Longest-edge bisection of selected tris until edges < maxe (shared midpoints; vectorized)."""
    V = [np.asarray(v, np.float64)]; nv = len(v); keep = f[~sel]; work = f[sel].astype(np.int64); done = []
    while len(work):
        P = np.vstack(V) if len(V) > 1 else V[0]; V = [P]
        E = np.stack([np.linalg.norm(P[work[:, i]] - P[work[:, (i + 1) % 3]], axis=1) for i in range(3)], 1)
        big = E.max(1) > maxe; done.append(work[~big]); w = work[big]; k = E[big].argmax(1)
        if not len(w): break
        w = np.stack([np.take_along_axis(w, ((k + j) % 3)[:, None], 1)[:, 0] for j in range(3)], 1)  # longest edge = (0,1)
        ea, eb = np.minimum(w[:, 0], w[:, 1]), np.maximum(w[:, 0], w[:, 1])
        key, inv = np.unique(ea * (1 << 32) + eb, return_inverse=True)
        ka, kb = key >> 32, key & 0xFFFFFFFF
        mid = len(P) + np.arange(len(key)); V.append((P[ka] + P[kb]) / 2); m = mid[inv.ravel()]
        work = np.vstack([np.stack([w[:, 0], m, w[:, 2]], 1), np.stack([m, w[:, 1], w[:, 2]], 1)])
    nf = np.vstack([keep] + done)
    return np.vstack(V).astype(np.float32), nf, len(keep)

# ---------- cup: fit v4 onto the banner relief ----------
cup = REC["cup"]; p = os.path.join(WORK, f"obj{cup['id']}.npz"); d = np.load(p); v, f = d["v"], d["f"]
top = v[np.abs(v[:, 2] - (v[:, 2].max() - 1.3)) < 0.4]
C = np.array([(top[:, 0].min() + top[:, 0].max()) / 2, (top[:, 1].min() + top[:, 1].max()) / 2]); Z0 = v[:, 2].min()
def cyl(P):
    r = np.hypot(P[:, 0] - C[0], P[:, 1] - C[1]); a = np.arctan2(P[:, 0] - C[0], -(P[:, 1] - C[1])); return r, a, P[:, 2] - Z0
cen = v[f].mean(1); r, a, z = cyl(cen)
m = (np.abs(a) < 1.05) & (z > 50) & (z < 112)
zb = np.round(z[m]).astype(int); base = {k: np.percentile(r[m][zb == k], 20) for k in np.unique(zb)}
R0 = float(np.median(list(base.values())))
dev = r[m] - np.array([base[k] for k in zb])
G = 0.25; S0, ZL = -60.0, 50.0; NX, NZ = int(120 / G), int(62 / G)
img = np.zeros((NZ, NX)); xi = ((a[m] * R0 - S0) / G).astype(int); yi = ((z[m] - ZL) / G).astype(int)
ok = (xi >= 0) & (xi < NX) & (yi >= 0) & (yi < NZ); np.maximum.at(img, (yi[ok], xi[ok]), dev[ok])
rel = nd.binary_fill_holes(nd.binary_closing(img > 0.4, iterations=4)); rl, n = nd.label(rel)
rel = rl == (np.argmax(nd.sum(rel, rl, range(1, n + 1))) + 1)
ry, rx = np.nonzero(rel); rs0, rs1, rz0, rz1 = S0 + rx.min() * G, S0 + rx.max() * G, ZL + ry.min() * G, ZL + ry.max() * G
ly, lx = np.nonzero(logo); u0, u1, v0, v1 = lx.min(), lx.max(), ly.min(), ly.max()
def logo_at(s, zz, T):  # (s,z) mm -> logo label via transform T = (cs, cz, kx, kz) mm per px
    cs, cz, kx, kz = T
    u = ((s - cs) / kx + (u0 + u1) / 2).astype(int); w = ((cz - zz) / kz + (v0 + v1) / 2).astype(int)
    okk = (u >= 0) & (u < L.shape[1]) & (w >= 0) & (w < L.shape[0]); out = np.zeros(len(s), np.int32)
    out[okk] = Lc[w[okk], u[okk]]; return out
gs, gz = np.meshgrid(S0 + (np.arange(NX) + .5) * G, ZL + (np.arange(NZ) + .5) * G)
best = (-1, None)
k0x, k0z = (rs1 - rs0) / (u1 - u0), (rz1 - rz0) / (v1 - v0)
for fx in np.linspace(0.94, 1.06, 7):
    for fz in np.linspace(0.94, 1.06, 7):
        for ds in np.linspace(-1.5, 1.5, 7):
            for dz in np.linspace(-1.5, 1.5, 7):
                T = ((rs0 + rs1) / 2 + ds, (rz0 + rz1) / 2 + dz, k0x * fx, k0z * fz)
                lm = (logo_at(gs.ravel(), gz.ravel(), T) > 0).reshape(rel.shape)
                iou = (lm & rel).sum() / (lm | rel).sum()
                if iou > best[0]: best = (iou, T)
iou, T = best
print(f"relief {rs1 - rs0:.1f} x {rz1 - rz0:.1f} mm | fit IoU {iou:.3f} | logo {(u1 - u0) * T[2]:.1f} x {(v1 - v0) * T[3]:.1f} mm")
pad = 3.0
sel = (np.abs(a) < 1.2) & (a * R0 > rs0 - pad) & (a * R0 < rs1 + pad) & (z > rz0 - pad) & (z < rz1 + pad) & (r > R0 - 1.0)
v2, f2, nk = subdivide(v, f, sel, 0.25)
pnt = np.zeros(len(f2), np.int32); pnt[:nk] = d["p"][~sel]
c2 = v2[f2[nk:]].mean(1); r2, a2, z2 = cyl(c2)
pnt[nk:] = EXT[logo_at(a2 * R0, z2, T)]
np.savez(p, v=v2, f=f2, p=pnt)
print("cup tris", len(f), "->", len(f2), "| painted", int((pnt > 0).sum()))

# ---------- lid: flat v4 spur on the top face ----------
cap = REC["cap"]; p = os.path.join(WORK, f"obj{cap['id']}.npz"); d = np.load(p); v, f = d["v"], d["f"]
dark = (Lc == iB) | (Lc == iG); dl, _ = nd.label(dark)
star = (1251, 1135)  # (row, col) on the spur rowel (v4 raster at 0.5 px/unit)
sy, sx = np.nonzero(dark[star[0] - 40:star[0] + 40, star[1] - 40:star[1] + 40])
spur = (dl == dl[star[0] - 40 + sy[0], star[1] - 40 + sx[0]]); spur[:, 1725:] = False  # cut where it meets the R
spur = nd.binary_fill_holes(spur | ((Lc == iW) & nd.binary_dilation(spur, iterations=14)))
spur = nd.binary_fill_holes(nd.binary_dilation(spur, iterations=2)) & (Lc > 0) & ~np.isin(Lc, [names.index(n) + 1 for n in ("Teal", "Pink", "Orange")])
SL = np.where(spur, Lc, 0)
yy, xx = np.nonzero(SL); su0, su1, sv0, sv1 = xx.min(), xx.max(), yy.min(), yy.max()
SPUR_W = 30.0; K = SPUR_W / (su1 - su0)  # mm per px
OFF = np.array([-11.0, -9.0])  # spur center on the lid (world X right, Y back), clear of the drink hole
cz0 = v[:, 2].min(); cc = (v.min(0) + v.max(0)) / 2
nrm = np.cross(v[f][:, 1] - v[f][:, 0], v[f][:, 2] - v[f][:, 0])
tc = v[f].mean(1); TX, TY = -(tc[:, 0] - cc[0]), tc[:, 1] - cc[1]
sel = (v[f][:, :, 2].max(1) < cz0 + 0.05) & (nrm[:, 2] < 0) & (np.abs(TX - OFF[0]) < SPUR_W * 0.75) & (np.abs(TY - OFF[1]) < SPUR_W * 0.75)
v2, f2, nk = subdivide(v, f, sel, 0.25)
pnt = np.zeros(len(f2), np.int32); pnt[:nk] = d["p"][~sel]
c2 = v2[f2[nk:]].mean(1)
X, Y = -(c2[:, 0] - cc[0]), (c2[:, 1] - cc[1])  # cap_matrix (rot X 180, Z 180): object (x,y) -> world (-x, y)
uu = ((X - OFF[0]) / K + (su0 + su1) / 2).astype(int); ww = ((OFF[1] - Y) / K + (sv0 + sv1) / 2).astype(int)
okk = (uu >= 0) & (uu < L.shape[1]) & (ww >= 0) & (ww < L.shape[0])
lab2 = np.zeros(len(c2), np.int32); lab2[okk] = SL[ww[okk], uu[okk]]
pnt[nk:] = EXT[lab2]; pnt[pnt == 2] = 0  # black on the black lid = lid default
np.savez(p, v=v2, f=f2, p=pnt)
print("lid tris", len(f), "->", len(f2), "| painted", int((pnt > 0).sum()))
print("RECOLOR OK filaments", FIL)
