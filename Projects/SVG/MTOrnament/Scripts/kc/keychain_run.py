"""Turn a multi-color SVG set into a flat multi-color KEYCHAIN (Bambu 3MF, one object, ironed top) in one command.

Input : a folder of <Name>_<Color>.svg files (layers.json optional), e.g.
        G:\\gimp-mcp\\Projects\\Keychain\\BushLeague\\Final\\BushLeague
Output: G:\\Blender\\blender-mcp\\Projects\\Keychain\\<Name>\\vN\\  (see Project.md in this folder)

Same face as the SVG Sanitizer Holder, without the casing / pins / biscuits:
  plate PLATE_T (3.0) in the outline color + every color raised RELIEF (1.0) on top -> 4.0 mm. Prints face UP.
  Keychain tab with a REAL 4 mm hole (no negative part). Each color = its own PART with its own filament.
Then optimize (no stop): ironing_type top + face-up seam/wall settings, X2D 0.4 (+ A1 mini when <= 4 filaments),
and 0.2 nozzle copies when the art has thin lines (auto) - each validated, never overwritten.

Run: python -I keychain.py <svg_dir> --out-dir <...\\Keychain\\<Name>\\vN> --name <Name> [options]   (dry run first: --dry-run)
"""
import argparse, glob, json, os, re, subprocess, sys, uuid, zipfile
import numpy as np
import shapely
from shapely import make_valid
from shapely.affinity import affine_transform, rotate, translate
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

HERE = "G:/gimp-mcp/Projects/SVG/MTOrnament/Scripts/kc"
PROJECTS = r"G:\Blender\blender-mcp\Projects"
OPT = os.path.join(PROJECTS, "Workflows", "3MF_Print_Optimize")
CONVERT, APPLY, CHECK = (os.path.join(OPT, f) for f in ("convert_printer.py", "apply_3mf.py", "check_3mf.py"))
VALIDATE = os.path.join(PROJECTS, "Workflows", "SVG Can Opener", "validate_3mf.py")

PLATE_T, RELIEF = 3.0, 1.0            # user 2026-12-02: 3.0 + 1.0 = 4.0 mm (holder face is 5.8 only because a casing is glued on)
BORDER, CLOSE = 0.0, 1.0              # face edge outside the art (0 = none, user rule 2026-12-03: ask) / fill tiny notches in the outline
HOLE_R, TAB_R, HOLE_GAP = 2.0, 4.0, 1.0   # 4 mm hole in an r4 tab (same as holder / can opener)
LINE04 = 0.42                         # 0.4 nozzle line width: art narrower than this breaks up (SisterHood P, 2026-12-02)
# face-up print settings (same as the shipped holder faces, SisterHood v4): iron the tops, seam at the back
IRON = {"ironing_type": "top", "seam_position": "back", "seam_slope_type": "external",
        "wall_sequence": "inner-outer-inner wall", "sparse_infill_pattern": "gyroid"}
PRINTERS = {"X2D": "X2D", "A1mini": "A1 mini", "A1": "A1", "P1S": "P1S", "P2S": "P2S"}

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("svgs", help="folder with <Name>_<Color>.svg (layers.json optional)")
ap.add_argument("--name", help="output name (default: layers.json name or the SVG file prefix)")
ap.add_argument("--out-dir", help=r"output folder: G:\Blender\blender-mcp\Projects\Keychain\<Name>\vN (default ...\Keychain\<Name>)")
ap.add_argument("--keep-main", type=float, default=0, help="svg px: erode by this, keep the BIGGEST piece only, grow back (drops loose bits). 0 = off")
ap.add_argument("--width-mm", type=float, help="art width, mm (default: the SVG's own size)")
ap.add_argument("--height-mm", type=float, help="art height, mm (default: the SVG's own size)")
ap.add_argument("--plate", type=float, default=PLATE_T, help="plate thickness under the art, mm")
ap.add_argument("--heights", default="", help=f'relief per color above the plate, e.g. "Black=1.5,Red=1.0" (default all {RELIEF})')
ap.add_argument("--outline", help="outline/base color: plate color, fills the gaps (default: Black, else White, else darkest)")
ap.add_argument("--merge", help='fold one color into another, e.g. "Blue=Navy". Comma list ok')
ap.add_argument("--stack", default="auto", choices=["auto", "top", "outline"], help="who wins overlaps (auto = top if layers.json)")
ap.add_argument("--fill-holes", help="color for gaps enclosed by the art (default: outline color)")
ap.add_argument("--border", type=float, default=BORDER, help="plate edge outside the art, mm")
ap.add_argument("--close", type=float, default=CLOSE, help="mm: fill notches in the plate outline")
ap.add_argument("--clean-px", type=float, default=1.5, help="cleanup opening radius, svg px (smaller keeps finer detail)")
ap.add_argument("--min-area-px", type=float, default=200, help="drop color pieces smaller than this, svg px^2")
ap.add_argument("--tab", choices=["add", "none"], default="add", help="add = r4 tab + 4 mm hole; none = no tab, the art's own enclosed see-through hole (e.g. an ornament ring, >= 3 mm) is the hanger")
ap.add_argument("--dome", action="append", default=[], help='gem dome: "Color:x,y[:h]" = the Color piece at keychain mm x,y becomes a round gem, solid to --dome-base height then domed h mm above it (default h = its radius, max 1.2). Repeatable')
ap.add_argument("--round", action="append", default=[], help='rounded top: "Color:x,y[:edge_h]" = that piece keeps its height in the middle and curves down to edge_h (default 1.0) at its edges (stepped, 10 layers). Repeatable')
ap.add_argument("--pillow", action="append", default=[], help='"area.json:h": art inside these areas (json {"wkt": SVG units}) gets a soft stepped dome: edges at its base height (zone or layer), rising h mm where it is thickest; thin parts (a thumb) stay lower. Repeatable')
ap.add_argument("--zone", action="append", default=[], help='"zone.json:h": art inside this area (json {"wkt": polygon in SVG units}) is flattened to h mm; domes inside it start at h. Repeatable')
ap.add_argument("--dome-base", default="Gold", help="--dome: the gem sides rise to this color's height (default Gold)")
ap.add_argument("--tab-angle", type=float, default=90.0, help="keychain tab direction, deg (90 = top, 180 left ...)")
ap.add_argument("--tab-shift", type=float, default=0.0, help="slide the tab sideways, mm")
ap.add_argument("--printers", default="X2D,A1mini", help="3MFs to write (A1mini skipped if > 4 filaments): X2D,A1mini,A1,P1S,P2S")
ap.add_argument("--nozzle02", default="auto", choices=["auto", "yes", "no"], help="0.2 nozzle copies: auto = only when thin lines are found")
ap.add_argument("--thin-limit", type=float, default=10.0, help="auto 0.2: a color with more than this %% of its area under a 0.42 mm line")
ap.add_argument("--blender", help="blender.exe (default: newest under Program Files\\Blender Foundation)")
ap.add_argument("--blend-only", action="store_true", help="while still designing: build + save the .blend (and STLs/previews), no 3MF")
ap.add_argument("--dry-run", action="store_true", help="layout + previews + STLs + thin-line report only, no 3MF / .blend")
ap.add_argument("--force", action="store_true", help="overwrite existing 3MFs / use a folder that has other files")
a = ap.parse_args()

def die(msg): sys.exit("ERROR: " + msg)
def lum(h): h = h.lstrip("#"); return sum(int(h[i:i + 2], 16) * w for i, w in zip((0, 2, 4), (0.3, 0.59, 0.11)))

# ======================= 1. SVG set -> color regions (svg px) =======================
lj = os.path.join(a.svgs, "layers.json")
if os.path.exists(lj):
    meta = json.load(open(lj)); NAME0 = meta["name"]
    LAY = [(l["color"], os.path.join(a.svgs, l["file"]), l.get("hex")) for l in meta["layers"]]
else:
    fs = [f for f in sorted(glob.glob(os.path.join(a.svgs, "*.svg")))
          if not re.search(r"preview|allcolors|_check", os.path.basename(f), re.I) and "_" in os.path.basename(f)]
    if not fs: die(f"no <Name>_<Color>.svg files in {a.svgs}")
    NAME0 = os.path.basename(fs[0]).rsplit("_", 1)[0]
    LAY = [(os.path.basename(f)[:-4].rsplit("_", 1)[1], f, None) for f in fs]
LAY = [(c, f, h or (re.search(r'fill="(#[0-9A-Fa-f]{6})"', open(f).read()) or [None, "#888888"])[1]) for c, f, h in LAY]
NAME = a.name or NAME0
COLORS = [c for c, _, _ in LAY]; HEX = {c: h.upper() for c, _, h in LAY}
OUTLINE = a.outline or next((c for c in ("Black", "White") if c in COLORS), None) or min(COLORS, key=lambda c: lum(HEX[c]))
if OUTLINE not in COLORS: die(f"--outline {OUTLINE} not in colors {COLORS}")
H = {c: RELIEF for c in COLORS}
for kv in filter(None, a.heights.split(",")):
    k, v = kv.split("="); H[k.strip()] = float(v)
print(f"set: {NAME}, colors {', '.join(f'{c} {HEX[c]}' for c in COLORS)}, outline/base {OUTLINE}")

# svg px -> mm from the file's own size (width="85.34mm" + viewBox)
head = open(LAY[0][1]).read(2000)
mw = re.search(r'width="([\d.]+)mm"', head); vb = re.search(r'viewBox="[\d.\-]+ [\d.\-]+ ([\d.]+) ([\d.]+)"', head)
MM_PX = float(mw.group(1)) / float(vb.group(1)) if mw and vb else None

OUT = a.out_dir or os.path.join(PROJECTS, "Keychain", NAME)
BASE = f"{NAME} Keychain"
if os.path.isdir(OUT) and not a.force:
    mine = {"STL", "Images", "Work"} | {f for f in os.listdir(OUT) if f.startswith(BASE)}
    other = [f for f in os.listdir(OUT) if f not in mine]
    if other: die(f"{OUT} already has other files {other[:5]}: pick --out-dir (next vN) or --force")
    if not (a.dry_run or a.blend_only) and any(f.endswith(".3mf") for f in os.listdir(OUT)): die(f"{OUT} already has 3MFs: next vN (or --force)")

def bez(p0, p1, p2, p3, n=8):
    t = np.linspace(0, 1, n + 1)[1:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3

def load_svg(path):  # M/C/L/Z paths, evenodd -> shapely   (same parser as holder / can opener)
    rings = []
    for d in re.findall(r'\sd="([^"]+)"', open(path).read()):
        toks = re.findall(r'[MCLZ]|-?[\d.]+(?:e-?\d+)?', d)
        i = 0; cur = None; ring = []
        while i < len(toks):
            c = toks[i]; i += 1
            if c == "M":
                if len(ring) > 2: rings.append(np.array(ring))
                cur = np.array([float(toks[i]), float(toks[i + 1])]); i += 2; ring = [cur]
            elif c == "C":
                while i < len(toks) and toks[i] not in "MCLZ":
                    p = [np.array([float(toks[i + 2 * k]), float(toks[i + 2 * k + 1])]) for k in range(3)]; i += 6
                    ring.extend(bez(cur, *p)); cur = p[2]
            elif c == "L":
                while i < len(toks) and toks[i] not in "MCLZ":
                    cur = np.array([float(toks[i]), float(toks[i + 1])]); i += 2; ring.append(cur)
            elif c == "Z":
                if len(ring) > 2: rings.append(np.array(ring))
                ring = []
        if len(ring) > 2: rings.append(np.array(ring))
    g = None
    for r in rings:
        p = make_valid(Polygon(r))
        g = p if g is None else g.symmetric_difference(p)
    if g is None: die(f"no paths in {path}")
    return g.buffer(0)

def polys(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and not p.is_empty]
def clean(g, r=None):
    r = a.clean_px if r is None else min(r, a.clean_px)
    if r > 0: g = g.buffer(-r).buffer(r)
    return unary_union([p for p in polys(g) if p.area > a.min_area_px])
def filled(g): return unary_union([Polygon(p.exterior) for p in polys(g)])

L = {c: load_svg(f) for c, f, _ in LAY}
for kv in filter(None, (a.merge or "").split(",")):
    src, dst = [t.strip() for t in kv.split("=")]
    if src not in L or dst not in L: die(f"--merge {kv}: colors are {list(L)}")
    L[dst] = L[dst].union(L.pop(src)); COLORS.remove(src); print(f"merge: {src} -> {dst}")
sil = unary_union(list(L.values())).buffer(2).buffer(-2)
if a.keep_main > 0:
    pieces = sorted(polys(sil.buffer(-a.keep_main)), key=lambda p: -p.area)
    if not pieces: die("--keep-main too big: nothing left")
    mask = pieces[0].buffer(a.keep_main + 2)
    print(f"keep-main {a.keep_main:g}px: kept the biggest of {len(pieces)} pieces, dropped {len(pieces) - 1}")
    L = {c: g.intersection(mask) for c, g in L.items()}
    sil = sil.intersection(mask); sil = max(polys(sil), key=lambda p: p.area)
STACK = a.stack if a.stack != "auto" else ("top" if os.path.exists(lj) else "outline")
art = {}
if STACK == "top":
    taken = None
    for c in reversed(COLORS):
        art[c] = clean(L[c] if taken is None else L[c].difference(taken)); taken = L[c] if taken is None else taken.union(L[c])
    art.pop(OUTLINE)
else:
    taken = L[OUTLINE]
    for c in COLORS:
        if c == OUTLINE: continue
        art[c] = clean(L[c].difference(taken)); taken = taken.union(art[c])
print(f"overlaps: {STACK} ({'upper layer wins' if STACK == 'top' else 'outline wins, then first listed'})")
gaps = filled(sil).difference(sil)
RING = Polygon()
if a.tab == "none":                                               # keep the art's own hanger hole open
    RING = unary_union([p for p in polys(gaps) if p.area > 0.02 * filled(sil).area / 100])
    if RING.is_empty: die("--tab none: the art has no enclosed see-through hole to hang it by")
    gaps = gaps.difference(RING)
if a.fill_holes and a.fill_holes != OUTLINE:
    if a.fill_holes not in art: die(f"--fill-holes {a.fill_holes} not in {COLORS}")
    art[a.fill_holes] = clean(art[a.fill_holes].union(gaps), 0.5)
    print(f"fill-holes: {gaps.area:.0f} px2 of enclosed gaps -> {a.fill_holes}")
art[OUTLINE] = clean(filled(sil).difference(unary_union(list(art.values()))).difference(RING), 0.5)
art = {c: g for c, g in art.items() if not g.is_empty}
for c in COLORS:
    if c not in art: print(f"WARNING: color {c} vanished in cleanup (try --clean-px 0.5 --min-area-px 10)")
X0, Y0, X1, Y1 = sil.bounds; CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2
wpx, hpx = X1 - X0, Y1 - Y0

# ======================= 2. size =======================
if a.width_mm: SCALE, how = a.width_mm / wpx, "--width-mm"
elif a.height_mm: SCALE, how = a.height_mm / hpx, "--height-mm"
elif MM_PX: SCALE, how = MM_PX, "SVG size"
else: die("SVG has no width=...mm + viewBox: pass --width-mm or --height-mm")
TF = [SCALE, 0, 0, -SCALE, -CX * SCALE, CY * SCALE]
AW, AH = wpx * SCALE, hpx * SCALE
print(f"art: {AW:.2f} x {AH:.2f} mm (scale {SCALE:.5f} mm/px, {how})")
core = filled(affine_transform(sil, TF)).buffer(a.border, 32)
if a.close > 0: core = core.buffer(a.close, 32).buffer(-a.close, 32)
core = max(polys(core), key=lambda p: p.area)
art_mm = {c: affine_transform(g, TF) for c, g in art.items()}

if a.tab == "none":
    ring_mm = affine_transform(RING, TF)
    body = max(polys(core.difference(ring_mm)), key=lambda p: p.area); TA = None
    hp = max(polys(ring_mm), key=lambda p: p.area)
    mic = shapely.maximum_inscribed_circle(hp, 0.01); hole_c = Point(mic.coords[0]); RING_D = 2 * mic.length
    if RING_D < 2 * HOLE_R: die(f"--tab none: art hole is only d {RING_D:.1f} mm (< {2 * HOLE_R:g}): make the art bigger or use the tab")
    art_mm = {c: g.difference(ring_mm) for c, g in art_mm.items()}
    if len(body.interiors) != len(polys(ring_mm)): print(f"WARNING: plate has {len(body.interiors)} holes (expected {len(polys(ring_mm))} = art hanger hole)")
else:
    # ======================= 3. keychain tab (real hole) =======================
    TA = a.tab_angle % 360
    P = rotate(core, 90 - TA, origin=(0, 0))
    ytop = max(q[1] for q in P.exterior.coords)                      # flat top edge -> tab in its middle, not at a corner
    xs_top = [q[0] for q in P.exterior.coords if q[1] >= ytop - 0.5]
    tx = (min(xs_top) + max(xs_top)) / 2 + a.tab_shift
    strip = P.intersection(box(tx - TAB_R, -1e4, tx + TAB_R, 1e4))
    if strip.is_empty: die("tab line misses the plate: use --tab-shift / --tab-angle")
    hy = strip.bounds[3] + HOLE_R + HOLE_GAP
    while not P.intersection(Point(tx, hy).buffer(HOLE_R + HOLE_GAP, 64)).is_empty: hy += 0.25
    tab = unary_union([Point(tx, hy).buffer(TAB_R, 64), box(tx - TAB_R, hy - TAB_R - 6, tx + TAB_R, hy)])
    tab = tab.intersection(box(-1e4, strip.bounds[1] + 2, 1e4, 1e4))
    P = unary_union([P, tab]).buffer(1.0, 32).buffer(-1.0, 32).difference(Point(tx, hy).buffer(HOLE_R, 64))
    body = max(polys(rotate(P, TA - 90, origin=(0, 0))), key=lambda p: p.area)
    hole_c = rotate(Point(tx, hy), TA - 90, origin=(0, 0))
    if len(body.interiors) != 1: print(f"WARNING: plate has {len(body.interiors)} holes (expected 1 = keychain hole)")
    for c, g in art_mm.items():
        if g.distance(hole_c) < HOLE_R + 0.5: die(f"art color {c} reaches the keychain hole: --tab-shift / --tab-angle")
bx0, by0, bx1, by1 = body.bounds
def sh(g): return translate(g, -bx0, -by0)
body = sh(body); art_mm = {c: sh(g) for c, g in art_mm.items()}; hole_c = sh(hole_c)
FW, FH = bx1 - bx0, by1 - by0
TT = a.plate + max(H[c] for c in art_mm)
print(f"keychain: {FW:.2f} x {FH:.2f} mm, plate {a.plate:g} + relief {max(H[c] for c in art_mm):g} = {TT:.1f} mm")
if a.tab == "none": print(f"keychain hole: art hanger hole, fits d {RING_D:.1f} mm at ({hole_c.x:.2f}, {hole_c.y:.2f}), no tab")
else: print(f"keychain hole: d {2 * HOLE_R:g} mm at ({hole_c.x:.2f}, {hole_c.y:.2f}), tab angle {TA:.0f} deg")

# ======================= 4. thin lines -> 0.2 nozzle? =======================
THIN = {}
for c, g in art_mm.items():
    r = LINE04 / 2; kept = g.buffer(-r, 16).buffer(r, 16)
    THIN[c] = 100.0 * max(0.0, g.area - kept.intersection(g).area) / g.area if g.area else 0.0
print("thin lines (% of area under a 0.42 mm line): " + ", ".join(f"{c} {v:.1f}%" for c, v in THIN.items()))
worst = max(THIN, key=THIN.get)
DO02 = a.nozzle02 == "yes" or (a.nozzle02 == "auto" and THIN[worst] > a.thin_limit)
if a.nozzle02 == "auto":
    print(f"0.2 nozzle: {'YES' if DO02 else 'no'} ({worst} {THIN[worst]:.1f}% {'>' if DO02 else '<='} {a.thin_limit:g}%)")
else: print(f"0.2 nozzle: {'YES' if DO02 else 'no'} (--nozzle02 {a.nozzle02})")

# ======================= 5. layout image =======================
from PIL import Image, ImageDraw, ImageChops
for d in ("STL", "Images", "Work"): os.makedirs(os.path.join(OUT, d), exist_ok=True)
def raster(g, tf, size):
    m = Image.new("L", size, 0)
    for p in polys(g):
        q = Image.new("L", size, 0); d = ImageDraw.Draw(q)
        d.polygon([tf(x, y) for x, y in p.exterior.coords], fill=255)
        for r in p.interiors: d.polygon([tf(x, y) for x, y in r.coords], fill=0)
        m = ImageChops.lighter(m, q)
    return m
S, pad = 10.0, 40
size = (int(FW * S + 2 * pad), int(FH * S + 2 * pad + 30))
tf = lambda x, y: (pad + x * S, size[1] - pad - y * S)
im = Image.new("RGB", size, (235, 235, 240)); dr = ImageDraw.Draw(im)
im.paste(HEX[OUTLINE], (0, 0), raster(body, tf, size))
for c in art_mm: im.paste(HEX[c], (0, 0), raster(art_mm[c], tf, size))
thin_all = unary_union([g.difference(g.buffer(-LINE04 / 2, 16).buffer(LINE04 / 2, 16)) for g in art_mm.values()])
im.paste((255, 0, 200), (0, 0), raster(thin_all, tf, size))
dr.text((10, 8), f"keychain {FW:.1f} x {FH:.1f} x {TT:.1f} mm, magenta = thinner than a 0.4 nozzle line (0.42 mm)", fill=(0, 0, 0))
im.save(os.path.join(OUT, "Images", "layout.png"))
print(f"layout image: {os.path.join(OUT, 'Images', 'layout.png')}")

# ======================= 6. Blender =======================
def tris(g, seg=1.0):
    g = shapely.segmentize(g.simplify(0.01), seg)
    return [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(g).geoms]
def hill_field(rf, cell=0.04, k=0.6, w=0.5):
    """'hill' profile for a region: inflate it like a soap film (Poisson: lap u = -1, u = 0 on the edge), height ~ (u/umax)^k.
    No ridge along the middle (distance-to-edge makes a sharp crest = 'mountain'); round cross-section, soft ends.
    rf = the colour pieces of one hill: hairline seams between them are closed first, so a colour seam stays at full
    height (no groove). Edge = soft bevel: height x sin(pi/2 * d/w) over the w mm next to the hill edge (d = exact
    distance, so the grid's stair-steps don't show as a saw-tooth)."""
    import scipy.sparse as _sp, scipy.sparse.linalg as _sl
    import shapely.vectorized as _sv
    from scipy.interpolate import RegularGridInterpolator
    rf = rf.buffer(0.2, 16).buffer(-0.2, 16)
    x0, y0, x1, y1 = rf.bounds
    xs = np.arange(x0 - 2 * cell, x1 + 3 * cell, cell); ys = np.arange(y0 - 2 * cell, y1 + 3 * cell, cell)
    GX, GY = np.meshgrid(xs, ys); ins = _sv.contains(rf, GX, GY)
    idx = -np.ones(ins.shape, int); idx[ins] = np.arange(ins.sum()); r, c = np.nonzero(ins); i0 = idx[r, c]
    rows, cols, vals = [i0], [i0], [np.full(len(i0), 4.0)]
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        j = idx[r + dr, c + dc]; m = j >= 0
        rows.append(i0[m]); cols.append(j[m]); vals.append(-np.ones(m.sum()))
    A = _sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(len(i0), len(i0)))
    U = np.zeros(ins.shape); U[ins] = _sl.spsolve(A, np.full(len(i0), cell * cell)); U /= U.max()
    f = RegularGridInterpolator((ys, xs), U, bounds_error=False, fill_value=0.0)
    edge = rf.boundary
    def fld(P):
        v = np.clip(f(np.c_[P[:, 1], P[:, 0]]), 0, 1) ** k
        d = shapely.distance(edge, shapely.points(P))
        return v * np.sin(np.clip(d / w, 0, 1) * np.pi / 2)            # 0 on the hill edge = exactly the base height
    fld.bevel = w
    return fld
def smooth_top(g, he, ht, step=0.15, ref=None, field=None):
    """one smooth curved top (no terraces): edges at he, rising to ht where the piece is thickest (R from the edge).
    Dense boundary + interior grid -> Delaunay (boundary edges are Gabriel edges, so kept), z = he + (ht-he)*sin(d/R*pi/2)."""
    from scipy.spatial import Delaunay
    import shapely.vectorized as _sv
    g = g.simplify(0.01); bd = shapely.segmentize(g, 0.1)
    rings = [bd.exterior] + list(bd.interiors)
    B = np.vstack([np.array(r.coords)[:-1] for r in rings])
    inset = 0.1
    bw = getattr(field, "bevel", 0)
    if bw:                       # hill: rings parallel to the edge across the bevel (even slope, no saw-tooth); first ring 0.08 in (> half a 0.1 edge) keeps edges Gabriel
        RR = [B]
        for dd in (0.08, 0.15, 0.23, 0.32, 0.42):
            if dd >= bw: break
            for p in polys(g.buffer(-dd, 16).simplify(0.005)):
                p = shapely.segmentize(p, 0.1)
                RR += [np.array(r.coords)[:-1] for r in [p.exterior] + list(p.interiors)]
        B = np.vstack(RR); inset = bw + 0.04
    x0, y0, x1, y1 = g.bounds
    gx, gy = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step)); G = np.c_[gx.ravel(), gy.ravel()]
    G = G[_sv.contains(g.buffer(-inset), G[:, 0], G[:, 1])] if len(G) else G
    P = np.vstack([B, G]) if len(G) else B
    D = Delaunay(P); C = P[D.simplices].mean(1)
    Q = P[D.simplices]; ar = np.abs((Q[:, 1, 0] - Q[:, 0, 0]) * (Q[:, 2, 1] - Q[:, 0, 1]) - (Q[:, 1, 1] - Q[:, 0, 1]) * (Q[:, 2, 0] - Q[:, 0, 0])) / 2
    keep = _sv.contains(g, C[:, 0], C[:, 1]) & (ar > 1e-6); S = D.simplices[keep]     # no flat slivers along straight edges
    if field is not None: z = he + (ht - he) * field(P)          # 'hill' region profile (see hill_field)
    else:
        rf = ref if ref is not None else g                          # ref = the whole region (a leg across pant/cuff/boot colours)
        R = max(shapely.maximum_inscribed_circle(rf, 0.01).length, 1e-6)
        edge = rf.boundary; d = np.array([edge.distance(Point(p)) for p in P])
        z = he + (ht - he) * np.sin(np.clip(d / R, 0, 1) * math.pi / 2)
    return [[list(P[i]) for i in t] for t in S], [[float(P[i][0]), float(P[i][1]), float(z[i])] for i in range(len(P))]
FIL = [OUTLINE] + [c for c in COLORS if c != OUTLINE and c in art_mm]
DOMES, EXTRAS = [], []
import math
for d in a.round:
    c, xy, *hh = d.split(":"); x, y = (float(t) for t in xy.split(","))
    if c not in art_mm: die(f"--round {d}: color {c} not in {list(art_mm)}")
    pc = [g for g in polys(art_mm[c]) if g.buffer(0.3).contains(Point(x, y))]
    if not pc: die(f"--round {d}: no {c} piece at {x},{y}")
    g = min(pc, key=lambda q: q.area); R = shapely.maximum_inscribed_circle(g, 0.01).length
    he = float(hh[0]) if hh else 1.0; ht = H[c]
    art_mm[c] = art_mm[c].difference(g.buffer(0.001))
    st_, zt_ = smooth_top(g, he, ht)
    EXTRAS.append({"color": c, "tris": st_, "geom": g, "h": he, "ztop": zt_})
    print(f"round: {c} piece at ({g.centroid.x:.2f}, {g.centroid.y:.2f}) width {2 * R:.2f} mm, edges {he:g} -> middle {ht:g}, smooth ({len(st_)} tris)")
ZONES, DISCS = [], []
for z in a.zone:
    zp, zh = z.rsplit(":", 1)
    if not os.path.exists(zp): die(f"--zone {z}: no file {zp}")
    ZONES.append((sh(affine_transform(shapely.from_wkt(json.load(open(zp))["wkt"]), TF)).buffer(0), float(zh)))
for d in a.dome:
    c, xy, *hh = d.split(":"); x, y = (float(t) for t in xy.split(","))
    if c not in art_mm: die(f"--dome {d}: color {c} not in {list(art_mm)}")
    pc = [g for g in polys(art_mm[c]) if g.buffer(0.3).contains(Point(x, y))]
    if not pc: die(f"--dome {d}: no {c} piece at {x},{y} (keychain mm, as Blender shows)")
    g = min(pc, key=lambda q: q.area); cx, cy = g.centroid.x, g.centroid.y
    r = max(Point(cx, cy).distance(Point(q)) for q in g.exterior.coords)      # cover the whole piece: no channel left
    disc = Point(cx, cy).buffer(r, 64)
    art_mm = {k: (v.difference(disc.buffer(0.3, 64)).union(disc) if k == c else v.difference(disc)) for k, v in art_mm.items()}   # gold etc. cut to the exact circle; same-colour neighbours kept 0.3 mm off so the gem stays its own piece
    bh = H.get(a.dome_base, max(H.values())); dh = float(hh[0]) if hh else min(r, 1.2); DISCS.append(disc)
    for zg, zh in ZONES:
        if zg.contains(Point(cx, cy)): bh = zh                     # dome in a flattened zone: sides to the zone height
    DOMES.append({"color": c, "x": cx, "y": cy, "r": r, "base": bh, "h": dh})
    print(f"dome: {c} gem at ({cx:.2f}, {cy:.2f}) d {2 * r:.2f} mm, sides to {bh:g} ({a.dome_base}), dome +{dh:.2f} -> top {bh + dh:.2f} mm above plate")
for pz in a.pillow:                          # --pillow: one smooth rounded top per region (gloves, belt, legs, boots)
    pp, ph = pz.rsplit(":", 1); ph = float(ph)
    if not os.path.exists(pp): die(f"--pillow {pz}: no file {pp}")
    pj = json.load(open(pp)); wk = pj.get("wkts") or [pj["wkt"]]; hill = pj.get("profile") == "hill"
    RG = []
    for w in wk:
        rg = sh(affine_transform(shapely.from_wkt(w), TF)).buffer(0)
        rg = rg.buffer(0.15, 16).buffer(-0.3, 16).buffer(0.15, 16).simplify(0.02)   # pixel mask -> smooth edge
        if DISCS:                                                                  # never cut into a dome at the region's edge (coat buttons near the belt);
            rgf = unary_union([Polygon(p.exterior) for p in polys(rg)])          # region with its holes filled (a button can sit in a hole of the mask)
            dout = [dsc for dsc in DISCS if not (rgf.contains(dsc.centroid) and rgf.buffer(0.05).intersection(dsc.exterior).length > 0.5 * dsc.exterior.length)]
            if dout: rg = rg.difference(unary_union(dout).buffer(0.35, 32))     # a dome inside the region (button on the coat) stays in it: the red between buttons rides the hill
        RG.append(max(polys(rg), key=lambda p: p.area))
    U = unary_union(RG)
    OTH = [unary_union([RG[k] for k in range(len(RG)) if k != i]) if len(RG) > 1 else Polygon() for i in range(len(RG))]
    CELL = [RG[i].buffer(1.0, 16).difference(OTH[i]) for i in range(len(RG))]                 # split line between regions
    if pj.get("cells"):                                             # exact straight split lines from the source (legs | legs, waist, ankles)
        CELL = [sh(affine_transform(shapely.from_wkt(w), TF)) for w in pj["cells"]]
    EXP = [RG[i].union(RG[i].buffer(0.4, 16).difference(OTH[i])) for i in range(len(RG))]     # cut line 0.4 mm outside a region
    for zg, zh in ZONES:                                            # ...but never past the zone edge (same smoothed line the zone cuts on)
        zs = zg.buffer(0.15, 16).buffer(-0.3, 16).buffer(0.15, 16).simplify(0.02)
        EXP = [e.intersection(zs) if r.intersection(zs).area > 0.5 * r.area else e for e, r in zip(EXP, RG)]
    PIECES = [[] for _ in RG]; nwhole = nsplit = ncut = 0
    def take(k, c, q):                                              # no pinched necks / hairline tails (self-touching = non-manifold slab)
        for qq in polys(q.buffer(-0.02, 8).buffer(0.02, 8)):
            if qq.area > 0.05: PIECES[k].append((c, qq))
    for c in list(art_mm):
        keep, made, moved = [], [], False
        for p in polys(art_mm[c]):
            if p.area < 1e-6 or not p.intersects(U) or (DISCS and p.intersection(unary_union(DISCS)).area > 0.5 * p.area): keep.append(p); continue   # dome gems stay domes
            fr = [p.intersection(r).area / p.area for r in RG]
            if sum(fr) >= 0.85:                  # art piece (nearly) all in the hills: move it WHOLE (its own smooth outline, no pixel cut)
                idx = sorted([k for k, x in enumerate(fr) if x > 0.15], key=lambda k: -fr[k]) or [int(np.argmax(fr))]
                moved = True
                if len(idx) == 1: take(idx[0], c, p); nwhole += 1; continue
                rem, parts = p, {}
                for k in idx: parts[k] = rem.intersection(CELL[k].buffer(-0.01, 8)); rem = rem.difference(CELL[k])   # spans 2 hills: split on the line
                made += polys(rem); nsplit += 1      # between them, 0.02 mm apart (same-colour walls must not touch: non-manifold)
                for k, q in parts.items():
                    take(k, c, q)
            elif p.intersection(U).buffer(-0.2).area > 0.3:   # big piece reaching into a hill: cut 0.4 mm outside the region edge
                rem = p; moved = True; ncut += 1
                for k, r in enumerate(RG):
                    if p.intersection(r).area < 0.3: continue
                    q = rem.intersection(EXP[k]); rem = rem.difference(EXP[k])
                    for qq in polys(q): (take(k, c, qq) if qq.area > 0.3 else made.append(qq))
                made += polys(rem)
            else: keep.append(p)
        if moved:
            made = [q for q in polys(unary_union(made).buffer(-0.03, 8).buffer(0.03, 8)) if q.area > 0.05] if made else []
            art_mm[c] = unary_union(keep + made)
    print(f"pillow {os.path.basename(pp)}: {len(RG)} region(s), art pieces moved whole {nwhole}, split between hills {nsplit}, cut {ncut}")
    for k in range(len(RG)):
        if not PIECES[k]: continue
        fp = unary_union([q for _, q in PIECES[k]])                 # the hill footprint = the art it got (edges = art edges)
        dk = [i for i, dsc in enumerate(DISCS) if hill and fp.buffer(0.05).intersection(dsc.exterior).length > 0.5 * dsc.exterior.length]
        if dk: fp = unary_union([fp] + [DISCS[i].buffer(0.01, 64) for i in dk])   # dome inside the hill (coat button): not an edge, no dip round it
        hf = hill_field(fp) if hill else None
        for i in dk:                                                # ...and the gem sits ON the hill: sides up to the hill height at its centre
            D = DOMES[i]; b0 = D["base"]; D["base"] = b0 + ph * float(hf(np.array([[D["x"], D["y"]]]))[0])
            print(f"pillow: dome at ({D['x']:.2f}, {D['y']:.2f}) sits on the hill: sides {b0:g} -> {D['base']:.2f}, top {D['base'] + D['h']:.2f}")
        for c, q in PIECES[k]:
            base = next((zh for zg, zh in ZONES if zg.contains(q.representative_point())), H[c])
            st_, zt_ = smooth_top(q, base, base + ph, ref=fp, field=hf)
            EXTRAS.append({"color": c, "tris": st_, "geom": q, "h": base, "ztop": zt_})
            print(f"pillow: {c} piece at ({q.centroid.x:.2f}, {q.centroid.y:.2f}) {q.area:.1f} mm2, edges {base:g} -> middle {base + ph:g}, smooth{' hill' if hill else ''} ({len(st_)} tris)")
for zg, zh in ZONES:                        # --zone: everything inside is one flat height (domes keep their own shape)
    zs = zg.buffer(0.15, 16).buffer(-0.3, 16).buffer(0.15, 16).simplify(0.02)   # pixel mask -> smooth edge
    DU = unary_union(DISCS) if DISCS else Polygon()
    for c in list(art_mm):
        if H[c] == zh: continue                                     # already that height
        keep, move, ncut = [], [], 0
        for p in polys(art_mm[c]):
            if p.intersection(DU).area > 0.01: keep.append(p); continue            # dome gems stay as built
            f = p.intersection(zg).area / p.area
            if f > 0.5: move.append(p)                               # whole piece: no stair-step edge
            elif f * p.area > 1.0:                                   # big piece crossing in (white field + hair): cut on the smooth edge
                ins, out = polys(p.intersection(zs)), polys(p.difference(zs))
                move += [q for q in ins if q.area >= 0.05] + [q for q in out if q.area < 0.05]
                keep += [q for q in out if q.area >= 0.05] + [q for q in ins if q.area < 0.05]; ncut += 1
            else: keep.append(p)
        art_mm[c] = unary_union(keep) if keep else Polygon()
        if not move: continue
        ins = unary_union(move)
        EXTRAS.append({"color": c, "tris": None, "geom": ins, "h": zh, "own": f"{c} zone"})   # own part (same filament): no shared walls inside one mesh
        print(f"zone: {c} {ins.area:.1f} mm2 -> {zh:g} mm ({len(move)} pieces, {ncut} cut)")
    art_mm = {c: g for c, g in art_mm.items() if not g.is_empty and g.area > 0.001}
SLOT = []                                   # one filament per distinct hex: layers of the same color (e.g. raised text) share it
for c in FIL:
    if HEX[c].upper() not in SLOT: SLOT.append(HEX[c].upper())
def fil_of(c): return SLOT.index(HEX[c].upper()) + 1
job = {"name": NAME, "base": BASE, "out": OUT, "plate_t": a.plate, "hex": HEX, "filaments": FIL,
       "body": tris(body, 2.0), "colors": {c: {"tris": tris(art_mm[c]), "h": H[c]} for c in FIL if c in art_mm},
       "domes": DOMES, "extras": [{"color": e["color"], "tris": e["tris"] if e.get("tris") else tris(e["geom"]), "h": e["h"], "own": e.get("own"), "ztop": e.get("ztop")} for e in EXTRAS], "hole": [hole_c.x, hole_c.y, RING_D / 2 if a.tab == "none" else HOLE_R], "save_blend": not a.dry_run}
jp = os.path.join(OUT, "Work", f"{NAME}_job.json"); json.dump(job, open(jp, "w"))
blender = a.blender or (sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe")) or [None])[-1]
if not blender: die("blender.exe not found (--blender)")
r = subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1",
                    "--python", os.path.join(HERE, "keychain_blender.py"), "--", jp], capture_output=True, text=True)
for ln in r.stdout.splitlines():
    if ln.startswith(("  ", "@@")) or "Error" in ln: print(ln)
if r.returncode: die("blender failed:\n" + r.stdout[-3000:] + r.stderr[-3000:])
mesh = json.load(open(os.path.join(OUT, "Work", f"{NAME}_mesh.json")))
bad = [p["name"] for p in mesh["parts"] if p["nonmanifold"]]
if bad: die(f"non-manifold parts after Blender: {bad}")
if any(ln.startswith("@@ probe") and ln.endswith("FAIL") for ln in r.stdout.splitlines()): die("a probe FAILED (see above)")
if a.dry_run:
    print(f"dry run done: look at {os.path.join(OUT, 'Images')} (layout.png, preview_*.png). No 3MF written.")
    sys.exit(0)
if a.blend_only:
    print(f"blend only: {os.path.join(OUT, BASE + '.blend') if 'BASE' in globals() else OUT} saved. No 3MF written (run without --blend-only when the design is final).")
    sys.exit(0)

# ======================= 7. seed 3MF: one object, 1 part per color, one plate =======================
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
parts = mesh["parts"]; U = lambda: str(uuid.uuid4()); OID = len(parts) + 1
sub = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
       f' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n']
for i, p in enumerate(parts, 1):
    sub.append(f'  <object id="{i}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n')
    sub.append("".join(f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>\n' for x, y, z in p["vertices"]))
    sub.append("    </vertices>\n    <triangles>\n")
    sub.append("".join(f'     <triangle v1="{u}" v2="{v}" v3="{w}"/>\n' for u, v, w in p["triangles"]))
    sub.append("    </triangles>\n   </mesh>\n  </object>\n")
sub.append(" </resources>\n</model>\n")
comps = "".join(f'    <component p:path="/3D/Objects/object_1.model" objectid="{i}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
                for i in range(1, len(parts) + 1))
res = f'  <object id="{OID}" p:UUID="{U()}" type="model">\n   <components>\n{comps}   </components>\n  </object>\n'
items = f'  <item objectid="{OID}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 20 20 0" printable="1"/>\n'
pxml = "".join(
    f'    <part id="{n}" subtype="normal_part">\n      <metadata key="name" value="{p["name"]}"/>\n'
    f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
    f'      <metadata key="extruder" value="{fil_of(p["color"])}"/>\n'
    f'      <mesh_stat face_count="{len(p["triangles"])}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n'
    for n, p in enumerate(parts, 1))
mcfg = (f'  <object id="{OID}">\n    <metadata key="name" value="{BASE}"/>\n    <metadata key="extruder" value="1"/>\n'
        f'    <metadata face_count="{sum(len(p["triangles"]) for p in parts)}"/>\n{pxml}  </object>\n')
main = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
        f' <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        f' <metadata name="Title">{BASE}</metadata>\n <resources>\n{res} </resources>\n <build p:UUID="{U()}">\n{items} </build>\n</model>\n')
ms = (f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n{mcfg}  <plate>\n    <metadata key="plater_id" value="1"/>\n'
      f'    <metadata key="plater_name" value="{NAME} Keychain"/>\n    <metadata key="locked" value="false"/>\n'
      f'    <metadata key="filament_map_mode" value="Auto For Flush"/>\n    <model_instance>\n'
      f'      <metadata key="object_id" value="{OID}"/>\n      <metadata key="instance_id" value="0"/>\n'
      f'      <metadata key="identify_id" value="{100 + OID}"/>\n    </model_instance>\n  </plate>\n</config>\n')
nf = len(SLOT)
seed_cfg = {"printer_settings_id": "seed", "nozzle_diameter": ["0.4"], "printable_area": ["0x0", "256x0", "256x256", "0x256"],
            "filament_colour": list(SLOT), "filament_settings_id": ["Bambu PLA Basic"] * nf,
            # convert_printer copies these from the source; missing = template's 2-slot defaults leak -> check_3mf FAIL
            "filament_colour_type": ["1"] * nf, "filament_multi_colour": list(SLOT),
            "filament_type": ["PLA"] * nf, "different_settings_to_system": [""] * (nf + 2)}
files = {
    "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        ' <Default Extension="png" ContentType="image/png"/>\n</Types>\n',
    "_rels/.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n',
    "3D/_rels/3dmodel.model.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        ' <Relationship Target="/3D/Objects/object_1.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n',
    "3D/3dmodel.model": main, "3D/Objects/object_1.model": "".join(sub),
    "Metadata/model_settings.config": ms, "Metadata/project_settings.config": json.dumps(seed_cfg, indent=4),
}
WORK = os.path.join(OUT, "Work")
seed = os.path.join(WORK, f"{BASE}_seed.3mf")
with zipfile.ZipFile(seed, "w", zipfile.ZIP_DEFLATED) as z:
    for k, v in files.items(): z.writestr(k, v)

# ======================= 8. optimize: printer/nozzle + ironing, validate, write =======================
def run(cmd, what):
    r = subprocess.run([sys.executable, "-I"] + cmd, capture_output=True, text=True)
    if r.returncode: die(f"{what} failed:\n{r.stdout[-1500:]}{r.stderr[-1500:]}")
    return r.stdout
def obj_meta(path):
    ms_ = zipfile.ZipFile(path).read("Metadata/model_settings.config").decode("utf-8")
    return {o: dict(re.findall(r'<metadata key="([^"]+)" value="([^"]*)"/>', re.split(r"<part ", b, 1)[0]))
            for o, b in re.findall(r'<object id="(\d+)">(.*?)</object>', ms_, re.S)}
targets = []
for p in [x.strip() for x in a.printers.split(",") if x.strip()]:
    if p not in PRINTERS: die(f"--printers {p}: pick from {list(PRINTERS)}")
    if p == "A1mini" and nf > 4: print(f"A1MINI SKIP {nf} filaments > 4 (AMS lite)"); continue
    for noz in ["0.4"] + (["0.2"] if DO02 else []):
        if not os.path.exists(os.path.join(OPT, "templates", f"{p}_{noz}.json")): print(f"SKIP {p} {noz}: no template"); continue
        targets.append((p, noz, os.path.join(OUT, f"{BASE} {PRINTERS[p]}{' 0.2 nozzle' if noz == '0.2' else ''}.3mf")))
for _, _, f in targets:
    if os.path.exists(f) and not a.force: die(f"{f} exists; never overwrite (next vN or --force)")
for p, noz, final in targets:
    tag = f"{p}_{noz}"; conv = os.path.join(WORK, f"{BASE}_{tag}_conv.3mf"); st = os.path.join(WORK, f"{BASE}_{tag}_staged.3mf")
    for f in (conv, st):
        if os.path.exists(f): os.remove(f)
    out = run([CONVERT, seed, conv, "--printer", p, "--nozzle", noz], f"convert_printer {tag}")
    for ln in out.splitlines():
        if ln.startswith(("WARN", "FAIL")): print("  " + ln)
    oid = next((o for o, m in obj_meta(conv).items() if m.get("name") == BASE), None)
    if oid is None: die(f"object '{BASE}' not found in {conv}")
    plan = {"source": conv, "use": "keychain/plaque", "global": {},
            "objects": {oid: {"name": BASE, "set": IRON, "why": {"ironing_type": "keychain prints face up: iron the tops"}, "flags": []}}}
    pp = os.path.join(WORK, f"{BASE}_{tag}_plan.json"); json.dump(plan, open(pp, "w"), indent=1)
    run([APPLY, pp, st], f"apply_3mf {tag}")
    miss = [k for k, v in IRON.items() if obj_meta(st).get(oid, {}).get(k) != v]
    if miss: die(f"settings missing in {st}: {miss}")
    v = subprocess.run([sys.executable, "-I", VALIDATE, st], capture_output=True, text=True)
    vl = [ln for ln in v.stdout.splitlines() if ln.startswith("3MF validation")]
    print(f"{os.path.basename(final)}: IRONING OK, {vl[-1] if vl else 'validation ?'}")
    if v.returncode: die(f"{st} did not pass validation; destination untouched:\n{v.stdout[-1500:]}")
    g = subprocess.run([sys.executable, "-I", CHECK, st], capture_output=True, text=True)
    gl = [ln for ln in (g.stdout + g.stderr).splitlines() if ln.startswith(("RESULT", "FAIL"))]
    print(f"{os.path.basename(final)}: check_3mf {gl[-1] if gl else '?'}")
    if not gl or not gl[-1].startswith("RESULT: PASS"): die(f"check_3mf failed on {st}; destination untouched:\n" + "\n".join(gl))
    os.replace(st, final); os.remove(conv); print(f"WROTE {final}")
print("filaments: " + ", ".join(f"{i + 1}={'+'.join(c for c in FIL if HEX[c].upper() == h)} {h}" for i, h in enumerate(SLOT)))
json.dump({"name": NAME, "svgs": os.path.abspath(a.svgs), "art_mm": [AW, AH], "keychain_mm": [FW, FH, TT], "tab_angle": TA,
           "thin_pct": THIN, "nozzle02": DO02, "filaments": FIL, "outputs": [t[2] for t in targets], "args": sys.argv[1:]},
          open(os.path.join(WORK, "build.json"), "w"), indent=1)
