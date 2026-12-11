"""Turn a multi-color SVG set into a 2-piece PocketBac sanitizer holder (Bambu 3MF: Face object + Casing object).

Input : a folder of <Name>_<Color>.svg files (layers.json optional), e.g.
        G:\\gimp-mcp\\Projects\\SVG\\SVGs Drafts\\Grinch_v1
Output: G:\\Blender\\blender-mcp\\Projects\\SanitizerHolder\\<Name>\\  (see Project.md in this folder)

Two pieces, glued, aligned by Ø1.75 filament pins in Ø2.4 blind holes (Cat-in-Hat couch convention):
  FACE   = art silhouette (holes filled, notches closed) + border, BASE_T thick in the outline color, colors raised
           on top (outline 1.5, others 1.0 -> 5.8 total = Minnie example). Prints face UP, flat back on the bed,
           no supports. Keychain tab with a REAL 4 mm hole (no negative part). Pin holes in the back, 45 deg cone tip.
  CASING = casing_template.stl UNCHANGED (from the Minnie PocketBac holder; thumb hole already a real hole) + pin
           holes in its top plate. Prints top plate DOWN (glue face on the bed).
Each color is its own PART of the Face object, with its own filament.

Run: python -I sanitizer_holder.py <svg_dir> [options]      (dry run first: --dry-run)
"""
import argparse, glob, json, math, os, re, struct, subprocess, sys, uuid, zipfile
import numpy as np
import shapely
from shapely import make_valid
from shapely.affinity import affine_transform, rotate, translate
from shapely.geometry import MultiLineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECTS = r"G:\Blender\blender-mcp\Projects"
CONVERT = os.path.join(PROJECTS, "Workflows", "3MF_Print_Optimize", "convert_printer.py")
VALIDATE = os.path.join(PROJECTS, "Workflows", "SVG Can Opener", "validate_3mf.py")
TEMPLATE = os.path.join(HERE, "casing_template.stl")
TINFO = json.load(open(os.path.join(HERE, "casing_template.json")))
TOP_Z = TINFO["top_z"]                     # casing top plate (glue side) z, casing local frame; open end = -Y

# ---- sizes (mm) ----
BASE_T = 4.3          # face plate thickness (Minnie face: plate 4.3 + relief to 5.84). Same depth = does not snap
BORDER = 0.0          # face edge outside the art (0 = none, user rule 2026-12-03: ask)
BASE_MARGIN = 1.5     # --base block margin round the casing
CLOSE = 3.0           # close notches in the outline (fur, spikes) so the casing hides better
PIN_HOLE = 2.4        # Ø hole for Ø1.75 filament (Cat-in-Hat: Ø2.4 = good glue fit)
PIN_FACE_D = 2.4      # straight depth into the face back (+ cone 1.2 -> 3.6, leaves 0.7 under the 4.3 plate top)
PIN_CASE_D = 3.0      # straight depth into the casing top plate (+ cone -> 4.2; plate is 5.2 deep at the pin spots)
PIN_XY = [(-17.0, -12.0), (17.0, -12.0), (-17.0, 12.0), (17.0, 12.0)]   # casing local; plate 5.2 deep at x=+-17 (only 4.0 at 15, 1.6 in the middle)
HOLE_R, TAB_R, HOLE_GAP = 2.0, 4.0, 1.0    # keychain: 4 mm hole in an r4 tab (same as can opener)
MOUTH = 3.0           # band at the casing open end: casing showing there = the mouth at the face edge (expected)

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("svgs", help="folder with <Name>_<Color>.svg (layers.json optional)")
ap.add_argument("--name", help="output name (default: layers.json name or the SVG file prefix)")
ap.add_argument("--out-dir", help=r"output folder (default: G:\Blender\blender-mcp\Projects\SanitizerHolder\<Name>)")
ap.add_argument("--keep-main", type=float, default=0, help="svg px: erode by this, keep the BIGGEST piece only, grow back (drops hands/text touching the main art). 0 = off")
ap.add_argument("--width-mm", type=float, help="art width (default: smallest width where the casing hides, see --max-visible)")
ap.add_argument("--max-visible", type=float, default=10.0, help="auto size: casing area allowed to show from the front outside the mouth band, mm^2")
ap.add_argument("--cap", default="down", help="bottle cap side: down | up | left | right | <deg> (0 right, 90 up, 180 left, 270 down)")
ap.add_argument("--cap-inset", type=float, default=0.0, help="move the casing open end this far inside the face edge, mm")
ap.add_argument("--casing-shift", type=float, default=0.0, help="slide the casing sideways (across the cap direction), mm, from the best spot")
ap.add_argument("--base", action="store_true", help="grow the face plate into a flat base that covers the casing (cap edge flat, nothing shows)")
ap.add_argument("--base-width", type=float, default=0.0, help="base block width, mm (default 0 = casing width + border; wider = flat bottom under more of the art)")
ap.add_argument("--base-round", type=float, default=3.0, help="base corner radius, mm")
ap.add_argument("--grip", type=float, default=0.0, help="grip ribs inside the casing side walls (cap down: bottle won't slide out), how far they stick in, mm. 0 = off (default), try 0.5, max 0.8")
ap.add_argument("--scoop", type=float, default=2.0, help="finger scoops: rounded groove on the inner top edge of each casing arm at the open end (spread arms, push bottle out), mm into the arm. Default 2.0, 0 = off, max 2.5")
ap.add_argument("--tab-angle", type=float, help="keychain tab direction, deg (default 90 = top; 135 if cap is up)")
ap.add_argument("--tab-shift", type=float, default=0.0, help="slide the tab sideways, mm (default: at the face's extreme point)")
ap.add_argument("--outline", help="outline/base color: face plate color, wins overlaps (default: Black, else White, else darkest)")
ap.add_argument("--casing-color", help="casing filament: a color name from the set or #RRGGBB (default: outline color)")
ap.add_argument("--heights", default="", help='relief per color above the plate, e.g. "Black=1.5,Red=1.0" (default outline 1.5, others 1.0)')
ap.add_argument("--ropes", help='textured cords: "x0,y0,x1,y1,n" svg px box split into n vertical cords; each cord gets a rounded top + knit V texture')
ap.add_argument("--rope-colors", help="colors inside --ropes that become cords (default: all but the darkest)")
ap.add_argument("--rope-h", default="0.6,0.7,0.3,1.4", help="cord base wall, dome, texture depth, texture pitch, mm")
ap.add_argument("--merge", help='fold one color into another, e.g. "Blue=Navy" (two near-identical shades -> one filament). Comma list ok')
ap.add_argument("--stack", default="auto", choices=["auto", "top", "outline"], help="who wins overlaps: top = later layer in layers.json (painter order), outline = outline then first listed. auto = top if layers.json else outline")
ap.add_argument("--fill-holes", help="color for gaps enclosed by the art (e.g. a heart's middle the SVG left empty). Default: outline color")
ap.add_argument("--border", type=float, default=BORDER)
ap.add_argument("--close", type=float, default=CLOSE, help="mm: fill notches in the face outline")
ap.add_argument("--clean-px", type=float, default=1.5, help="cleanup opening radius, svg px (smaller keeps finer detail)")
ap.add_argument("--min-area-px", type=float, default=200, help="drop color pieces smaller than this, svg px^2")
ap.add_argument("--printer", default="X2D", help="Bambu template printer: X2D | A1mini | A1 | P1S | P2S")
ap.add_argument("--nozzle", default="0.4")
ap.add_argument("--blender", help="blender.exe (default: newest under Program Files\\Blender Foundation)")
ap.add_argument("--dry-run", action="store_true", help="layout + previews + STLs only, no 3MF / .blend")
ap.add_argument("--biscuit-len", type=float, default=10.0, help="biscuits: longest biscuit, mm (user 2026-12-03: alignment only, 26 was far too long). Each one shrinks (to 6) and slides along the casing until it fits the face")
ap.add_argument("--joint", default="biscuits", choices=["biscuits", "pins"],
                help="biscuits (default, user 2026-12-02): 2 peaked slots + a Biscuits part on the casing plate; pins: 4 filament pin holes")
ap.add_argument("--force", action="store_true", help="overwrite an existing 3MF / use a folder that has other files")
a = ap.parse_args()

def die(msg): sys.exit("ERROR: " + msg)
if not 0 <= a.scoop <= 2.5: die("--scoop must be 0..2.5 mm (arm top is ~5 mm wide)")
if not 0 <= a.grip <= 0.8: die("--grip must be 0..0.8 mm (rib would break through the casing wall)")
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
H = {c: (1.5 if c == OUTLINE else 1.0) for c in COLORS}
for kv in filter(None, a.heights.split(",")):
    k, v = kv.split("="); H[k.strip()] = float(v)
print(f"set: {NAME}, colors {', '.join(f'{c} {HEX[c]}' for c in COLORS)}, outline/base {OUTLINE}")

OUT = a.out_dir or os.path.join(PROJECTS, "SanitizerHolder", NAME)
BASE = f"{NAME} Sanitizer Holder"
OUT3MF = os.path.join(OUT, f"{BASE}.3mf")
if os.path.isdir(OUT) and not a.force:
    mine = {"STL", "Images", "Work"} | {f for f in os.listdir(OUT) if f.startswith(BASE)}
    other = [f for f in os.listdir(OUT) if f not in mine]
    if other: die(f"{OUT} already has other files {other[:5]}: pick --out-dir or --force")
if os.path.exists(OUT3MF) and not a.force and not a.dry_run: die(f"{OUT3MF} exists (--force to overwrite)")

def bez(p0, p1, p2, p3, n=8):
    t = np.linspace(0, 1, n + 1)[1:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3

def load_svg(path):  # M/C/L/Z paths, evenodd -> shapely   (same parser as SVG Can Opener)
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
for kv in filter(None, (a.merge or "").split(",")):     # e.g. Blue=Navy: Blue's shapes become Navy (one filament less)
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
if STACK == "top":      # painter's order (layers.json order = bottom..top, like the preview SVG): upper layer wins
    taken = None
    for c in reversed(COLORS):
        art[c] = clean(L[c] if taken is None else L[c].difference(taken)); taken = L[c] if taken is None else taken.union(L[c])
    art.pop(OUTLINE)
else:                   # outline wins, then first listed wins
    taken = L[OUTLINE]
    for c in COLORS:
        if c == OUTLINE: continue
        art[c] = clean(L[c].difference(taken)); taken = taken.union(art[c])
print(f"overlaps: {STACK} ({'upper layer wins' if STACK == 'top' else 'outline wins, then first listed'})")
gaps = filled(sil).difference(sil)
if a.fill_holes and a.fill_holes != OUTLINE:
    if a.fill_holes not in art: die(f"--fill-holes {a.fill_holes} not in {COLORS}")
    art[a.fill_holes] = clean(art[a.fill_holes].union(gaps), 0.5); taken = taken.union(gaps)
    print(f"fill-holes: {gaps.area:.0f} px2 of enclosed gaps -> {a.fill_holes}")
art[OUTLINE] = clean(filled(sil).difference(unary_union(list(art.values()))), 0.5)
art = {c: g for c, g in art.items() if not g.is_empty}
ROPES_PX = []      # (color, piece, column center x, half width) in svg px
if a.ropes:
    rx0, ry0, rx1, ry1, rn = [float(v) for v in a.ropes.split(",")]; rn = int(rn)
    rbox = box(rx0, ry0, rx1, ry1); cw = (rx1 - rx0) / rn
    rcols = a.rope_colors.split(",") if a.rope_colors else [c for c in art if c != min(art, key=lambda c: lum(HEX[c]))]
    for c in rcols:
        if c not in art: die(f"--rope-colors {c} not in {list(art)}")
        for i in range(rn):
            col = box(rx0 + i * cw, ry0, rx0 + (i + 1) * cw, ry1)
            for pc in polys(art[c].intersection(col)):
                if pc.area > a.min_area_px: ROPES_PX.append((c, pc, rx0 + (i + 0.5) * cw, cw / 2))
        art[c] = clean(art[c].difference(rbox), 0.5)
    art = {c: g for c, g in art.items() if not g.is_empty}
    print(f"ropes: {rn} cords in box {rx0:g},{ry0:g}..{rx1:g},{ry1:g} px, {len(ROPES_PX)} pieces, colors {rcols}")
for c in COLORS:
    if c not in art: print(f"WARNING: color {c} vanished in cleanup (try --clean-px 0.5 --min-area-px 10)")
X0, Y0, X1, Y1 = sil.bounds; CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2
wpx, hpx = X1 - X0, Y1 - Y0

# ======================= 2. casing footprint (template, local mm) =======================
def stl_tris(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[80:84])[0]
    return np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].reshape(n, 3, 3).astype(float)
def zslice(T, h):
    segs = []
    d = T[:, :, 2] - h
    for tri, dd in zip(T, d):
        pts = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if (dd[i] < 0) != (dd[j] < 0):
                s = dd[i] / (dd[i] - dd[j]); pts.append(tuple(np.round((tri[i] + s * (tri[j] - tri[i]))[:2], 4)))
        if len(pts) == 2: segs.append(pts)
    g = None
    for p in sorted(polygonize(unary_union(MultiLineString(segs))), key=lambda p: -p.area):
        g = p if g is None else g.symmetric_difference(p)
    return g
FP = filled(zslice(stl_tris(TEMPLATE), TOP_Z - 2.4))      # widest outline (just under the top fillet)
FP = max(polys(FP), key=lambda p: p.area)
FPX0, FPY0, FPX1, FPY1 = FP.bounds; CW = FPX1 - FPX0
print(f"casing template: {FPX1 - FPX0:.1f} x {FPY1 - FPY0:.1f} x {TINFO['bbox_max'][2] - TINFO['bbox_min'][2]:.1f} mm, open end -Y")

# ======================= 3. size + casing placement =======================
CAPS = {"down": 270, "up": 90, "left": 180, "right": 0}
CA = (float(CAPS[a.cap]) if a.cap in CAPS else float(a.cap)) % 360
def rot_to_down(g, ang): return rotate(g, 270 - ang, origin=(0, 0))
def rot_back(g, ang): return rotate(g, ang - 270, origin=(0, 0))

def face_body(s):
    TF = [s, 0, 0, -s, -CX * s, CY * s]
    core = filled(affine_transform(sil, TF)).buffer(a.border, 32)
    if a.close > 0: core = core.buffer(a.close, 32).buffer(-a.close, 32)
    core = max(polys(core), key=lambda p: p.area)
    if a.base: core = add_base(core)
    return core, TF

def add_base(core):
    """flat base: casing-wide block (+border) from the cap edge up past the casing end, centered on the art (+--casing-shift)."""
    Q = rot_to_down(core, CA); qx0, qy0, qx1, _ = Q.bounds; mid = (qx0 + qx1) / 2 + a.casing_shift
    hw, r = max(CW / 2 + BASE_MARGIN, a.base_width / 2), a.base_round
    blk = box(mid - hw, qy0, mid + hw, qy0 + a.cap_inset + (FPY1 - FPY0) + BASE_MARGIN)
    if r > 0: blk = blk.buffer(-r, 32).buffer(r, 32)
    blk = blk.union(box(mid - hw + r, qy0, mid + hw - r, qy0 + r))          # keep the cap edge flat to the corners
    g = filled(unary_union([Q, blk]))
    if a.close > 0: g = g.buffer(a.close, 32).buffer(-a.close, 32)
    return rot_back(max(polys(g), key=lambda p: p.area), CA)

def place(core):
    """best casing spot: open end on the face edge at the cap side (cap pokes out), rest hidden behind the face.
    Returns (visible mm2, cx, y0) in the cap-down frame."""
    Q = rot_to_down(core, CA); qx0, _, qx1, _ = Q.bounds; mid = (qx0 + qx1) / 2
    best = None
    for cx in np.arange(qx0 + CW / 2, qx1 - CW / 2 + 1e-6, 0.5):
        strip = Q.intersection(box(cx - CW / 2, -1e4, cx + CW / 2, 1e4))
        if strip.is_empty: continue
        y0 = strip.bounds[1] + a.cap_inset
        fp = translate(FP, cx - (FPX0 + FPX1) / 2, y0 - FPY0)
        vis_g = fp.difference(Q); vis = vis_g.area
        side = vis_g.difference(box(-1e4, -1e4, 1e4, y0 - a.cap_inset + MOUTH)).area   # minus the mouth band
        cost = vis + 0.05 * abs(cx - mid)
        if best is None or cost < best[0]: best = (cost, vis, side, float(cx), float(y0))
    return best

if a.width_mm: SCALE = a.width_mm / wpx
else:
    SCALE = None
    for w in np.arange(55, 131, 1.0):
        b = place(face_body(w / wpx)[0])
        if b and b[2] <= a.max_visible: SCALE = w / wpx; break
    if SCALE is None: die("casing never hides up to 130 mm art width: try --cap / --max-visible / --width-mm")
core, TF = face_body(SCALE)
cost, VIS, SIDE, PCX, PY0 = place(core)
if a.casing_shift and not a.base:      # with --base the shift already moved the base + casing
    Q = rot_to_down(core, CA); PCX += a.casing_shift
    strip = Q.intersection(box(PCX - CW / 2, -1e4, PCX + CW / 2, 1e4)); PY0 = strip.bounds[1] + a.cap_inset
    vg = translate(FP, PCX - (FPX0 + FPX1) / 2, PY0 - FPY0).difference(Q); VIS = vg.area
    SIDE = vg.difference(box(-1e4, -1e4, 1e4, PY0 - a.cap_inset + MOUTH)).area
AW, AH = wpx * SCALE, hpx * SCALE
print(f"art: {AW:.2f} x {AH:.2f} mm (scale {SCALE:.5f} mm/px){'' if a.width_mm else f' auto: smallest width with casing showing <= {a.max_visible:g} mm2'}")
print(f"casing: cap {a.cap} ({CA:.0f} deg), shows {VIS:.1f} mm2 from the front: {VIS - SIDE:.1f} at the mouth (chin edge), {SIDE:.1f} elsewhere")
if SIDE > 40: print("WARNING: a lot of casing shows from the front: bigger --width-mm, or --cap-inset / --casing-shift. ASK the user")
art_mm = {c: affine_transform(g, TF) for c, g in art.items()}
ropes_mm = [(c, affine_transform(pc, TF), cx * SCALE - CX * SCALE, hw * SCALE) for c, pc, cx, hw in ROPES_PX]

# casing local -> face frame: rotate(CA-270) about 0 after translating by (tx, ty) in the cap-down frame
TX, TY = PCX - (FPX0 + FPX1) / 2, PY0 - FPY0
PHI = math.radians(CA - 270)
def cas2face(x, y):
    x, y = x + TX, y + TY; c, s = math.cos(PHI), math.sin(PHI); return (c * x - s * y, s * x + c * y)
fp_face = rot_back(translate(FP, TX, TY), CA)

# ======================= 4. keychain tab (real hole) =======================
TA = a.tab_angle % 360 if a.tab_angle is not None else (135.0 if abs(((CA - 90) + 180) % 360 - 180) < 45 else 90.0)
P = rotate(core, 90 - TA, origin=(0, 0))
top = max(P.exterior.coords, key=lambda q: q[1]); tx = top[0] + a.tab_shift
strip = P.intersection(box(tx - TAB_R, -1e4, tx + TAB_R, 1e4))
if strip.is_empty: die("tab line misses the face: use --tab-shift / --tab-angle")
hy = strip.bounds[3] + HOLE_R + HOLE_GAP
while not P.intersection(Point(tx, hy).buffer(HOLE_R + HOLE_GAP, 64)).is_empty: hy += 0.25
tab = unary_union([Point(tx, hy).buffer(TAB_R, 64), box(tx - TAB_R, hy - TAB_R - 6, tx + TAB_R, hy)])
tab = tab.intersection(box(-1e4, strip.bounds[1] + 2, 1e4, 1e4))
P = unary_union([P, tab]).buffer(1.0, 32).buffer(-1.0, 32).difference(Point(tx, hy).buffer(HOLE_R, 64))
body = max(polys(rotate(P, TA - 90, origin=(0, 0))), key=lambda p: p.area)
hole_c = rotate(Point(tx, hy), TA - 90, origin=(0, 0))
if len(body.interiors) != 1: print(f"WARNING: face has {len(body.interiors)} holes (expected 1 = keychain hole)")
for c, g in art_mm.items():
    if g.distance(hole_c) < HOLE_R + 0.5: die(f"art color {c} reaches the keychain hole: --tab-shift / --tab-angle")
if fp_face.distance(hole_c) < HOLE_R + 1.0: die("keychain hole sits over the casing: --tab-angle / --tab-shift")

# ======================= 5. pins =======================
pins = []
BISC = []                                   # biscuit lengths (one per slot); pins = slot ends, Blender cuts them, bisc.py turns pairs into slots
if a.joint == "biscuits":
    inner = body.buffer(-1.0)
    for sx in (-17.0, 17.0):                # casing plate is only thick (5.2) at x +-17
        best, L = None, a.biscuit_len
        while best is None and L >= 6.0 - 1e-9:
            half = (L + 1.2) / 2            # slot L+0.4 + 0.4 chamfer mouth each end
            lim = 13.6 - half               # stay on the casing span the old 26 mm slots used
            for yc in (sorted(np.arange(-lim, lim + 1e-9, 0.25), key=abs) if lim >= 0 else []):
                q = Polygon([cas2face(sx + dx, yc + dy) for dx, dy in ((-1.6, -half), (1.6, -half), (1.6, half), (-1.6, half))])
                if inner.contains(q): best = (L, float(yc)); break
            L -= 0.5
        if best is None: print(f"WARNING: no room for a biscuit at casing x {sx:+.0f}: dropped"); continue
        L, yc = best; BISC.append(L)
        for py in (yc - (L - 2) / 2, yc + (L - 2) / 2):
            fx, fy = cas2face(sx, py); pins.append({"local": [sx, py], "face": [fx, fy]})
        print(f"biscuit slot at casing x {sx:+.0f}: {L:g} mm biscuit, centre y {yc:+.2f}")
    if not BISC: die("no biscuit fits on the face: bigger --width-mm / --cap-inset, or --joint pins")
else:
    for px, py in PIN_XY:
        fx, fy = cas2face(px, py)
        if body.buffer(-(PIN_HOLE / 2 + 1.0)).contains(Point(fx, fy)): pins.append({"local": [px, py], "face": [fx, fy]})
        else: print(f"WARNING: pin at casing ({px:+.0f},{py:+.0f}) is off the face edge: dropped")
if len(pins) < 2: die("fewer than 2 pins land on the face: bigger --width-mm or --cap-inset")
print(f"pins: {len(pins)} x Ø{PIN_HOLE} holes (face {PIN_FACE_D}+cone, casing {PIN_CASE_D}+cone) -> cut Ø1.75 filament "
      f"{PIN_FACE_D + PIN_CASE_D - 0.4:.1f} mm long")

# shift so the face min corner is (0, 0)
bx0, by0, bx1, by1 = body.bounds
def sh(g): return translate(g, -bx0, -by0)
body = sh(body); art_mm = {c: sh(g) for c, g in art_mm.items()}; hole_c = sh(hole_c); fp_face = sh(fp_face)
ropes_mm = [(c, sh(pc), cx - bx0, hw) for c, pc, cx, hw in ropes_mm]
for p in pins: p["face"] = [p["face"][0] - bx0, p["face"][1] - by0]
FW, FH = bx1 - bx0, by1 - by0
print(f"face: {FW:.2f} x {FH:.2f} mm, plate {BASE_T} + relief {max(H.values())} = {BASE_T + max(H.values()):.1f} mm")
print(f"keychain hole: d {2 * HOLE_R} mm at ({hole_c.x:.2f}, {hole_c.y:.2f}), tab angle {TA:.0f} deg")
CAS = {"phi": PHI, "tx": TX, "ty": TY, "dx": -bx0, "dy": -by0, "top_z": TOP_Z}

# ======================= 6. layout image =======================
from PIL import Image, ImageDraw, ImageFont
for d in ("STL", "Images", "Work"): os.makedirs(os.path.join(OUT, d), exist_ok=True)
def raster(g, tf, size):   # one mask per polygon, OR-ed (a hole of one polygon must not erase an island inside it)
    from PIL import ImageChops
    m = Image.new("L", size, 0)
    for p in polys(g):
        q = Image.new("L", size, 0); d = ImageDraw.Draw(q)
        d.polygon([tf(x, y) for x, y in p.exterior.coords], fill=255)
        for r in p.interiors: d.polygon([tf(x, y) for x, y in r.coords], fill=0)
        m = ImageChops.lighter(m, q)
    return m
def layout_png(path):
    S, pad = 10.0, 40
    allb = unary_union([body, fp_face]).bounds
    size = (int((allb[2] - allb[0]) * S + 2 * pad), int((allb[3] - allb[1]) * S + 2 * pad + 30))
    tf = lambda x, y: (pad + (x - allb[0]) * S, size[1] - pad - (y - allb[1]) * S)
    im = Image.new("RGB", size, (235, 235, 240)); dr = ImageDraw.Draw(im)
    im.paste((110, 110, 110), (0, 0), raster(body, tf, size))
    for c in [OUTLINE] + [c for c in art_mm if c != OUTLINE]: im.paste(HEX[c], (0, 0), raster(art_mm[c], tf, size))
    for c, pc, _, _ in ropes_mm: im.paste(HEX[c], (0, 0), raster(pc, tf, size))
    vis = fp_face.difference(body)
    im.paste((255, 0, 200), (0, 0), raster(vis, tf, size))
    dr.line([tf(x, y) for x, y in fp_face.exterior.coords], fill=(0, 140, 255), width=3)
    for p in pins:
        x, y = tf(*p["face"]); r = PIN_HOLE / 2 * S; dr.ellipse([x - r, y - r, x + r, y + r], outline=(255, 160, 0), width=3)
    cx, cy = tf(*cas2face_s(0, FPY0 - 4));
    try: font = ImageFont.truetype("arialbd.ttf", 22)
    except OSError: font = ImageFont.load_default()
    dr.text((cx, cy), "CAP", fill=(0, 140, 255), font=font, anchor="mm")
    dr.text((10, 8), f"blue = casing behind face, magenta = casing showing ({VIS:.0f} mm2), orange = pins, face {FW:.0f}x{FH:.0f} mm",
            fill=(0, 0, 0))
    im.save(path)
def cas2face_s(x, y): fx, fy = cas2face(x, y); return fx - bx0, fy - by0
layout_png(os.path.join(OUT, "Images", "layout.png"))
print(f"layout image: {os.path.join(OUT, 'Images', 'layout.png')}")

# ======================= 7. Blender =======================
def tris(g, seg=1.0):
    g = shapely.segmentize(g.simplify(0.01), seg)
    return [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(g).geoms]
FIL = [OUTLINE] + [c for c in COLORS if c != OUTLINE and (c in art_mm or any(r[0] == c for r in ropes_mm))]
CC = a.casing_color or OUTLINE
if CC.startswith("#"):
    HEX["Casing"] = CC.upper(); FIL.append("Casing"); CC = "Casing"
elif CC not in FIL: die(f"--casing-color {CC} not in {FIL} (or give #RRGGBB)")
job = {"name": NAME, "base": BASE, "out": OUT, "base_t": BASE_T, "hex": HEX, "filaments": FIL, "casing_color": CC,
       "body": tris(body, 2.0), "colors": {c: {"tris": tris(art_mm[c]), "h": H[c]} for c in FIL if c in art_mm},
       "template": TEMPLATE, "casing": CAS, "thumb": TINFO["thumb_hole"]["center"],
       "pins": pins, "pin": {"d": PIN_HOLE, "face_d": PIN_FACE_D, "case_d": PIN_CASE_D},
       "hole": [hole_c.x, hole_c.y, HOLE_R], "save_blend": not a.dry_run, "grip": a.grip, "scoop": a.scoop,
       "ropes": [{"color": c, "tris": tris(pc, 0.5), "cx": cx, "hw": hw} for c, pc, cx, hw in ropes_mm],
       "rope_h": dict(zip(("base", "dome", "tex", "pitch"), map(float, a.rope_h.split(","))))}
jp = os.path.join(OUT, "Work", f"{NAME}_job.json"); json.dump(job, open(jp, "w"))
blender = a.blender or (sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe")) or [None])[-1]
if not blender: die("blender.exe not found (--blender)")
r = subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1",
                    "--python", os.path.join(HERE, "holder_blender.py"), "--", jp], capture_output=True, text=True)
for ln in r.stdout.splitlines():
    if ln.startswith(("  ", "@@")) or "Error" in ln: print(ln)
if r.returncode: die("blender failed:\n" + r.stdout[-3000:] + r.stderr[-3000:])
mesh = json.load(open(os.path.join(OUT, "Work", f"{NAME}_mesh.json")))
bad = [p["name"] for p in mesh["parts"] if p["nonmanifold"]]
if bad: die(f"non-manifold parts after Blender: {bad}")
if any(ln.startswith("@@ probe") and ln.endswith("FAIL") for ln in r.stdout.splitlines()): die("a probe FAILED (see above)")
# ======================= 7b. pins -> biscuits (default; --joint pins keeps the filament pins) =======================
if a.joint == "biscuits":
    sys.path.insert(0, os.path.join(HERE, "biscuits")); import bisc
    for p in mesh["parts"]:
        if (p["object"], p["name"]) in (("Face", "Body"), ("Casing", "Casing print")):
            try:
                bv, bt, msg = bisc.convert(np.array(p["vertices"], float), np.array(p["triangles"], int),
                                           bisc.FACE_D if p["object"] == "Face" else bisc.CASE_D, p["name"], lens=BISC)
            except SystemExit as e: die(f"biscuits: {e} (or use --joint pins)")
            p["vertices"], p["triangles"] = bv.tolist(), bt.tolist(); print("biscuits:", msg)
    cas = next(p for p in mesh["parts"] if p["object"] == "Casing"); cv = np.array(cas["vertices"])
    bv, bt = bisc.biscuit_pair(BISC, (cv[:, 0].min() + cv[:, 0].max()) / 2, cv[:, 1].min() - 8 - bisc.BH / 2 - (bisc.BH + 6))
    mesh["parts"].append({"name": "Biscuits", "object": "Casing", "color": cas["color"], "nonmanifold": 0,
                          "vertices": bv.tolist(), "triangles": bt.tolist()})
    stl = lambda k: os.path.join(OUT, "STL", f"{BASE} - {k}.stl")
    face = [p for p in mesh["parts"] if p["object"] == "Face"]
    bisc.wstl(stl("Face Body"), np.array(face[0]["vertices"]), np.array(face[0]["triangles"]))
    bisc.wstl(stl("Casing"), np.array(cas["vertices"]), np.array(cas["triangles"]))
    bisc.wstl(stl("Biscuits"), bv, bt)
    fv, ft, off = [], [], 0
    for p in face: fv.append(np.array(p["vertices"])); ft.append(np.array(p["triangles"]) + off); off += len(p["vertices"])
    bisc.wstl(stl("Face All"), np.vstack(fv), np.vstack(ft))
    print(f"biscuits: {len(BISC)} x ({' + '.join(f'{x:g}' for x in BISC)}) x {bisc.BH:.1f} x {bisc.BT:.0f} mm part 'Biscuits' on the casing plate; slots = chamfered mouth + peaked roof"
          " (STLs updated; .blend + preview images still show the pin spots)")
# product image: front + back side by side (cap down, PocketBac stand-in), like a shop listing
pf, pb = (os.path.join(OUT, "Images", f"_product_{k}.png") for k in ("front", "back"))
if os.path.exists(pf) and os.path.exists(pb):
    ims = [Image.open(p).convert("RGBA") for p in (pf, pb)]
    sheet = Image.new("RGBA", (2000, 1100), (244, 240, 234, 255)); dr = ImageDraw.Draw(sheet)
    try: lf = ImageFont.truetype("arialbd.ttf", 44)
    except OSError: lf = ImageFont.load_default()
    for k, (im, lab) in enumerate(zip(ims, ("Front View", "Back View"))):
        sheet.alpha_composite(im, (k * 1000, 0)); dr.text((k * 1000 + 500, 1050), lab, fill=(40, 40, 40), font=lf, anchor="mm")
    sheet.convert("RGB").save(os.path.join(OUT, "Images", "preview_product.png"))
    for p in (pf, pb): os.remove(p)
    print(f"product image: {os.path.join(OUT, 'Images', 'preview_product.png')}")
if a.dry_run:
    print(f"dry run done: look at {os.path.join(OUT, 'Images')} (layout.png, preview_*.png). No 3MF written.")
    sys.exit(0)

# ======================= 8. 3MF: Face object (1 part per color) + Casing object =======================
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
parts = mesh["parts"]; U = lambda: str(uuid.uuid4())
groups = {"Face": [i for i, p in enumerate(parts, 1) if p["object"] == "Face"],
          "Casing": [i for i, p in enumerate(parts, 1) if p["object"] == "Casing"]}
OIDS = {"Face": len(parts) + 1, "Casing": len(parts) + 2}
sub = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
       f' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n']
for i, p in enumerate(parts, 1):
    sub.append(f'  <object id="{i}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n')
    sub.append("".join(f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>\n' for x, y, z in p["vertices"]))
    sub.append("    </vertices>\n    <triangles>\n")
    sub.append("".join(f'     <triangle v1="{u}" v2="{v}" v3="{w}"/>\n' for u, v, w in p["triangles"]))
    sub.append("    </triangles>\n   </mesh>\n  </object>\n")
sub.append(" </resources>\n</model>\n")
res, items, mcfg, inst = "", "", "", {}
xoff = {"Face": 20.0, "Casing": 20.0}   # casing mesh already sits 10 mm right of the face
for k, ids in groups.items():
    comps = "".join(f'    <component p:path="/3D/Objects/object_1.model" objectid="{i}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n' for i in ids)
    res += f'  <object id="{OIDS[k]}" p:UUID="{U()}" type="model">\n   <components>\n{comps}   </components>\n  </object>\n'
    items += f'  <item objectid="{OIDS[k]}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {xoff[k]:.4f} 60 0" printable="1"/>\n'
    pxml = "".join(
        f'    <part id="{n}" subtype="normal_part">\n      <metadata key="name" value="{parts[i - 1]["name"]}"/>\n'
        f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
        f'      <metadata key="extruder" value="{FIL.index(parts[i - 1]["color"]) + 1}"/>\n'
        f'      <mesh_stat face_count="{len(parts[i - 1]["triangles"])}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n'
        for n, i in enumerate(ids, 1))
    ext = FIL.index(parts[ids[0] - 1]["color"]) + 1
    sup = ""   # no supports on either plate: casing printed clean without them (SisterHood v2 test print, 2026-12-01)
    mcfg += (f'  <object id="{OIDS[k]}">\n    <metadata key="name" value="{BASE} - {k}"/>\n    <metadata key="extruder" value="{ext}"/>\n{sup}'
             f'    <metadata face_count="{sum(len(parts[i - 1]["triangles"]) for i in ids)}"/>\n{pxml}  </object>\n')
    inst[k] = (f'    <model_instance>\n      <metadata key="object_id" value="{OIDS[k]}"/>\n      <metadata key="instance_id" value="0"/>\n'
             f'      <metadata key="identify_id" value="{100 + OIDS[k]}"/>\n    </model_instance>\n')
main = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
        f' <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        f' <metadata name="Title">{BASE}</metadata>\n <resources>\n{res} </resources>\n <build p:UUID="{U()}">\n{items} </build>\n</model>\n')
# plate 1 = Face (multi-color), plate 2 = Casing (one color, no swaps / prime tower)
ms = (f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n{mcfg}' + "".join(
      f'  <plate>\n    <metadata key="plater_id" value="{n}"/>\n'
      f'    <metadata key="plater_name" value="{NAME} {k}"/>\n    <metadata key="locked" value="false"/>\n'
      f'    <metadata key="filament_map_mode" value="Auto For Flush"/>\n{inst[k]}  </plate>\n' for n, k in enumerate(("Face", "Casing"), 1))
      + '</config>\n')
nf = len(FIL)
seed_cfg = {"printer_settings_id": "seed", "nozzle_diameter": [a.nozzle], "printable_area": ["0x0", "256x0", "256x256", "0x256"],
            "filament_colour": [HEX[c].upper() for c in FIL], "filament_settings_id": ["Bambu PLA Basic"] * nf,
            # convert_printer copies these from the source; missing = template's 2-slot defaults leak -> check_3mf FAIL (2026-12-02)
            "filament_colour_type": ["1"] * nf, "filament_multi_colour": [HEX[c].upper() for c in FIL],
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
seed = os.path.join(OUT, "Work", f"{BASE}_seed.3mf")
with zipfile.ZipFile(seed, "w", zipfile.ZIP_DEFLATED) as z:
    for k, v in files.items(): z.writestr(k, v)
staged = os.path.join(OUT, "Work", f"{BASE}_staged.3mf")
if os.path.exists(staged): os.remove(staged)
r = subprocess.run([sys.executable, "-I", CONVERT, seed, staged, "--printer", a.printer, "--nozzle", a.nozzle], capture_output=True, text=True)
print("\n".join("  " + l for l in r.stdout.splitlines() if l.startswith(("filament", "target", "WARN", "FAIL", "plate"))))
if r.returncode or not os.path.exists(staged): die("convert_printer failed:\n" + r.stdout[-2000:] + r.stderr[-2000:])
sys.stdout.flush()
v = subprocess.run([sys.executable, "-I", VALIDATE, staged])
if v.returncode: die("staged 3MF did not pass validation; destination untouched. Read the defect counts above.")
os.replace(staged, OUT3MF)
print("filaments: " + ", ".join(f"{i + 1}={c} {HEX[c]}" for i, c in enumerate(FIL)) + f" (casing = {CC})")
print(f"wrote {OUT3MF}")
json.dump({"name": NAME, "svgs": os.path.abspath(a.svgs), "art_mm": [AW, AH], "face_mm": [FW, FH, BASE_T + max(H.values())],
           "cap": a.cap, "casing_visible_mm2": VIS, "casing_visible_side_mm2": SIDE, "tab_angle": TA, "pins": len(pins),
           "pin_cut_mm": PIN_FACE_D + PIN_CASE_D - 0.4, "joint": a.joint, "filaments": FIL, "args": sys.argv[1:]},
          open(os.path.join(OUT, "Work", "build.json"), "w"), indent=1)
