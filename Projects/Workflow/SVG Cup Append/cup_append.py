"""Add a multi-color SVG layer set to a cooler cup 3MF: raised relief on the cup front and/or inlay on the lid.

Input: a layer set from the SVG Creation workflow (<Name>_<Color>.svg + layers.json) and a cup 3MF.
cup: each color = own closed shell wrapped onto the cup wall (sunk EMBED into it), appended to the cup
     part's mesh (one part, overlapping shells, like the Grinch/Snoopy finals). Outline stands taller.
lid: the lid prints face-down, so colors are inlaid flush (LID_DEPTH pocket, own shells joined into the
     cap mesh, like the Grinch caps). Art reads upright with the straw hole at 12 o'clock; by default it
     sits below the hole or wherever misses it. The hole cuts the art only with --lid-place through.
Separate shells -> Bambu's paint bucket stops at each color. Other objects, plates, settings untouched.

Run: python -I cup_append.py <layer_set_dir> <src.3mf> <out.3mf> [options]   (see SVG_Cup_Append_Workflow.md)
"""
import argparse, glob, json, math, os, re, subprocess, sys, zipfile
from tempfile import NamedTemporaryFile
import numpy as np
import shapely
from shapely import make_valid
from shapely.affinity import affine_transform, rotate
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from shapely.prepared import prep

HERE = os.path.dirname(os.path.abspath(__file__))
# cooler cup base (NewSTL/cup.stl, 116.84 tall): mm measured from the cup bottom
RECESS_TOP = 31.5         # spigot recess edge (wall leaves R below this)
RECESS_GAP = 1.0          # art bottom stays this far above it
TOP_GAP = 3.592           # art top stays this far below the cup rim
W_MAX = 60.0              # arc width limit: grip panels start ~50deg = +-36.6mm
EMBED = 0.2               # cup bodies sink into wall
R_PLAIN = 41.91           # plain cup front wall radius
# lid (cap.stl): flat top face prints on the bed
LID_DEPTH = 0.6           # inlay depth (3 layers @ 0.2)
LID_EDGE = 1.0            # art stays this far inside the flat face edge
LID_MAX_TILT = 45.0       # lid art may tilt this much either way, never lie on its side or upside down
LID_HOLE_GAP = 1.0        # art stays this far from the straw hole (through mode: 0.5 rim kept)

ap = argparse.ArgumentParser()
ap.add_argument("layers", help="layer set folder (has layers.json)")
ap.add_argument("src", help="cup 3MF (never modified)")
ap.add_argument("out", help="output 3MF")
ap.add_argument("--target", choices=("cup", "lid", "both"), default="cup", help="where the art goes")
g = ap.add_mutually_exclusive_group()
g.add_argument("--height-mm", type=float, help="cup art height (default: layers.json size)")
g.add_argument("--width-mm", type=float, help="cup art arc width")
ap.add_argument("--align", choices=("center", "top"), default="center", help="cup: center in free band, or top at rim gap")
ap.add_argument("--z-shift", type=float, default=0.0, help="cup: move art up (+) / down (-) mm after aligning")
ap.add_argument("--u-shift", type=float, default=0.0, help="cup: move art around the cup (+ = right, arc mm)")
ap.add_argument("--outline", help="color that wins overlaps, fills hairline gaps, stands taller on the cup (default: Black/White if present)")
ap.add_argument("--heights", default="", help='cup raise per color, e.g. "White=0.8,Pink=0.6" (default outline 0.8, others 0.6)')
ap.add_argument("--clean-px", type=float, default=1.5, help="cleanup opening radius, svg px (smaller keeps finer detail)")
ap.add_argument("--min-area-px", type=float, default=200, help="drop color pieces smaller than this, svg px^2")
ap.add_argument("--fill-holes", action="store_true", help="fill holes inside the art with the outline color (default: keep open, e.g. P counter)")
ap.add_argument("--lid-place", choices=("best", "below", "miss", "gap", "through"), default="best",
                help="lid: best = largest of below/miss/gap (default); below the straw hole; anywhere that misses it; "
                     "hole inside a gap of the art; or centered with the hole cut through the art (only on request)")
ap.add_argument("--lid-height-mm", type=float, help="lid art height (default: largest that fits)")
ap.add_argument("--lid-rotate", type=float, help="lid: turn the art this many degrees, counterclockwise as read from outside (default: 0; best tries 0, +-15, +-30, +-45; at most +-45: the art's top always points to the straw hole)")
ap.add_argument("--lid-shift", default="0,0", help='lid: nudge "right,up" mm (hole = up)')
ap.add_argument("--object", default="cup", help="name (substring) of the cup object in the 3MF")
ap.add_argument("--lid-object", default="cap", help="name (substring) or object id of the lid in the 3MF")
ap.add_argument("--work", help=r"work folder (default: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\<Name>\work)")
ap.add_argument("--blender", help="blender.exe (default: newest under Program Files\\Blender Foundation)")
ap.add_argument("--dry-run", action="store_true", help="layout + previews only, no 3MF written")
ap.add_argument("--force", action="store_true", help="allow overwriting out, or adding to a cup/lid that already has art")
a = ap.parse_args()
DO_CUP, DO_LID = a.target in ("cup", "both"), a.target in ("lid", "both")

def die(msg): sys.exit("ERROR: " + msg)

# ---------- layer set ----------
meta = json.load(open(os.path.join(a.layers, "layers.json")))
NAME = meta["name"]
COLORS = [l["color"] for l in meta["layers"]]
HEX = {l["color"]: l.get("hex", "#888888") for l in meta["layers"]}
OUTLINE = a.outline or next((c for c in ("Black", "White") if c in COLORS), None)
if OUTLINE and OUTLINE not in COLORS: die(f"--outline {OUTLINE} not in layers {COLORS}")
H = {c: (0.8 if c == OUTLINE else 0.6) for c in COLORS}
for kv in filter(None, a.heights.split(",")):
    k, v = kv.split("="); H[k.strip()] = float(v)
WORK = a.work or rf"G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\{NAME}\work"
if os.path.abspath(a.out) == os.path.abspath(a.src) and not a.force and not a.dry_run:
    die("out == src: pass --force to overwrite the src in place")
if os.path.exists(a.out) and not a.force and not a.dry_run: die(f"{a.out} exists (--force to overwrite)")

def bez(p0, p1, p2, p3, n=8):
    t = np.linspace(0, 1, n + 1)[1:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3

def load_svg(path):  # M/C/L/H/V/Z paths, absolute or relative; potrace <g transform="translate() scale()">; evenodd -> shapely
    txt = open(path).read()
    rings = []
    for d in re.findall(r'\sd="([^"]+)"', txt):
        toks = re.findall(r'[MmCcLlHhVvZz]|-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?', d)
        i = 0; cmd = None; cur = start = np.zeros(2); ring = []
        while i < len(toks):
            if toks[i].isalpha(): cmd = toks[i]; i += 1
            if cmd in "Zz":
                if len(ring) > 2: rings.append(np.array(ring))
                ring = []; cur = start; continue
            rel = cmd.islower(); k = cmd.upper(); base = cur if rel else np.zeros(2)
            if k in "HV":
                v = float(toks[i]); i += 1
                cur = np.array([v + (cur[0] if rel else 0), cur[1]]) if k == "H" else np.array([cur[0], v + (cur[1] if rel else 0)])
                ring.append(cur); continue
            n = 3 if k == "C" else 1
            p = [base + np.array([float(toks[i + 2 * j]), float(toks[i + 2 * j + 1])]) for j in range(n)]; i += 2 * n
            if k == "M":
                if len(ring) > 2: rings.append(np.array(ring))
                ring = [p[0]]; start = p[0]; cmd = "l" if rel else "L"
            elif k == "C": ring.extend(bez(cur, *p))
            else: ring.append(p[0])
            cur = p[-1]
        if len(ring) > 2: rings.append(np.array(ring))
    gt = re.search(r'<g[^>]*transform="translate\(([-\d.eE]+)[ ,]+([-\d.eE]+)\)\s*scale\(([-\d.eE]+)[ ,]+([-\d.eE]+)\)"', txt)
    if gt:
        tx, ty, sx, sy = map(float, gt.groups()); rings = [r * [sx, sy] + [tx, ty] for r in rings]
    g = None
    for r in rings:
        p = make_valid(Polygon(r))
        g = p if g is None else g.symmetric_difference(p)
    return g.buffer(0)

def clean(g, r=None):  # drop slivers / specks (svg px)
    r = a.clean_px if r is None else min(r, a.clean_px)
    if r > 0: g = g.buffer(-r).buffer(r)
    return unary_union([p for p in getattr(g, "geoms", [g]) if p.area > a.min_area_px])

def filled(g): return unary_union([Polygon(p.exterior) for p in getattr(g, "geoms", [g])])

L = {l["color"]: load_svg(os.path.join(a.layers, l["file"])) for l in meta["layers"]}
sil = unary_union(list(L.values())).buffer(2).buffer(-2)   # closes hairline gaps, keeps holes
if a.fill_holes: sil = filled(sil)
art = {}
if OUTLINE:  # outline wins overlaps; others cut by everything placed before them; leftovers -> outline
    taken = L[OUTLINE]
    for c in COLORS:
        if c == OUTLINE: continue
        art[c] = clean(L[c].difference(taken)); taken = taken.union(art[c])
    art[OUTLINE] = clean(sil.difference(unary_union([art[c] for c in art])), 0.5)
else:
    taken = None
    for c in COLORS:
        art[c] = clean(L[c] if taken is None else L[c].difference(taken)); taken = art[c] if taken is None else taken.union(art[c])
art = {c: g for c, g in art.items() if not g.is_empty}
X0, Y0, X1, Y1 = sil.bounds; CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2

def triangulate(g, seg):
    g = shapely.segmentize(g.simplify(0.012), seg)
    return [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(g).geoms]

# ---------- 3MF objects ----------
zin = zipfile.ZipFile(a.src)
cfg = zin.read("Metadata/model_settings.config").decode()
root = zin.read("3D/3dmodel.model").decode()
paths = dict(re.findall(r'<object id="(\d+)"[^>]*>\s*<components>\s*<component p:path="([^"]+)"', root))
OBJS = []
for oid, blk in re.findall(r'<object id="(\d+)">(.*?)</object>', cfg, re.S):
    nm = re.search(r'key="name" value="([^"]*)"', blk).group(1)
    if oid in paths and blk.count("<part ") == 1:
        OBJS.append((oid, nm, paths[oid].lstrip("/")))

def find_obj(key, what):
    c = [o for o in OBJS if o[0] == key] or [o for o in OBJS if key.lower() in o[1].lower()]
    if not c: die(f'no single-part {what} object matching "{key}" (objects: {[(o[0], o[1]) for o in OBJS]})')
    return max(c, key=lambda o: zin.getinfo(o[2]).file_size)

def read_mesh(model):
    m = zin.read(model).decode()
    V = np.array(re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"', m), float)
    T = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', m), int)
    return m, V, T

STL_DT = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("x", "<u2")])
def write_stl(path, V, T):
    rec = np.zeros(len(T), dtype=STL_DT); rec["v"] = V[T].astype("<f4")
    with open(path, "wb") as f: f.write(b"\0" * 80 + np.uint32(len(T)).tobytes() + rec.tobytes())
def read_indexed_mesh(path):
    with open(path, encoding="utf-8") as stream:
        mesh = json.load(stream)
    return np.asarray(mesh["vertices"], dtype=float), np.asarray(mesh["triangles"], dtype=int)

def vxml(V): return "".join(f'     <vertex x="{p:.17g}" y="{q:.17g}" z="{t:.17g}"/>\n' for p, q, t in V)
def txml(T): return "".join(f'     <triangle v1="{p}" v2="{q}" v3="{t}"/>\n' for p, q, t in T)

blender = a.blender or (sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe")) or [None])[-1]
if not blender: die("blender.exe not found (--blender)")
def run_blender(script, *args):
    r = subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(HERE, script), "--", *args], capture_output=True, text=True)
    for ln in r.stdout.splitlines():
        if ln.startswith(("  ", "Saved")) or "Error" in ln: print(ln)
    if r.returncode: die("blender failed:\n" + r.stdout[-3000:] + r.stderr[-3000:])

for d in ("Work", "STL", "Images"): os.makedirs(os.path.join(WORK, d), exist_ok=True)
edits = {}   # model path -> new text
faces = {}   # object id -> new face count

# ---------- cup: raised relief on the front wall ----------
if DO_CUP:
    OBJ, OBJ_NAME, MODEL = find_obj(a.object, "cup")
    m, V, T = read_mesh(MODEL)
    z0, z1 = V[:, 2].min(), V[:, 2].max()
    band = (V[:, 2] > z0 + RECESS_TOP + 2) & (V[:, 2] < z1 - TOP_GAP - 2) & (np.abs(V[:, 0]) < 15) & (V[:, 1] < 0)
    R = np.hypot(V[band, 0], V[band, 1]).max()
    print(f"cup: object {OBJ} '{OBJ_NAME}' ({MODEL}), {len(V)} verts {len(T)} tris, z {z0:.2f}..{z1:.2f}, front wall R {R:.3f}")
    if abs(R - R_PLAIN) > 0.05 and not a.force:
        die(f"front wall R {R:.3f} != {R_PLAIN}: cup already has relief, or not the cooler cup base (--force to continue)")
    if "paint_color" in m: print("note: cup has painted triangles; kept, new relief comes unpainted")
    # layout: u = arc mm from front, z = 3MF local z
    zmin, zmax = z0 + RECESS_TOP + RECESS_GAP, z1 - TOP_GAP
    s = a.width_mm / (X1 - X0) if a.width_mm else (a.height_mm or meta["size_mm"][1]) / (Y1 - Y0)
    w, h = (X1 - X0) * s, (Y1 - Y0) * s
    if h > zmax - zmin:
        print(f"WARNING: {h:.1f} mm tall > free band {zmax - zmin:.1f} mm -> scaled down"); s *= (zmax - zmin) / h; w, h = (X1 - X0) * s, (Y1 - Y0) * s
    # Art must stay on the smooth front between the grip ribs (W_MAX keeps ~6 mm padding each side). Never wider.
    if w > W_MAX + 1e-6:
        print(f"NOTE: {w:.2f} mm wide > {W_MAX} mm between the grips -> scaled down to fit"); s *= W_MAX / w; w, h = (X1 - X0) * s, (Y1 - Y0) * s
    if abs(a.u_shift) + w / 2 > W_MAX / 2 + 1e-6:
        die(f"--u-shift {a.u_shift} puts the art edge {abs(a.u_shift) + w / 2:.1f} mm from center: past the {W_MAX / 2:.0f} mm grip limit. Use a smaller shift or size")
    ztop = ((zmin + zmax + h) / 2 if a.align == "center" else zmax) + a.z_shift
    if ztop > zmax + 1e-6 or ztop - h < zmin - 1e-6:
        die(f"art z {ztop - h:.2f}..{ztop:.2f} leaves the free band {zmin:.2f}..{zmax:.2f} (rim / spigot). Use a smaller --z-shift or size")
    tf = [s, 0, 0, -s, -CX * s + a.u_shift, ztop + Y0 * s]
    print(f"cup art: {w:.2f} x {h:.2f} mm, z {ztop - h:.2f}..{ztop:.2f} (local), {ztop - h - z0:.2f}..{ztop - z0:.2f} from cup bottom")
    tris = {}
    for c, g in art.items():
        tris[c] = triangulate(affine_transform(g, tf), 0.35)   # dense boundary for bending
        print(f"  {c}: raise {H[c]} mm")
    jt = os.path.join(WORK, "Work", f"{NAME}_tris.json")
    json.dump({"name": NAME, "R": R, "embed": EMBED, "heights": H, "hex": HEX, "tris": tris}, open(jt, "w"))
    cup_stl = os.path.join(WORK, "Work", "cup_preview.stl"); write_stl(cup_stl, V, T)
    run_blender("cup_decal_blender.py", jt, WORK, cup_stl)
    lv, lt = read_indexed_mesh(os.path.join(WORK, "Work", f"{NAME}_cup_mesh.json"))
    lr = np.hypot(lv[:, 0], lv[:, 1])
    print(f"cup relief r {lr.min():.3f}..{lr.max():.3f} (wall {R:.3f})")
    i = m.rindex("\n", 0, m.index("</vertices>")) + 1; m = m[:i] + vxml(lv) + m[i:]
    i = m.rindex("\n", 0, m.index("</triangles>")) + 1; m = m[:i] + txml(lt + len(V)) + m[i:]
    edits[MODEL] = m; faces[OBJ] = len(T) + len(lt)

# ---------- lid: flush inlay on the top face ----------
if DO_LID:
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    LID, LID_NAME, LMODEL = find_obj(a.lid_object, "lid")
    m, V, T = read_mesh(LMODEL)
    z0 = V[:, 2].min()
    on = np.all(np.abs(V[T][:, :, 2] - z0) < 2e-3, axis=1)
    face = unary_union([Polygon(t[:, :2]).buffer(1e-4) for t in V[T[on]] if Polygon(t[:, :2]).area > 1e-9]).buffer(-1e-4)
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]]])
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V), len(V))), directed=False)
    nshell = len(set(lab[T[on][:, 0]]))
    print(f"lid: object {LID} '{LID_NAME}' ({LMODEL}), {len(V)} verts {len(T)} tris, face z {z0:.2f}, face shells {nshell}")
    if nshell > 1 and not a.force: die("lid face already has inlaid art (--force to continue)")
    if nshell > 1: face = max(getattr(face, "geoms", [face]), key=lambda g: g.area)
    if face.geom_type != "Polygon" or not face.interiors: die(f"lid face at z {z0:.2f} is not one disc with a straw hole")
    disc = Polygon(face.exterior); hole = Polygon(max(face.interiors, key=lambda r: Polygon(r).area))
    Rf = math.sqrt(disc.area / math.pi); oc = np.array(disc.centroid.coords[0])
    hc = np.array(hole.centroid.coords[0]) - oc; rh = math.sqrt(hole.area / math.pi); dh = np.hypot(*hc)
    # frame (a right, b up) as read from outside (view x = -local x), hole straight up at (0, dh)
    bl = hc / dh                                   # up, in local xy
    al = np.array([-bl[1], bl[0]])                 # right, in local xy (mirrored view)
    print(f"  face R {Rf:.2f}, straw hole d {2 * rh:.2f} at {dh:.2f} mm from center")
    allowed = Point(0, 0).buffer(Rf - LID_EDGE, 256)
    if a.lid_place != "through": allowed = allowed.difference(Point(0, dh).buffer(rh + LID_HOLE_GAP, 128))
    pa = prep(allowed)
    sx, sy = a.lid_shift.split(",")
    ta0, tb0 = float(sx), float(sy)
    top = dh - rh - LID_HOLE_GAP

    def oriented(r):  # art turned r degrees (counterclockwise as read from outside)
        fr = rotate(filled(sil), -r, origin=(CX, CY)); gr = rotate(sil, -r, origin=(CX, CY))
        bx0, by0, bx1, by1 = fr.bounds
        return {"r": r, "fill": fr.simplify(2),   # holes filled: art never straddles the straw hole
                "gap": gr.simplify(0.5),          # holes kept: the hole may sit inside a gap of the art (never on it)
                "cx": (bx0 + bx1) / 2, "cy": (by0 + by1) / 2, "w": bx1 - bx0, "h": by1 - by0}

    def place(g, s, ta, tb, o): return affine_transform(g, [s, 0, 0, -s, ta - o["cx"] * s, tb + o["cy"] * s])

    def fits(s, mode, o):  # -> (ta, tb) or None
        if mode == "below":
            tb = (top - (Rf - LID_EDGE)) / 2 + tb0   # centered in the span below the hole
            return (ta0, tb) if pa.contains(place(o["fill"], s, ta0, tb, o)) else None
        if mode == "through":
            return (ta0, tb0) if pa.contains(place(o["fill"], s, ta0, tb0, o)) else None
        shp = o["gap"] if mode == "gap" else o["fill"]
        st = 0.5; grid = np.arange(-Rf, Rf + st, st)
        ok = [(x, y) for x in grid for y in grid if pa.contains(place(shp, s, x, y, o))]
        if mode == "gap":   # only spots where the hole is inside the art's outline (in a gap), not beside it
            ok = [(x, y) for x, y in ok if place(o["fill"], s, x, y, o).contains(Point(0, dh))]
        if not ok: return None
        c = np.mean(ok, axis=0); best = min(ok, key=lambda q: np.hypot(q[0] - c[0], q[1] - c[1]))
        return (best[0] + ta0, best[1] + tb0)

    def biggest(mode, o):  # -> (scale, pos) or (0, None)
        if a.lid_height_mm:
            s = a.lid_height_mm / (Y1 - Y0); return (s, fits(s, mode, o))
        lo, hi = 0.0, 2 * Rf / max(o["w"], o["h"])
        if mode in ("miss", "gap"): hi = min(hi, 2 * Rf / o["h"])
        for _ in range(16 if mode in ("below", "through") else 9):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if fits(mid, mode, o) else (lo, mid)
        return (lo, fits(lo, mode, o) if lo > 0 else None)

    if a.lid_rotate is not None and abs(a.lid_rotate) > LID_MAX_TILT:
        die(f"--lid-rotate {a.lid_rotate:g}: the art must stay upright (top toward the straw hole), at most {LID_MAX_TILT:g} degrees either way")
    modes = ("below", "miss", "gap") if a.lid_place == "best" else (a.lid_place,)
    rots = [a.lid_rotate] if a.lid_rotate is not None else ([0, 15, -15, 30, -30, 45, -45] if a.lid_place == "best" else [0])
    options = []
    for r in rots:
        o = oriented(r)
        for md in modes:
            sm, pm = biggest(md, o)
            options.append((sm if pm else 0, md, r, o, pm))
    if len(options) > 1:
        print("  lid options (logo size, placement, rotation):")
        for sm, md, r, o, pm in sorted(options, key=lambda t: -t[0]):
            print(f"    {(X1 - X0) * sm:5.1f} x {(Y1 - Y0) * sm:5.1f} mm  --lid-place {md} --lid-rotate {r:g}" if pm
                  else f"      does not fit  --lid-place {md} --lid-rotate {r:g}")
    s, mode, r, o, pos = max(options, key=lambda t: t[0])
    if pos is None or s <= 0:
        die(f"art does not fit on the lid" + (f" at --lid-height-mm {a.lid_height_mm}" if a.lid_height_mm else "") + f" with --lid-place {a.lid_place}")
    ta, tb = pos
    lw, lh = (X1 - X0) * s, (Y1 - Y0) * s
    print(f"lid art ({mode}, rotate {r:g}): {lw:.2f} x {lh:.2f} mm, center {ta:.2f},{tb:.2f} mm (right,up from lid center; hole up)")
    # frame -> local: p_local = oc + a*al + b*bl
    M = [al[0], bl[0], al[1], bl[1], oc[0], oc[1]]
    keep = face.buffer(-(0.5 if a.lid_place == "through" else 0.05))    # through: hole cuts the art, 0.5 rim stays
    ltris, lg = {}, []
    for c, g in art.items():
        gl = affine_transform(place(rotate(g, -r, origin=(CX, CY)), s, ta, tb, o), M).intersection(keep)
        gl = unary_union([p for p in getattr(gl, "geoms", [gl]) if p.geom_type == "Polygon" and p.area > 0.05])
        if gl.is_empty: print(f"  {c}: nothing left on the lid"); continue
        ltris[c] = triangulate(gl, 0.5); lg.append(gl)
        print(f"  {c}: {gl.area:.0f} mm2, {len(getattr(gl, 'geoms', [gl]))} pieces")
    cut = unary_union([g.buffer(1e-3, join_style="mitre") for g in lg])   # one clean outline: touching colors would leave inner walls
    jt = os.path.join(WORK, "Work", f"{NAME}_lid_tris.json")
    rz = math.atan2(bl[0], -bl[1])   # preview camera from below: hole up
    json.dump({"name": NAME, "z0": z0, "depth": LID_DEPTH, "hex": HEX, "tris": ltris, "cut": triangulate(cut, 0.5), "cam_rz": rz,
               "center": [float(oc[0]), float(oc[1])]}, open(jt, "w"))
    cap_stl = os.path.join(WORK, "Work", "lid_src.stl"); write_stl(cap_stl, V, T)
    run_blender("lid_inlay_blender.py", jt, WORK, cap_stl)
    nv, nt = read_indexed_mesh(os.path.join(WORK, "Work", f"{NAME}_lid_mesh.json"))
    i = m.index("<vertices>") + len("<vertices>\n"); j = m.rindex("\n", 0, m.index("</vertices>")) + 1; m = m[:i] + vxml(nv) + m[j:]
    i = m.index("<triangles>") + len("<triangles>\n"); j = m.rindex("\n", 0, m.index("</triangles>")) + 1; m = m[:i] + txml(nt) + m[j:]
    edits[LMODEL] = m; faces[LID] = len(nt)
    print(f"lid tris {len(T)} -> {len(nt)}")

if a.dry_run: sys.exit(f"dry run: previews in {os.path.join(WORK, 'Images')}")

# ---------- write 3MF ----------
for oid, n in faces.items():
    i = cfg.index(f'<object id="{oid}">'); j = cfg.index("</object>", i)
    cfg = cfg[:i] + re.sub(r'face_count="\d+"', f'face_count="{n}"', cfg[i:j]) + cfg[j:]
edits["Metadata/model_settings.config"] = cfg
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
# Stage beside the destination so publication is atomic, including in-place runs.
os.makedirs(os.path.join(WORK, "Work"), exist_ok=True)
with NamedTemporaryFile(dir=os.path.join(WORK, "Work"), suffix=".3mf", delete=False) as staged:   # cancelled runs leave junk in work
    tmp = staged.name
try:
    with zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        for it in zin.infolist():
            data = edits[it.filename].encode() if it.filename in edits else zin.read(it)
            zo.writestr(it, data, compress_type=zipfile.ZIP_DEFLATED)
    sys.stdout.flush()
    result = subprocess.run([sys.executable, "-I", os.path.join(HERE, "validate_3mf.py"), tmp])
    if result.returncode:
        die("staged 3MF did not pass validation. Destination kept as-is. Check the meshes listed above.")
    import shutil; shutil.move(tmp, a.out)                 # work may be on another drive
finally:
    if os.path.exists(tmp):
        os.unlink(tmp)
print(f"wrote {a.out}")
